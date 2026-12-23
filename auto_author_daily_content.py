#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Two-Stage Midnight/Pre-Dawn Cloud Orchestrator (auto_author_daily_content.py):
1) `--mode night-summary` (runs at ~02:00 AM PT after pre-midnight study finishes):
   - Pulls all App + Grok answers from cloud store (`sync_cloud_store.py`).
   - Summarizes the just-completed study day (`night_summary.json`), promotes all missed/unsure
     points to the front of `tutor_prefs.json` `focus_points`, and runs `run_brain_algorithm.py --sync-only`
     without touching the active day's audio/HTML before 05:00 AM PT.
2) `--mode morning-prepare` (runs at ~05:00 AM PT when study date flips to the new day):
   - Audits unplayed `uchi_intellectual`《锵锵三人行》chapters and unseen quiz variant cards.
   - Curated reserve modules (`radio_salon_uchi_vol*.py`, `weak_expansion_wave*.py`) always take top priority;
     if on a future day the curated reserve ever runs low, uses `_call_chat_llm` (`GITHUB_MODELS_TOKEN` /
     `GEMINI_API_KEY` / `OPENAI_API_KEY`) to author strictly validated fallback chapters & variant cards into
     `audio/auto_generated_salon.json` and `audio/auto_generated_variants.json` before TTS synthesis begins.
"""
from __future__ import annotations

import argparse
import base64
import datetime
import gzip
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import urllib.request
from zoneinfo import ZoneInfo

BASE_DIR = pathlib.Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from daily_news_salon_gen import (
    _call_chat_llm,
    _format_n2_pedagogy_instruction,
    _sanitize_generated_turns,
    bilingual_ramp_guidance,
    diagnose_generated_story,
    fetch_live_nhk_news,
    load_cloud_qq_style_exemplars,
    load_qq_corpus_exemplars,
    validate_generated_story,
)
from grok_point_resolver import assert_zero_pii_text, contains_pii
import tutor_prefs

PT_TZ = ZoneInfo("America/Los_Angeles")
MIN_REAL_TS = 1_700_000_000
SAFETY_RUNWAY = 2
DEFAULT_VARIANT_RELAY_TOPIC = "n3vars_8e41c92a7b3d50f19a4c6e20"
DEFAULT_N2_SALON_RELAY_TOPIC = "n2salon_c3f8a1e47b92d6051e84a9b2"

LOG_PATH = BASE_DIR / "practice_log.jsonl"
SNAP_PATH = BASE_DIR / "cloud_state_snapshot.json"
PREFS_PATH = BASE_DIR / "tutor_prefs.json"
NIGHT_SUMMARY_PATH = BASE_DIR / "night_summary.json"
CLOUD_SYNC_CFG_PATH = BASE_DIR / "cloud_sync_config.json"
AUTO_SALON_JSON = BASE_DIR / "audio" / "auto_generated_salon.json"
AUTO_VARIANTS_JSON = BASE_DIR / "audio" / "auto_generated_variants.json"
AUTO_N2_VARIANTS_JSON = BASE_DIR / "audio" / "auto_generated_n2_variants.json"
AUTO_N2_LISTENING_JSON = BASE_DIR / "audio" / "auto_generated_n2_listening.json"
AUTO_N2_READING_JSON = BASE_DIR / "audio" / "auto_generated_n2_reading.json"
AUTO_JPDEEP_JSON = BASE_DIR / "audio" / "jpdeep" / "auto_jpdeep_scripts.json"
AUTO_N2_VOCAB_JSON = BASE_DIR / "n2_prep" / "auto_n2_vocab_bank.json"


def collect_study_history(cutoff_study_day: str | None = None) -> tuple[
    dict[str, list[dict]],
    set[str],
    dict[str, list[str]],
    dict[str, list[str]],
    dict[str, list[str]],
]:
    by_day_events: dict[str, list[dict]] = {}
    ever_seen_cards: set[str] = set()
    missed_by_day: dict[str, list[str]] = {}
    missed_vocab_by_day: dict[str, list[str]] = {}
    looked_up_by_day: dict[str, list[str]] = {}

    if SNAP_PATH.exists():
        try:
            snap = json.loads(SNAP_PATH.read_text(encoding="utf-8"))
            for d, dobj in (snap.get("dates") or {}).items():
                if cutoff_study_day and d > cutoff_study_day:
                    continue
                for cid, ts in (dobj.get("greenAt") or {}).items():
                    if int(ts or 0) >= MIN_REAL_TS:
                        ever_seen_cards.add(str(cid))
                for cid, ts in (dobj.get("retestAt") or {}).items():
                    if int(ts or 0) >= MIN_REAL_TS:
                        ever_seen_cards.add(str(cid))
                for lk_expr in (dobj.get("lookedUp") or []):
                    lk_s = str(lk_expr).strip()
                    if lk_s and not contains_pii(lk_s):
                        lst = looked_up_by_day.setdefault(d, [])
                        if lk_s not in lst:
                            lst.append(lk_s)
        except Exception:
            pass

    if LOG_PATH.exists():
        for raw in LOG_PATH.read_text(encoding="utf-8").splitlines():
            raw = raw.strip()
            if not raw:
                continue
            try:
                ev = json.loads(raw)
            except Exception:
                continue
            ts_raw = str(ev.get("ts") or "").strip()
            sday = ""
            if ts_raw:
                try:
                    dt_utc = datetime.datetime.fromisoformat(ts_raw.replace("Z", "+00:00"))
                    sday = (dt_utc.astimezone(PT_TZ) - datetime.timedelta(hours=4)).strftime("%Y-%m-%d")
                except Exception:
                    sday = ts_raw[:10]
            if not sday or (cutoff_study_day and sday > cutoff_study_day):
                continue
            by_day_events.setdefault(sday, []).append(ev)
            cid = str(ev.get("id") or "").strip()
            pt = str(ev.get("point") or "").strip()
            ok = str(ev.get("correct", "")).lower() == "true" or ev.get("correct") is True
            ask_again = str(ev.get("ask_again", "")).lower() == "true" or ev.get("ask_again", "") is True
            choice = str(ev.get("choice") or "")

            if cid.startswith("LK:"):
                expr = (pt or cid[3:]).strip()
                if expr and not contains_pii(expr):
                    lst = looked_up_by_day.setdefault(sday, [])
                    if expr not in lst:
                        lst.append(expr)
                continue

            if cid.startswith("VC-"):
                w = (pt or cid[3:]).strip()
                if w and not ok and not contains_pii(w):
                    vlst = missed_vocab_by_day.setdefault(sday, [])
                    if w not in vlst:
                        vlst.append(w)
                continue

            if cid.startswith("GA-"):
                if pt and choice in ("盘点:陌生", "盘点:易混", "盘点:不熟") and not contains_pii(pt):
                    pts = missed_by_day.setdefault(sday, [])
                    if pt not in pts:
                        pts.append(pt)
                continue

            if cid.startswith("HES:") or choice == "犹豫过关":
                continue

            if cid.startswith("N3_SCORE:") or choice.startswith("N3实考:") or cid.startswith("RADIO_FB:") or cid.startswith("ENG:") or choice.startswith("评本期:"):
                continue

            if cid.startswith("DICT:"):
                if pt and not ok and not contains_pii(pt):
                    pts = missed_by_day.setdefault(sday, [])
                    if pt not in pts:
                        pts.append(pt)
                continue

            if cid.startswith("MOCK:"):
                if pt and not ok and not contains_pii(pt):
                    pts = missed_by_day.setdefault(sday, [])
                    if pt not in pts:
                        pts.append(pt)
                continue

            if cid.startswith("SPK:") or choice.startswith(("开口:", "试读:")):
                if pt and not ok and not contains_pii(pt):
                    pts = missed_by_day.setdefault(sday, [])
                    if pt not in pts:
                        pts.append(pt)
                continue

            if cid.startswith("RV:") or choice.startswith("听后复盘:"):
                if pt and choice in ("听后复盘:重学", "听后复盘:再过") and not contains_pii(pt):
                    pts = missed_by_day.setdefault(sday, [])
                    if pt not in pts:
                        pts.append(pt)
                continue

            if cid and not cid.startswith("GROK-"):
                ever_seen_cards.add(cid)

            if pt and (not ok or ask_again or choice == "不确定"):
                _noise_toks = ("缺失", "未答", "题卡", "轮次", "po0", "sp0", "t45s", "早间", "の区別", "の助詞", "文化 ", "语法 ", "词汇 ")
                if not any(nt in pt for nt in _noise_toks) and len(pt) <= 18 and not contains_pii(pt):
                    pts = missed_by_day.setdefault(sday, [])
                    if pt not in pts:
                        pts.append(pt)

    return by_day_events, ever_seen_cards, missed_by_day, missed_vocab_by_day, looked_up_by_day


def run_night_summary(target_closed_day: str | None = None) -> int:
    subprocess.run([sys.executable, str(BASE_DIR / "sync_cloud_store.py")], cwd=str(BASE_DIR), check=False)
    now_pt = datetime.datetime.now(PT_TZ)
    # At 02:00 AM PT, now_pt - 4h is 22:00 of the just-finished study day; when called from morning-prepare (>=04:00 AM), target_closed_day is yesterday.
    closed_study_day = target_closed_day or (now_pt - datetime.timedelta(hours=4)).strftime("%Y-%m-%d")
    by_day, ever_seen, missed_by_day, missed_vocab_by_day, looked_up_by_day = collect_study_history(
        cutoff_study_day=closed_study_day
    )

    day_events = by_day.get(closed_study_day, [])
    missed_today = list(missed_by_day.get(closed_study_day, []))
    missed_vocab_today = list(missed_vocab_by_day.get(closed_study_day, []))
    looked_up_today = list(looked_up_by_day.get(closed_study_day, []))

    if not missed_today and missed_by_day:
        latest_d = sorted(missed_by_day.keys())[-1]
        missed_today = list(missed_by_day[latest_d])

    subprocess.run([sys.executable, str(BASE_DIR / "run_brain_algorithm.py"), "--sync-only"], cwd=str(BASE_DIR), check=True)
    st_live = json.loads((BASE_DIR / "n3_live_state.json").read_text(encoding="utf-8")) if (BASE_DIR / "n3_live_state.json").exists() else {}
    _live_phase = str(st_live.get("phase") or "")
    is_post_n3_sum = _live_phase in ("n2_climb", "n1_sprint") or closed_study_day >= "2026-12-06"
    green_keys: set[str] = set()
    audit_blank_keys: list[str] = []
    audit_confuse_keys: list[str] = []
    _mods_sum = (
        ("n2_grammar_points", "point"),
        ("n2_grammar_points", "id"),
        ("henkei_points", "id"),
        ("vocab_tracked", "word"),
        ("listening_points", "id"),
    ) if is_post_n3_sum else (
        ("grammar_points", "name"),
        ("henkei_points", "id"),
        ("vocab_tracked", "word"),
        ("listening_points", "id"),
    )
    for _mod, _fld in _mods_sum:
        for _it in st_live.get(_mod, []):
            if not isinstance(_it, dict):
                continue
            if _it.get("status") == "green":
                _k = str(_it.get(_fld) or "").strip()
                if _k:
                    green_keys.add(_k)
            if (not is_post_n3_sum) and _mod == "grammar_points" and _it.get("status") != "green":
                _av = str(_it.get("audit_verdict") or "")
                _wk = str(_it.get("name") or "").strip()
                if _wk:
                    if _av in ("blank", "weak") and _wk not in audit_blank_keys:
                        audit_blank_keys.append(_wk)
                    elif _av == "confuse" and _wk not in audit_confuse_keys:
                        audit_confuse_keys.append(_wk)

    old_prefs = json.loads(PREFS_PATH.read_text(encoding="utf-8")) if PREFS_PATH.exists() else {}
    prefs = json.loads(json.dumps(old_prefs, ensure_ascii=False))
    prefs["schema"] = prefs.get("schema") or "n3-tutor-prefs/3"
    if not is_post_n3_sum:
        prefs["exam_date"] = "2026-12-06"
        prefs.setdefault("load_caps", {"normal": 60, "light": 30, "off": 10})
        prefs.setdefault("grammar_audit_daily_count", 39)
    else:
        try:
            from n2_prep.n2_curriculum_engine import get_phase_info as _get_pi_sum
            prefs["exam_date"] = str(_get_pi_sum(closed_study_day).get("exam_date") or "2027-07-04")
        except Exception:
            prefs["exam_date"] = "2027-07-04"
        prefs["load_caps"] = {"normal": 10, "light": 7, "busy": 6, "off": 6}
        prefs["vocab_daily_count"] = 18
        prefs.setdefault("busy_weekdays", [1, 2])
        prefs["grammar_audit_daily_count"] = 0
    _dl = dict(prefs.get("daily_load") or {})
    _dl[prefs["exam_date"]] = {"load": "off", "why": "exam_day"}
    prefs["daily_load"] = _dl
    if is_post_n3_sum:
        grammar_names = {str(p.get("point") or "") for p in (st_live.get("n2_grammar_points") or []) if isinstance(p, dict) and p.get("point")}
    else:
        grammar_names = {str(p.get("name") or "") for p in (st_live.get("grammar_points") or []) if isinstance(p, dict) and p.get("name")}
    relearn_all = [
        k for k in (st_live.get("radio_relearn_queue") or {}).keys()
        if k and k not in green_keys and not contains_pii(k)
    ]
    spk_slip_all = [
        k for k in ((st_live.get("speaking_practice") or {}).get("slips") or {}).keys()
        if k and k not in green_keys and not contains_pii(k)
    ]
    ext_ai_sum = st_live.get("external_ai_summary") or {}
    ext_weak_raw = [
        str(x or "").strip()
        for x in (
            list((ext_ai_sum.get("chatgpt") or {}).get("weak") or [])
            + list((ext_ai_sum.get("grok") or {}).get("weak") or [])
            + list(ext_ai_sum.get("pit_words") or [])
        )
        if str(x or "").strip() and str(x or "").strip() not in green_keys and not contains_pii(str(x or ""))
    ]
    ext_weak_grammar = [k for k in ext_weak_raw if k.startswith(("〜", "～")) or k in grammar_names]
    ext_weak_vocab = [k for k in ext_weak_raw if not k.startswith(("〜", "～")) and k not in grammar_names and len(k) <= 10]
    relearn_grammar = [k for k in relearn_all + spk_slip_all if k.startswith(("〜", "～")) or k in grammar_names]
    relearn_vocab = [k for k in relearn_all + spk_slip_all if not k.startswith(("〜", "～")) and k not in grammar_names]

    prev_focus = [p for p in prefs.get("focus_points", []) if isinstance(p, str)]
    if is_post_n3_sum:
        # Cleanly retire old N3-only focus_points once in N2 unless still active N2 grammar / N2L / N2R
        prev_focus = [p for p in prev_focus if (p in grammar_names or p.startswith(("N2L-", "N2G-", "N2R-")) or p in ext_weak_grammar)]
    merged_focus: list[str] = []
    # Prioritize live mistakes + external AI weak points + active radio/speaking grammar slips first
    for p in missed_today + ext_weak_grammar + relearn_grammar + audit_blank_keys + audit_confuse_keys + prev_focus:
        if p and p not in green_keys and not contains_pii(p) and p not in merged_focus:
            merged_focus.append(p)
    prefs["focus_points"] = merged_focus[:50]

    # Dedicated vocab focus slot so grammar items NEVER evict failed vocab cards, lookups, external-AI pit words, or radio relearn words!
    prev_focus_vocab = [
        w for w in prefs.get("focus_vocab", [])
        if isinstance(w, str) and not w.startswith(("〜", "～")) and w not in grammar_names
    ]
    merged_vocab: list[str] = []
    for w in missed_vocab_today + ext_weak_vocab + relearn_vocab + prev_focus_vocab:
        if w and w not in green_keys and not w.startswith(("〜", "～")) and w not in grammar_names and not contains_pii(w) and w not in merged_vocab:
            merged_vocab.append(w)
    prefs["focus_vocab"] = merged_vocab[:28]

    prefs["ui"] = {"orientation": "portrait"}
    prefs["generated_at"] = now_pt.strftime("%Y-%m-%dT%H:%M%z")
    prefs_txt = json.dumps(prefs, ensure_ascii=False, indent=2) + "\n"
    assert_zero_pii_text(prefs_txt, "tutor_prefs.json")
    PREFS_PATH.write_text(prefs_txt, encoding="utf-8")

    # Cloud-native compilation of word/phrase lookup telemetry (zero Mac mini dependency!)
    word_lookups = st_live.get("word_lookups") or {}
    sorted_lookups = sorted(
        word_lookups.items(),
        key=lambda kv: (-int((kv[1] or {}).get("count") or 1), str((kv[1] or {}).get("last_ts") or "")),
    )

    ledger_path = BASE_DIR / "lookup_weakness_ledger.md"
    ledger_lines = [
        "# Cloud Lookup & Weakness Telemetry Ledger",
        "",
        f"- Updated: `{now_pt.strftime('%Y-%m-%d %H:%M PT')}`",
        f"- Closed Study Day: `{closed_study_day}`",
        f"- Total Looked-Up Words/Phrases: `{len(sorted_lookups)}`",
        "",
        "| Word / Phrase | Lookups | Last Seen | Contexts |",
        "| :--- | :---: | :--- | :--- |",
    ]
    for surf, lobj in sorted_lookups[:120]:
        cnt = int((lobj or {}).get("count") or 1)
        lts = str((lobj or {}).get("last_ts") or "")[:16].replace("T", " ")
        ctxs = ", ".join((lobj or {}).get("contexts") or [])[:60]
        ledger_lines.append(f"| `{surf}` | {cnt} | `{lts}` | {ctxs} |")
    ledger_txt = "\n".join(ledger_lines) + "\n"
    assert_zero_pii_text(ledger_txt, "lookup_weakness_ledger.md")
    ledger_path.write_text(ledger_txt, encoding="utf-8")

    conf_pairs = st_live.get("confusion_pairs") or {}
    top_conf = [
        {"point": k, "wrong_choice": v.get("top_wrong", ""), "count": int(v.get("total", 1)), "last_date": v.get("last_date", "")}
        for k, v in sorted(
            conf_pairs.items(),
            key=lambda kv: (-int((kv[1] or {}).get("total") or 0), -int(str((kv[1] or {}).get("last_date") or "0") or 0)),
        )[:20]
        if isinstance(v, dict) and v.get("top_wrong") and not contains_pii(k) and not contains_pii(str(v.get("top_wrong") or ""))
    ]

    fb_hist = [
        h for h in (st_live.get("radio_feedback_history") or [])
        if isinstance(h, dict) and not contains_pii(json.dumps(h, ensure_ascii=False))
    ][-7:]

    try:
        from fsrs_engine import collect_leeches as _collect_leeches
        _leeches = _collect_leeches(st_live, max_items=10)
    except Exception:
        _leeches = {"vocab": [], "points": []}

    _eng_summary: dict = {}
    try:
        import listening_engagement_engine as _lee_ns
        _next_day_str = (datetime.date.fromisoformat(closed_study_day) + datetime.timedelta(days=1)).isoformat()
        _eng_led_ns = _lee_ns.rebuild_engagement_ledger(today_str=_next_day_str, persist=True)
        _eng_summary = _lee_ns.format_engagement_summary_zh(_eng_led_ns)
    except Exception as _lee_exc:
        print(f"[night-summary] listening_engagement warning: {_lee_exc}")

    summary_obj = {
        "closed_study_day": closed_study_day,
        "phase": _live_phase or ("n2_climb" if is_post_n3_sum else "n3_sprint"),
        "summarized_at_pt": now_pt.isoformat(timespec="seconds"),
        "day_events_count": len(day_events),
        "missed_or_unsure_points": missed_today[:30],
        "missed_vocab_words": missed_vocab_today[:20],
        "external_ai_summary": ext_ai_sum,
        "top_confusion_pairs": top_conf,
        "leech_words": _leeches.get("vocab", []),
        "leech_points": _leeches.get("points", []),
        "looked_up_expressions": looked_up_today[:25],
        "looked_up_words_count": len(sorted_lookups),
        "top_looked_up_words": [
            {"surface": k, "count": int((v or {}).get("count") or 1), "last_ts": str((v or {}).get("last_ts") or "")}
            for k, v in sorted_lookups[:40]
        ],
        "recent_radio_feedback": fb_hist,
        "listening_engagement": _eng_summary,
        "ever_seen_cards_count": len(ever_seen),
    }
    sum_txt = json.dumps(summary_obj, ensure_ascii=False, indent=2) + "\n"
    assert_zero_pii_text(sum_txt, "night_summary.json")
    NIGHT_SUMMARY_PATH.write_text(sum_txt, encoding="utf-8")
    print(
        f"[night-summary] Closed {closed_study_day} at {now_pt.strftime('%H:%M PT')} (phase={summary_obj['phase']}): "
        f"events={len(day_events)}, missed_quiz={len(missed_today)}, "
        f"missed_vocab={len(missed_vocab_today)}, ext_weak={len(ext_weak_raw)}, leeches={len(_leeches.get('vocab', []))}, lookups={len(looked_up_today)}, confusions={len(top_conf)}, radio_fb={len(fb_hist)}"
    )
    try:
        import daily_progress_researcher as _dpr
        _dpr.run_research(mode="pre-deck", strict=False)
    except Exception as _re:
        print(f"[night-summary] daily_progress_researcher warning: {_re}")
    return 0


_LISTEN_OPT_RE = re.compile(r"^(?:いち|に|さん)[。、\s]+")
_LISTEN_ORDINAL_BAN_RE = re.compile(r"第[一二三123][项句个]|选项[一二三123]|[123]番")
_KANJI_KANA_GLUE_RE = re.compile(r"[\u4e00-\u9fff][\u3040-\u30ff]+|[\u3040-\u30ff]+[\u4e00-\u9fff]")
_BAD_EXP_OPENER_RE = re.compile(r"^(?:考(?!虑)|这句是说|这道题考|本题考查)")


def _load_variant_relay_ntfy_topic() -> str:
    env_t = (os.environ.get("VARIANT_FACTORY_NTFY_TOPIC") or "").strip()
    if env_t:
        return env_t
    if CLOUD_SYNC_CFG_PATH.exists():
        try:
            cfg = json.loads(CLOUD_SYNC_CFG_PATH.read_text(encoding="utf-8"))
            t = str(cfg.get("variant_relay_ntfy_topic") or "").strip()
            if t:
                return t
        except Exception:
            pass
    return DEFAULT_VARIANT_RELAY_TOPIC


def _load_n2_salon_relay_ntfy_topic() -> str:
    env_t = (os.environ.get("N2_SALON_RELAY_NTFY_TOPIC") or "").strip()
    if env_t:
        return env_t
    if CLOUD_SYNC_CFG_PATH.exists():
        try:
            cfg = json.loads(CLOUD_SYNC_CFG_PATH.read_text(encoding="utf-8"))
            t = str(cfg.get("n2_salon_ntfy_topic") or "").strip()
            if t:
                return t
        except Exception:
            pass
    return DEFAULT_N2_SALON_RELAY_TOPIC


def decode_ntfy_chunked_batches(messages: list[str], expected_schema: str, min_date: str = "") -> list[dict]:
    """Reassemble SHA-256 verified gzip+b64 JSON batches published from the private workspace over ntfy."""
    buckets: dict[str, dict] = {}
    order: list[str] = []
    for raw_msg in messages or []:
        s = str(raw_msg or "").strip()
        if not s.startswith("{"):
            continue
        try:
            obj = json.loads(s)
        except Exception:
            continue
        if isinstance(obj, dict) and obj.get("event") == "message" and isinstance(obj.get("message"), str):
            try:
                obj = json.loads(obj["message"])
            except Exception:
                continue
        if not isinstance(obj, dict) or obj.get("v") != 1:
            continue
        d_str = str(obj.get("date") or "")[:10]
        if min_date and d_str < min_date:
            continue
        uid = str(obj.get("uid") or "").strip()
        sha = str(obj.get("sha") or "").strip()
        idx = int(obj.get("i", -1))
        total = int(obj.get("n", 0))
        chunk = str(obj.get("d") or "")
        if not uid or not sha or total <= 0 or not (0 <= idx < total):
            continue
        if uid not in buckets:
            buckets[uid] = {"n": total, "sha": sha, "date": d_str, "parts": {}}
            order.append(uid)
        buckets[uid]["parts"][idx] = chunk

    batches: list[dict] = []
    for uid in order:
        b = buckets[uid]
        if len(b["parts"]) != b["n"]:
            continue
        try:
            b64 = "".join(b["parts"][i] for i in range(b["n"]))
            raw = gzip.decompress(base64.b64decode(b64.encode("ascii")))
            if hashlib.sha256(raw).hexdigest()[:12] != b["sha"]:
                continue
            data = json.loads(raw.decode("utf-8"))
            if isinstance(data, dict) and data.get("schema") == expected_schema:
                batches.append(data)
        except Exception:
            continue
    return batches


def decode_ntfy_variant_batches(messages: list[str], min_date: str = "") -> list[dict]:
    """Reassemble SHA-256 verified gzip+b64 variant batches published by private Variant Runway Factory."""
    return decode_ntfy_chunked_batches(messages, expected_schema="variant_runway_v1", min_date=min_date)


def _poll_ntfy_lines(topic: str, timeout: float = 10.0, user_agent: str = "N3VariantRelay/1.0") -> list[str]:
    if not topic:
        return []
    url = f"https://ntfy.sh/{topic}/json?poll=1&since=all"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": user_agent})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read().decode("utf-8", errors="replace").splitlines()
    except Exception as e:
        print(f"[info] ntfy relay poll ({topic[:8]}...) skipped: {e}")
        return []


def pull_relayed_variants_from_ntfy(study_today: str, lookback_days: int = 7, timeout: float = 10.0) -> tuple[list[dict], list[dict]]:
    """Pull validated N3 (including Listening) + N2 variants from private Variant Runway Factory relay."""
    topic = _load_variant_relay_ntfy_topic()
    if not topic:
        return [], []
    min_date = (datetime.date.fromisoformat(str(study_today)[:10]) - datetime.timedelta(days=lookback_days)).isoformat()
    lines = _poll_ntfy_lines(topic, timeout=timeout, user_agent="N3VariantRelay/1.0")
    n3_items: list[dict] = []
    n2_items: list[dict] = []
    for batch in decode_ntfy_variant_batches(lines, min_date=min_date):
        n3_items.extend([x for x in (batch.get("n3_variants") or []) if isinstance(x, dict)])
        n2_items.extend([x for x in (batch.get("n2_variants") or []) if isinstance(x, dict)])
    return n3_items, n2_items


def pull_relayed_n2_assets_from_ntfy(study_today: str, lookback_days: int = 14, timeout: float = 10.0) -> dict[str, list[dict]]:
    """Pull auto-authored N2 long listening (N2L), Kanji reading snipers (N2R), N2 3-track vocab cards, and pure-Japanese deep talk episodes."""
    out: dict[str, list[dict]] = {"n2_listening": [], "n2_reading": [], "jpdeep_episodes": [], "n2_vocab": []}
    topic = _load_variant_relay_ntfy_topic()
    if not topic:
        return out
    min_date = (datetime.date.fromisoformat(str(study_today)[:10]) - datetime.timedelta(days=lookback_days)).isoformat()
    lines = _poll_ntfy_lines(topic, timeout=timeout, user_agent="N2AssetRelay/1.0")
    for batch in decode_ntfy_variant_batches(lines, min_date=min_date):
        out["n2_listening"].extend([x for x in (batch.get("n2_listening") or []) if isinstance(x, dict)])
        out["n2_reading"].extend([x for x in (batch.get("n2_reading") or []) if isinstance(x, dict)])
        out["jpdeep_episodes"].extend([x for x in (batch.get("jpdeep_episodes") or []) if isinstance(x, dict)])
        out["n2_vocab"].extend([x for x in (batch.get("n2_vocab") or []) if isinstance(x, dict)])
    return out


def pull_relayed_n2_salon_from_ntfy(study_today: str, lookback_days: int = 5, timeout: float = 10.0) -> list[dict]:
    """Pull validated Day 4+ N2 《锵锵》 & World-from-Japan chapters authored in private workspace (newest/fullest batch wins per date)."""
    topic = _load_n2_salon_relay_ntfy_topic()
    if not topic:
        return []
    min_date = (datetime.date.fromisoformat(str(study_today)[:10]) - datetime.timedelta(days=lookback_days)).isoformat()
    lines = _poll_ntfy_lines(topic, timeout=timeout, user_agent="N2SalonRelay/1.0")
    batches = decode_ntfy_chunked_batches(lines, expected_schema="n2_salon_v1", min_date=min_date)
    latest_by_date: dict[str, dict] = {}
    for batch in batches:
        bdate = str(batch.get("date") or "")[:10]
        if not bdate:
            continue
        prev = latest_by_date.get(bdate)
        prev_n = len((prev or {}).get("stories") or [])
        cur_n = len(batch.get("stories") or [])
        if prev is None or cur_n >= prev_n or cur_n >= 2 or batch.get("force"):
            latest_by_date[bdate] = batch
    stories: list[dict] = []
    for bdate in sorted(latest_by_date.keys()):
        for st in (latest_by_date[bdate].get("stories") or []):
            if isinstance(st, dict) and st.get("id"):
                stories.append(st)
    return stories


def _validate_auto_n2_listening(item: dict, existing_ids: set[str]) -> bool:
    if not isinstance(item, dict):
        return False
    lid = str(item.get("id") or "").strip()
    if not lid or lid in existing_ids or not lid.startswith("N2L-"):
        return False
    blob = json.dumps(item, ensure_ascii=False)
    if "—" in blob or "——" in blob or contains_pii(blob):
        return False
    turns = item.get("turns") or []
    choices = item.get("choices") or []
    ans = str(item.get("answer") or "").strip()
    if not isinstance(turns, list) or len(turns) < 2 or not isinstance(choices, list) or len(choices) != 3 or len(set(choices)) != 3 or ans not in choices:
        return False
    if not str(item.get("question_ja") or "").strip() or not str(item.get("zh_meaning") or "").strip():
        return False
    notes = item.get("opt_notes") or {}
    if not isinstance(notes, dict) or set(notes.keys()) != set(choices):
        return False
    return all(len(str(v or "").strip()) >= 6 for v in notes.values())


def _validate_auto_n2_reading(item: dict, existing_ids: set[str], existing_words: set[str]) -> bool:
    if not isinstance(item, dict):
        return False
    rid = str(item.get("id") or "").strip()
    word = str(item.get("word") or "").strip()
    kana = str(item.get("kana") or "").strip()
    if not rid or rid in existing_ids or not rid.startswith("N2R-") or not word or word in existing_words or not kana:
        return False
    blob = json.dumps(item, ensure_ascii=False)
    if "—" in blob or "——" in blob or contains_pii(blob):
        return False
    choices = item.get("choices") or []
    ans = str(item.get("answer") or "").strip()
    if not isinstance(choices, list) or len(choices) != 4 or len(set(choices)) != 4 or ans not in choices:
        return False
    if f"【{word}】" not in str(item.get("prompt") or "") or not str(item.get("onyomi_rule") or "").strip():
        return False
    notes = item.get("opt_notes") or {}
    if not isinstance(notes, dict) or set(notes.keys()) != set(choices):
        return False
    return all(len(str(v or "").strip()) >= 4 for v in notes.values())


def _validate_auto_jpdeep_episode(ep: dict, existing_ids: set[str]) -> bool:
    if not isinstance(ep, dict):
        return False
    eid = str(ep.get("id") or "").strip()
    if not eid or eid in existing_ids or not eid.startswith("jpdeep_"):
        return False
    blob = json.dumps(ep, ensure_ascii=False)
    if "—" in blob or "——" in blob or contains_pii(blob):
        return False
    turns = ep.get("turns") or []
    if not isinstance(turns, list) or len(turns) < 8:
        return False
    if not str(ep.get("date") or "").strip() or not str(ep.get("title_ja") or "").strip() or not str(ep.get("title_zh") or "").strip():
        return False
    for t in turns:
        if not isinstance(t, (list, tuple)) or len(t) < 4:
            return False
        if str(t[1]) not in ("K", "N") or not str(t[2] or "").strip() or not str(t[3] or "").strip():
            return False
    return True


_N2_VOCAB_BLOCKED_NOISE = {
    # Grammar particles/expressions that belong in N2 grammar, never vocab cards
    "にとって", "について", "によって", "において", "に対して", "に関して",
    "をめぐって", "を通じて", "にわたって", "をもとに", "を中心に", "をはじめ",
    "わけにはいかない", "ざるを得ない", "ほかない", "ことから", "ところに", "に伴って",
    # Basic N5/N4 words or ChatGPT meta-log nouns that must not pollute the N2 bank
    "閉める", "開ける", "食べる", "飲む", "行く", "来る", "見る", "聞く", "言う", "買う",
    "する", "ある", "いる", "なる", "ない", "こと", "もの", "ため", "よう",
    "未確認", "確認", "復習", "結果", "答え", "意味", "動詞", "昨日", "今夜", "友達", "先生", "仕事",
}


_PROTECTED_N2_VOCAB_CACHE: set[str] | None = None


def _get_protected_n2_vocab_exclusions() -> set[str]:
    """Return words that auto-generated N2 vocab MUST never duplicate or overwrite (hand-crafted N3 carryover + N2 grammar + noise)."""
    global _PROTECTED_N2_VOCAB_CACHE
    if _PROTECTED_N2_VOCAB_CACHE is not None:
        return _PROTECTED_N2_VOCAB_CACHE
    blocked: set[str] = set(_N2_VOCAB_BLOCKED_NOISE)
    try:
        from vocab_cards import VOCAB_CARDS
        blocked.update(str(k).strip() for k in VOCAB_CARDS.keys() if str(k).strip())
    except Exception:
        pass
    try:
        from n2_prep.n2_grammar_syllabus import N2_GRAMMAR_SYLLABUS
        for _g in N2_GRAMMAR_SYLLABUS:
            _raw = re.sub(r"[〜～・\s/／（）()①②③]+", "", str(_g.get("point") or ""))
            if _raw:
                blocked.add(_raw)
    except Exception:
        pass
    _PROTECTED_N2_VOCAB_CACHE = blocked
    return blocked


def _validate_auto_n2_vocab(item: dict, existing_words: set[str]) -> bool:
    if not isinstance(item, dict):
        return False
    word = str(item.get("word") or "").strip()
    kana = str(item.get("kana") or "").strip()
    zh = str(item.get("zh") or "").strip()
    if not word or word in existing_words or len(word) > 10:
        return False
    if word.startswith(("〜", "～")) or word in _get_protected_n2_vocab_exclusions():
        return False
    if len(word) < 2 and not re.search(r"[\u4e00-\u9fff]", word):
        return False
    if not kana or not re.fullmatch(r"[ぁ-んー]+", kana):
        return False
    if not zh or re.search(r"[\u3040-\u30ff]", zh):
        return False
    blob = json.dumps(item, ensure_ascii=False)
    if "—" in blob or "——" in blob or contains_pii(blob):
        return False
    _banned_mn = (
        "按假名", "假名节拍", "节拍念准", "按拍念准", "按拍锁死", "按拍读准",
        "按节奏记读音", "直接脱口而出", "开口脱口而出", "直接绑定核心义",
        "整体顺口读", "整体干脆读作", "这是汉字训读词干", "中间顿拍踩稳", "咬清气口",
    )
    mn_txt = str(item.get("mnemonic") or "")
    if any(b in blob for b in _banned_mn) or any(lbl in (mn_txt + str(item.get("twin") or "") + str(item.get("onyomi_rule") or "")) for lbl in ("中文", "英文", "谐音")):
        return False
    track = str(item.get("track") or "reading_trap").strip()
    if track not in ("fast_screen", "reading_trap", "hard_bone"):
        return False
    chunk_ja = str(item.get("chunk_ja") or word).strip()
    if len(chunk_ja) > 10:
        return False
    return True


def _validate_auto_variant(card: dict, base_id: str, existing_ids: set[str]) -> bool:
    if not isinstance(card, dict):
        return False
    cid = str(card.get("id") or "").strip()
    if not cid or cid in existing_ids:
        return False
    blob = json.dumps(card, ensure_ascii=False)
    if "—" in blob or contains_pii(blob):
        return False
    choices = card.get("choices")
    ans = str(card.get("answer") or "").strip()
    prompt = str(card.get("prompt") or "").strip()
    full_ja = str(card.get("full_ja") or "").strip()
    is_lis = bool(card.get("is_listening") or str(card.get("subject") or "") in ("聴解", "听力"))
    if not isinstance(choices, list) or len(set(choices)) != len(choices) or ans not in choices:
        return False
    if is_lis:
        if len(choices) != 3:
            return False
        q_turns = card.get("q_turns")
        if not isinstance(q_turns, list) or len(q_turns) < 6:
            return False
        opt_cnt = 0
        stem_cnt = 0
        for entry in q_turns:
            if not isinstance(entry, (list, tuple)) or len(entry) != 2:
                return False
            spk, val = str(entry[0]).strip(), entry[1]
            if spk == "PAUSE":
                continue
            if spk not in ("JF", "JM"):
                return False
            vs = str(val or "").strip()
            if _LISTEN_OPT_RE.match(vs):
                opt_cnt += 1
            elif opt_cnt == 0 and vs:
                stem_cnt += 1
        if stem_cnt < 1 or opt_cnt != 3:
            return False
    else:
        if len(choices) != 4:
            return False
    if not prompt or not full_ja:
        return False
    notes = card.get("option_notes")
    if isinstance(notes, dict) and notes:
        if set(notes.keys()) != set(choices):
            return False
        for v in notes.values():
            vs = str(v or "").strip()
            if len(vs) < 6 or (is_lis and _LISTEN_ORDINAL_BAN_RE.search(vs)):
                return False
    exp_zh = str(card.get("exp_zh") or "").strip()
    if len(exp_zh) < 12 or _KANJI_KANA_GLUE_RE.search(exp_zh) or _BAD_EXP_OPENER_RE.search(exp_zh):
        return False
    if is_lis and _LISTEN_ORDINAL_BAN_RE.search(exp_zh):
        return False
    return True


def _validate_auto_n2_variant(card: dict, existing_ids: set[str], valid_n2_gids: set[str] | None = None) -> bool:
    if not isinstance(card, dict):
        return False
    cid = str(card.get("id") or "").strip()
    v_of = str(card.get("variant_of") or card.get("gid") or "").strip()
    if not cid or cid in existing_ids or not cid.startswith(("N2G-", "VARA-N2-")):
        return False
    if not v_of.startswith("N2G-") or (valid_n2_gids is not None and v_of not in valid_n2_gids):
        return False
    blob = json.dumps(card, ensure_ascii=False)
    if "—" in blob or contains_pii(blob):
        return False
    choices = card.get("choices")
    ans = str(card.get("answer") or "").strip()
    if not isinstance(choices, list) or len(choices) != 4 or len(set(choices)) != 4 or ans not in choices:
        return False
    prompt = str(card.get("prompt") or "").strip()
    full_ja = str(card.get("full_ja") or "").strip()
    zh_m = str(card.get("zh_meaning") or "").strip()
    why_l = str(card.get("why_line") or "").strip()
    if not prompt or not full_ja or not zh_m or len(why_l) < 6:
        return False
    notes = card.get("option_notes")
    if not isinstance(notes, dict) or set(notes.keys()) != set(choices):
        return False
    if any(len(str(v or "").strip()) < 6 for v in notes.values()):
        return False
    return True


def _author_trio_chapter(
    cid: str,
    tab_label: str,
    theme_desc: str,
    target_items: list[str],
    ja_pct: int,
    headlines: list[dict],
    exemplars: list[dict],
    seed_key: str = "",
    pair_part: int = 0,
    imm_profile: dict | None = None,
    n2_pedagogy: dict | None = None,
    explicit_point_ids: list[str] | None = None,
) -> dict | None:
    recent_fb = []
    if NIGHT_SUMMARY_PATH.exists():
        try:
            recent_fb = (json.loads(NIGHT_SUMMARY_PATH.read_text(encoding="utf-8")).get("recent_radio_feedback") or [])[:5]
        except Exception:
            recent_fb = []
    vocab_brief = {}
    try:
        import immersion_vocab_engine as _ive
        vocab_brief = _ive.get_prompt_vocab_brief()
    except Exception:
        vocab_brief = {}
    n2_block = _format_n2_pedagogy_instruction(n2_pedagogy, act_role="news" if pair_part == 1 and cid.endswith("_1") else "story")
    ramp_line = bilingual_ramp_guidance(imm_profile or {"ja_ratio": max(0.12, ja_pct / 100.0), "ramp_days": 700, "day_of_365": 1, "phase": "n3_sprint"})
    sys_p = (
        "你是凤凰卫视《锵锵三人行》原班总撰稿（深谙 3,182 期实录里的『人味』与『把一个真实历史事件剥洋葱讲透』的叙事功力）。\n"
        "三位老友（严格还原真实《锵锵三人行》2005-2017原版说话DNA）：窦文涛(W，俗人真性情、好奇心重爱追问荒唐细节、多4到15字短反应绝不当报幕员)、"
        "梁文道(D，港台温厚书卷腔、善用『其实你想想看啊』『某种程度上讲』『说起来挺吊诡的』层层推进，绝不堆砌白皮书统计数字)、"
        "许子东(X，冷幽默学者、敢用『不不不，我的问题是』『对不对？』一句拆穿时代体面背后的人性与社会结构)。\n"
        f"请围绕主题「{theme_desc}」【只讲透这一个 100% 真实发生过的日本或跨国镜像历史事件与国民公共记忆】（v52 一期《锵锵》精炼篇幅：本半场参考约 5.5 到 6.5 分钟、11 到 15 轮、约 1,000 到 1,350 字；分钟数、字数、轮数都只是软参考而非硬约束，重点是内容质量拉满：绝不为凑字数注水废话，也绝不为省篇幅草草收尾），严禁泛泛议论、严禁虚构不存在的假人物或编造故事，故事性要让人听完牢牢记住！\n"
        "【听众底线：学过三年日语的内行听众，严禁一切游客科普与入门老梗！】：\n"
        "绝对禁止京都茶泡饭逐客令、京都人夸手表钢琴、京都观光公害/清水寺/岚山/艺伎、大阪阿姨砍价/指枪喊砰、敬语内外科普/报联相菠菜/鞠躬章、平安夜吃肯德基、红白跨年荞麦面一百零八下钟声、忠犬八公基础科普。\n"
        "欢迎深挖北陆金泽加贺百万石、长崎出岛、北海道、东北、九州等非京阪东深度地方史，跨国日本商业/文化镜像，以及战后政经、法律、公司治理、科学工程与人性深水区；认真呼应 `recent_listener_feedback` 里听众近期 30 秒听后反馈。\n"
        + n2_block +
        "硬性铁律：\n"
        "1. 【100% 真实公共记忆 + 找活人讲活故事 · 彻底告别 MBA 干瘪总结】：严禁写『某日方高管』『当地团队』『很多学者』这类没脸没姓的抽象概念！每组专题必须锚定至少 2 到 3 位真实具名人物（带出他们的年龄、脾气、绰号、尴尬失败与命运反转），开场直切一个带时代空气与感官细节的真实历史现场（具体年份、街道、器物、原话），让听众瞬间回到当年那个年代的街头与屋里，绝不念维基百科年表或商学院教科书提纲。\n"
        "2. 【呼吸感黄金文法节奏（数量是软参考，参考顺嘴带出 2–3 个核心语法点，绝不频繁刹车讲课）】：先让故事自然推进，在情绪到位处由 D/X 顺嘴带出一句地道日文示范并用一两句大白话点透，绝不为了凑数量硬塞语法。\n"
        "3. 【零洋泾浜碎词 · 自然带出词账实词】：严禁在中文句里乱塞 `いえ / くるま / じかん / おかね / せかい / くに / みせ` 这类入门小词切碎句子；可顺着语境自然提到 1 到 2 个 `immersion_vocab_ledger` 里的优先实词。\n"
        f"4. {ramp_line}\n"
        "5. 对白内所有日文词句必须 100% 用纯平假名或纯片假名书写，前后用空格或中文标点与汉字隔开，严禁汉字紧贴假名！多用句号问号，克制少用感叹号！\n"
        "6. 【直称原词 · 拒绝生硬中文音译】：凡地名、街区、地标、欧美/国际人名、品牌、科技与金融术语，一律直接用原词英文或日文（如 Saratoga、Noe Valley、Berkeley、San Jose、Blue Bottle、Google、Apple、AI、LED、CLT、NISA、mRNA、GLP-1、MoMA、きっさてん、あかり），绝对不要写成生硬中文音译（严禁『萨拉托加』『诺伊谷』『人工智能』『发光二极管』『露丝·浅泽』等），哪怕用日文原词也不要中文硬翻！年份与数量词仍写中文（如『一九一八年』『百分之三十八』），严禁破折号、『哈哈』『噗』、日期或考试倒计时。\n"
        "输出 JSON：{\"short_tab\": \"四字标签\", \"title\": \"章节标题\", \"ja_focus\": \"日文原句(此处可写汉字假名供屏幕显示)\", "
        "\"turns\": [[\"W\", \"...\"], [\"X\", \"...\"], [\"D\", \"...\"], ...]}"
    )
    _res_note = str((tutor_prefs.load_prefs().get("research_directives") or {}).get("radio_note") or "").strip()
    usr_p = json.dumps(
        {
            "theme": theme_desc,
            "must_weave_targets": target_items,
            "daily_research_note": _res_note,
            "n2_episode_pedagogy": n2_pedagogy or {},
            "immersion_vocab_ledger": vocab_brief,
            "recent_listener_feedback": recent_fb,
            "nhk_context": headlines[:3],
            "authentic_qqsrx_style_reference": load_cloud_qq_style_exemplars(seed_key or cid),
            "authentic_qiangqiang_examples": exemplars,
        },
        ensure_ascii=False,
    )
    raw = _call_chat_llm(sys_p, usr_p)
    if not raw:
        return None
    try:
        parsed = json.loads(raw)
        is_n2 = bool(explicit_point_ids and any(str(x).startswith("N2G-") for x in explicit_point_ids))
        st_obj = {
            "id": cid,
            "tier": "n2_cross_border_world" if is_n2 else "uchi_intellectual",
            "short_tab": str(parsed.get("short_tab") or tab_label)[:5],
            "tags": ["跨国镜像", "N2深教", "一期锵锵23分"] if is_n2 else ["真实日本公共记忆", "少而透深故事", "润物细无声N3"],
            "title": str(parsed.get("title") or theme_desc),
            "point_ids": list(explicit_point_ids) if explicit_point_ids else ["N3-G13", "G-20261114-10", "N3-G55"],
            "ja_focus": str(parsed.get("ja_focus") or ""),
            "turns": _sanitize_generated_turns(parsed.get("turns") or []),
        }
        if pair_part in (1, 2):
            st_obj["pair_part"] = pair_part
        if validate_generated_story(st_obj, require_light_explain=(ja_pct < 45), min_chars=650) and not contains_pii(json.dumps(st_obj, ensure_ascii=False)):
            return st_obj
    except Exception:
        return None
    return None


def _interleave_taste_and_horizon(
    entries: list[tuple[int, bool, int, tuple[str, str, list[str]]]],
) -> list[tuple[str, str, list[str]]]:
    """Within each priority tier, interleave 2 resonance topics with 1 growth-horizon topic (anti-echo-chamber)."""
    by_prio: dict[int, list[tuple[bool, int, tuple[str, str, list[str]]]]] = {}
    for prio, is_horizon, seq, payload in entries:
        by_prio.setdefault(prio, []).append((is_horizon, seq, payload))
    out: list[tuple[str, str, list[str]]] = []
    for prio in sorted(by_prio.keys()):
        bucket = sorted(by_prio[prio], key=lambda x: x[1])
        taste = [p for is_h, _s, p in bucket if not is_h]
        horizon = [p for is_h, _s, p in bucket if is_h]
        ti = hi = 0
        while ti < len(taste) or hi < len(horizon):
            for _ in range(2):
                if ti < len(taste):
                    out.append(taste[ti])
                    ti += 1
            if hi < len(horizon):
                out.append(horizon[hi])
                hi += 1
    return out


_GENERIC_TOPIC_SUBSTRS = frozenset({
    "日本看", "看世界", "日本人", "日本社", "日本的", "为什么", "如何靠", "如何改",
    "怎样用", "怎么变", "怎么看", "全球科", "公共记", "跨国镜", "大地震", "现代医",
})


def _collect_existing_salon_signals(used_ids: set[str], existing_titles: set[str]) -> tuple[set[str], list[str]]:
    """Merge explicit IDs/titles with persisted catalog_topic_id, catalog_title, title, and short_tab from auto_generated_salon.json."""
    ids_out = {str(x).strip() for x in (used_ids or set()) if x}
    titles_out = [str(x).strip() for x in (existing_titles or set()) if str(x).strip()]
    if AUTO_SALON_JSON.exists():
        try:
            arr = json.loads(AUTO_SALON_JSON.read_text(encoding="utf-8"))
            if isinstance(arr, list):
                for st in arr:
                    if not isinstance(st, dict):
                        continue
                    for k in ("id", "catalog_topic_id"):
                        v = str(st.get(k) or "").strip()
                        if v:
                            ids_out.add(v)
                    for k in ("title", "catalog_title", "short_tab"):
                        v = str(st.get(k) or "").strip()
                        if v and v not in titles_out:
                            titles_out.append(v)
        except Exception:
            pass
    return ids_out, titles_out


def _topic_already_covered(tid: str, tab: str, title: str, used_ids: set[str], existing_titles: list[str]) -> bool:
    if not title:
        return True
    if tid and (tid in used_ids or any(tid in uid for uid in used_ids)):
        return True
    if title in existing_titles:
        return True
    # Quoted distinctive names/terms (len >= 3) inside 「...」 / 『...』 / 《...》
    quoted = [
        q.strip() for q in re.findall(r"[「『《]([^」』》]{3,16})[」』》]", title)
        if q.strip() and q.strip() not in ("日本", "东京", "世界", "中国", "美国")
    ]
    # Distinctive 3-char CJK tokens from title (strip punctuation/digits)
    cjk_title = re.sub(r"[^\u4e00-\u9fff]", "", title)
    tri_set = {
        cjk_title[i : i + 3]
        for i in range(max(0, len(cjk_title) - 2))
        if cjk_title[i : i + 3] not in _GENERIC_TOPIC_SUBSTRS
    }
    clean_tab = re.sub(r"[^\u4e00-\u9fffA-Za-z]", "", tab or "")
    for et in existing_titles:
        if not et:
            continue
        if clean_tab and len(clean_tab) >= 4 and clean_tab not in ("公共记忆", "跨国镜像", "日本看世界") and clean_tab in et:
            return True
        if any(q in et for q in quoted):
            return True
        if tri_set:
            cjk_et = re.sub(r"[^\u4e00-\u9fff]", "", et)
            if len(cjk_et) >= 4:
                hits = sum(1 for tri in tri_set if tri in cjk_et)
                if hits >= 2:
                    return True
    return False


def _load_unused_public_memory_topics_with_ids(
    used_ids: set[str], existing_titles: set[str]
) -> list[tuple[str, str, list[str], str, str]]:
    all_used_ids, all_titles = _collect_existing_salon_signals(used_ids, existing_titles)
    entries: list[tuple[int, bool, int, tuple[str, str, list[str], str, str]]] = []
    seq = 0
    cat_path = BASE_DIR / "public_memory_catalog.json"
    if cat_path.exists():
        try:
            raw_cat = json.loads(cat_path.read_text(encoding="utf-8"))
            topics = raw_cat.get("topics") if isinstance(raw_cat, dict) else raw_cat
            for tp in (topics or []):
                if tp.get("deprecated_tourist_cliche"):
                    continue
                tid = str(tp.get("id") or "")
                tab = str(tp.get("short_tab") or "公共记忆")[:4]
                title = str(tp.get("title") or "")
                summary = str(tp.get("real_facts") or tp.get("summary") or "")
                targets = list(tp.get("n3_targets") or [])
                if _topic_already_covered(tid, tab, title, all_used_ids, all_titles):
                    continue
                prio = int(tp.get("priority", 2))
                is_h = bool(tp.get("growth_horizon", False))
                entries.append((prio, is_h, seq, (tab, f"{title}：{summary}", targets, tid, title)))
                seq += 1
        except Exception:
            pass

    # Also integrate curated cross-border Japan mirror catalog (high editorial fit for post-N3 / N2 phase)
    cb_path = BASE_DIR / "n2_prep" / "cross_border_japan_catalog.json"
    if cb_path.exists():
        try:
            cb_raw = json.loads(cb_path.read_text(encoding="utf-8"))
            for pil in (cb_raw.get("pillars") or []):
                for tp in (pil.get("topics") or []):
                    if tp.get("deprecated_tourist_cliche") or tp.get("covered_in_curated"):
                        continue
                    tid = str(tp.get("id") or "")
                    title = str(tp.get("title") or "")
                    angle = str(tp.get("angle") or "")
                    if _topic_already_covered(tid, "跨国镜像", title, all_used_ids, all_titles):
                        continue
                    prio = int(tp.get("priority", 1))
                    is_h = bool(tp.get("growth_horizon", False))
                    entries.append((prio, is_h, seq, ("跨国镜像", f"{title}：{angle}", [], tid, title)))
                    seq += 1
        except Exception:
            pass

    return _interleave_taste_and_horizon(entries)


def _load_unused_public_memory_topics(used_ids: set[str], existing_titles: set[str]) -> list[tuple[str, str, list[str]]]:
    return [
        (tab, desc, targets)
        for tab, desc, targets, _tid, _raw_t in _load_unused_public_memory_topics_with_ids(used_ids, existing_titles)
    ]


def _load_unused_world_topics_with_ids(
    used_ids: set[str], existing_titles: set[str]
) -> list[tuple[str, str, list[str], str, str]]:
    cat_path = BASE_DIR / "world_perspective_catalog.json"
    if not cat_path.exists():
        return []
    all_used_ids, all_titles = _collect_existing_salon_signals(used_ids, existing_titles)
    try:
        raw_cat = json.loads(cat_path.read_text(encoding="utf-8"))
        topics = raw_cat.get("topics") if isinstance(raw_cat, dict) else raw_cat
        entries: list[tuple[int, bool, int, tuple[str, str, list[str], str, str]]] = []
        for idx, tp in enumerate(topics or []):
            if tp.get("deprecated_tourist_cliche"):
                continue
            tid = str(tp.get("id") or "")
            tab = str(tp.get("short_tab") or "日本看世界")[:5]
            title = str(tp.get("title") or "")
            angle = str(tp.get("japan_angle") or "")
            targets = list(tp.get("n3_targets") or [])
            if _topic_already_covered(tid, tab, title, all_used_ids, all_titles):
                continue
            prio = int(tp.get("priority", 2))
            is_h = bool(tp.get("growth_horizon", False))
            entries.append((prio, is_h, idx, (tab, f"{title}（日本视角：{angle}）", targets, tid, title)))
        return _interleave_taste_and_horizon(entries)
    except Exception:
        return []


def _load_unused_world_topics(used_ids: set[str], existing_titles: set[str]) -> list[tuple[str, str, list[str]]]:
    return [
        (tab, desc, targets)
        for tab, desc, targets, _tid, _raw_t in _load_unused_world_topics_with_ids(used_ids, existing_titles)
    ]


def _author_world_finale_chapter(
    cid: str,
    tab_label: str,
    theme_desc: str,
    target_items: list[str],
    ja_pct: int,
    exemplars: list[dict],
    seed_key: str = "",
    imm_profile: dict | None = None,
    n2_pedagogy: dict | None = None,
    explicit_point_ids: list[str] | None = None,
) -> dict | None:
    recent_fb = []
    if NIGHT_SUMMARY_PATH.exists():
        try:
            recent_fb = (json.loads(NIGHT_SUMMARY_PATH.read_text(encoding="utf-8")).get("recent_radio_feedback") or [])[:5]
        except Exception:
            recent_fb = []
    vocab_brief = {}
    try:
        import immersion_vocab_engine as _ive
        vocab_brief = _ive.get_prompt_vocab_brief()
    except Exception:
        vocab_brief = {}
    n2_block = _format_n2_pedagogy_instruction(n2_pedagogy, act_role="world")
    ramp_line = bilingual_ramp_guidance(imm_profile or {"ja_ratio": max(0.12, ja_pct / 100.0), "ramp_days": 700, "day_of_365": 1, "phase": "n3_sprint"})
    sys_p = (
        "你是凤凰卫视《锵锵三人行》原班总撰稿，负责节目压轴板块【日本看世界】（参考约 7–9 分钟、22–34 轮，但分钟数、字数、轮数都是软参考而非硬约束，内容质量与洞察深度是唯一硬标准：绝不为凑字数注水，讲透精彩处可自然展开；不局限文史哲，主打科学/科技/医学/能源/全球财经/太空/国际新闻）。\n"
        f"请围绕主题「{theme_desc}」从日本媒体与日本社会的视角，把这件世界大事剥洋葱讲透、故事性拉满。\n"
        "三位老友（严格还原原版说话DNA）：窦文涛(W，真性情爱追问、多4到15字短反应)、梁文道(D，港台温厚书卷腔、善用『其实你想想看啊』『某种程度上讲』『挺吊诡的』)、许子东(X，犀利冷幽默、敢用『不不不，我的问题是』『对不对？』抬杠拆台)。\n"
        "听众底线（学过三年日语的内行听众）：严禁游客观光类肤浅话题与入门常识科普；优先吸收 `recent_listener_feedback` 里听众近期反馈的口味偏好与改进建议。\n"
        "编辑审美品味（知己与拓界并重）：既重底层科学原理、制度反差与人类心理，也敢拆解容易被宏大叙事忽略的微观工艺、生命机制与反直觉细节，文风冷静锋利有余味，绝不喊口号不灌鸡汤、多用句号少用感叹号。\n"
        + n2_block +
        "硬性铁律：\n"
        "1. 【找活人讲活现场 · 拒绝干瘪综述】：严禁把科学家、工程师或当事人抽象成『日本团队』『欧美专家』！必须锚定至少 2 位真实具名人物、他们遭遇的真实挫败与突破现场（具体时间、地点、原话或实验细节），让人听出滚烫的现场感。\n"
        "2. 【呼吸感黄金文法节奏（数量软参考，参考自然带出 2–3 个核心语法表达，绝不频繁刹车讲课）】。\n"
        "3. 【零洋泾浜碎词 · 自然带出词账实词】：严禁把 `いえ / くるま / じかん / おかね / せかい` 等入门小词撒进中文句子切碎语流；可顺着语境自然提到 1 到 2 个 `immersion_vocab_ledger` 里的优先实词。\n"
        "4. 【凤凰卫视原版《锵锵》真实收尾制式·聊天不停自然收束】：所有日语点拨在收尾前讲完，结尾留一段纯中文活络闲聊（参考约 8–12 轮、不含日文假名）！严禁整期回顾、严禁『一壶茶喝完』『咱们明天见』，三人顺着话题幽默细节意犹未尽地收束。\n"
        f"5. {ramp_line}\n"
        "6. 对白内所有日文纯假名、严禁汉字紧贴假名、严禁破折号/哈哈/噗/倒计时；凡地名、地标、欧美/国际人名、品牌与科技/医学/金融原词一律直称英文或日文原词（如 AI、LED、CLT、NISA、mRNA、GLP-1、Saratoga、Google、Apple、MoMA），严禁生硬中文音译，年份和数量词写中文。\n"
        "输出 JSON：{\"short_tab\": \"五字标签\", \"title\": \"章节标题\", \"ja_focus\": \"日文原句\", \"turns\": [[\"W\", \"...\"], ...]}"
    )
    usr_p = json.dumps(
        {
            "theme": theme_desc,
            "must_weave_targets": target_items,
            "n2_episode_pedagogy": n2_pedagogy or {},
            "immersion_vocab_ledger": vocab_brief,
            "recent_listener_feedback": recent_fb,
            "authentic_qqsrx_style_reference": load_cloud_qq_style_exemplars(seed_key or cid),
            "authentic_qiangqiang_examples": exemplars,
        },
        ensure_ascii=False,
    )
    raw = _call_chat_llm(sys_p, usr_p)
    if not raw:
        return None
    try:
        parsed = json.loads(raw)
        is_n2 = bool(explicit_point_ids and any(str(x).startswith("N2G-") for x in explicit_point_ids))
        st_obj = {
            "id": cid,
            "tier": "world_from_japan",
            "is_world_finale": True,
            "short_tab": str(parsed.get("short_tab") or tab_label)[:5],
            "tags": ["日本看世界", "科学科技国际", "N2复现" if is_n2 else "润物细无声N3"],
            "title": str(parsed.get("title") or theme_desc),
            "point_ids": list(explicit_point_ids) if explicit_point_ids else ["N3-G69", "N3-G65", "N3-G19"],
            "ja_focus": str(parsed.get("ja_focus") or ""),
            "turns": _sanitize_generated_turns(parsed.get("turns") or []),
        }
        if validate_generated_story(st_obj, require_light_explain=(ja_pct < 45), min_chars=900) and not contains_pii(json.dumps(st_obj, ensure_ascii=False)):
            return st_obj
    except Exception:
        return None
    return None


def run_morning_prepare() -> int:
    now_pt = datetime.datetime.now(PT_TZ)
    study_today_dt = (now_pt - datetime.timedelta(hours=4)).date()
    study_today = study_today_dt.strftime("%Y-%m-%d")
    yesterday_str = (study_today_dt - datetime.timedelta(days=1)).strftime("%Y-%m-%d")
    # Ensure yesterday's night_summary & lookup ledger are completely fresh even if 02:00 AM cron was delayed/skipped!
    run_night_summary(target_closed_day=yesterday_str)

    _, ever_seen, missed_by_day, missed_vocab_by_day, looked_up_by_day = collect_study_history(cutoff_study_day=None)

    prior_days = sorted(
        set(missed_by_day.keys()) | set(missed_vocab_by_day.keys()) | set(looked_up_by_day.keys())
    )
    prior_days = [d for d in prior_days if d < study_today]
    last_d = prior_days[-1] if prior_days else ""
    focus_missed = list(missed_by_day.get(last_d, []))
    focus_vocab = list(missed_vocab_by_day.get(last_d, []))
    focus_lookups = list(looked_up_by_day.get(last_d, []))
    combined_last_night = []
    for item in focus_missed + focus_vocab + focus_lookups:
        if item and item not in combined_last_night:
            combined_last_night.append(item)
    if not combined_last_night:
        combined_last_night = tutor_prefs.load_prefs().get("focus_points", [])[:10]

    # 1. Check unplayed Uchi real public-memory reserve & Post-N3 N2/N1 pedagogy!
    from radio_dialogue_bank import SALON_STORIES
    from adaptive_bank import EXTRA_PRIMARY_CARDS, VARIANT_CARDS
    from tutor_data import TUTOR_ITEMS

    _phase_info = {"phase": "n3_sprint", "n2_day": 0}
    _n2_bundle = None
    try:
        from n2_prep.n2_curriculum_engine import get_n2_radio_day, get_n2_radio_stories_for_day, get_phase_info
        _phase_info = get_phase_info(study_today)
        if _phase_info.get("phase") in ("n2_climb", "n1_sprint"):
            _st_cur = json.loads((BASE_DIR / "n3_live_state.json").read_text(encoding="utf-8")) if (BASE_DIR / "n3_live_state.json").exists() else {}
            _r_day = get_n2_radio_day(study_today)
            if _r_day >= 1:
                _n2_bundle = get_n2_radio_stories_for_day(
                    _r_day,
                    recent_wrong_ids=[str(x) for x in (_st_cur.get("radio_relearn_queue") or {}).keys()],
                    recent_lookup_ids=[str(x) for x in (_st_cur.get("word_lookups") or {}).keys()],
                    speaking_slip_points=[str(x) for x in ((_st_cur.get("speaking_practice") or {}).get("slips") or {}).keys()],
                    confusion_pairs=_st_cur.get("confusion_pairs") or {},
                )
    except Exception:
        _n2_bundle = None

    def _resolve_pk(pid: str) -> str:
        if pid in TUTOR_ITEMS:
            return str(TUTOR_ITEMS[pid].get("point_key", pid))
        for ext in EXTRA_PRIMARY_CARDS:
            if ext["id"] == pid:
                return str(ext["point_key"])
        return pid

    rhist_path = BASE_DIR / "audio" / "radio_history.json"
    rhist = (json.loads(rhist_path.read_text(encoding="utf-8")).get("recent_days") or {}) if rhist_path.exists() else {}
    cutoff_dt = datetime.date.fromisoformat(study_today) - datetime.timedelta(days=21)
    recent_played = {
        sid
        for d, sids in rhist.items()
        if d < study_today and d >= cutoff_dt.isoformat()
        for sid in (sids or [])
    }
    unplayed_uchi = [
        st for st in SALON_STORIES
        if (str(st.get("id") or "").startswith("uchi") or st.get("tier") == "uchi_intellectual")
        and st["id"] not in recent_played
    ]

    covered_keys = set()
    covered_ja_blob = " ".join(str(st.get("ja_focus") or "") for st in unplayed_uchi[:12])
    for st in unplayed_uchi[:12]:
        for pid in (st.get("point_ids") or []):
            covered_keys.add(pid)
            covered_keys.add(_resolve_pk(pid))
    uncovered_last_night = [
        x for x in combined_last_night
        if x not in covered_keys and x not in covered_ja_blob
    ]
    print(
        f"[morning-prepare] {study_today} (phase={_phase_info.get('phase')}): unplayed_uchi={len(unplayed_uchi)}, "
        f"last_night_signals={combined_last_night[:10]}, uncovered={uncovered_last_night[:8]}"
    )

    existing_auto = []
    if AUTO_SALON_JSON.exists():
        try:
            existing_auto = json.loads(AUTO_SALON_JSON.read_text(encoding="utf-8"))
        except Exception:
            existing_auto = []
    existing_ids = {st["id"] for st in SALON_STORIES} | {st.get("id") for st in existing_auto if isinstance(st, dict)}
    existing_titles = {str(st.get("title") or "") for st in SALON_STORIES} | {
        str(st.get("title") or "") for st in existing_auto if isinstance(st, dict)
    }

    imm = tutor_prefs.immersion_profile(day=study_today)
    ja_pct = int(round(float(imm.get("ja_ratio", 0.14)) * 100))
    headlines = fetch_live_nhk_news(max_items=6)
    exemplars = load_qq_corpus_exemplars(study_today, count=2)
    added_chapters = 0
    day_compact = study_today.replace("-", "")

    # Post-N3 (N2 Day 4+ -> 2027-12): Always guarantee a dedicated N2/N1 episode anchored to today's
    # exact `plan_n2_episode_pedagogy(radio_day)` (+1/+5/+14 spaced callbacks) instead of falling back to N3!
    is_post_n3 = _phase_info.get("phase") in ("n2_climb", "n1_sprint")
    has_curated_n2_today = bool(_n2_bundle and _n2_bundle.get("stories"))
    n2_ped = (_n2_bundle or {}).get("pedagogy") if isinstance(_n2_bundle, dict) else None
    n2_pids_today: list[str] = []
    n2_target_labels: list[str] = []
    if isinstance(n2_ped, dict):
        for _g in (list(n2_ped.get("primary_new_grammar") or []) + list(n2_ped.get("spaced_callbacks") or [])):
            if isinstance(_g, dict):
                if _g.get("id") and str(_g["id"]) not in n2_pids_today:
                    n2_pids_today.append(str(_g["id"]))
                if _g.get("point") and str(_g["point"]) not in n2_target_labels:
                    n2_target_labels.append(str(_g["point"]))

    # Priority A for Day 4+ N2 Salon: Pull pre-authored Gemini N2 《锵锵》 & World chapters from private workspace relay!
    if is_post_n3 and not has_curated_n2_today:
        relayed_salon = pull_relayed_n2_salon_from_ntfy(study_today)
        force_replace_today = os.environ.get("FORCE_RADIO_REGEN") == "1"
        pulled_valid: list[dict] = []
        for rst in relayed_salon:
            rcid = str(rst.get("id") or "").strip()
            if not rcid:
                continue
            is_today_rcid = rcid.startswith(f"n2_auto_{day_compact}_") or rcid.startswith(f"n2_world_auto_{day_compact}")
            if rcid in existing_ids and not (force_replace_today and is_today_rcid):
                continue
            rst["turns"] = _sanitize_generated_turns(rst.get("turns") or [])
            try:
                import n2_radio_listening_engine as _n2le
                if rst.get("n2_echo_beats"):
                    rst["n2_echo_beats"] = _n2le.sanitize_n2_echo_beats(rst.get("n2_echo_beats"))
                if rst.get("n2_quote_anchors"):
                    rst["n2_quote_anchors"] = _n2le.sanitize_n2_quote_anchors(rst.get("n2_quote_anchors"))
            except Exception:
                pass
            ok_st, diag_st = diagnose_generated_story(rst, require_light_explain=(ja_pct < 45), min_chars=650)
            if ok_st and not contains_pii(json.dumps(rst, ensure_ascii=False)):
                if force_replace_today and is_today_rcid:
                    existing_auto = [x for x in existing_auto if not (isinstance(x, dict) and str(x.get("id") or "") == rcid)]
                pulled_valid.append(rst)
                existing_ids.add(rcid)
                existing_titles.add(str(rst.get("title") or ""))
                added_chapters += 1
            else:
                print(f"[morning-prepare] Skipped relayed salon {rcid}: {diag_st}")
        if pulled_valid:
            # Prepend in original authored order so Part 1 always precedes Part 2!
            existing_auto = pulled_valid + existing_auto
            print(f"[morning-prepare] Pulled +{len(pulled_valid)} validated Day 4+ N2 Salon chapters from private cloud relay!")

    if is_post_n3 and not has_curated_n2_today:
        today_n2_auto_ids = [sid for sid in existing_ids if str(sid).startswith(f"n2_auto_{day_compact}_")]
        if len(today_n2_auto_ids) < 2:
            catalog_topics = _load_unused_public_memory_topics(existing_ids | recent_played, existing_titles)
            # Prioritize high-drama human stories & Cross-Border Japan mirror topics during N2/N1!
            catalog_topics.sort(key=lambda x: 0 if x[0] == "跨国镜像" else 1)
            topic_themes = catalog_topics[:1] if catalog_topics else [
                ("昭和奇案", "真实发生在日本社会与商界、极具戏剧张力与人性反差的传奇档案", n2_target_labels[:2]),
            ]
            newly_built = []
            for idx_t in range(2):
                base_label, base_desc, base_targets = topic_themes[0]
                part_no = idx_t + 1
                part_tag = "上半场：人物登场、荒诞细节与时代现场" if part_no == 1 else "下半场：高潮反转、真实原话与人性余波"
                cid = f"n2_auto_{day_compact}_{idx_t + 1}"
                if cid in existing_ids:
                    continue
                target_slice = (n2_target_labels + base_targets)[:4]
                st_obj = _author_trio_chapter(
                    cid=cid,
                    tab_label=base_label,
                    theme_desc=f"{base_desc}（{part_tag}）",
                    target_items=target_slice,
                    ja_pct=ja_pct,
                    headlines=headlines,
                    exemplars=exemplars,
                    seed_key=f"n2:{study_today}:{idx_t}",
                    pair_part=part_no,
                    imm_profile=imm,
                    n2_pedagogy=n2_ped,
                    explicit_point_ids=n2_pids_today[:4] or None,
                )
                if st_obj:
                    newly_built.append(st_obj)
                    existing_ids.add(cid)
                    added_chapters += 1
            if newly_built:
                existing_auto = newly_built + existing_auto
        w_n2_cid = f"n2_world_auto_{day_compact}"
        if w_n2_cid not in existing_ids:
            w_topics = _load_unused_world_topics(existing_ids | recent_played, existing_titles)
            if w_topics:
                w_tab, w_desc, w_targets = w_topics[0]
                w_obj = _author_world_finale_chapter(
                    cid=w_n2_cid,
                    tab_label=w_tab,
                    theme_desc=w_desc,
                    target_items=(n2_target_labels + w_targets)[:4],
                    ja_pct=ja_pct,
                    exemplars=exemplars,
                    seed_key=f"n2_world:{study_today}",
                    imm_profile=imm,
                    n2_pedagogy=n2_ped,
                    explicit_point_ids=n2_pids_today[:4] or None,
                )
                if w_obj:
                    existing_auto = [w_obj] + existing_auto
                    existing_ids.add(w_n2_cid)
                    added_chapters += 1
    elif len(unplayed_uchi) < 5:
        # Pre-N3 sprint fallback if curated Uchi volumes ever run low (< 5 scenes)
        needed_n = max(0, 4 - len(unplayed_uchi))
        catalog_topics = _load_unused_public_memory_topics(existing_ids | recent_played, existing_titles)
        topic_themes = catalog_topics[:2] if catalog_topics else [
            ("时代拐点", "1964年东京奥运会与东海道新干线通车改变全日本生活节奏的真实国民记忆", ["〜につれて", "〜ばかりだ"]),
            ("商业传奇", "1979年索尼盛田昭夫力排众议推出Walkman随身听改写世界音乐史的真实内幕", ["〜にもかかわらず", "〜ことにする"]),
        ]
        newly_built = []
        for idx_t in range(min(needed_n, len(topic_themes) * 2)):
            base_label, base_desc, base_targets = topic_themes[(idx_t // 2) % len(topic_themes)]
            part_no = (idx_t % 2) + 1
            part_tag = "上半场真实历史铺陈与悬念" if part_no == 1 else "下半场关键转折与今天日本社会的余波"
            cid = f"uchi_auto_{day_compact}_{idx_t + 1}"
            if cid in existing_ids:
                continue
            target_slice = (base_targets + combined_last_night[idx_t * 2 : idx_t * 2 + 2])[:3] or combined_last_night[:3]
            st_obj = _author_trio_chapter(
                cid=cid,
                tab_label=base_label,
                theme_desc=f"{base_desc}（{part_tag}）",
                target_items=target_slice,
                ja_pct=ja_pct,
                headlines=headlines,
                exemplars=exemplars,
                seed_key=f"{study_today}:{idx_t}",
                pair_part=part_no,
                imm_profile=imm,
            )
            if st_obj:
                newly_built.append(st_obj)
                existing_ids.add(cid)
                added_chapters += 1
        if newly_built:
            existing_auto = newly_built + existing_auto

    unplayed_world = [
        st for st in SALON_STORIES
        if (st.get("is_world_finale") or st.get("tier") == "world_from_japan")
        and st["id"] not in recent_played
    ]
    if not is_post_n3 and len(unplayed_world) < 1:
        w_topics = _load_unused_world_topics(existing_ids | recent_played, existing_titles)
        if w_topics:
            w_tab, w_desc, w_targets = w_topics[0]
            w_cid = f"world_auto_{day_compact}"
            if w_cid not in existing_ids:
                w_obj = _author_world_finale_chapter(
                    cid=w_cid,
                    tab_label=w_tab,
                    theme_desc=w_desc,
                    target_items=(w_targets + combined_last_night[:2])[:4],
                    ja_pct=ja_pct,
                    exemplars=exemplars,
                    seed_key=f"world:{study_today}",
                    imm_profile=imm,
                )
                if w_obj:
                    existing_auto = [w_obj] + existing_auto
                    existing_ids.add(w_cid)
                    added_chapters += 1

    if added_chapters > 0:
        AUTO_SALON_JSON.parent.mkdir(parents=True, exist_ok=True)
        AUTO_SALON_JSON.write_text(json.dumps(existing_auto, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[morning-prepare] Auto-authored/relayed {added_chapters} validated Salon chapters into {AUTO_SALON_JSON.name}")

    # 2. Permanent Proactive Variant Runway Replenishment (>= 2 unseen cards across N2 Grammar/Listening/Reading/JpDeep & N3 Bridge!)
    # Priority A: Pull pre-authored Gemini assets from private Variant Runway Factory ntfy relay (zero extra secrets in public repo)
    by_base: dict[str, list[str]] = {}
    existing_card_ids: set[str] = set()
    existing_ja_sigs: set[str] = set()

    def _norm_sig(s: str) -> str:
        return re.sub(r"[\s　。、，,.！？!?「」『』（）()]+", "", str(s or ""))

    for vc in VARIANT_CARDS:
        vid = str(vc.get("id") or "")
        existing_card_ids.add(vid)
        by_base.setdefault(str(vc.get("variant_of") or ""), []).append(vid)
        for _fld in ("prompt", "full_ja"):
            _sv = _norm_sig(vc.get(_fld) or "")
            if _sv:
                existing_ja_sigs.add(_sv)

    prim_map: dict[str, dict] = {}
    if isinstance(TUTOR_ITEMS, dict):
        for k, v in TUTOR_ITEMS.items():
            existing_card_ids.add(k)
            prim_map[k] = {
                "id": k,
                "subject": v.get("subject", "文法"),
                "point_key": v.get("point_key", k),
                "prompt": v.get("prompt_display", ""),
                "full_ja": v.get("full_ja", ""),
                "choices": v.get("choices", []),
                "answer": v.get("answer", ""),
            }
            for _fld in ("prompt_display", "full_ja"):
                _sv = _norm_sig(v.get(_fld) or "")
                if _sv:
                    existing_ja_sigs.add(_sv)
    for ep in EXTRA_PRIMARY_CARDS:
        eid = str(ep.get("id") or "")
        existing_card_ids.add(eid)
        prim_map[eid] = ep
        for _fld in ("prompt", "full_ja"):
            _sv = _norm_sig(ep.get(_fld) or "")
            if _sv:
                existing_ja_sigs.add(_sv)

    auto_vars: list[dict] = []
    if AUTO_VARIANTS_JSON.exists():
        try:
            auto_vars = json.loads(AUTO_VARIANTS_JSON.read_text(encoding="utf-8"))
        except Exception:
            auto_vars = []
    for _av in auto_vars:
        if isinstance(_av, dict) and _av.get("id"):
            existing_card_ids.add(str(_av["id"]))
            by_base.setdefault(str(_av.get("variant_of") or ""), []).append(str(_av["id"]))

    # Load existing N2 card IDs & valid N2 grammar IDs for N2 relay validation
    existing_n2_ids: set[str] = set()
    valid_n2_gids: set[str] = set()
    existing_n2_sigs: set[str] = set()
    try:
        from n2_prep.n2_curriculum_engine import build_n2_question_bank
        for _np in build_n2_question_bank():
            valid_n2_gids.add(str(_np["id"]))
            for _nc in [_np["primary"]] + list(_np.get("variants") or []):
                existing_n2_ids.add(str(_nc["id"]))
                for _fld in ("prompt", "full_ja"):
                    _sv = _norm_sig(_nc.get(_fld) or "")
                    if _sv:
                        existing_n2_sigs.add(_sv)
    except Exception:
        pass

    auto_n2_vars: list[dict] = []
    if AUTO_N2_VARIANTS_JSON.exists():
        try:
            auto_n2_vars = json.loads(AUTO_N2_VARIANTS_JSON.read_text(encoding="utf-8"))
        except Exception:
            auto_n2_vars = []
    for _nv in auto_n2_vars:
        if isinstance(_nv, dict) and _nv.get("id"):
            existing_n2_ids.add(str(_nv["id"]))

    relayed_n3, relayed_n2 = pull_relayed_variants_from_ntfy(study_today)
    pulled_n3 = 0
    for it in relayed_n3:
        v_of = str(it.get("variant_of") or "").strip()
        if v_of not in prim_map:
            continue
        psig = _norm_sig(it.get("prompt") or "")
        fsig = _norm_sig(it.get("full_ja") or "")
        if (psig and psig in existing_ja_sigs) or (fsig and fsig in existing_ja_sigs):
            continue
        if _validate_auto_variant(it, v_of, existing_card_ids):
            auto_vars.append(it)
            existing_card_ids.add(str(it["id"]))
            by_base.setdefault(v_of, []).append(str(it["id"]))
            if psig:
                existing_ja_sigs.add(psig)
            if fsig:
                existing_ja_sigs.add(fsig)
            pulled_n3 += 1
    if pulled_n3 > 0:
        AUTO_VARIANTS_JSON.parent.mkdir(parents=True, exist_ok=True)
        AUTO_VARIANTS_JSON.write_text(json.dumps(auto_vars, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[morning-prepare] Pulled +{pulled_n3} validated N3 (incl. Listening) variants from private cloud relay into {AUTO_VARIANTS_JSON.name}")

    pulled_n2 = 0
    for it in relayed_n2:
        psig = _norm_sig(it.get("prompt") or "")
        fsig = _norm_sig(it.get("full_ja") or "")
        if (psig and psig in existing_n2_sigs) or (fsig and fsig in existing_n2_sigs):
            continue
        if _validate_auto_n2_variant(it, existing_n2_ids, valid_n2_gids=valid_n2_gids or None):
            auto_n2_vars.append(it)
            existing_n2_ids.add(str(it["id"]))
            if psig:
                existing_n2_sigs.add(psig)
            if fsig:
                existing_n2_sigs.add(fsig)
            pulled_n2 += 1
    if pulled_n2 > 0:
        AUTO_N2_VARIANTS_JSON.parent.mkdir(parents=True, exist_ok=True)
        AUTO_N2_VARIANTS_JSON.write_text(json.dumps(auto_n2_vars, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[morning-prepare] Pulled +{pulled_n2} validated N2 variants from private cloud relay into {AUTO_N2_VARIANTS_JSON.name}")

    # Priority A2: Pull relayed N2 Long Listening (N2L), Kanji Reading Snipers (N2R), and Pure-Japanese Deep Talk scripts!
    relayed_assets = pull_relayed_n2_assets_from_ntfy(study_today)
    if relayed_assets.get("n2_listening"):
        try:
            from n2_prep.n2_listening_studio import get_all_n2_long_listening_bank
            exist_n2l_ids = {str(x["id"]) for x in get_all_n2_long_listening_bank()}
        except Exception:
            exist_n2l_ids = set()
        auto_n2l = json.loads(AUTO_N2_LISTENING_JSON.read_text(encoding="utf-8")) if AUTO_N2_LISTENING_JSON.exists() else []
        pulled_n2l = 0
        for lit in relayed_assets["n2_listening"]:
            if _validate_auto_n2_listening(lit, exist_n2l_ids):
                auto_n2l.append(lit)
                exist_n2l_ids.add(str(lit["id"]))
                pulled_n2l += 1
        if pulled_n2l > 0:
            AUTO_N2_LISTENING_JSON.parent.mkdir(parents=True, exist_ok=True)
            AUTO_N2_LISTENING_JSON.write_text(json.dumps(auto_n2l, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"[morning-prepare] Pulled +{pulled_n2l} validated N2 Long Listening dialogues into {AUTO_N2_LISTENING_JSON.name}")

    if relayed_assets.get("n2_reading"):
        try:
            from n2_prep.n2_listening_studio import get_all_n2_kanji_reading_bank
            _cur_rb = get_all_n2_kanji_reading_bank()
            exist_n2r_ids = {str(x["id"]) for x in _cur_rb}
            exist_n2r_words = {str(x["word"]) for x in _cur_rb}
        except Exception:
            exist_n2r_ids, exist_n2r_words = set(), set()
        auto_n2r = json.loads(AUTO_N2_READING_JSON.read_text(encoding="utf-8")) if AUTO_N2_READING_JSON.exists() else []
        pulled_n2r = 0
        for rit in relayed_assets["n2_reading"]:
            if _validate_auto_n2_reading(rit, exist_n2r_ids, exist_n2r_words):
                auto_n2r.append(rit)
                exist_n2r_ids.add(str(rit["id"]))
                exist_n2r_words.add(str(rit["word"]))
                pulled_n2r += 1
        if pulled_n2r > 0:
            AUTO_N2_READING_JSON.parent.mkdir(parents=True, exist_ok=True)
            AUTO_N2_READING_JSON.write_text(json.dumps(auto_n2r, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"[morning-prepare] Pulled +{pulled_n2r} validated N2 Kanji Reading snipers into {AUTO_N2_READING_JSON.name}")

    if relayed_assets.get("jpdeep_episodes"):
        try:
            from n2_prep.jp_deep_talk_studio import get_all_jp_deep_scripts
            exist_jp_ids = {str(x["id"]) for x in get_all_jp_deep_scripts()}
        except Exception:
            exist_jp_ids = set()
        auto_jp = json.loads(AUTO_JPDEEP_JSON.read_text(encoding="utf-8")) if AUTO_JPDEEP_JSON.exists() else []
        pulled_jp = 0
        for jep in relayed_assets["jpdeep_episodes"]:
            if _validate_auto_jpdeep_episode(jep, exist_jp_ids):
                auto_jp.append(jep)
                exist_jp_ids.add(str(jep["id"]))
                pulled_jp += 1
        if pulled_jp > 0:
            AUTO_JPDEEP_JSON.parent.mkdir(parents=True, exist_ok=True)
            AUTO_JPDEEP_JSON.write_text(json.dumps(auto_jp, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"[morning-prepare] Pulled +{pulled_jp} validated Pure-Japanese Deep Talk episodes into {AUTO_JPDEEP_JSON.name}")

    if relayed_assets.get("n2_vocab"):
        _protected_n2v = _get_protected_n2_vocab_exclusions()
        try:
            from n2_prep.n2_curriculum_engine import build_n2_vocab_cards
            exist_n2v_words = set(build_n2_vocab_cards().keys()) | _protected_n2v
        except Exception:
            exist_n2v_words = set(_protected_n2v)
        auto_n2v = json.loads(AUTO_N2_VOCAB_JSON.read_text(encoding="utf-8")) if AUTO_N2_VOCAB_JSON.exists() else []
        if not isinstance(auto_n2v, list):
            auto_n2v = []
        # Scrub any pre-existing entries that collide with hand-crafted N3 carryover cards or N2 grammar noise
        orig_auto_len = len(auto_n2v)
        auto_n2v = [
            exv for exv in auto_n2v
            if isinstance(exv, dict) and str(exv.get("word") or "").strip() not in _protected_n2v
        ]
        scrubbed_n2v = orig_auto_len - len(auto_n2v)
        for exv in auto_n2v:
            if isinstance(exv, dict) and exv.get("word"):
                exist_n2v_words.add(str(exv["word"]).strip())
        pulled_n2v = 0
        for vit in relayed_assets["n2_vocab"]:
            if _validate_auto_n2_vocab(vit, exist_n2v_words):
                auto_n2v.append(vit)
                exist_n2v_words.add(str(vit["word"]).strip())
                pulled_n2v += 1
        if pulled_n2v > 0 or scrubbed_n2v > 0:
            AUTO_N2_VOCAB_JSON.parent.mkdir(parents=True, exist_ok=True)
            AUTO_N2_VOCAB_JSON.write_text(json.dumps(auto_n2v, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"[morning-prepare] Pulled +{pulled_n2v} validated N2 3-track vocab cards (scrubbed {scrubbed_n2v} collisions) into {AUTO_N2_VOCAB_JSON.name}")

    # Priority B: Direct local LLM fallback (only during pre-N3 sprint when API key is configured locally)
    low_runway_bases = []
    if not is_post_n3:
        for bid, pinfo in prim_map.items():
            if str(pinfo.get("subject") or "") in ("聴解", "听力"):
                continue
            all_cids = [bid] + by_base.get(bid, [])
            if len([c for c in all_cids if c not in ever_seen]) < SAFETY_RUNWAY:
                low_runway_bases.append(pinfo)

    if low_runway_bases:
        print(f"[morning-prepare] Local fallback check: {len(low_runway_bases)} non-listening bases below runway {SAFETY_RUNWAY}; attempting direct LLM if key configured...")
        batch = low_runway_bases[:12]
        sys_v = (
            "你是 JLPT N3 命题专家。请为给定的每个考点编写 1 道全新日文例句真题标准四选一变式题（严禁与原句雷同）。\n"
            "要求：\n"
            "1. prompt 用（　　）挖空，choices 含 4 个自然且互斥的选项（严禁近义双正解），answer 必须在 choices 内，full_ja 为填入正确答案后的完整日文句，option_notes 必须为全部 4 个选项逐一给出简洁人话中文解释（绝不可漏写，严禁破折号）。\n"
            "2. 例句场景自然鲜活，兼顾真实成人视野（东京职场与敬语、科技产品、医学健康、美术馆与建筑、荞麦面与居酒屋、篮球与体能、制造与财经），并在干扰项里刻意打磨『形态接续、纯假名副词/拟态词微差、使役与授受视角』等最容易凭大意猜错的细节，绝不出低幼送分题。\n"
            "3. q_before 与 q_after 为挖空前后的纯日文朗读片段（若考汉字读音则只给 q_before 不泄露目标词读音）。\n"
            "4. exp_zh 为一段干脆利落的中文语音讲解：绝不重复朗读原日文句，也绝不用「这句是说……」复述整句翻译；"
            "第一句直接说人话切入本题核心逻辑与干扰项辨析（严禁机械开头「考语法」「考词汇」），"
            "里面穿插的日文必须 100% 写成纯假名且前后留空格（严禁汉字紧贴假名！），严禁破折号。\n"
            "输出 JSON：{\"items\": [{\"variant_of\": \"...\", \"subject\": \"...\", \"point_key\": \"...\", \"prompt\": \"...\", "
            "\"choices\": [\"...\", \"...\", \"...\", \"...\"], \"answer\": \"...\", \"full_ja\": \"...\", \"zh_meaning\": \"...\", "
            "\"why_line\": \"...\", \"core_rule\": \"...\", \"option_notes\": {\"选项1\": \"...\", \"选项2\": \"...\", \"选项3\": \"...\", \"选项4\": \"...\"}, "
            "\"q_before\": \"...\", \"q_after\": \"...\", \"exp_zh\": \"...\"}]}"
        )
        conf_map = {}
        try:
            _st_conf = json.loads((BASE_DIR / "n3_live_state.json").read_text(encoding="utf-8"))
            conf_map = _st_conf.get("confusion_pairs") or {}
        except Exception:
            conf_map = {}
        batch_enriched = []
        for p_it in batch:
            row = dict(p_it)
            c_info = conf_map.get(str(row.get("point_key") or ""))
            if isinstance(c_info, dict) and c_info.get("top_wrong"):
                row["learner_frequent_wrong_choice"] = c_info["top_wrong"]
            batch_enriched.append(row)
        raw_v = _call_chat_llm(sys_v, json.dumps({"points": batch_enriched}, ensure_ascii=False))
        if raw_v:
            try:
                items = (json.loads(raw_v).get("items") or [])
                added_v = 0
                seq_v = 1
                for it in items:
                    v_of = str(it.get("variant_of") or "").strip()
                    if v_of not in prim_map:
                        continue
                    cid = f"VARA-{study_today.replace('-', '')}-{seq_v:02d}"
                    while cid in existing_card_ids:
                        seq_v += 1
                        cid = f"VARA-{study_today.replace('-', '')}-{seq_v:02d}"
                    it["id"] = cid
                    if _validate_auto_variant(it, v_of, existing_card_ids):
                        auto_vars.append(it)
                        existing_card_ids.add(cid)
                        seq_v += 1
                        added_v += 1
                if added_v > 0:
                    AUTO_VARIANTS_JSON.parent.mkdir(parents=True, exist_ok=True)
                    AUTO_VARIANTS_JSON.write_text(json.dumps(auto_vars, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                    print(f"[morning-prepare] Auto-authored {added_v} unseen variant cards into {AUTO_VARIANTS_JSON.name}")
            except Exception as e:
                print(f"[info] Auto-variant parse skipped: {e}")

    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("night-summary", "morning-prepare"), required=True)
    args = ap.parse_args()
    if args.mode == "night-summary":
        return run_night_summary()
    return run_morning_prepare()


if __name__ == "__main__":
    sys.exit(main())
