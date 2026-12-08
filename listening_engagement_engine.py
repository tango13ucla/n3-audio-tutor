#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multi-Channel Listening Depth & Editorial Encore Engine (Zero-PII).

Tracks true listening & practice engagement across every learning channel:
  - 《锵锵三人行》 per-chapter depth: `deep` (认真听), `skimmed` (略听/快进),
    `skipped` (主动跳过), `unheard` (没听到 / 时间不够未播到).
  - 日语短片 (`jpv`), 纯日深聊 (`jpdeep`), 语法微课 (`gpod`), 睡前故事 (`sleep`).
  - Retroactively infers chapter-level listening depth for historical days that only
    recorded `radioMaxSec` / `radioDone`, while preferring exact client telemetry (`rc` / `ENG:`).
  - Scores high-craft evergreen chapters that were `unheard` or `skimmed` and builds
    an editorial Encore Queue (`encore_queue`) so great missed stories naturally return
    into future 《锵锵三人行》 episodes (at most 1 encore arc per episode, never daily news,
    never deliberately skipped topics, never nagging a story more than once).

100% Zero-PII public study module. Zero em dashes.
"""
from __future__ import annotations

import datetime
import json
import os
import pathlib
import re
from collections import Counter, defaultdict
from typing import Any
from zoneinfo import ZoneInfo

BASE_DIR = pathlib.Path(__file__).resolve().parent
AUDIO_DIR = BASE_DIR / "audio"
LEDGER_PATH = AUDIO_DIR / "listening_engagement_ledger.json"
RADIO_HISTORY_PATH = AUDIO_DIR / "radio_history.json"
RADIO_META_PATH = AUDIO_DIR / "daily_radio_meta.json"
SNAPSHOT_PATH = BASE_DIR / "cloud_state_snapshot.json"
LOG_PATH = BASE_DIR / "practice_log.jsonl"
AUTO_SALON_PATH = BASE_DIR / "auto_salon_stories.json"
PT_TZ = ZoneInfo("America/Los_Angeles")

# Engagement status codes shared between browser JS (`rc` / `me`) and Python engine:
#   0 = unheard (没听到)
#   1 = skipped (主动跳过)
#   2 = skimmed (略听/快进)
#   3 = deep    (认真听)
CODE_TO_STATUS = {0: "unheard", 1: "skipped", 2: "skimmed", 3: "deep"}
STATUS_TO_CODE = {v: k for k, v in CODE_TO_STATUS.items()}
STATUS_LABEL_ZH = {
    "deep": "认真听",
    "skimmed": "略听",
    "skipped": "主动跳过",
    "unheard": "没听到",
}


def _clean_cn(text: str) -> str:
    return str(text or "").replace("——", "，").replace("—", "，").strip()


def _load_json(path: pathlib.Path, default: Any) -> Any:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return default


def parse_rc_string(rc_str: str) -> list[dict[str, int]]:
    """Parse compact browser chapter telemetry string `code:pct:sec:rep:skp:spd10,...`."""
    out: list[dict[str, int]] = []
    if not isinstance(rc_str, str) or not rc_str.strip():
        return out
    for raw in rc_str.split(","):
        parts = (raw.strip().split(":") + ["0"] * 6)[:6]
        try:
            code = max(0, min(3, int(parts[0] or 0)))
            pct = max(0, min(100, int(parts[1] or 0)))
            sec = max(0, int(parts[2] or 0))
            rep = max(0, int(parts[3] or 0))
            skp = max(0, int(parts[4] or 0))
            spd10 = max(5, min(30, int(parts[5] or 10))) if parts[5] else 10
        except Exception:
            code, pct, sec, rep, skp, spd10 = 0, 0, 0, 0, 0, 10
        out.append({"code": code, "pct": pct, "sec": sec, "rep": rep, "skp": skp, "spd10": spd10})
    return out


def encode_rc_list(entries: list[dict[str, int]]) -> str:
    parts = []
    for e in entries:
        parts.append(
            f"{int(e.get('code', 0))}:{int(e.get('pct', 0))}:{int(e.get('sec', 0))}:"
            f"{int(e.get('rep', 0))}:{int(e.get('skp', 0))}:{int(e.get('spd10', 10))}"
        )
    return ",".join(parts)


def _rank_code(code: int) -> int:
    # Monotonic CRDT order: unheard(0) < skipped(1) < skimmed(2) < deep(3)
    return {0: 0, 1: 1, 2: 2, 3: 3}.get(int(code or 0), 0)


def merge_rc_strings(rc_a: str, rc_b: str) -> str:
    """Monotonic CRDT merge for compact per-chapter engagement strings."""
    a = parse_rc_string(rc_a)
    b = parse_rc_string(rc_b)
    n = max(len(a), len(b))
    if n == 0:
        return ""
    merged: list[dict[str, int]] = []
    for i in range(n):
        ea = a[i] if i < len(a) else {"code": 0, "pct": 0, "sec": 0, "rep": 0, "skp": 0, "spd10": 10}
        eb = b[i] if i < len(b) else {"code": 0, "pct": 0, "sec": 0, "rep": 0, "skp": 0, "spd10": 10}
        win_code = ea["code"] if _rank_code(ea["code"]) >= _rank_code(eb["code"]) else eb["code"]
        win_spd = ea["spd10"] if ea["sec"] >= eb["sec"] else eb["spd10"]
        merged.append({
            "code": win_code,
            "pct": max(ea["pct"], eb["pct"]),
            "sec": max(ea["sec"], eb["sec"]),
            "rep": max(ea["rep"], eb["rep"]),
            "skp": max(ea["skp"], eb["skp"]),
            "spd10": win_spd or 10,
        })
    return encode_rc_list(merged)


def merge_me_dicts(me_a: dict | None, me_b: dict | None) -> dict:
    """Monotonic CRDT merge for multi-channel engagement map `me` (v/d/g/s)."""
    a = me_a if isinstance(me_a, dict) else {}
    b = me_b if isinstance(me_b, dict) else {}
    out: dict[str, Any] = {}
    for key in ("v", "s"):
        va = a.get(key) if isinstance(a.get(key), list) else None
        vb = b.get(key) if isinstance(b.get(key), list) else None
        if va or vb:
            pa = [int(x or 0) for x in ((va or [0, 0, 0]) + [0, 0, 0])[:3]]
            pb = [int(x or 0) for x in ((vb or [0, 0, 0]) + [0, 0, 0])[:3]]
            out[key] = [
                pa[0] if _rank_code(pa[0]) >= _rank_code(pb[0]) else pb[0],
                max(pa[1], pb[1]),
                max(pa[2], pb[2]),
            ]
    # jpdeep: [ep_id, code, pct, sec]
    da = a.get("d") if isinstance(a.get("d"), list) and len(a.get("d")) >= 4 else None
    db = b.get("d") if isinstance(b.get("d"), list) and len(b.get("d")) >= 4 else None
    if da and db:
        if str(da[0]) == str(db[0]):
            c_win = int(da[1] or 0) if _rank_code(int(da[1] or 0)) >= _rank_code(int(db[1] or 0)) else int(db[1] or 0)
            out["d"] = [str(da[0]), c_win, max(int(da[2] or 0), int(db[2] or 0)), max(int(da[3] or 0), int(db[3] or 0))]
        else:
            out["d"] = db if int(db[3] or 0) >= int(da[3] or 0) else da
    elif da or db:
        src = da or db
        out["d"] = [str(src[0]), int(src[1] or 0), int(src[2] or 0), int(src[3] or 0)]
    # gpod: [heard_cnt, deep_cnt]
    ga = a.get("g") if isinstance(a.get("g"), list) and len(a.get("g")) >= 2 else None
    gb = b.get("g") if isinstance(b.get("g"), list) and len(b.get("g")) >= 2 else None
    if ga or gb:
        pa = [int(x or 0) for x in ((ga or [0, 0]) + [0, 0])[:2]]
        pb = [int(x or 0) for x in ((gb or [0, 0]) + [0, 0])[:2]]
        out["g"] = [max(pa[0], pb[0]), max(pa[1], pb[1])]
    return out


def classify_chapter(cov_pct: int, listened_sec: int, replays: int, skips: int, avg_speed: float, jumped_over: bool = False) -> str:
    """Canonical 4-state engagement classifier (matches client-side JS thresholds)."""
    if (cov_pct >= 72 and (avg_speed <= 1.35 or replays >= 1)) or (cov_pct >= 60 and replays >= 2):
        return "deep"
    if (skips >= 1 or jumped_over) and listened_sec < 25 and cov_pct < 15:
        return "skipped"
    if cov_pct >= 15 or listened_sec >= 25:
        return "skimmed"
    return "unheard"


def _estimate_story_seconds(story: dict) -> float:
    turns = story.get("turns") or []
    chars = sum(len(str(t[1])) for t in turns if isinstance(t, (list, tuple)) and len(t) >= 2)
    return max(90.0, chars / 4.2 + len(turns) * 0.45)


def _is_news_story(sid: str, story: dict | None = None) -> bool:
    s = str(sid or "")
    if s.startswith("live_nhk_news_") or "_s1_news" in s or "news_fallback" in s:
        return True
    if story and (story.get("is_news_slot") or str(story.get("short_tab") or "") in ("今日新闻", "今日时局")):
        return True
    return False


def _is_world_story(sid: str, story: dict | None = None) -> bool:
    s = str(sid or "")
    if "_world_" in s or s.startswith(("live_world_finale_", "world_auto_", "n2_world_auto_")):
        return True
    if story and (story.get("is_world_finale") or story.get("tier") == "world_from_japan"):
        return True
    return False


def _pair_group_of(sid: str, story: dict | None = None) -> tuple[str, int]:
    """Return (pair_group_id, part_no 1|2|0) for cohesive 2-part 《锵锵》 arcs."""
    s = str(sid or "")
    m = re.match(r"^(n2_v\d+_s[23])([ab])$", s)
    if m:
        return m.group(1), (1 if m.group(2) == "a" else 2)
    m2 = re.match(r"^(uchi\d+_s[23])([ab])_", s)
    if m2:
        return m2.group(1), (1 if m2.group(2) == "a" else 2)
    m3 = re.match(r"^(n2_auto_\d{8}_)([1-4])$", s)
    if m3:
        n = int(m3.group(2))
        grp = f"{m3.group(1)}{'pair1' if n <= 2 else 'pair2'}"
        return grp, (1 if n in (1, 3) else 2)
    pp = int((story or {}).get("pair_part") or 0)
    if pp in (1, 2):
        base = re.sub(r"_part[12]$", "", s)
        return base, pp
    return "", 0


def _score_story_quality(sid: str, story: dict | None) -> int:
    """Intrinsic editorial craft score (0-100) for deciding whether a missed story deserves an Encore."""
    if not story:
        return 40
    if _is_news_story(sid, story):
        return 10
    score = 50
    tier = str(story.get("tier") or "")
    if sid.startswith("n2_v"):
        score += 36
    elif tier == "uchi_intellectual" or sid.startswith("uchi"):
        score += 28
    elif _is_world_story(sid, story):
        score += 26
    elif sid.startswith("n2_auto_"):
        score += 24
    else:
        score += 12

    turns = story.get("turns") or []
    chars = sum(len(str(t[1])) for t in turns if isinstance(t, (list, tuple)) and len(t) >= 2)
    if len(turns) >= 18 or chars >= 1500:
        score += 12
    elif len(turns) >= 11 or chars >= 950:
        score += 7

    tags = " ".join(str(x) for x in (story.get("tags") or []))
    if any(k in tags for k in ("跨国镜像", "真实日本公共记忆", "日本看世界", "N2")):
        score += 6
    if story.get("ja_focus"):
        score += 4
    return min(100, score)


def load_story_catalog() -> dict[str, dict]:
    """Load all authored & auto-generated 《锵锵》 stories indexed by story_id."""
    cat: dict[str, dict] = {}
    try:
        from radio_dialogue_bank import SALON_STORIES
        for st in SALON_STORIES:
            if isinstance(st, dict) and st.get("id"):
                cat[str(st["id"])] = st
    except Exception:
        pass
    try:
        from n2_prep.n2_radio_vol1_preview import SALON_STORIES_N2_VOL1
        for st in SALON_STORIES_N2_VOL1:
            if isinstance(st, dict) and st.get("id"):
                cat[str(st["id"])] = st
    except Exception:
        pass
    try:
        from n2_prep.n2_radio_vol2_chengdu_special import SALON_STORIES_N2_VOL2_CHENGDU
        for st in SALON_STORIES_N2_VOL2_CHENGDU:
            if isinstance(st, dict) and st.get("id"):
                cat[str(st["id"])] = st
    except Exception:
        pass
    try:
        from n2_prep.n2_radio_vol2_3 import SALON_STORIES_N2_VOL2, SALON_STORIES_N2_VOL3
        for st in list(SALON_STORIES_N2_VOL2) + list(SALON_STORIES_N2_VOL3):
            if isinstance(st, dict) and st.get("id"):
                cat[str(st["id"])] = st
    except Exception:
        pass
    auto_list = _load_json(AUTO_SALON_PATH, [])
    if isinstance(auto_list, list):
        for st in auto_list:
            if isinstance(st, dict) and st.get("id"):
                cat[str(st["id"])] = st
    return cat


def _parse_eng_and_fb_logs() -> tuple[dict[str, list[dict]], dict[str, str], dict[str, list[dict]]]:
    """Read ENG: and RADIO_FB: events from practice_log.jsonl."""
    eng_by_story: dict[str, list[dict]] = defaultdict(list)
    fb_by_date: dict[str, str] = {}
    media_eng_by_date: dict[str, list[dict]] = defaultdict(list)
    if not LOG_PATH.exists():
        return eng_by_story, fb_by_date, media_eng_by_date
    for raw in LOG_PATH.read_text(encoding="utf-8").splitlines():
        raw = raw.strip()
        if not raw:
            continue
        try:
            ev = json.loads(raw)
        except Exception:
            continue
        cid = str(ev.get("id") or "").strip()
        pt = str(ev.get("point") or "").strip()
        choice = str(ev.get("choice") or "").strip()
        ts = str(ev.get("ts") or "").strip()
        sday = ""
        if ts.startswith("202"):
            try:
                dt_utc = datetime.datetime.fromisoformat(ts.replace("Z", "+00:00"))
                sday = (dt_utc.astimezone(PT_TZ) - datetime.timedelta(hours=4)).strftime("%Y-%m-%d")
            except Exception:
                sday = ts[:10]
        if cid.startswith("RADIO_FB:"):
            d_raw = cid.split(":", 1)[1][:8]
            d_iso = f"{d_raw[:4]}-{d_raw[4:6]}-{d_raw[6:8]}" if len(d_raw) == 8 and d_raw.isdigit() else sday
            if d_iso:
                fb_by_date[d_iso] = pt
        elif cid.startswith("ENG:RADIO:"):
            sid = cid[len("ENG:RADIO:"):].strip()
            if sid:
                eng_by_story[sid].append({"date": sday, "choice": choice, "point": pt, "ts": ts})
        elif cid.startswith("ENG:"):
            if sday:
                media_eng_by_date[sday].append({"id": cid, "point": pt, "choice": choice, "ts": ts})
    return eng_by_story, fb_by_date, media_eng_by_date


def _story_ids_from_meta(meta: dict, fallback_ids: list[str]) -> list[tuple[str, float, float]]:
    """Map episode chapters -> (story_id, start_sec, end_sec)."""
    segs = meta.get("segments") or []
    chaps = meta.get("chapters") or []
    dur = float(meta.get("duration_sec") or 0)
    out: list[tuple[str, float, float]] = []
    if segs:
        for idx, sg in enumerate(segs):
            sid = str(sg.get("story_id") or "").strip()
            if not sid and idx < len(chaps):
                sid = str((chaps[idx] or {}).get("story_id") or "").strip()
            if not sid and idx < len(fallback_ids):
                sid = str(fallback_ids[idx] or "").strip()
            s0 = float(sg.get("start") or 0.0)
            s1 = float(sg.get("end") or (dur if idx + 1 == len(segs) else s0 + 240.0))
            if sid:
                out.append((sid, s0, max(s0 + 15.0, s1)))
        return out
    return []


def rebuild_engagement_ledger(
    today_str: str | None = None,
    persist: bool = True,
    snapshot_override: dict | None = None,
    history_override: dict | None = None,
) -> dict[str, Any]:
    """Recompute complete multi-channel listening engagement ledger & Encore Queue."""
    now_pt = datetime.datetime.now(PT_TZ)
    if not today_str:
        today_str = (now_pt - datetime.timedelta(hours=4)).strftime("%Y-%m-%d")

    prev_ledger = _load_json(LEDGER_PATH, {})
    prev_stories = prev_ledger.get("stories") if isinstance(prev_ledger.get("stories"), dict) else {}

    catalog = load_story_catalog()
    rhist_obj = history_override if history_override is not None else _load_json(RADIO_HISTORY_PATH, {})
    recent_days = rhist_obj.get("recent_days") if isinstance(rhist_obj, dict) else {}
    if not isinstance(recent_days, dict):
        recent_days = {}

    snap = snapshot_override if snapshot_override is not None else _load_json(SNAPSHOT_PATH, {})
    snap_dates = snap.get("dates") if isinstance(snap, dict) else {}
    if not isinstance(snap_dates, dict):
        snap_dates = {}

    cur_meta = _load_json(RADIO_META_PATH, {})
    meta_date = str(cur_meta.get("date") or "")

    eng_logs_by_story, fb_by_date, media_logs_by_date = _parse_eng_and_fb_logs()

    # Track encore history from auto stories (`encore_of`) + previous ledger
    encore_dates_by_sid: dict[str, list[str]] = defaultdict(list)
    for sid, prev_rec in prev_stories.items():
        if isinstance(prev_rec, dict):
            for ed in prev_rec.get("encore_dates") or []:
                if ed and ed not in encore_dates_by_sid[sid]:
                    encore_dates_by_sid[sid].append(str(ed))
    for sid, st in catalog.items():
        if isinstance(st, dict) and st.get("encore_of"):
            e_date = ""
            m_d = re.search(r"(\d{8})", sid)
            if m_d:
                dd = m_d.group(1)
                e_date = f"{dd[:4]}-{dd[4:6]}-{dd[6:8]}"
            targets = st["encore_of"] if isinstance(st["encore_of"], list) else [st["encore_of"]]
            for tgt in targets:
                tsid = str(tgt or "").strip()
                if tsid and e_date and e_date not in encore_dates_by_sid[tsid]:
                    encore_dates_by_sid[tsid].append(e_date)

    stories_out: dict[str, dict[str, Any]] = {}
    daily_channels: dict[str, dict[str, Any]] = {}

    all_radio_dates = sorted(set(recent_days.keys()) | set(snap_dates.keys()))
    for d in all_radio_dates:
        sids = [str(x) for x in (recent_days.get(d) or []) if x]
        day_snap = snap_dates.get(d) if isinstance(snap_dates.get(d), dict) else {}
        rc_list = parse_rc_string(str(day_snap.get("radioChapEng") or ""))
        me_obj = day_snap.get("mediaEng") if isinstance(day_snap.get("mediaEng"), dict) else {}
        max_sec = int(day_snap.get("radioMaxSec") or 0)
        radio_done = int(day_snap.get("radioDone") or 0)
        rv_arr = day_snap.get("radioReview") if isinstance(day_snap.get("radioReview"), list) else []
        rv_done = bool(rv_arr and rv_arr[0])

        # Build chapter bounds for date d
        bounds: list[tuple[str, float, float]] = []
        if d == meta_date and cur_meta:
            bounds = _story_ids_from_meta(cur_meta, sids)
        if not bounds and sids:
            cursor_s = 12.0
            for sid in sids:
                dur_est = _estimate_story_seconds(catalog.get(sid) or {})
                bounds.append((sid, cursor_s, cursor_s + dur_est))
                cursor_s += dur_est + 6.0

        ep_est_dur = bounds[-1][2] if bounds else 2100.0
        day_counts = Counter()
        day_real_sec = 0

        # Detect if user listened deeply to any later chapter on exact telemetry (for skipped detection)
        deep_indices = {i for i, e in enumerate(rc_list) if e["code"] == 3}
        max_deep_idx = max(deep_indices) if deep_indices else -1

        for idx, (sid, s0, s1) in enumerate(bounds):
            st_obj = catalog.get(sid) or {}
            chap_dur = max(20.0, s1 - s0)
            p_grp, p_part = _pair_group_of(sid, st_obj)
            is_news = _is_news_story(sid, st_obj)
            is_world = _is_world_story(sid, st_obj)

            # Determine engagement on THIS airing date
            # Whenever exact per-chapter `rc_list` telemetry exists for the day, trust it for ALL chapters
            # (including 0 = truly unheard!) instead of letting a scrubbed `radioMaxSec` falsely mark unheard chapters deep!
            if rc_list and idx < len(rc_list):
                e = rc_list[idx]
                avg_spd = round(e["spd10"] / 10.0, 2)
                jumped_over = (e["skp"] >= 1) and (idx < max_deep_idx)
                status = classify_chapter(e["pct"], e["sec"], e["rep"], e["skp"], avg_spd, jumped_over=jumped_over)
                if e["code"] == 1:
                    status = "skipped"
                cov_pct = e["pct"]
                listened_sec = e["sec"]
                replays = e["rep"]
                skips = e["skp"]
                src = "exact"
            else:
                # Backward-compatible inference from historical radioMaxSec / radioDone
                replays = 0
                skips = 0
                avg_spd = 1.0
                if radio_done > 0 or (max_sec > 0 and max_sec >= ep_est_dur * 0.88):
                    status = "deep"
                    cov_pct = 95
                    listened_sec = int(chap_dur * 0.95)
                    src = "inferred"
                elif max_sec <= 15:
                    status = "unheard"
                    cov_pct = 0
                    listened_sec = 0
                    src = "unheard"
                else:
                    if max_sec >= s1 - 15.0:
                        status = "deep" if (rv_done or max_sec >= s1) else "deep"
                        cov_pct = 90
                        listened_sec = int(chap_dur * 0.9)
                        src = "inferred"
                    elif max_sec > s0 + 25.0:
                        frac = max(0.0, min(1.0, (max_sec - s0) / chap_dur))
                        cov_pct = int(round(frac * 100))
                        listened_sec = int(max_sec - s0)
                        status = "deep" if cov_pct >= 75 else ("skimmed" if cov_pct >= 15 else "unheard")
                        src = "inferred"
                    else:
                        status = "unheard"
                        cov_pct = 0
                        listened_sec = 0
                        src = "inferred"

            # Apply any direct ENG:RADIO: log milestones for this story
            for ev in eng_logs_by_story.get(sid) or []:
                ch_txt = str(ev.get("choice") or "")
                if "认真听" in ch_txt:
                    status = "deep"
                    cov_pct = max(cov_pct, 80)
                    src = "exact"
                elif "略听" in ch_txt and status == "unheard":
                    status = "skimmed"
                    cov_pct = max(cov_pct, 30)
                    src = "exact"
                elif "跳过" in ch_txt and status == "unheard":
                    status = "skipped"
                    src = "exact"

            day_counts[status] += 1
            day_real_sec += listened_sec

            cur = stories_out.get(sid)
            if cur is None:
                cur = {
                    "story_id": sid,
                    "title": _clean_cn(st_obj.get("title") or sid),
                    "short_tab": _clean_cn(st_obj.get("short_tab") or ""),
                    "tier": str(st_obj.get("tier") or ""),
                    "quality_score": _score_story_quality(sid, st_obj),
                    "pair_group": p_grp,
                    "pair_part": p_part,
                    "is_news": is_news,
                    "is_world": is_world,
                    "est_sec": int(round(chap_dur)),
                    "aired_dates": [],
                    "encore_dates": list(encore_dates_by_sid.get(sid) or []),
                    "status": "unheard",
                    "best_cov_pct": 0,
                    "listened_sec": 0,
                    "replays": 0,
                    "skips": 0,
                    "avg_speed": 1.0,
                    "telemetry_source": "unheard",
                    "fb_boost": 0,
                }
                stories_out[sid] = cur

            if d not in cur["aired_dates"]:
                cur["aired_dates"].append(d)
                if len(cur["aired_dates"]) >= 2 and d not in cur["encore_dates"]:
                    cur["encore_dates"].append(d)

            # Merge strongest engagement evidence across airings
            if _rank_code(STATUS_TO_CODE[status]) >= _rank_code(STATUS_TO_CODE[cur["status"]]):
                cur["status"] = status
                if src == "exact" or cur["telemetry_source"] != "exact":
                    cur["telemetry_source"] = src
            cur["best_cov_pct"] = max(int(cur["best_cov_pct"]), int(cov_pct))
            cur["listened_sec"] = max(int(cur["listened_sec"]), int(listened_sec))
            cur["replays"] = max(int(cur["replays"]), int(replays))
            cur["skips"] = max(int(cur["skips"]), int(skips))
            if listened_sec > 0:
                cur["avg_speed"] = avg_spd

            # Feedback love boost on the episode where user loved it but didn't finish later chapters
            fb_txt = fb_by_date.get(d, "")
            if any(k in fb_txt for k in ("极好", "超爱", "故事有劲", "冷门有深度")):
                cur["fb_boost"] = max(int(cur["fb_boost"]), 15)

        # Store daily multi-channel summary
        jpv_arr = me_obj.get("v") if isinstance(me_obj.get("v"), list) else []
        jpd_arr = me_obj.get("d") if isinstance(me_obj.get("d"), list) else []
        gpd_arr = me_obj.get("g") if isinstance(me_obj.get("g"), list) else []
        slp_arr = me_obj.get("s") if isinstance(me_obj.get("s"), list) else []
        daily_channels[d] = {
            "date": d,
            "radio_chapters": {
                "total": len(bounds),
                "deep": int(day_counts.get("deep", 0)),
                "skimmed": int(day_counts.get("skimmed", 0)),
                "skipped": int(day_counts.get("skipped", 0)),
                "unheard": int(day_counts.get("unheard", 0)),
                "real_min": round(day_real_sec / 60.0, 1),
                "has_exact_telemetry": bool(rc_list),
            },
            "jp_video": {
                "status": CODE_TO_STATUS.get(int(jpv_arr[0]), "unheard") if len(jpv_arr) >= 1 else "unheard",
                "pct": int(jpv_arr[1]) if len(jpv_arr) >= 2 else 0,
                "sec": int(jpv_arr[2]) if len(jpv_arr) >= 3 else 0,
            },
            "jp_deep": {
                "ep_id": str(jpd_arr[0]) if len(jpd_arr) >= 1 else "",
                "status": CODE_TO_STATUS.get(int(jpd_arr[1]), "unheard") if len(jpd_arr) >= 2 else "unheard",
                "pct": int(jpd_arr[2]) if len(jpd_arr) >= 3 else 0,
                "sec": int(jpd_arr[3]) if len(jpd_arr) >= 4 else 0,
            },
            "gpod": {
                "heard": int(gpd_arr[0]) if len(gpd_arr) >= 1 else 0,
                "deep": int(gpd_arr[1]) if len(gpd_arr) >= 2 else 0,
            },
            "sleep": {
                "status": CODE_TO_STATUS.get(int(slp_arr[0]), "unheard") if len(slp_arr) >= 1 else "unheard",
                "pct": int(slp_arr[1]) if len(slp_arr) >= 2 else 0,
                "sec": int(slp_arr[2]) if len(slp_arr) >= 3 else 0,
            },
            "eng_events": len(media_logs_by_date.get(d) or []),
        }

    # Finalize retirement flag on every story
    for sid, rec in stories_out.items():
        already_encored = len(rec["encore_dates"]) >= 1
        rec["retired"] = bool(
            rec["is_news"]
            or rec["status"] in ("deep", "skipped")
            or already_encored
        )

    # Build Encore Queue grouped by cohesive 2-part arcs (or standalone high-craft stories)
    today_dt = datetime.date.fromisoformat(today_str)
    by_group: dict[str, list[dict]] = defaultdict(list)
    singles: list[dict] = []
    for sid, rec in stories_out.items():
        if rec["is_news"] or rec["retired"]:
            continue
        last_aired = max(rec["aired_dates"]) if rec["aired_dates"] else ""
        if not last_aired or last_aired >= today_str:
            continue  # Never encore today's currently-airing episode!
        age_days = (today_dt - datetime.date.fromisoformat(last_aired)).days
        if age_days < 1 or age_days > 45:
            continue
        if rec["quality_score"] < 62:
            continue
        if rec["pair_group"]:
            by_group[rec["pair_group"]].append(rec)
        else:
            singles.append(rec)

    encore_candidates: list[dict[str, Any]] = []

    def _add_candidate(recs: list[dict], is_pair: bool) -> None:
        recs_sorted = sorted(recs, key=lambda r: (r["pair_part"], r["story_id"]))
        sids_c = [r["story_id"] for r in recs_sorted]
        # Check if sibling in same pair was already deeply heard
        p_grp = recs_sorted[0]["pair_group"]
        all_siblings = [r for r in stories_out.values() if p_grp and r["pair_group"] == p_grp]
        sibling_deep = any(r["status"] == "deep" for r in all_siblings)
        any_skimmed = any(r["status"] == "skimmed" for r in recs_sorted)
        all_unheard = all(r["status"] == "unheard" for r in recs_sorted)

        # Decide natural encore delivery mode
        if all_unheard and not sibling_deep and (len(recs_sorted) == 2 or recs_sorted[0]["is_world"] or not is_pair):
            mode = "full_encore"
        else:
            mode = "reweave_angle"

        avg_q = sum(r["quality_score"] for r in recs_sorted) / len(recs_sorted)
        last_aired = max(max(r["aired_dates"]) for r in recs_sorted)
        age_days = (today_dt - datetime.date.fromisoformat(last_aired)).days
        eng_bonus = 28 if all_unheard else 16
        pair_bonus = 14 if len(recs_sorted) == 2 else (8 if recs_sorted[0]["is_world"] else 0)
        recency_bonus = max(0, 14 - abs(age_days - 3) * 2)
        fb_bonus = max(r["fb_boost"] for r in recs_sorted)
        encore_score = int(round(avg_q + eng_bonus + pair_bonus + recency_bonus + fb_bonus))

        short_d = f"{last_aired[5:7]}/{last_aired[8:10]}"
        if all_unheard and not sibling_deep:
            reason = f"{short_d} 没播到这节，高口碑专题值得完整返场"
        elif sibling_deep:
            reason = f"{short_d} 前半场已认真听完，后半场没来得及听到"
        elif any_skimmed:
            best_p = max(r["best_cov_pct"] for r in recs_sorted)
            reason = f"{short_d} 当时只略听约 {best_p}%，适合换个新视角接着聊透"
        else:
            reason = f"{short_d} 精彩片段未听完，适合自然接进新节目"

        title_base = recs_sorted[0]["title"]
        title_clean = re.sub(r"[（(][上下][)）]$", "", title_base).strip()
        encore_candidates.append({
            "mode": mode,
            "story_ids": sids_c,
            "is_world": bool(recs_sorted[0]["is_world"]),
            "title": _clean_cn(title_clean),
            "short_tab": _clean_cn(recs_sorted[0]["short_tab"] or title_clean[:4]),
            "last_aired": last_aired,
            "age_days": age_days,
            "status": "unheard" if all_unheard else "skimmed",
            "best_cov_pct": max(r["best_cov_pct"] for r in recs_sorted),
            "quality_score": int(round(avg_q)),
            "encore_score": encore_score,
            "reason_zh": _clean_cn(reason),
        })

    for _grp, grecs in by_group.items():
        _add_candidate(grecs, is_pair=True)
    for srec in singles:
        _add_candidate([srec], is_pair=False)

    encore_candidates.sort(key=lambda x: (-x["encore_score"], x["last_aired"], x["story_ids"][0]))

    # Taste signals (topics user listened deeply to with replays vs explicitly skipped)
    deep_favorites = [
        _clean_cn(r["short_tab"] or r["title"][:12])
        for r in sorted(
            [x for x in stories_out.values() if x["status"] == "deep" and not x["is_news"]],
            key=lambda x: (-x["replays"], -x["quality_score"], -(max(x["aired_dates"]) >= today_str)),
        )[:8]
    ]
    skipped_topics = [
        _clean_cn(r["short_tab"] or r["title"][:12])
        for r in sorted(
            [x for x in stories_out.values() if x["status"] == "skipped" and not x["is_news"]],
            key=lambda x: -x["skips"],
        )[:6]
    ]

    # Rolling 7-day summary (excluding today if today has 0 activity yet, else including)
    recent_7_keys = [d for d in sorted(daily_channels.keys()) if d < today_str][-7:]
    sum_7d = Counter()
    real_min_7d = 0.0
    for dk in recent_7_keys:
        rc_d = daily_channels[dk]["radio_chapters"]
        for k in ("deep", "skimmed", "skipped", "unheard"):
            sum_7d[k] += int(rc_d.get(k, 0))
        real_min_7d += float(rc_d.get("real_min", 0.0))

    ledger = {
        "schema": "n2-listening-engagement-ledger/1",
        "updated_at_pt": now_pt.strftime("%Y-%m-%d %H:%M PT"),
        "study_date": today_str,
        "days_tracked": len(daily_channels),
        "summary_7d": {
            "days": recent_7_keys,
            "deep_chapters": int(sum_7d["deep"]),
            "skimmed_chapters": int(sum_7d["skimmed"]),
            "skipped_chapters": int(sum_7d["skipped"]),
            "unheard_chapters": int(sum_7d["unheard"]),
            "real_listened_min": round(real_min_7d, 1),
        },
        "taste_profile": {
            "deep_favorites": list(dict.fromkeys(deep_favorites))[:8],
            "skipped_topics": list(dict.fromkeys(skipped_topics))[:6],
        },
        "encore_queue": encore_candidates[:12],
        "daily_channels": {d: daily_channels[d] for d in sorted(daily_channels.keys())[-14:]},
        "stories": stories_out,
    }

    if persist:
        LEDGER_PATH.parent.mkdir(parents=True, exist_ok=True)
        LEDGER_PATH.write_text(json.dumps(ledger, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return ledger


def get_top_encore_candidate(
    ledger: dict[str, Any],
    target_date: str,
    allow_modes: tuple[str, ...] = ("full_encore", "reweave_angle"),
    require_non_world: bool = True,
    min_age_days: int = 1,
) -> dict[str, Any] | None:
    """Pick the single highest-priority eligible Encore gem for `target_date` (respects cooldown)."""
    stories = ledger.get("stories") or {}
    # Cooldown: never encore two consecutive days so every episode stays predominantly fresh!
    try:
        yday_str = (datetime.date.fromisoformat(target_date[:10]) - datetime.timedelta(days=1)).isoformat()
    except Exception:
        yday_str = ""
    if yday_str:
        for rec in stories.values():
            if isinstance(rec, dict) and yday_str in (rec.get("encore_dates") or []):
                return None

    for item in ledger.get("encore_queue") or []:
        if not isinstance(item, dict):
            continue
        if item.get("mode") not in allow_modes:
            continue
        if require_non_world and item.get("is_world"):
            continue
        if int(item.get("age_days") or 0) < min_age_days:
            continue
        return item
    return None


def mark_encore_aired(story_ids: list[str], aired_date: str) -> None:
    """Persist encore airing date in ledger so the same story never repeats a second time."""
    ledger = _load_json(LEDGER_PATH, {})
    stories = ledger.get("stories")
    if not isinstance(stories, dict):
        return
    changed = False
    for sid in story_ids:
        rec = stories.get(str(sid))
        if isinstance(rec, dict):
            ed = list(rec.get("encore_dates") or [])
            if aired_date not in ed:
                ed.append(aired_date)
                rec["encore_dates"] = ed
                rec["retired"] = True
                changed = True
    if changed:
        LEDGER_PATH.write_text(json.dumps(ledger, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def format_engagement_summary_zh(ledger: dict[str, Any]) -> dict[str, Any]:
    """Return compact plain-Chinese summary for daily_progress_researcher & PM Twin memory."""
    s7 = ledger.get("summary_7d") or {}
    eq = ledger.get("encore_queue") or []
    tp = ledger.get("taste_profile") or {}
    return {
        "updated_at_pt": ledger.get("updated_at_pt", ""),
        "deep_chapters_7d": int(s7.get("deep_chapters") or 0),
        "skimmed_chapters_7d": int(s7.get("skimmed_chapters") or 0),
        "skipped_chapters_7d": int(s7.get("skipped_chapters") or 0),
        "unheard_chapters_7d": int(s7.get("unheard_chapters") or 0),
        "real_listened_min_7d": float(s7.get("real_listened_min") or 0.0),
        "encore_queue_top5": [
            {
                "mode": x["mode"],
                "story_ids": x["story_ids"],
                "short_tab": x["short_tab"],
                "title": x["title"],
                "last_aired": x["last_aired"],
                "status": x["status"],
                "encore_score": x["encore_score"],
                "reason_zh": x["reason_zh"],
            }
            for x in eq[:5]
        ],
        "deep_favorites": tp.get("deep_favorites") or [],
        "skipped_topics": tp.get("skipped_topics") or [],
    }


if __name__ == "__main__":
    led = rebuild_engagement_ledger(persist=True)
    s = format_engagement_summary_zh(led)
    print(
        f"[listening-engagement] days={led['days_tracked']} stories={len(led['stories'])} "
        f"7d(deep={s['deep_chapters_7d']}, skimmed={s['skimmed_chapters_7d']}, "
        f"skipped={s['skipped_chapters_7d']}, unheard={s['unheard_chapters_7d']}, min={s['real_listened_min_7d']})"
    )
    print(f"[listening-engagement] Top encore queue ({len(led['encore_queue'])} total):")
    for idx, it in enumerate(s["encore_queue_top5"], 1):
        print(f"  {idx}. [{it['mode']}|score={it['encore_score']}] {it['short_tab']} ({it['last_aired']}, {it['status']}): {it['title']} -> {it['reason_zh']}")
