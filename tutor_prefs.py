#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Memory-driven tutor prefs reader (sanitized; zero personal data).

`tutor_prefs.json` is exported from the private PM Twin memory (learning prefs only;
the calendar is never consulted, exam prep first). It only contains learning knobs:
  - daily_load:   {"YYYY-MM-DD": {"load": "normal|light|off", "why": "..."}}
  - load_caps:    {"normal": 50, "light": 25, "off": 10}  quiz deck size per load
  - focus_points: point keys / names to prioritise in quiz + radio
  - radio:        {"prefer_tags": [...], "avoid_story_ids": [...]}
  - ui:           {"orientation": "portrait" | "any"}
Missing / malformed file => safe defaults (behaviour identical to before).
"""
from __future__ import annotations
import datetime
import json
import os
from zoneinfo import ZoneInfo

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PREFS_PATH = os.path.join(BASE_DIR, "tutor_prefs.json")
PT_TZ = ZoneInfo("America/Los_Angeles")
DEFAULT_CAPS = {"normal": 50, "light": 25, "off": 10}


def load_prefs() -> dict:
    try:
        with open(PREFS_PATH, encoding="utf-8") as f:
            p = json.load(f)
        return p if isinstance(p, dict) else {}
    except Exception:
        return {}


def study_date() -> str:
    now = datetime.datetime.now(PT_TZ)
    return (now - datetime.timedelta(hours=4)).date().isoformat()


def today_load(prefs: dict | None = None, day: str | None = None) -> tuple[str, str]:
    prefs = load_prefs() if prefs is None else prefs
    ent = (prefs.get("daily_load") or {}).get(day or study_date()) or {}
    lv = ent.get("load", "normal")
    return (lv if lv in DEFAULT_CAPS else "normal"), str(ent.get("why", ""))


def _resolve_phase_for_day(cur_day: str) -> dict:
    try:
        from n2_prep.n2_curriculum_engine import get_phase_info
        return get_phase_info(cur_day)
    except Exception:
        return {"phase": "n3_sprint", "is_travel_floor": False, "is_busy_weekday": False}


def is_busy_weekday(prefs: dict | None = None, day: str | None = None) -> bool:
    """Return True on weekly busiest light-touch days (default Tue=1, Wed=2, effective 2026-12-13+)."""
    prefs = load_prefs() if prefs is None else prefs
    cur_day = (day or study_date())[:10]
    if cur_day < "2026-12-13":
        return False
    pinfo = _resolve_phase_for_day(cur_day)
    if pinfo.get("phase") not in ("n2_climb", "n1_sprint"):
        return False
    raw_days = prefs.get("busy_weekdays")
    if isinstance(raw_days, list) and raw_days:
        busy_set = {int(x) for x in raw_days if isinstance(x, (int, float)) and 0 <= int(x) <= 6}
    else:
        busy_set = {1, 2}
    try:
        dt = datetime.date.fromisoformat(cur_day)
        return dt.weekday() in busy_set
    except Exception:
        return bool(pinfo.get("is_busy_weekday"))


def is_restart_ramp(day: str | None = None) -> bool:
    """Return True during the gentle 4-day post-France-break warm-up ramp (2026-12-22..2026-12-25)."""
    cur_day = (day or study_date())[:10]
    return "2026-12-22" <= cur_day <= "2026-12-25"


def deck_cap(prefs: dict | None = None, day: str | None = None) -> int:
    prefs = load_prefs() if prefs is None else prefs
    cur_day = (day or study_date())[:10]
    if cur_day <= "2026-11-22":
        return 50
    pinfo = _resolve_phase_for_day(cur_day)
    if pinfo.get("phase") in ("n2_climb", "n1_sprint"):
        day_tag = cur_day.replace("-", "")[:8]
        is_sprint = ("20270613" <= day_tag <= "20270704") or ("20271115" <= day_tag <= "20271205")
        is_busy = is_busy_weekday(prefs, cur_day)
        if cur_day >= "2026-12-22":
            # Sustainable lighter N2 rhythm (redesigned 2026-12-22):
            # Restart (12/22-12/25): 6 | Tue/Wed: 6 (Sprint: 9) | Travel (12/26-01/09): 7 | Normal (01/10+): 10 | Sprint: 18
            if is_restart_ramp(cur_day):
                return 6
            if is_sprint and is_busy:
                return 9
            if is_busy:
                return 6
            if pinfo.get("is_travel_floor"):
                return 7
            if is_sprint:
                return 18
            return 10
        if is_sprint and is_busy:
            return 12
        if is_busy:
            return 8
        if pinfo.get("is_travel_floor"):
            return 10
        if is_sprint:
            return 24
        return 15
    lv, _ = today_load(prefs, cur_day)
    caps = dict(DEFAULT_CAPS)
    for k, v in (prefs.get("load_caps") or {}).items():
        try:
            if k in caps:
                caps[k] = max(5, min(80, int(v)))
        except Exception:
            pass
    return caps[lv]


def vocab_daily_count(prefs: dict | None = None, day: str | None = None) -> int:
    prefs = load_prefs() if prefs is None else prefs
    cur_day = (day or study_date())[:10]
    if cur_day <= "2026-11-21":
        return 18
    pinfo = _resolve_phase_for_day(cur_day)
    if pinfo.get("phase") in ("n2_climb", "n1_sprint"):
        if cur_day >= "2026-12-22":
            # Sustainable lighter N2 vocab rhythm (2026-12-22+):
            # Restart (12/22-12/25): 10 (6 deep + 4 fast) | Tue/Wed: 10 (7+3) | Travel: 12 (8+4) | Normal: 18 (12+6)
            if is_restart_ramp(cur_day):
                return 10
            if is_busy_weekday(prefs, cur_day):
                return 10
            return 12 if pinfo.get("is_travel_floor") else 18
        if is_busy_weekday(prefs, cur_day):
            return 14
        return 20 if pinfo.get("is_travel_floor") else 28
    lv, why = today_load(prefs, cur_day)
    if lv == "off":
        return 12
    if lv == "light" and why != "pre_exam_half_taper":
        return 18
    try:
        return max(10, min(40, int(prefs.get("vocab_daily_count", 18))))
    except Exception:
        return 18


def vocab_fast_screen_quota(prefs: dict | None = None, day: str | None = None) -> int:
    """Dedicated 1-tap fast-screen Kanji slot count inside N2/N1 daily vocab batch."""
    prefs = load_prefs() if prefs is None else prefs
    cur_day = (day or study_date())[:10]
    pinfo = _resolve_phase_for_day(cur_day)
    if pinfo.get("phase") not in ("n2_climb", "n1_sprint"):
        return 0
    day_tag = cur_day.replace("-", "")[:8]
    if ("20270613" <= day_tag <= "20270704") or ("20271115" <= day_tag <= "20271205"):
        return 0
    if cur_day >= "2026-12-22":
        if is_restart_ramp(cur_day):
            return 4
        if is_busy_weekday(prefs, cur_day):
            return 3
        return 4 if pinfo.get("is_travel_floor") else 6
    if is_busy_weekday(prefs, cur_day):
        return 4
    return 6 if pinfo.get("is_travel_floor") else 8


def grammar_audit_daily_count(prefs: dict | None = None, day: str | None = None) -> int:
    prefs = load_prefs() if prefs is None else prefs
    cur_day = day or study_date()
    pinfo = _resolve_phase_for_day(cur_day)
    if pinfo.get("phase") in ("n2_climb", "n1_sprint"):
        return 0
    lv, _ = today_load(prefs, cur_day)
    if lv == "off":
        return 0
    try:
        return max(15, min(60, int(prefs.get("grammar_audit_daily_count", 39))))
    except Exception:
        return 39



def focus_set(prefs: dict | None = None) -> set:
    prefs = load_prefs() if prefs is None else prefs
    return {str(x).strip() for x in (prefs.get("focus_points") or []) if str(x).strip()}


def radio_prefs(prefs: dict | None = None) -> dict:
    prefs = load_prefs() if prefs is None else prefs
    r = prefs.get("radio") or {}
    ep = r.get("episode_minutes")
    if isinstance(ep, list) and len(ep) >= 2:
        ep_bounds = (max(20, int(ep[0])), max(25, int(ep[1])))
    else:
        ep_bounds = (43, 47)
    return {
        "prefer_tags": [str(t) for t in (r.get("prefer_tags") or [])],
        "avoid_story_ids": {str(s) for s in (r.get("avoid_story_ids") or [])},
        "episode_minutes": ep_bounds,
        "perspective": str(r.get("perspective", "uchi_real_public_memory_and_world_from_japan")),
        "story_structure": str(r.get("story_structure", "4_act_jp_news_2_real_stories_plus_final_fifth_world_from_japan")),
        "world_finale_share": float(r.get("world_finale_share", 0.2)),
        "grammar_frequency_multiplier": float(r.get("grammar_frequency_multiplier", 1.35)),
        "direct_inline_ja_level": str(r.get("direct_inline_ja_level", "n5_and_easy_n4")),
        "immersion_365": dict(r.get("immersion_365") or {}),
    }


def immersion_profile(prefs: dict | None = None, day: str | None = None) -> dict:
    """
    Computes today's exact position on the 700-Day (`1/700` slow ear-conditioning) Qiang-Qiang Bilingual Ramp:
      - Pre-N3 (up through 2026-12-06): ~10% Japanese, crisp -12% sentence tempo, Mandarin framing.
      - Post-N3 (2026-12-07 -> Post-N3 Day 700): ultra-gentle `1/700` daily step (~+0.12%/day) from 10% -> 92% Japanese
        (~35% at 2027-07 N2, ~53% at 2027-12 N1, 92% at Day 700), while Japanese sentence tempo eases imperceptibly
        over ~450 post-N3 days from -12% -> +0% native broadcast speed. Supports `hold_ja_ratio` plateau lock anytime.
    """
    rp = radio_prefs(prefs)
    imm = rp.get("immersion_365") or {}
    cur_str = day or study_date()
    try:
        cur_dt = datetime.date.fromisoformat(cur_str)
    except Exception:
        cur_dt = datetime.date.today()
    start_dt = datetime.date.fromisoformat(str(imm.get("start_date", "2026-11-15"))[:10])
    gate_dt = datetime.date.fromisoformat(str(imm.get("n3_gate_date", "2026-12-06"))[:10])
    ramp_days = max(30, int(imm.get("post_n3_ramp_days", 700)))
    pre_ratio = float(imm.get("pre_n3_ja_ratio", 0.10))
    post_start = float(imm.get("post_n3_start_ja_ratio", 0.10))
    target_ratio = float(imm.get("target_ja_ratio", 0.92))

    day_num = max(1, (cur_dt - start_dt).days + 1)

    if cur_dt <= gate_dt:
        days_after_n3 = 0
        ja_ratio = pre_ratio
        phase = "n3_sprint"
        ja_rate_pct = -12
    else:
        days_after_n3 = (cur_dt - gate_dt).days
        # SLA v86 calibrated comprehensible-input ramp (Krashen i+1 / Nation Four Strands):
        # Smooth concave progression so continuous Japanese reaches meaningful syntactic-parsing mass
        # by N2 milestone (~36% by Day 115 / 2027-03-31, ~50% by Jul 2027, ~70% by Dec 2027, 92% by Day 700)
        prog = min(1.0, days_after_n3 / float(ramp_days))
        curved = prog ** 0.72
        ja_ratio = round(post_start + curved * (target_ratio - post_start), 4)
        # Gently lift Japanese sentence speed from -10% (Dec 7) to +0% native speed over ~300 post-N3 days
        ja_rate_pct = min(0, int(round(-10 + min(1.0, days_after_n3 / 300.0) * 10)))
        phase = "n2_climb" if ja_ratio < 0.45 else ("n1_immersion" if ja_ratio < 0.74 else "native_podcast")

    if imm.get("hold_ja_ratio") is not None:
        try:
            ja_ratio = max(0.05, min(0.95, round(float(imm["hold_ja_ratio"]), 4)))
        except Exception:
            pass

    return {
        "day_of_365": min(ramp_days, day_num),
        "post_n3_day": days_after_n3,
        "ramp_days": ramp_days,
        "phase": phase,
        "ja_ratio": ja_ratio,
        "ja_sentence_rate": f"{ja_rate_pct:+d}%",
        "bilingual_framing": cur_dt > gate_dt,
    }


def orientation(prefs: dict | None = None) -> str:
    prefs = load_prefs() if prefs is None else prefs
    return "portrait" if (prefs.get("ui") or {}).get("orientation") == "portrait" else "any"
