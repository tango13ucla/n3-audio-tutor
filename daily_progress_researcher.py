#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Autonomous Daily Learning Scientist & Progress Researcher (v107).

Runs automatically every night (02:02 AM PT night_summary), every morning (04:05 AM PT pre-deck
& post-deck across all 3 GitHub Actions workflows), and on demand:
  1. Forensically analyzes multi-day study telemetry (`practice_log.jsonl`, `n3_live_state.json`,
     `night_summary.json`, `cloud_state_snapshot.json`) across all 4 quiz pillars + daily 24 vocab.
  2. Self-heals any stuck or silently downgraded items whose verified multi-day clean first-try
     passes in `practice_log.jsonl` exceed their stored streak.
  3. Clusters recent mistakes, hesitations (HES:), lookups (LK:), speaking slips (SPK:), and
     confusion pairs into linguistic root-cause families + identifies 2/3 harvestable ROI targets.
  4. Synthesizes plain-Chinese zero-dash daily coaching insights (Gemini 2.5 Flash/Pro when
     GEMINI_API_KEY is present, with high-signal deterministic analytical fallback).
  5. Writes actionable steering directives into `tutor_prefs.json["research_directives"]` so the
     next day's deck and podcast actively adapt to real progress.
  6. In `--mode post-deck --strict`, audits the freshly built `index.html` for zero-waste
     integrity (zero cleanly-passed-yesterday bouncebacks, zero stuck items, high freshness)
     and fails CI if any invariant is violated.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import pathlib
import re
import sys
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from zoneinfo import ZoneInfo

BASE_DIR = pathlib.Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from grok_point_resolver import assert_zero_pii_text, contains_pii

PT_TZ = ZoneInfo("America/Los_Angeles")
STATE_PATH = BASE_DIR / "n3_live_state.json"
LOG_PATH = BASE_DIR / "practice_log.jsonl"
PREFS_PATH = BASE_DIR / "tutor_prefs.json"
NIGHT_PATH = BASE_DIR / "night_summary.json"
HTML_PATH = BASE_DIR / "index.html"
OUT_JSON = BASE_DIR / "daily_study_research.json"
OUT_MD = BASE_DIR / "daily_study_research.md"

NON_QUIZ_PREFIXES = ("VC-", "GA-", "HES:", "LK:", "SPK:", "RV:", "RADIO_FB:", "ENG:", "MOCK:", "N3_SCORE:", "CLINIC:", "DICT:", "FLASH-", "GPT_OK:", "GPT_WEAK:", "GROK_OK:", "GROK_WEAK:", "GPT_LOG:")


def _clean_cn(text: str) -> str:
    s = str(text or "").replace("——", "，").replace("—", "，").strip()
    s = re.sub(r"\s+", " ", s)
    return s


def _norm_ymd(raw: str) -> str:
    digits = re.sub(r"[^0-9]", "", str(raw or ""))
    return digits[:8] if len(digits) >= 8 else ""


def _study_day_from_ts(ts_raw: str) -> str:
    s = str(ts_raw or "").strip()
    if not s.startswith("202"):
        return ""
    try:
        dt_utc = datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))
        return (dt_utc.astimezone(PT_TZ) - datetime.timedelta(hours=4)).strftime("%Y-%m-%d")
    except Exception:
        return s[:10] if re.match(r"^\d{4}-\d{2}-\d{2}", s) else ""


def _days_between(ymd_a: str, ymd_b: str) -> int:
    a, b = _norm_ymd(ymd_a), _norm_ymd(ymd_b)
    if len(a) != 8 or len(b) != 8:
        return 99
    try:
        da = datetime.date(int(a[:4]), int(a[4:6]), int(a[6:8]))
        db = datetime.date(int(b[:4]), int(b[4:6]), int(b[6:8]))
        return (db - da).days
    except Exception:
        return 99


def _clean_family_label(raw_fam: str, section: str) -> str:
    s = re.sub(r"^\d+(?:\.\d+)?\.\s*", "", str(raw_fam or "")).strip()
    if section == "listening_points":
        if not s:
            return "听力即时应答"
        return f"听力·{s[:14]}"
    if section == "henkei_points":
        if "敬" in s or "授受" in s or "謙譲" in s or "尊敬" in s:
            return "敬语与授受方向"
        if "自他" in s:
            return "自他动词配对"
        if "使役" in s or "被动" in s or "受身" in s:
            return "使役与被动变形"
        return s[:14] or "动词活用变形"
    if section == "vocab_tracked":
        if "假名" in s or "副词" in s or "拟态" in s:
            return "纯假名与拟态副词"
        if "读音" in s or "长短" in s or "促音" in s:
            return "汉字读音与长短促音"
        return s[:14] or "核心词汇辨析"
    # Grammar families -> clean Chinese labels
    fam_map = {
        "時間": "时间与瞬间",
        "原因": "原因与结果",
        "逆接": "逆接与让步",
        "条件": "条件与假设",
        "仮定": "条件与假设",
        "推量": "推量与判断",
        "伝聞": "推量与传闻",
        "授受": "敬语与授受",
        "敬語": "敬语与授受",
        "限定": "限定与否定呼应",
        "否定": "限定与否定呼应",
        "程度": "比较与程度",
        "比較": "比较与程度",
        "対象": "对象与基准",
        "基準": "对象与基准",
        "アスペクト": "体态与情感强制",
        "感情": "体态与情感强制",
        "並列": "并列与伴随",
        "付帯": "并列与伴随",
    }
    for kw, cn in fam_map.items():
        if kw in s:
            return cn
    return _clean_cn(s)[:14] or "核心语法辨析"


def _build_state_index(state: dict) -> tuple[dict[str, tuple[str, dict]], dict[str, str]]:
    """Map every lookup key (point, name, id, word) -> (section, item_dict) and key -> canonical display name."""
    idx: dict[str, tuple[str, dict]] = {}
    disp: dict[str, str] = {}
    is_n2 = str(state.get("phase") or "") in ("n2_climb", "n1_sprint") and bool(state.get("n2_grammar_points"))
    spec: tuple[tuple[str, tuple[str, ...]], ...] = (
        ("grammar_points", ("name", "id")),
        ("henkei_points", ("id", "name")),
        ("listening_points", ("id", "name")),
        ("vocab_tracked", ("word",)),
    )
    if is_n2:
        spec = spec + (("n2_grammar_points", ("point", "id")),)
    for sec, fields in spec:
        for it in state.get(sec, []) or []:
            if not isinstance(it, dict):
                continue
            canon = str(it.get(fields[0]) or "").strip()
            if not canon:
                continue
            for f in fields:
                k = str(it.get(f) or "").strip()
                if k:
                    idx[k] = (sec, it)
                    raw_d = str(it.get("point") or it.get("name") or it.get("word") or canon)
                    if sec == "henkei_points" and "→" in raw_d:
                        raw_d = raw_d.split("→", 1)[1].strip()
                    disp[k] = raw_d
    return idx, disp


def _parse_practice_log() -> tuple[dict[str, list[dict]], dict[str, dict[str, dict[str, int]]]]:
    """Return (events_by_study_day, item_day_outcomes[key][ymd] = {ok, ng, hes})."""
    by_day: dict[str, list[dict]] = defaultdict(list)
    outcomes: dict[str, dict[str, dict[str, int]]] = defaultdict(lambda: defaultdict(lambda: {"ok": 0, "ng": 0, "hes": 0}))
    if not LOG_PATH.exists():
        return by_day, outcomes

    for raw in LOG_PATH.read_text(encoding="utf-8").splitlines():
        raw = raw.strip()
        if not raw:
            continue
        try:
            ev = json.loads(raw)
        except Exception:
            continue
        sday = _study_day_from_ts(ev.get("ts", ""))
        if not sday:
            continue
        ymd = sday.replace("-", "")
        by_day[sday].append(ev)

        cid = str(ev.get("id") or "").strip()
        pt = str(ev.get("point") or "").strip()
        ok = str(ev.get("correct", "")).lower() == "true" or ev.get("correct") is True
        again = str(ev.get("ask_again", "")).lower() == "true" or ev.get("ask_again") is True
        choice = str(ev.get("choice") or "")

        if cid.startswith("HES:") or choice == "犹豫过关":
            k = pt or cid[4:].strip()
            if k:
                outcomes[k][ymd]["hes"] += 1
            continue
        if cid.startswith("GA-"):
            if pt:
                if choice in ("盘点:陌生", "盘点:易混", "盘点:不熟"):
                    outcomes[pt][ymd]["ga_reset"] = 1
                elif choice == "盘点:看懂":
                    outcomes[pt][ymd]["ga_cap2"] = 1
            continue
        if cid.startswith(("LK:", "SPK:", "RV:", "RADIO_FB:", "ENG:", "N3_SCORE:", "CLINIC:", "DICT:", "GPT_OK:", "GPT_WEAK:", "GROK_OK:", "GROK_WEAK:", "GPT_LOG:")):
            continue
        if cid.startswith("VC-") or cid.startswith("FLASH-"):
            w = (pt or cid.split("-", 1)[1]).strip()
            if w:
                if ok and not again:
                    outcomes[w][ymd]["ok"] += 1
                else:
                    outcomes[w][ymd]["ng"] += 1
            continue
        # Regular quiz answer (record against both point and id)
        keys = []
        if pt:
            keys.append(pt)
        if cid and not cid.startswith(("VAR", "Q-", "G-")):
            keys.append(cid)
        for k in keys:
            if ok and not again and choice != "不确定":
                outcomes[k][ymd]["ok"] += 1
            else:
                outcomes[k][ymd]["ng"] += 1
    return by_day, outcomes


def _self_heal_stuck_items(
    state: dict,
    outcomes: dict[str, dict[str, dict[str, int]]],
    dry_run: bool = False,
) -> list[dict]:
    """Detect & self-heal any item whose verified post-audit multi-day clean passes exceed stored streak."""
    repairs: list[dict] = []
    spec: tuple[tuple[str, tuple[str, ...]], ...] = (
        ("grammar_points", ("name", "id")),
        ("henkei_points", ("id", "name")),
        ("listening_points", ("id", "name")),
        ("vocab_tracked", ("word",)),
    )
    if state.get("n2_grammar_points"):
        spec = spec + (("n2_grammar_points", ("point", "id")),)
    for sec, fields in spec:
        for it in state.get(sec, []) or []:
            if not isinstance(it, dict):
                continue
            cur_status = str(it.get("status") or "gray")
            cur_streak = int(it.get("streak") or 0)
            if cur_status == "green" and cur_streak >= 3:
                continue
            day_map: dict[str, dict[str, int]] = {}
            for f in fields:
                k = str(it.get(f) or "").strip()
                if k and k in outcomes:
                    for ymd, rec in outcomes[k].items():
                        slot = day_map.setdefault(ymd, {"ok": 0, "ng": 0, "hes": 0, "ga_reset": 0, "ga_cap2": 0})
                        slot["ok"] += rec.get("ok", 0)
                        slot["ng"] += rec.get("ng", 0)
                        slot["hes"] += rec.get("hes", 0)
                        slot["ga_reset"] = max(slot["ga_reset"], rec.get("ga_reset", 0))
                        slot["ga_cap2"] = max(slot["ga_cap2"], rec.get("ga_cap2", 0))
            if not day_map:
                continue
            # Replay chronological clean pass streak strictly honoring GA- self-audits & misses
            last_ng_stored = _norm_ymd(it.get("last_ng_date") or "")
            sorted_days = sorted(day_map.keys())
            ng_or_reset_days = [d for d in sorted_days if day_map[d]["ng"] > 0 or day_map[d]["ga_reset"] > 0]
            ga_cap2_days = [d for d in sorted_days if day_map[d]["ga_cap2"] > 0]
            latest_reset = max([last_ng_stored] + ng_or_reset_days) if (last_ng_stored or ng_or_reset_days) else ""
            latest_cap2 = max(ga_cap2_days) if ga_cap2_days else ""
            floor_date = max("20261115", latest_reset)
            clean_ok_days = [
                d for d in sorted_days
                if d > floor_date and day_map[d]["ok"] > 0 and day_map[d]["ng"] == 0 and day_map[d]["ga_reset"] == 0
            ]
            if latest_cap2 and latest_cap2 >= latest_reset:
                post_cap2_ok = [d for d in clean_ok_days if d > latest_cap2]
                verified_streak = min(3, 2 + len(post_cap2_ok)) if post_cap2_ok else min(2, cur_streak)
            else:
                verified_streak = min(3, len(clean_ok_days))
            if verified_streak > cur_streak and clean_ok_days:
                new_status = "green" if verified_streak >= 3 else "yellow"
                canon = str(it.get(fields[0]) or "")
                repairs.append({
                    "section": sec,
                    "key": canon,
                    "old_status": cur_status,
                    "old_streak": cur_streak,
                    "new_status": new_status,
                    "new_streak": verified_streak,
                    "clean_days": clean_ok_days[-3:],
                })
                if not dry_run:
                    it["streak"] = verified_streak
                    it["status"] = new_status
                    it["last_ok_date"] = clean_ok_days[-1]
    if repairs and not dry_run:
        _recompute_state_summary(state)
    return repairs


def _recompute_state_summary(state: dict) -> None:
    summ = state.setdefault("summary", {})
    groups: list[tuple[str, str]] = [
        ("grammar_points", "grammar"),
        ("henkei_points", "henkei"),
        ("listening_points", "listening"),
        ("vocab_tracked", "vocab"),
    ]
    if state.get("n2_grammar_points"):
        groups.append(("n2_grammar_points", "n2_grammar"))
    for sec, skey in groups:
        arr = state.get(sec, []) or []
        cnts = Counter(str(x.get("status") or "gray") for x in arr if isinstance(x, dict))
        slot = summ.setdefault(skey, {})
        slot["total"] = len(arr)
        slot["green"] = cnts.get("green", 0)
        slot["yellow"] = cnts.get("yellow", 0)
        slot["orange"] = cnts.get("orange", 0)
        slot["red"] = cnts.get("red", 0)
        slot["gray"] = cnts.get("gray", 0)
        slot["counts"] = {
            "green": cnts.get("green", 0),
            "yellow": cnts.get("yellow", 0),
            "orange": cnts.get("orange", 0),
            "red": cnts.get("red", 0),
            "gray": cnts.get("gray", 0),
        }


def _active_grammar_section(state: dict) -> tuple[str, str]:
    ph = str(state.get("phase") or "n3_sprint")
    if ph in ("n2_climb", "n1_sprint") and state.get("n2_grammar_points"):
        return "n2_grammar_points", "point"
    return "grammar_points", "name"


def _compute_pillar_snapshot(state: dict, plan_ymd: str) -> dict[str, dict]:
    out = {}
    gram_sec, _ = _active_grammar_section(state)
    for sec, key, label in (
        (gram_sec, "grammar", "语法"),
        ("henkei_points", "henkei", "活用"),
        ("listening_points", "listening", "听力"),
        ("vocab_tracked", "vocab", "词汇"),
    ):
        arr = state.get(sec, []) or []
        green = wip = wip2 = todo = gray = grad_yday = 0
        yday_ymd = ""
        if len(plan_ymd) == 8:
            d0 = datetime.date(int(plan_ymd[:4]), int(plan_ymd[4:6]), int(plan_ymd[6:8]))
            yday_ymd = (d0 - datetime.timedelta(days=1)).strftime("%Y%m%d")
        for x in arr:
            if not isinstance(x, dict):
                continue
            st = str(x.get("status") or "gray")
            sk = int(x.get("streak") or 0)
            okd = _norm_ymd(x.get("last_ok_date") or "")
            if st == "green":
                green += 1
                if yday_ymd and okd == yday_ymd:
                    grad_yday += 1
            elif st == "yellow" or sk >= 1:
                wip += 1
                if sk >= 2:
                    wip2 += 1
            elif st in ("red", "orange"):
                todo += 1
            else:
                gray += 1
        out[key] = {
            "label": label,
            "total": len(arr),
            "green": green,
            "wip": wip,
            "wip2": wip2,
            "todo": todo,
            "gray": gray,
            "graduated_yesterday": grad_yday,
        }
    return out


def _build_7day_ledger(
    by_day: dict[str, list[dict]],
    state: dict,
    plan_date: str,
) -> list[dict]:
    # Count graduations per study day from n3_live_state last_ok_date where status == green
    grad_by_day: Counter[str] = Counter()
    gram_sec, _ = _active_grammar_section(state)
    for sec in (gram_sec, "henkei_points", "listening_points", "vocab_tracked"):
        for it in state.get(sec, []) or []:
            if isinstance(it, dict) and str(it.get("status")) == "green":
                okd = _norm_ymd(it.get("last_ok_date") or "")
                if len(okd) == 8:
                    grad_by_day[f"{okd[:4]}-{okd[4:6]}-{okd[6:8]}"] += 1

    days = [d for d in sorted(by_day.keys()) if d < plan_date][-7:]
    if not days:
        days = sorted(by_day.keys())[-7:]
    ledger = []
    for d in days:
        evs = by_day[d]
        quiz = [e for e in evs if not str(e.get("id") or "").startswith(NON_QUIZ_PREFIXES)]
        q_ok = sum(1 for e in quiz if str(e.get("correct", "")).lower() == "true" and str(e.get("choice") or "") != "不确定")
        vc = [e for e in evs if str(e.get("id") or "").startswith(("VC-", "FLASH-"))]
        vc_ok = sum(1 for e in vc if str(e.get("correct", "")).lower() == "true")
        hes = sum(1 for e in evs if str(e.get("id") or "").startswith("HES:") or str(e.get("choice") or "") == "犹豫过关")
        lk = sum(1 for e in evs if str(e.get("id") or "").startswith("LK:"))
        spk = sum(1 for e in evs if str(e.get("id") or "").startswith("SPK:"))
        rv = sum(1 for e in evs if str(e.get("id") or "").startswith("RV:"))
        ledger.append({
            "date": d,
            "quiz_total": len(quiz),
            "quiz_ok": q_ok,
            "quiz_acc": round(100 * q_ok / len(quiz)) if quiz else 0,
            "vocab_total": len(vc),
            "vocab_ok": vc_ok,
            "hes_count": hes,
            "lookup_count": lk,
            "spk_count": spk,
            "rv_count": rv,
            "graduated": grad_by_day.get(d, 0),
        })
    return ledger


def _analyze_clusters_and_steering(
    state: dict,
    by_day: dict[str, list[dict]],
    state_idx: dict[str, tuple[str, dict]],
    disp_map: dict[str, str],
    plan_date: str,
    days_to_exam: int,
) -> tuple[list[dict], list[dict], dict]:
    """Identify top 3 linguistic bottleneck families, top harvestable 2/3 items, and non-resting steering directives."""
    plan_ymd = plan_date.replace("-", "")
    recent_days = [d for d in sorted(by_day.keys()) if d < plan_date][-7:]
    fam_score: Counter[str] = Counter()
    fam_examples: dict[str, list[str]] = defaultdict(list)
    recent_miss_keys: list[str] = []
    recent_hes_keys: list[str] = []

    for d in recent_days:
        w_recency = 2 if d == (recent_days[-1] if recent_days else "") else 1
        for ev in by_day[d]:
            cid = str(ev.get("id") or "").strip()
            pt = str(ev.get("point") or "").strip()
            ok = str(ev.get("correct", "")).lower() == "true" or ev.get("correct") is True
            choice = str(ev.get("choice") or "")
            if cid.startswith("HES:") or choice == "犹豫过关":
                k = pt or cid[4:].strip()
                if k and k in state_idx:
                    sec, it = state_idx[k]
                    if str(it.get("status")) != "green":
                        fl = _clean_family_label(it.get("family") or it.get("category") or "", sec)
                        fam_score[fl] += w_recency
                        nm = disp_map.get(k, k)
                        if nm not in fam_examples[fl]:
                            fam_examples[fl].append(nm)
                        if k not in recent_hes_keys:
                            recent_hes_keys.append(k)
                continue
            if cid.startswith(("LK:", "GA-", "RV:", "RADIO_FB:", "N3_SCORE:", "CLINIC:", "DICT:")):
                continue
            if not ok or choice == "不确定":
                k = pt or (cid[3:] if cid.startswith("VC-") else cid)
                if k and k in state_idx:
                    sec, it = state_idx[k]
                    if str(it.get("status")) != "green":
                        fl = _clean_family_label(it.get("family") or it.get("category") or "", sec)
                        fam_score[fl] += 2 * w_recency
                        nm = disp_map.get(k, k)
                        if nm not in fam_examples[fl]:
                            fam_examples[fl].append(nm)
                        if k not in recent_miss_keys:
                            recent_miss_keys.append(k)

    # Also fold top active confusion pairs
    conf_pairs = state.get("confusion_pairs") or {}
    top_conf_clean = []
    for k, v in sorted(
        conf_pairs.items(),
        key=lambda kv: (-int((kv[1] or {}).get("total") or 0), -int(_norm_ymd((kv[1] or {}).get("last_date") or "") or 0)),
    )[:12]:
        if not isinstance(v, dict) or contains_pii(k):
            continue
        if k in state_idx and str(state_idx[k][1].get("status")) == "green":
            continue
        top_conf_clean.append({
            "point": disp_map.get(k, k),
            "key": k,
            "wrong_choice": str(v.get("top_wrong") or ""),
            "count": int(v.get("total") or 1),
        })

    bottlenecks = []
    for fl, sc in fam_score.most_common(4):
        bottlenecks.append({
            "family": fl,
            "signal_score": sc,
            "examples": fam_examples[fl][:4],
        })

    # Harvestable 2/3 items (non-resting: unseen >=2d or hesitant)
    hes_set = set((state.get("hesitant_points") or {}).keys())
    harvestable = []
    _gsec_h, _gkf_h = _active_grammar_section(state)
    for sec, kf in (
        (_gsec_h, _gkf_h),
        ("henkei_points", "id"),
        ("listening_points", "id"),
        ("vocab_tracked", "word"),
    ):
        for it in state.get(sec, []) or []:
            if not isinstance(it, dict):
                continue
            if str(it.get("status")) == "green":
                continue
            sk = int(it.get("streak") or 0)
            if sk != 2:
                continue
            k = str(it.get(kf) or "").strip()
            okd = _norm_ymd(it.get("last_ok_date") or "")
            ds = _days_between(okd, plan_ymd) if okd else 99
            is_hes = k in hes_set
            min_gap = 1 if (days_to_exam <= 4 or is_hes) else 2
            if ds >= min_gap:
                harvestable.append({
                    "key": k,
                    "name": disp_map.get(k, str(it.get("point") or it.get("name") or it.get("word") or k)),
                    "section": sec,
                    "days_since": ds,
                    "hesitant": is_hes,
                })
    harvestable.sort(key=lambda x: (-int(x["hesitant"]), -x["days_since"], x["key"]))

    # Non-resting boost_points (never include cleanly-passed-yesterday resting items!)
    boost_points: list[str] = []
    vocab_spotlight: list[str] = []
    final_72h = 1 <= days_to_exam <= 3
    for cand_k in recent_miss_keys + [h["key"] for h in harvestable[:12]] + recent_hes_keys:
        if not cand_k or cand_k not in state_idx or contains_pii(cand_k):
            continue
        sec, it = state_idx[cand_k]
        if str(it.get("status")) == "green":
            continue
        sk = int(it.get("streak") or 0)
        okd = _norm_ymd(it.get("last_ok_date") or "")
        ngd = _norm_ymd(it.get("last_ng_date") or "")
        ds_ok = _days_between(okd, plan_ymd) if okd else 99
        is_hes = cand_k in hes_set
        is_clean_yday_resting = (not final_72h) and sk >= 1 and ds_ok <= 1 and (not ngd or ngd < okd) and not is_hes
        if is_clean_yday_resting:
            continue
        if sec == "vocab_tracked":
            if cand_k not in vocab_spotlight and len(vocab_spotlight) < 6:
                vocab_spotlight.append(cand_k)
        else:
            if cand_k not in boost_points and len(boost_points) < 10:
                boost_points.append(cand_k)

    ext_sum_r = state.get("external_ai_summary") or {}
    ext_weak_all = (
        list((ext_sum_r.get("chatgpt") or {}).get("weak") or [])
        + list((ext_sum_r.get("grok") or {}).get("weak") or [])
        + list(ext_sum_r.get("pit_words") or [])
    )
    for ew in ext_weak_all:
        ews = str(ew or "").strip()
        if not ews or contains_pii(ews):
            continue
        if ews.startswith(("〜", "～")):
            if ews not in boost_points and len(boost_points) < 12:
                boost_points.append(ews)
        elif len(ews) <= 8:
            if ews not in vocab_spotlight and len(vocab_spotlight) < 8:
                vocab_spotlight.append(ews)

    directives = {
        "plan_date": plan_date,
        "priority_families": [b["family"] for b in bottlenecks[:3]],
        "boost_points": boost_points,
        "vocab_spotlight": vocab_spotlight,
        "top_confusions": top_conf_clean[:4],
    }
    return bottlenecks, harvestable[:8], directives


def _call_gemini_coach_synthesis(fact_sheet: dict) -> dict | None:
    api_key = (os.environ.get("GEMINI_API_KEY") or "").strip()
    if not api_key:
        return None
    _qcap_g = int(fact_sheet.get("deck_cap") or 15)
    _vcap_g = int(fact_sheet.get("vocab_daily_count") or 20)
    sys_prompt = (
        "你是一位极其专业、克制、诚实的 JLPT 日语私人学习研究员。\n"
        "请基于下方真实多日学习数据（绝不编造任何不存在的题号或数字），输出严格 JSON：\n"
        "{\"headline\": \"一句不超过32字的今日学习总判断\", "
        "\"findings\": [\"发现1（点出具体薄弱家族与典型考点，不超过58字）\", \"发现2（点出犹豫或连胜进度趋势，不超过58字）\", \"发现3（点出临门毕业机会或薄弱科，不超过58字）\"], "
        f"\"today_focus\": \"两句话以内说明今天{_qcap_g}题和{_vcap_g}张记词的重点策略与原因（不超过88字）\", "
        "\"radio_note\": \"一句给明日《锵锵》顺带植入的易混语法/词汇提示（不超过48字）\"}\n"
        "硬性铁律：\n"
        "1. 全部说大白话人话，绝不用破折号（不用 — 或 ——），绝不提任何脚本名、代码、缓存、API 或工程黑话。\n"
        "2. 严禁泄露任何个人姓名、邮箱、行程或隐私信息（纯日语学习内容）。\n"
        "3. 每条必须有数据依据，直击提分要害，宁短勿虚。"
    )
    user_payload = json.dumps(fact_sheet, ensure_ascii=False)
    for model in ("gemini-2.5-flash", "gemini-2.5-pro"):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        body = json.dumps({
            "systemInstruction": {"parts": [{"text": sys_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_payload}]}],
            "generationConfig": {
                "temperature": 0.25,
                "maxOutputTokens": 900,
                "responseMimeType": "application/json",
            },
        }).encode("utf-8")
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
            txt = raw["candidates"][0]["content"]["parts"][0]["text"]
            parsed = json.loads(txt)
            if isinstance(parsed, dict) and parsed.get("headline") and isinstance(parsed.get("findings"), list):
                out = {
                    "headline": _clean_cn(parsed.get("headline", ""))[:44],
                    "findings": [_clean_cn(x)[:80] for x in parsed.get("findings", [])[:3] if str(x).strip()],
                    "today_focus": _clean_cn(parsed.get("today_focus", ""))[:110],
                    "radio_note": _clean_cn(parsed.get("radio_note", ""))[:68],
                    "synthesized_by": model,
                }
                if not contains_pii(json.dumps(out, ensure_ascii=False)) and len(out["findings"]) >= 2:
                    return out
        except Exception:
            continue
    return None


def _deterministic_coach_synthesis(fact_sheet: dict) -> dict:
    d_left = int(fact_sheet.get("days_to_exam") or 7)
    phase = str(fact_sheet.get("phase") or "n3_sprint")
    track = "N2" if phase == "n2_climb" else ("N1" if phase == "n1_sprint" else "N3")
    yday = fact_sheet.get("yesterday") or {}
    pillars = fact_sheet.get("pillars") or {}
    bns = fact_sheet.get("bottlenecks") or []
    harv = fact_sheet.get("harvestable_wip2") or []
    repairs = fact_sheet.get("auto_repairs") or []

    g = pillars.get("grammar") or {}
    h = pillars.get("henkei") or {}
    l = pillars.get("listening") or {}
    v = pillars.get("vocab") or {}
    tot_wip2 = sum(int((pillars.get(k) or {}).get("wip2") or 0) for k in ("grammar", "henkei", "listening", "vocab"))

    _is_restart = bool(fact_sheet.get("is_restart_ramp"))
    if d_left == 0:
        headline = f"{track} 今日正式开考，保持手感轻装上阵"
    elif _is_restart:
        headline = f"距 {track} 还有 {d_left} 天，先用 6 道熟题轻松找回手感"
    elif d_left <= 3:
        headline = f"距 {track} 仅剩 {d_left} 天，全力收割 {tot_wip2} 项临门提分点"
    elif int(yday.get("quiz_total") or 0) == 0:
        headline = f"距 {track} 还有 {d_left} 天，今日轻装上阵稳步推进"
    else:
        headline = f"距 {track} 剩 {d_left} 天，昨日稳住 {yday.get('quiz_acc', 0)}% 正确率，今日扩大新点覆盖"

    findings: list[str] = []
    quiz_bns = [b for b in bns if b["family"] not in ("汉字读音与长短促音", "纯假名与拟态副词", "核心词汇辨析")]
    vocab_bns = [b for b in bns if b["family"] in ("汉字读音与长短促音", "纯假名与拟态副词", "核心词汇辨析")]
    if quiz_bns:
        qb = quiz_bns[0]
        q_ex = "、".join(qb.get("examples", [])[:3])
        findings.append(f"近 7 天做题最高频卡点在「{qb['family']}」（如 {q_ex}），今天优先安排异句辨析巩固。")
    elif bns:
        top_b = bns[0]
        ex_s = "、".join(top_b.get("examples", [])[:3])
        findings.append(f"近 7 天最高频失分集中在「{top_b['family']}」（如 {ex_s}），今天优先做异句辨析。")
    if vocab_bns:
        vb = vocab_bns[0]
        v_ex = "、".join(vb.get("examples", [])[:3])
        findings.append(f"词汇与听辨易犹豫区在「{vb['family']}」（如 {v_ex}），昨日共记下 {yday.get('hes_count', 0)} 次犹豫，正逼近反应自动化。")
    elif len(bns) >= 2:
        b2 = bns[1]
        ex2 = "、".join(b2.get("examples", [])[:3])
        findings.append(f"次级易犹豫区在「{b2['family']}」（如 {ex2}），昨日共记下 {yday.get('hes_count', 0)} 次犹豫反应，正处于自动化临界点。")
    else:
        findings.append(f"昨日完成 {yday.get('quiz_total', 0)} 次作答与 {yday.get('vocab_total', 0)} 次记词，记下 {yday.get('hes_count', 0)} 次犹豫信号，反应速度稳步提升。")

    if harv:
        h_names = "、".join(x["name"] for x in harv[:3])
        findings.append(f"全科共有 {tot_wip2} 项停在 2/3 临门一脚（{h_names} 等已到期），今天干脆答对一次即可永久变真绿。")
    else:
        findings.append(f"目前{track}语法已真绿 {g.get('green', 0)}/{g.get('total', 190)}、词汇 {v.get('green', 0)}/{v.get('total', 133)}、听力 {l.get('green', 0)}、活用 {h.get('green', 0)}，四科齐头推进。")

    if repairs:
        findings[-1] = f"每日自检已自动追回 {len(repairs)} 项被误压的真实连胜进度，确保每一道做对的题都如实算数。"

    _qcap = int(fact_sheet.get("deck_cap") or (10 if phase in ("n2_climb", "n1_sprint") else 60))
    _vcap = int(fact_sheet.get("vocab_daily_count") or (18 if phase in ("n2_climb", "n1_sprint") else 24))
    _vfast = int(fact_sheet.get("vocab_fast_screen_quota") or 0)
    _vdeep = max(1, _vcap - _vfast)
    _is_busy_wd = bool(fact_sheet.get("is_busy_weekday"))
    _wd_zh = str(fact_sheet.get("weekday_zh") or "")
    _vdesc = (
        f"{_vdeep} 张 FSRS 精磨 + {_vfast} 张规律汉字快筛（读准一次直过，读错转精磨）"
        if _vfast > 0 else f"{_vcap} 张记词同步压低隔日重复并优先补齐耳聋词与外脑读音坑"
    )
    _lad = fact_sheet.get("listening_ladder") or {}
    _short_cnt = 1 if _qcap <= 7 else (2 if _qcap <= 10 else 4)
    _lis_desc = (
        f"{_short_cnt} 篇短对话精听与打字听写"
        if int(_lad.get("stage") or 0) == 1
        else "短对话精听与 N2 分段听辨"
    )
    if _is_restart:
        today_focus = (
            f"重启热身期暂不加新语法：今日仅 {_qcap} 题（优先收割 2/3 临门熟题 + {_lis_desc}），"
            f"搭配 {_vdesc}，7 分钟内轻松收工找回节奏。"
        )
    else:
        _busy_prefix = f"{_wd_zh}最忙轻触日不断档，" if (_is_busy_wd and _wd_zh) else ""
        today_focus = (
            f"{_busy_prefix}今日 {_qcap} 题严守零隔日误返：只保留昨晚真做错或主动标犹豫的复考题，其余全部轮换新考点、{_lis_desc}与 2/3 到期收割题；"
            f"{_vdesc}。"
        )
    radio_top = quiz_bns[0] if quiz_bns else (bns[0] if bns else None)
    radio_note = (
        f"明日顺口带出「{radio_top['family']}」核心辨析（{'、'.join(radio_top.get('examples', [])[:2])}）"
        if radio_top else "明日保持高含金量真故事与自然语境复现"
    )
    return {
        "headline": _clean_cn(headline),
        "findings": [_clean_cn(x) for x in findings[:3]],
        "today_focus": _clean_cn(today_focus),
        "radio_note": _clean_cn(radio_note),
        "synthesized_by": "deterministic-analyst",
    }


def _audit_live_html(state: dict, by_day: dict[str, list[dict]]) -> dict:
    """Post-deck forensic audit of the actual built index.html."""
    if not HTML_PATH.exists():
        return {"verified": False, "reason": "index.html missing"}
    html_txt = HTML_PATH.read_text(encoding="utf-8")
    m = re.search(r"const DATA = (\{.*?\});\n", html_txt)
    if not m:
        return {"verified": False, "reason": "DATA block missing"}
    data = json.loads(m.group(1))
    plan_date = str(data.get("plan_date") or "")[:10]
    days_to_exam = int(data.get("days_to_exam") if data.get("days_to_exam") is not None else 14)
    phase = str(data.get("phase") or "n3_sprint")
    points = data.get("points") or []

    yday_date = ""
    yday_ymd = ""
    if len(plan_date) == 10:
        d0 = datetime.date.fromisoformat(plan_date) - datetime.timedelta(days=1)
        yday_date = d0.isoformat()
        yday_ymd = d0.strftime("%Y%m%d")

    st_lookup: dict[str, dict] = {}
    _lookup_spec: tuple[tuple[str, tuple[str, ...]], ...] = (
        ("grammar_points", ("name", "id")),
        ("henkei_points", ("id", "name")),
        ("listening_points", ("id", "name")),
        ("vocab_tracked", ("word",)),
    )
    if phase in ("n2_climb", "n1_sprint") and state.get("n2_grammar_points"):
        _lookup_spec = _lookup_spec + (("n2_grammar_points", ("point", "id")),)
    for sec, kfs in _lookup_spec:
        for it in state.get(sec, []) or []:
            if not isinstance(it, dict):
                continue
            for kf in kfs:
                kv = str(it.get(kf) or "").strip()
                if kv:
                    st_lookup[kv] = it
    hes_set = set((state.get("hesitant_points") or {}).keys())

    # Keys answered in quiz on yday AND exact card IDs ever answered before plan_date
    yday_touched: set[str] = set()
    ever_seen_qids: set[str] = set()
    today_answered_pids: set[str] = set()
    for sday_k, evs in by_day.items():
        for ev in evs:
            cid = str(ev.get("id") or "").strip()
            if cid.startswith(NON_QUIZ_PREFIXES):
                continue
            pt = str(ev.get("point") or "").strip()
            if sday_k == yday_date:
                if pt:
                    yday_touched.add(pt)
                if cid:
                    yday_touched.add(cid)
            if sday_k and plan_date and sday_k < plan_date and cid:
                ever_seen_qids.add(cid)
            if sday_k == plan_date:
                if cid:
                    today_answered_pids.add(cid)
                if pt:
                    today_answered_pids.add(pt)

    by_subj = Counter()
    overlap_by_subj = Counter()
    bounced_clean = []
    untouched_verbatim_repeats = []
    untouched_listening_repeats = []
    unpicked_fresh_variants = []
    for pt in points:
        subj = str(pt.get("subject") or "其他")
        pk = str(pt.get("point_key") or "")
        pid = str(pt.get("id") or "")
        prim = pt.get("primary") or {}
        prim_id = str(prim.get("id") or pid)
        vars_list = pt.get("variants") or []
        by_subj[subj] += 1
        if pk in yday_touched or pid in yday_touched:
            overlap_by_subj[subj] += 1
        so = st_lookup.get(pk) or st_lookup.get(pid) or {}
        sk = int(so.get("streak") or 0)
        okd = _norm_ymd(so.get("last_ok_date") or "")
        ngd = _norm_ymd(so.get("last_ng_date") or "")
        if days_to_exam > 4 and sk >= 1 and okd == yday_ymd and (not ngd or ngd < yday_ymd) and pk not in hes_set and pid not in hes_set:
            bounced_clean.append({"subject": subj, "id": pid, "point_key": pk, "streak": sk})
        # Check verbatim question-ID repeat on untouched points (the exact bug that causes hearing the same listening audio verbatim!)
        is_touched_today = (pid in today_answered_pids) or (prim_id in today_answered_pids) or (pk in today_answered_pids)
        if not is_touched_today and prim_id in ever_seen_qids:
            untouched_verbatim_repeats.append({"subject": subj, "id": pid, "primary_id": prim_id})
            if subj == "听力":
                untouched_listening_repeats.append({"id": pid, "primary_id": prim_id})
            unseen_alt = [v.get("id") for v in vars_list if v.get("id") and str(v.get("id")) not in ever_seen_qids]
            if unseen_alt:
                unpicked_fresh_variants.append({"id": pid, "primary_id": prim_id, "unseen_alt": unseen_alt})

    total_pts = len(points)
    total_overlap = sum(overlap_by_subj.values())
    g_cnt = by_subj.get("语法", 0)
    g_ov = overlap_by_subj.get("语法", 0)
    g_fresh = max(0, g_cnt - g_ov)
    g_fresh_pct = round(100 * g_fresh / g_cnt) if g_cnt else 100
    total_fresh_pct = round(100 * max(0, total_pts - total_overlap) / total_pts) if total_pts else 100

    verdict = "GREEN"
    issues = []
    if bounced_clean:
        verdict = "CRITICAL"
        issues.append(f"发现 {len(bounced_clean)} 道昨日干脆过关的休眠题误返今日考卷")
    if days_to_exam > 4 and g_cnt >= 10 and g_fresh_pct < 55:
        verdict = "CRITICAL"
        issues.append(f"今日语法新/久未见比例仅 {g_fresh_pct}%，低于 55% 底线")
    if unpicked_fresh_variants:
        verdict = "CRITICAL"
        issues.append(f"发现 {len(unpicked_fresh_variants)} 道未做题存在全新变式却仍出旧原句")
    if phase == "n3_sprint" and days_to_exam >= 1 and len(untouched_listening_repeats) > 2:
        verdict = "CRITICAL"
        issues.append(f"今日未做听力题有 {len(untouched_listening_repeats)} 题原录音重复，题库变式告急")
    if total_pts == 0:
        verdict = "CRITICAL"
        issues.append("今日题目数为 0")

    return {
        "verified": True,
        "plan_date": plan_date,
        "total_points": total_pts,
        "subject_counts": dict(by_subj),
        "overlap_vs_yesterday": total_overlap,
        "fresh_total_pct": total_fresh_pct,
        "grammar_count": g_cnt,
        "grammar_fresh_count": g_fresh,
        "grammar_fresh_pct": g_fresh_pct,
        "bounced_clean_count": len(bounced_clean),
        "bounced_clean": bounced_clean,
        "untouched_verbatim_repeat_count": len(untouched_verbatim_repeats),
        "untouched_listening_repeat_count": len(untouched_listening_repeats),
        "unpicked_fresh_variant_count": len(unpicked_fresh_variants),
        "health_verdict": verdict,
        "issues": issues,
    }


def _audit_variant_runway(state: dict, plan_date: str) -> dict:
    """Proactive safety-runway telemetry across N2 grammar, N2 long listening, N2 Kanji reading, pure-Japanese deep talk, and N3 bridge."""
    try:
        from adaptive_bank import EXTRA_PRIMARY_CARDS, VARIANT_CARDS
        from auto_author_daily_content import collect_study_history
        from n2_prep.n2_curriculum_engine import build_n2_question_bank, get_phase_info
        from tutor_data import TUTOR_ITEMS
    except Exception as e:
        return {"verified": False, "error": str(e)}

    _, ever_seen, _, _, _ = collect_study_history(cutoff_study_day=None)
    phase_info = get_phase_info(plan_date)
    phase = str(phase_info.get("phase") or "n3_sprint")
    n2_day = int(phase_info.get("n2_day") or 0)
    n2_max_day = max(25, n2_day + 21) if n2_day >= 1 else 25

    def _infer_b(cid: str, subj: str, pk: str) -> str:
        s = str(subj or "")
        if "聴" in s or "听" in s:
            return "listening"
        if "活" in s or "変" in s:
            return "henkei"
        if "語" in s or "词" in s:
            return "vocab"
        if "文" in s or "语" in s:
            return "grammar"
        if str(pk).startswith("N3L-") or str(cid).startswith(("Q-", "N3-L", "L-")):
            return "listening"
        if str(cid).startswith(("H-", "HQ-", "N3-H")) or re.match(r"^[VKTIA]-\d+", str(pk)):
            return "henkei"
        if str(cid).startswith(("V-", "N3-V")):
            return "vocab"
        return "grammar"

    st_by_b: dict[str, dict[str, tuple[str, int]]] = {"grammar": {}, "n2_grammar": {}, "henkei": {}, "listening": {}, "vocab": {}}
    for mod, b in (
        ("grammar_points", "grammar"),
        ("n2_grammar_points", "n2_grammar"),
        ("henkei_points", "henkei"),
        ("listening_points", "listening"),
        ("vocab_tracked", "vocab"),
    ):
        for it in state.get(mod) or []:
            if not isinstance(it, dict):
                continue
            stt = str(it.get("status") or "yellow")
            stk = int(it.get("streak") or 0)
            for fld in ("id", "point", "name", "word"):
                v = str(it.get(fld) or "").strip()
                if v:
                    st_by_b[b][v] = (stt, stk)

    groups: dict[tuple[str, str], dict] = {}
    base_to_g: dict[str, tuple[str, str]] = {}
    for tid, tv in (TUTOR_ITEMS.items() if isinstance(TUTOR_ITEMS, dict) else []):
        pk = str(tv.get("point_key") or tid)
        b = _infer_b(tid, str(tv.get("subject") or ""), pk)
        gk = (b, pk)
        g = groups.setdefault(gk, {"base_ids": [], "cards": set()})
        g["base_ids"].append(tid)
        g["cards"].add(tid)
        base_to_g[tid] = gk
    for ep in EXTRA_PRIMARY_CARDS:
        eid = str(ep.get("id") or "")
        pk = str(ep.get("point_key") or eid)
        b = _infer_b(eid, str(ep.get("subject") or ""), pk)
        gk = (b, pk)
        g = groups.setdefault(gk, {"base_ids": [], "cards": set()})
        g["base_ids"].append(eid)
        g["cards"].add(eid)
        base_to_g[eid] = gk
    for vc in VARIANT_CARDS:
        gk = base_to_g.get(str(vc.get("variant_of") or ""))
        if gk and gk in groups:
            groups[gk]["cards"].add(str(vc.get("id") or ""))

    n3_exhausted_0 = 0
    n3_listen_under2 = 0
    n3_henkei_low_under2 = 0
    for (b, pk), g in groups.items():
        bmap = st_by_b[b]
        stt, stk = bmap.get(pk) or next((bmap[bid] for bid in g["base_ids"] if bid in bmap), ("yellow", 0))
        if stt == "green":
            continue
        unseen_cnt = len([c for c in g["cards"] if c not in ever_seen])
        if unseen_cnt == 0:
            n3_exhausted_0 += 1
        if b == "listening" and unseen_cnt < 2:
            n3_listen_under2 += 1
        if b == "henkei" and stk <= 1 and unseen_cnt < 2:
            n3_henkei_low_under2 += 1

    n2_upcoming_under2 = 0
    for pt in build_n2_question_bank():
        if int(pt.get("day") or 999) > n2_max_day:
            continue
        gid = str(pt["id"])
        stt, _ = st_by_b["n2_grammar"].get(gid) or st_by_b["n2_grammar"].get(str(pt.get("point_key") or "")) or ("gray", 0)
        if stt == "green":
            continue
        cids = [str(pt["primary"]["id"])] + [str(v["id"]) for v in (pt.get("variants") or [])]
        if len([c for c in cids if c not in ever_seen]) < 2:
            n2_upcoming_under2 += 1

    n2_long_unseen = 0
    n2_reading_unseen = 0
    jpdeep_runway_days = 0
    try:
        from n2_prep.n2_listening_studio import get_all_n2_kanji_reading_bank, get_all_n2_long_listening_bank
        for _li in get_all_n2_long_listening_bank():
            _lid = str(_li.get("id") or "")
            _lst, _ = st_by_b["listening"].get(_lid) or ("gray", 0)
            if _lst != "green" and _lid not in ever_seen:
                n2_long_unseen += 1
        for _ri in get_all_n2_kanji_reading_bank():
            _rid = str(_ri.get("id") or "")
            _rw = str(_ri.get("word") or "")
            _rst, _ = st_by_b["vocab"].get(_rw) or ("gray", 0)
            if _rst != "green" and _rid not in ever_seen:
                n2_reading_unseen += 1
    except Exception:
        pass
    try:
        from n2_prep.jp_deep_talk_studio import get_all_jp_deep_scripts
        _all_jp = get_all_jp_deep_scripts()
        _max_jp_date = max((str(e.get("date") or "") for e in _all_jp), default="")
        if _max_jp_date and plan_date:
            jpdeep_runway_days = max(0, (datetime.date.fromisoformat(_max_jp_date[:10]) - datetime.date.fromisoformat(plan_date[:10])).days + 1)
    except Exception:
        pass

    if phase in ("n2_climb", "n1_sprint"):
        runway_ok = (n2_upcoming_under2 == 0 and n2_long_unseen >= 6 and n2_reading_unseen >= 10 and jpdeep_runway_days >= 2)
    else:
        runway_ok = (n3_exhausted_0 == 0 and n3_listen_under2 == 0 and n2_upcoming_under2 == 0)

    return {
        "verified": True,
        "phase": phase,
        "safety_runway_target": 2,
        "n3_exhausted_0_unseen": n3_exhausted_0,
        "n3_listening_under2": n3_listen_under2,
        "n3_henkei_low_streak_under2": n3_henkei_low_under2,
        "n2_upcoming_window_max_day": n2_max_day,
        "n2_upcoming_under2": n2_upcoming_under2,
        "n2_long_listening_unseen": n2_long_unseen,
        "n2_kanji_reading_unseen": n2_reading_unseen,
        "jpdeep_runway_days": jpdeep_runway_days,
        "status": "GREEN" if runway_ok else "REFILL_QUEUED",
    }


def _render_markdown(doc: dict) -> str:
    audit = doc.get("today_deck_audit") or {}
    runway = doc.get("variant_runway") or {}
    yday = doc.get("yesterday") or {}
    pillars = doc.get("pillars") or {}
    ext_ai = doc.get("external_ai") or {}
    is_n2 = str(doc.get("phase") or "") in ("n2_climb", "n1_sprint")
    lines = [
        f"# 每日学习进度深度研报 ({doc.get('plan_date', '')})",
        "",
        f"- 更新时间：`{doc.get('generated_at_pt', '')}`",
        f"- 阶段与倒计时：`{doc.get('track_label', 'N2')}` · 距考 **`{doc.get('days_to_exam', '?')}` 天**",
        f"- 零浪费体检结论：**`{doc.get('health_verdict', 'GREEN')}`**（昨日过关误返 `{audit.get('bounced_clean_count', 0)}` 题 · 卡死自愈 `{len(doc.get('auto_repairs') or [])}` 项 · 语法新/久未见 `{audit.get('grammar_fresh_count', '?')}/{audit.get('grammar_count', '?')}`）",
        f"- 核心判断：{doc.get('headline', '')}",
        "",
        "## 一、 昨日与四科真实进度",
        f"- 昨日学习日（`{yday.get('date', '最近一日')}`）：做题 `{yday.get('quiz_total', 0)}` 次（正确率 `{yday.get('quiz_acc', 0)}%`）、记词 `{yday.get('vocab_total', 0)}` 次、犹豫 `{yday.get('hes_count', 0)}` 次、听后复盘 `{yday.get('rv_count', 0)}` 次、新毕业真绿 `{yday.get('graduated', 0)}` 项",
    ]
    for k in ("grammar", "henkei", "listening", "vocab"):
        p = pillars.get(k) or {}
        lines.append(
            f"- **{p.get('label', k)}**：真绿 `{p.get('green', 0)}/{p.get('total', 0)}` · 巩固中 `{p.get('wip', 0)}`（临门 2/3 `{p.get('wip2', 0)}`）· 待攻克 `{p.get('todo', 0)}`"
        )
    gpt_s = ext_ai.get("chatgpt") or {}
    grk_s = ext_ai.get("grok") or {}
    if gpt_s.get("ok") or gpt_s.get("weak") or grk_s.get("ok") or grk_s.get("weak"):
        lines.append(
            f"- **外脑近 14 天联动**：ChatGPT 稳过 `{len(gpt_s.get('ok') or [])}` / 待补 `{len(gpt_s.get('weak') or [])}` · Grok 稳过 `{len(grk_s.get('ok') or [])}` / 待补 `{len(grk_s.get('weak') or [])}`"
        )
    lines.extend(["", "## 二、 深度错因与瓶颈发现"])
    for f in doc.get("findings") or []:
        lines.append(f"- {f}")
    lines.extend([
        "",
        "## 三、 今日排题与教学策略",
        f"- {doc.get('today_focus', '')}",
    ])
    if audit.get("verified"):
        sc = audit.get("subject_counts") or {}
        lines.append(
            f"- 今日 {audit.get('total_points', 15)} 题实盘校验：语法 `{sc.get('语法', 0)}` · 听力 `{sc.get('听力', 0)}` · 活用 `{sc.get('活用', 0)}` · 词汇 `{sc.get('词汇', 0)}`（新/久未见占比 `{audit.get('fresh_total_pct', 0)}%`，昨日过关误返 `{audit.get('bounced_clean_count', 0)}` 题，未做原句重复 `{audit.get('untouched_verbatim_repeat_count', 0)}` 题，听力原录音重复 `{audit.get('untouched_listening_repeat_count', 0)}` 题）"
        )
    if runway.get("verified"):
        if is_n2:
            lines.append(
                f"- N2 题库与内容跑道自检：状态 `{runway.get('status', 'GREEN')}` · N2 语法未来窗口（≤Day {runway.get('n2_upcoming_window_max_day', 25)}）<2 余量 `{runway.get('n2_upcoming_under2', 0)}` 项 · N2 长听力未见 `{runway.get('n2_long_listening_unseen', 0)}` 题 · N2 读音狙击未见 `{runway.get('n2_kanji_reading_unseen', 0)}` 题 · 纯日深聊储备 `{runway.get('jpdeep_runway_days', 0)}` 天"
            )
        else:
            lines.append(
                f"- 题库安全跑道自检（≥2 题未见过底线）：状态 `{runway.get('status', 'GREEN')}` · N3 全科 0 余量 `{runway.get('n3_exhausted_0_unseen', 0)}` 项 · N3 听力 <2 余量 `{runway.get('n3_listening_under2', 0)}` 项 · N3 低连胜活用 <2 余量 `{runway.get('n3_henkei_low_streak_under2', 0)}` 项 · N2 未来窗口（≤Day {runway.get('n2_upcoming_window_max_day', 25)}）<2 余量 `{runway.get('n2_upcoming_under2', 0)}` 项"
            )
    lad = doc.get("listening_ladder") or {}
    if lad:
        _lad_acc = round(float(lad.get("dict_acc") or 0) * 100)
        _lad_goal = int(lad.get("next_goal_ok") or 0)
        _lad_prog = (
            f"已听准 `{lad.get('dict_ok', 0)}/{_lad_goal}` 词（近正确率 `{_lad_acc}%`）"
            if _lad_goal > 0
            else f"已听准 `{lad.get('dict_ok', 0)}` 词（近正确率 `{_lad_acc}%` · 全阶解锁）"
        )
        lines.append(f"- 听力三阶晋级梯：**{lad.get('label', '一阶 · 短句逐句精听')}** · {_lad_prog}")
    eng = doc.get("listening_engagement") or {}
    if eng:
        lines.append(
            f"- 近 7 日《锵锵》听读深度：认真听 `{eng.get('deep_chapters_7d', 0)}` 节 · 略听 `{eng.get('skimmed_chapters_7d', 0)}` 节 · 主动跳过 `{eng.get('skipped_chapters_7d', 0)}` 节 · 未听完 `{eng.get('unheard_chapters_7d', 0)}` 节（实听约 `{eng.get('real_listened_min_7d', 0)}` 分钟）"
        )
        eq_top = eng.get("encore_queue_top5") or []
        if eq_top:
            eq_str = "、".join(f"{x.get('short_tab', '')}({str(x.get('last_aired', ''))[5:10]})" for x in eq_top[:4])
            lines.append(f"- 高口碑未听/略听返场队列：{eq_str}")
    lines.extend([
        "",
        "## 四、 近 7 个学习日趋势账本",
        "",
        "| 学习日 | 做题 | 正确率 | 记词 | 犹豫 | 复盘 | 新毕业真绿 |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for row in doc.get("daily_ledger") or []:
        lines.append(
            f"| `{row['date']}` | {row['quiz_total']} | {row['quiz_acc']}% | {row['vocab_total']} | {row['hes_count']} | {row['rv_count']} | +{row['graduated']} |"
        )
    return "\n".join(lines) + "\n"


def run_research(mode: str = "pre-deck", strict: bool = False) -> int:
    now_pt = datetime.datetime.now(PT_TZ)
    state = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    plan_date = str(state.get("study_date") or (now_pt - datetime.timedelta(hours=4)).strftime("%Y-%m-%d"))[:10]
    plan_ymd = plan_date.replace("-", "")
    default_exam = "2027-07-04" if plan_date >= "2026-12-06" else "2026-12-06"
    exam_date = str(state.get("exam_date") or default_exam)[:10]
    try:
        days_to_exam = max(0, (datetime.date.fromisoformat(exam_date) - datetime.date.fromisoformat(plan_date)).days)
    except Exception:
        days_to_exam = int(state.get("days_left") or 7)
    phase = str(state.get("phase") or ("n2_climb" if plan_date >= "2026-12-06" else "n3_sprint"))
    track_label = str(state.get("track_label") or ("N2" if phase == "n2_climb" else ("N1" if phase == "n1_sprint" else "N3")))

    by_day, outcomes = _parse_practice_log()
    repairs = _self_heal_stuck_items(state, outcomes, dry_run=(mode == "post-deck"))
    if repairs and mode != "post-deck":
        STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[progress-researcher] Auto-repaired {len(repairs)} stuck/downgraded items in n3_live_state.json!")

    state_idx, disp_map = _build_state_index(state)
    pillars = _compute_pillar_snapshot(state, plan_ymd)
    ledger = _build_7day_ledger(by_day, state, plan_date)
    yday = ledger[-1] if ledger else {"date": "", "quiz_total": 0, "quiz_ok": 0, "quiz_acc": 0, "vocab_total": 0, "vocab_ok": 0, "hes_count": 0, "lookup_count": 0, "spk_count": 0, "rv_count": 0, "graduated": 0}
    bottlenecks, harvestable, directives = _analyze_clusters_and_steering(state, by_day, state_idx, disp_map, plan_date, days_to_exam)

    eng_summary: dict = {}
    try:
        import listening_engagement_engine as _lee
        _eng_led = _lee.rebuild_engagement_ledger(today_str=plan_date, persist=(mode != "post-deck"))
        eng_summary = _lee.format_engagement_summary_zh(_eng_led)
    except Exception as _eng_exc:
        print(f"[progress-researcher] listening_engagement warning: {_eng_exc}")

    listening_ladder: dict = {}
    if phase in ("n2_climb", "n1_sprint"):
        try:
            from n2_prep.n2_curriculum_engine import compute_listening_ladder_stage
            listening_ladder = compute_listening_ladder_stage(
                sla_telemetry=state.get("sla_telemetry"),
                study_date_tag=plan_date,
            )
        except Exception as _lad_exc:
            print(f"[progress-researcher] listening_ladder warning: {_lad_exc}")

    prev_doc = {}
    if OUT_JSON.exists():
        try:
            prev_doc = json.loads(OUT_JSON.read_text(encoding="utf-8"))
        except Exception:
            prev_doc = {}

    try:
        import tutor_prefs as _tp_fs
        _deck_cap_fs = int(_tp_fs.deck_cap(day=plan_date))
        _vocab_cap_fs = int(_tp_fs.vocab_daily_count(day=plan_date))
        _vocab_fast_fs = int(_tp_fs.vocab_fast_screen_quota(day=plan_date))
        _is_busy_wd_fs = bool(_tp_fs.is_busy_weekday(day=plan_date))
        _is_restart_fs = bool(_tp_fs.is_restart_ramp(day=plan_date))
    except Exception:
        _deck_cap_fs = 10 if phase in ("n2_climb", "n1_sprint") else 60
        _vocab_cap_fs = 18 if phase in ("n2_climb", "n1_sprint") else 24
        _vocab_fast_fs = 6 if phase in ("n2_climb", "n1_sprint") else 0
        _is_busy_wd_fs = False
        _is_restart_fs = False
    try:
        _wd_zh_fs = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][datetime.date.fromisoformat(plan_date).weekday()]
    except Exception:
        _wd_zh_fs = ""

    ext_ai_snap = state.get("external_ai_summary") or {}
    fact_sheet = {
        "plan_date": plan_date,
        "days_to_exam": days_to_exam,
        "phase": phase,
        "track_label": track_label,
        "is_restart_ramp": _is_restart_fs,
        "is_busy_weekday": _is_busy_wd_fs,
        "weekday_zh": _wd_zh_fs,
        "deck_cap": _deck_cap_fs,
        "vocab_daily_count": _vocab_cap_fs,
        "vocab_fast_screen_quota": _vocab_fast_fs,
        "yesterday": yday,
        "pillars": pillars,
        "bottlenecks": bottlenecks,
        "harvestable_wip2": harvestable[:6],
        "auto_repairs": repairs,
        "daily_ledger": ledger,
        "external_ai": ext_ai_snap,
        "listening_ladder": listening_ladder,
        "listening_engagement": eng_summary,
    }

    # In post-deck mode, reuse today's already-synthesized coach narrative if plan_date matches!
    if mode == "post-deck" and prev_doc.get("plan_date") == plan_date and prev_doc.get("headline"):
        synth = {
            "headline": prev_doc["headline"],
            "findings": prev_doc.get("findings") or [],
            "today_focus": prev_doc.get("today_focus") or "",
            "radio_note": prev_doc.get("radio_note") or "",
            "synthesized_by": prev_doc.get("synthesized_by") or "cached",
        }
    else:
        synth = _call_gemini_coach_synthesis(fact_sheet) or _deterministic_coach_synthesis(fact_sheet)

    directives["radio_note"] = synth["radio_note"]
    if eng_summary:
        directives["encore_queue_top5"] = eng_summary.get("encore_queue_top5") or []
        directives["listening_taste"] = {
            "deep_favorites": eng_summary.get("deep_favorites") or [],
            "skipped_topics": eng_summary.get("skipped_topics") or [],
        }
    directives["updated_at_pt"] = now_pt.strftime("%Y-%m-%dT%H:%M%z")

    audit = _audit_live_html(state, by_day) if (mode == "post-deck" or HTML_PATH.exists()) else {"verified": False, "health_verdict": "GREEN", "bounced_clean_count": 0}
    runway = _audit_variant_runway(state, plan_date)
    verdict = audit.get("health_verdict", "GREEN") if audit.get("verified") else "GREEN"

    doc = {
        "schema": "n3-daily-study-research/1",
        "plan_date": plan_date,
        "generated_at_pt": now_pt.strftime("%Y-%m-%d %H:%M PT"),
        "phase": phase,
        "track_label": track_label,
        "exam_date": exam_date,
        "days_to_exam": days_to_exam,
        "health_verdict": verdict,
        "synthesized_by": synth["synthesized_by"],
        "headline": synth["headline"],
        "findings": synth["findings"],
        "today_focus": synth["today_focus"],
        "radio_note": synth["radio_note"],
        "yesterday": yday,
        "pillars": pillars,
        "bottlenecks": bottlenecks,
        "harvestable_wip2": harvestable[:6],
        "auto_repairs": repairs,
        "external_ai": ext_ai_snap,
        "listening_ladder": listening_ladder,
        "listening_engagement": eng_summary,
        "steering_directives": directives,
        "daily_ledger": ledger,
        "today_deck_audit": audit,
        "variant_runway": runway,
    }

    json_txt = json.dumps(doc, ensure_ascii=False, indent=2) + "\n"
    md_txt = _render_markdown(doc)
    assert_zero_pii_text(json_txt, "daily_study_research.json")
    assert_zero_pii_text(md_txt, "daily_study_research.md")
    OUT_JSON.write_text(json_txt, encoding="utf-8")
    OUT_MD.write_text(md_txt, encoding="utf-8")

    # Write non-PII steering directives into tutor_prefs.json in pre-deck mode
    if mode == "pre-deck" and PREFS_PATH.exists():
        try:
            prefs = json.loads(PREFS_PATH.read_text(encoding="utf-8"))
            prefs["research_directives"] = directives
            prefs_txt = json.dumps(prefs, ensure_ascii=False, indent=2) + "\n"
            assert_zero_pii_text(prefs_txt, "tutor_prefs.json")
            PREFS_PATH.write_text(prefs_txt, encoding="utf-8")
        except Exception as e:
            print(f"[progress-researcher] Warning updating tutor_prefs.json: {e}")

    print(
        f"[progress-researcher] mode={mode} date={plan_date} verdict={verdict} "
        f"synth={synth['synthesized_by']} repairs={len(repairs)} "
        f"bounced={audit.get('bounced_clean_count', 0)} g_fresh={audit.get('grammar_fresh_count', '?')}/{audit.get('grammar_count', '?')}"
    )
    if strict and verdict != "GREEN":
        print(f"[progress-researcher] STRICT GATE FAILED: {audit.get('issues')}", file=sys.stderr)
        return 1
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Autonomous Daily JLPT Progress Researcher")
    ap.add_argument("--mode", choices=("pre-deck", "post-deck"), default="pre-deck")
    ap.add_argument("--strict", action="store_true", help="Exit non-zero if post-deck health verdict is not GREEN")
    args = ap.parse_args()
    return run_research(mode=args.mode, strict=args.strict)


if __name__ == "__main__":
    raise SystemExit(main())
