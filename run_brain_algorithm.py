#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Antigravity N3 Central Brain Algorithm v6.0 (Cross-Day 3/3 True Green + Cloud Grok Brief)
Merges answers from Phone/Desktop Audio PWA (practice_log.jsonl & cloud_state_snapshot.json)
and Grok Bots across ALL 4 modules (grammar, henkei, vocab, listening), and publishes
a live Zero-PII `grok_daily_brief.md` + `grok_daily_brief.json` for Grok's 07:30 PT sync.

Honest Mastery Rule (Zero Fake Green):
- Stage 0/3 ("todo" -> red / orange): Unfamiliar, lapsed today, or explicitly flagged "还是要考".
- Stage 1/3 ("wip1:YYYYMMDD" -> yellow, streak=1): Passed once cleanly on 1 study date.
- Stage 2/3 ("wip2:YYYYMMDD" -> yellow, streak=2): Passed cleanly across 2 distinct study dates.
- Stage 3/3 ("done" -> green, streak=3): Passed cleanly across 3 distinct study dates (or explicitly sealed as 太熟 / 不用再考).
Same-day repeat passes NEVER advance more than +1 step per study date!
"""
from __future__ import annotations
import datetime
import json
import os
import re
import subprocess
from zoneinfo import ZoneInfo

from grok_point_resolver import CLEAN_JA_WORD_RE, assert_zero_pii_text

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_PATH = os.path.join(BASE_DIR, "n3_live_state.json")
LOG_PATH = os.path.join(BASE_DIR, "practice_log.jsonl")
SNAPSHOT_PATH = os.path.join(BASE_DIR, "cloud_state_snapshot.json")
CONFIG_PATH = os.path.join(BASE_DIR, "cloud_sync_config.json")
GROK_BRIEF_MD_PATH = os.path.join(BASE_DIR, "grok_daily_brief.md")
GROK_BRIEF_JSON_PATH = os.path.join(BASE_DIR, "grok_daily_brief.json")

EXAM_DATE = datetime.date(2026, 12, 6)
PT_TZ = ZoneInfo("America/Los_Angeles")
TRUE_GREEN_EPOCH = 1794761500
MIN_REAL_TS = 1_700_000_000

SKIP_VOCAB_ENROLL = {
    "口语听辨", "高频假名副词", "核心词汇", "语法", "活用",
    "では", "には", "から", "まで", "ので", "のだ", "だよ", "だね",
    "こと", "おく", "ない", "だ",
    "ぱさぱさ", "ずしっと", "万年筆",
}


def _iso_to_day_tag(ts_iso: str, fallback_tag: str) -> str:
    if not ts_iso:
        return fallback_tag
    try:
        s = str(ts_iso).strip().replace("Z", "+00:00")
        dt = datetime.datetime.fromisoformat(s)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=datetime.timezone.utc)
        dt_pt = dt.astimezone(PT_TZ) - datetime.timedelta(hours=4)
        return dt_pt.strftime("%Y%m%d")
    except Exception:
        return fallback_tag


def _cur_streak(item: dict) -> int:
    if "streak" in item and isinstance(item["streak"], int):
        return max(0, min(3, item["streak"]))
    st = item.get("status", "red")
    if st == "green":
        return 3
    if st == "yellow":
        return 1
    return 0


def _update_item_fsrs_safe(item: dict, day_tag: str, ok: bool, again: bool, instant_done: bool = False) -> None:
    try:
        from fsrs_engine import update_fsrs_on_review
        update_fsrs_on_review(item, day_tag, ok=ok, again=again, instant_done=instant_done)
    except Exception:
        pass


def _apply_cross_day_step(item: dict, day_tag: str, ok: bool, again: bool, instant_done: bool = False) -> None:
    if instant_done:
        item["streak"] = 3
        item["last_ok_date"] = day_tag
        item["status"] = "green"
        _update_item_fsrs_safe(item, day_tag, ok=True, again=False, instant_done=True)
        return
    if not ok or again:
        item["streak"] = 0
        item["last_ng_date"] = day_tag
        item["status"] = "orange" if (ok and again) else "red"
        _update_item_fsrs_safe(item, day_tag, ok=False, again=again, instant_done=False)
        return

    # Correct answer / Right-Swipe
    if item.get("last_ng_date") == day_tag:
        # Lapsed or peeked ("直接看讲解") earlier on this same day: NEVER promote on the day of a miss!
        item["streak"] = 0
        item["status"] = "red"
        return

    if item.get("last_ok_date") == day_tag:
        # Already advanced on this study date: do not double-promote on same day
        s = max(1, _cur_streak(item))
        item["streak"] = s
        item["status"] = "green" if s >= 3 else "yellow"
        return

    new_s = min(3, _cur_streak(item) + 1)
    item["streak"] = new_s
    item["last_ok_date"] = day_tag
    item["status"] = "green" if new_s >= 3 else "yellow"
    _update_item_fsrs_safe(item, day_tag, ok=True, again=False, instant_done=False)


def _apply_tier_override(item: dict, tier_raw: str, log_day_outcomes: dict | None = None, item_keys: tuple[str, ...] = ()) -> bool:
    t = str(tier_raw or "").strip()
    if not t:
        return False
    cur_s = _cur_streak(item)
    cur_ok = str(item.get("last_ok_date") or "").replace("-", "")[:8]
    cur_ng = str(item.get("last_ng_date") or "").replace("-", "")[:8]

    if t == "done":
        item["streak"] = 3
        item["status"] = "green"
        return True
    if t.startswith("todo"):
        parts = t.split(":", 1)
        day_s = parts[1][:8] if len(parts) == 2 and len(parts[1]) >= 8 else ""
        # Server-side honesty guard: NEVER allow a stale/buggy client todo override to wipe out
        # a newer clean pass, or downgrade a day where practice_log proved clean pass with 0 misses!
        if day_s and cur_ok and cur_ok > day_s:
            return False
        if day_s and log_day_outcomes:
            for ik in item_keys:
                rec_d = log_day_outcomes.get((ik, day_s))
                if rec_d and rec_d.get("ok", 0) > 0 and rec_d.get("ng", 0) == 0:
                    return False
        item["streak"] = 0
        item["status"] = "red"
        if day_s:
            item["last_ng_date"] = day_s
        return True
    if t.startswith("wip2"):
        parts = t.split(":", 1)
        day_s = parts[1][:8] if len(parts) == 2 and len(parts[1]) >= 8 else ""
        # NEVER downgrade 3/3 true green or a newer miss/pass with a stale wip2 override!
        if cur_s >= 3 or (day_s and cur_ok and cur_ok > day_s) or (day_s and cur_ng and cur_ng >= day_s):
            return False
        if cur_s >= 2 and (not day_s or day_s <= cur_ok):
            return False
        item["streak"] = max(cur_s, 2)
        item["status"] = "yellow"
        if day_s and day_s > cur_ok:
            item["last_ok_date"] = day_s
        return True
    if t.startswith("wip"):
        parts = t.split(":", 1)
        day_s = parts[1][:8] if len(parts) == 2 and len(parts[1]) >= 8 else ""
        # NEVER downgrade 2/3 or 3/3 back down to 1/3 via a stale client wip1 override!
        if cur_s >= 2 or (day_s and cur_ok and cur_ok > day_s) or (day_s and cur_ng and cur_ng >= day_s):
            return False
        if cur_s >= 1 and (not day_s or day_s <= cur_ok):
            return False
        item["streak"] = max(cur_s, 1)
        item["status"] = "yellow"
        if day_s and day_s > cur_ok:
            item["last_ok_date"] = day_s
        return True
    return False


def _load_extra_vocab_meta() -> dict:
    meta = {}
    try:
        import sys
        if BASE_DIR not in sys.path:
            sys.path.insert(0, BASE_DIR)
        from adaptive_bank import CORE_N3_KANA_VOCAB, EXTRA_WORDS
        from sentence_lexicon import SENTENCE_LEXICON
        from tutor_data import WORD_DICT
        from vocab_cards import VOCAB_CARDS
        for src in (SENTENCE_LEXICON, WORD_DICT, EXTRA_WORDS):
            for w, info in src.items():
                if isinstance(info, dict) and info.get("zh"):
                    meta[w] = {
                        "category": "核心词汇",
                        "note": info.get("tip") or info.get("zh") or "",
                    }
        for w, vc in VOCAB_CARDS.items():
            meta[w] = {
                "category": "汉字读音与训读" if vc.get("mode") == "kanji_read" else "高频假名与副词",
                "note": vc.get("twin") or vc.get("zh") or "",
            }
        for kw, pitch, desc in CORE_N3_KANA_VOCAB:
            meta.setdefault(kw, {
                "category": "高频假名副词",
                "note": f"声调 {pitch} · {desc}",
            })
        try:
            from n2_prep.n2_listening_studio import get_all_n2_kanji_reading_bank, get_all_n2_listening_lexicon
            for r_it in get_all_n2_kanji_reading_bank():
                rw = str(r_it.get("word") or "").strip()
                if rw:
                    meta[rw] = {
                        "category": "N2汉字读音狙击",
                        "note": str(r_it.get("onyomi_rule") or r_it.get("why_line") or ""),
                    }
            for lw, linfo in get_all_n2_listening_lexicon().items():
                if lw and lw not in meta and isinstance(linfo, dict) and linfo.get("zh"):
                    meta[lw] = {
                        "category": "N2精听核心词",
                        "note": str(linfo.get("zh") or ""),
                    }
            from n2_prep.n2_curriculum_engine import build_n2_vocab_cards
            for nw, nvc in build_n2_vocab_cards().items():
                if nw and nw not in meta and isinstance(nvc, dict):
                    meta[nw] = {
                        "category": str(nvc.get("family") or "N2核心词"),
                        "note": str(nvc.get("onyomi_rule") or nvc.get("twin") or nvc.get("zh") or ""),
                    }
        except Exception:
            pass
    except Exception:
        pass
    return meta


def _can_enroll_word(word: str, extra_meta: dict) -> bool:
    if not word or word in SKIP_VOCAB_ENROLL:
        return False
    if word in extra_meta:
        return True
    if any(tok in word for tok in ("・", "（", "）", "(", ")", "／", "/", "発話表現", "即時応答", "聴解", "課題理解", "ポイント理解", "概要理解", "敬語", "尊敬語", "謙譲語", "授受")):
        return False
    if re.match(r"^(?:N3L?|[VTKAQGH])-?\d", word):
        return False
    if len(word) > 8:
        return False
    return bool(CLEAN_JA_WORD_RE.match(word))


def _enroll_vocab_if_needed(state: dict, v_map: dict, word: str, extra_meta: dict, init_status: str) -> dict | None:
    if not word or word in v_map:
        return v_map.get(word)
    if not _can_enroll_word(word, extra_meta):
        return None
    info = extra_meta.get(word, {})
    has_kanji = bool(re.search(r"[\u4e00-\u9fff]", word))
    entry = {
        "word": word,
        "category": info.get("category") or ("汉字读音与训读" if has_kanji else "高频假名与副词"),
        "status": init_status,
        "seen": 0,
        "wrong": 0,
        "streak": 3 if init_status == "green" else (1 if init_status == "yellow" else 0),
        "classroom_note": info.get("note") or "",
    }
    state.setdefault("vocab_tracked", []).append(entry)
    v_map[word] = entry
    return entry


def apply_practice_logs(state: dict, fallback_day_tag: str = "") -> int:
    if not fallback_day_tag:
        now_pt = datetime.datetime.now(PT_TZ)
        fallback_day_tag = (now_pt - datetime.timedelta(hours=4)).strftime("%Y%m%d")

    applied = 0
    seen_ts = set(state.get("_processed_log_ts", []))
    extra_meta = _load_extra_vocab_meta()

    g_map = {p["name"]: p for p in state.get("grammar_points", [])}
    n2_g_map = {p["point"]: p for p in state.get("n2_grammar_points", []) if isinstance(p, dict) and p.get("point")}
    n2_g_id_map = {p["id"]: p for p in state.get("n2_grammar_points", []) if isinstance(p, dict) and p.get("id")}
    h_map = {p["id"]: p for p in state.get("henkei_points", [])}
    h_name_map = {p["name"]: p for p in state.get("henkei_points", [])}
    v_map = {v["word"]: v for v in state.get("vocab_tracked", [])}
    l_map = {lp["id"]: lp for lp in state.get("listening_points", [])}
    l_name_map = {lp["name"]: lp for lp in state.get("listening_points", [])}

    if os.path.exists(LOG_PATH):
        with open(LOG_PATH, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except Exception:
                    continue
                ts = str(rec.get("ts", "")).strip()
                rec_id = str(rec.get("id") or rec.get("question_id") or "").strip()
                pt = str(rec.get("point", "")).strip()
                choice = str(rec.get("choice", "")).strip()
                src = str(rec.get("source", "")).strip()
                is_correct = str(rec.get("correct", "")).lower() == "true" or rec.get("correct") is True
                is_vocab_card = (
                    rec_id.startswith("FLASH-")
                    or rec_id.startswith("VC-")
                    or choice.startswith("闪卡:")
                    or choice.startswith("记词:")
                )
                dedup_key = f"{ts}|{rec_id}|{pt}|{choice}" if ts else ""
                if ts and (dedup_key in seen_ts or (ts in seen_ts and not is_vocab_card and src != "grok")):
                    continue
                if dedup_key:
                    seen_ts.add(dedup_key)

                # Lookup telemetry ("LK:<surface>"): record to brain without mutating active practice queue!
                if rec_id.startswith("LK:") or src == "lookup":
                    surf = rec_id[3:].strip() if rec_id.startswith("LK:") else choice
                    if surf:
                        wlk = state.setdefault("word_lookups", {})
                        cur_lk = wlk.get(surf) or {"count": 0, "last_ts": "", "contexts": []}
                        ctxs = list(cur_lk.get("contexts") or [])
                        if pt and pt not in ctxs:
                            ctxs.append(pt)
                        wlk[surf] = {
                            "count": int(cur_lk.get("count") or 0) + 1,
                            "last_ts": max(str(cur_lk.get("last_ts") or ""), ts),
                            "contexts": ctxs[-12:],
                        }
                    continue

                # Automaticity latency signal ("HES:<qid>"): gentle spacing nudge without penalizing streak
                if rec_id.startswith("HES:") or choice == "犹豫过关":
                    day_tag_h = _iso_to_day_tag(ts, fallback_day_tag)
                    if pt:
                        hes_map = state.setdefault("hesitant_points", {})
                        hes_map[pt] = max(str(hes_map.get(pt) or ""), day_tag_h)
                    continue

                # Daily 30-second Post-Listening Podcast Feedback ("RADIO_FB:<YYYYMMDD>"):
                # Records listener feel, likes, fixes & optional freeform note for next-day podcast evolution.
                if rec_id.startswith("RADIO_FB:") or choice.startswith("评本期:"):
                    day_tag_fb = rec_id.split(":", 1)[1][:8] if ":" in rec_id and rec_id.split(":", 1)[1][:8].isdigit() else _iso_to_day_tag(ts, fallback_day_tag)
                    feel_val = ""
                    good_tags: list[str] = []
                    fix_tags: list[str] = []
                    for seg in str(pt or "").split("|"):
                        if seg.startswith("feel="):
                            feel_val = seg[5:].strip()
                        elif seg.startswith("good="):
                            good_tags = [x.strip() for x in seg[5:].split(",") if x.strip()]
                        elif seg.startswith("fix="):
                            fix_tags = [x.strip() for x in seg[4:].split(",") if x.strip()]
                    note_val = choice[4:].strip() if choice.startswith("评本期:") else choice.strip()
                    hist = state.setdefault("radio_feedback_history", [])
                    entry = {
                        "date": day_tag_fb,
                        "feel": feel_val,
                        "good": good_tags[:6],
                        "fix": fix_tags[:6],
                        "note": note_val[:140],
                        "ts": ts,
                    }
                    hist = [h for h in hist if isinstance(h, dict) and str(h.get("date") or "") != day_tag_fb]
                    hist.append(entry)
                    hist.sort(key=lambda h: (str(h.get("date") or ""), str(h.get("ts") or "")))
                    state["radio_feedback_history"] = hist[-30:]
                    continue

                # Multi-channel listening/viewing engagement milestones ("ENG:<CHANNEL>:<id>"):
                # Never pollutes quiz FSRS streaks; records deep/skimmed/skipped milestones cleanly.
                if rec_id.startswith("ENG:"):
                    day_tag_eng = _iso_to_day_tag(ts, fallback_day_tag)
                    eng_hist = state.setdefault("listening_engagement_events", [])
                    eng_entry = {
                        "id": rec_id[:72],
                        "point": str(pt or "")[:48],
                        "choice": str(choice or "")[:48],
                        "date": day_tag_eng,
                        "ts": ts,
                    }
                    eng_hist = [
                        e for e in eng_hist
                        if isinstance(e, dict) and not (e.get("id") == eng_entry["id"] and e.get("date") == day_tag_eng)
                    ]
                    eng_hist.append(eng_entry)
                    state["listening_engagement_events"] = eng_hist[-80:]
                    continue

                # Post-exam real JLPT N3 score calibration ("N3_SCORE:<total>"):
                if rec_id.startswith("N3_SCORE:") or choice.startswith("N3实考:"):
                    day_tag_sc = _iso_to_day_tag(ts, fallback_day_tag)
                    m_sc = re.search(r"(\d{1,3})", rec_id.split(":", 1)[-1] if ":" in rec_id else choice)
                    if m_sc:
                        sc_val = max(0, min(180, int(m_sc.group(1))))
                        state["n3_real_score"] = {
                            "total": sc_val,
                            "detail": choice[:64],
                            "date": day_tag_sc,
                        }
                    continue

                # Timed 15-min Mock Exam result ("MOCK:<qid>"):
                # Missed mock items feed straight into tomorrow's priority queue; passed mock items record attempt without inflating 3/3.
                if rec_id.startswith("MOCK:"):
                    if not is_correct and pt:
                        applied += 1
                        day_tag_mk = _iso_to_day_tag(ts, fallback_day_tag)
                        _mk_base = rec_id.split(":", 1)[1].split("-V", 1)[0] if ":" in rec_id else ""
                        if _mk_base in n2_g_id_map or pt in n2_g_map:
                            _n2p = n2_g_id_map.get(_mk_base) or n2_g_map.get(pt)
                            _n2p["status"] = "red"
                            _n2p["streak"] = 0
                            _n2p["last_ng_date"] = day_tag_mk
                        elif pt in g_map:
                            g_map[pt]["status"] = "red"
                            g_map[pt]["streak"] = 0
                            g_map[pt]["last_ng_date"] = day_tag_mk
                        elif pt in h_map or pt in h_name_map:
                            hp = h_map.get(pt) or h_name_map.get(pt)
                            hp["status"] = "red"
                            hp["streak"] = 0
                            hp["last_ng_date"] = day_tag_mk
                        elif pt in l_map or pt in l_name_map:
                            lp = l_map.get(pt) or l_name_map.get(pt)
                            lp["status"] = "red"
                            lp["streak"] = 0
                            lp["last_ng_date"] = day_tag_mk
                        elif pt in v_map:
                            v_map[pt]["status"] = "red"
                            v_map[pt]["streak"] = 0
                            v_map[pt]["last_ng_date"] = day_tag_mk
                    continue

                # Real Spoken Voice Active Output & Pronunciation Mirror ("SPK:<id>"):
                # Never falsely inflates 3/3 true green; records spoken reps (including quiet commute shadow pass),
                # clears redeemed slips on pass, and flags pronunciation/grammar slips for cross-module reinforcement!
                if rec_id.startswith("SPK:") or choice.startswith(("开口:", "试读:")):
                    day_tag_s = _iso_to_day_tag(ts, fallback_day_tag)
                    spk_st = state.setdefault("speaking_practice", {"total_reps": 0, "last_date": "", "slips": {}})
                    spk_st["total_reps"] = int(spk_st.get("total_reps") or 0) + 1
                    spk_st["last_date"] = max(str(spk_st.get("last_date") or ""), day_tag_s)
                    slips = spk_st.setdefault("slips", {})
                    if not is_correct and pt:
                        cur_sl = slips.get(pt) or {"count": 0, "last_date": "", "last_note": ""}
                        slips[pt] = {
                            "count": int(cur_sl.get("count") or 0) + 1,
                            "last_date": max(str(cur_sl.get("last_date") or ""), day_tag_s),
                            "last_note": choice[:48],
                        }
                    elif is_correct and pt and pt in slips:
                        prev_d = str((slips.get(pt) or {}).get("last_date") or "")
                        if not prev_d or day_tag_s >= prev_d:
                            slips.pop(pt, None)
                    continue

                # SLA v86+ Telemetry: Anti-Fossilization Slips (SLIP:), Minimal Pairs (MP:),
                # Shadowing (SHAD:), 4/3/2 Fluency Retell (RET432:), N2 Micro-Reading (READ:),
                # Weekend Real-Tutor Mission checkoff (TUTOR_USE:), v92 Blackboard Clinic (CLINIC:),
                # and v138 Micro-Dictation (DICT:).
                if rec_id.startswith(("SLIP:", "MP:", "SHAD:", "RET432:", "READ:", "TUTOR_USE:", "CLINIC:", "DICT:")):
                    day_tag_sla = _iso_to_day_tag(ts, fallback_day_tag)
                    sla_st = state.setdefault("sla_telemetry", {
                        "fossil_slips": {},
                        "minimal_pairs": {},
                        "shadowing_days": [],
                        "retell_432_days": [],
                        "micro_readings": {},
                        "tutor_used": {},
                        "dialogue_clinics": {},
                        "dictation": {},
                    })
                    if rec_id.startswith("SLIP:"):
                        sid = rec_id.split(":", 1)[1]
                        fs = sla_st.setdefault("fossil_slips", {})
                        cur = fs.get(sid) or {"reps": 0, "ok": 0, "last_date": ""}
                        cur["reps"] = int(cur.get("reps") or 0) + 1
                        if is_correct:
                            cur["ok"] = int(cur.get("ok") or 0) + 1
                        cur["last_date"] = max(str(cur.get("last_date") or ""), day_tag_sla)
                        fs[sid] = cur
                    elif rec_id.startswith("MP:"):
                        mpid = rec_id.split(":", 1)[1]
                        mps = sla_st.setdefault("minimal_pairs", {})
                        cur = mps.get(mpid) or {"reps": 0, "ok": 0, "last_date": ""}
                        cur["reps"] = int(cur.get("reps") or 0) + 1
                        if is_correct:
                            cur["ok"] = int(cur.get("ok") or 0) + 1
                        cur["last_date"] = max(str(cur.get("last_date") or ""), day_tag_sla)
                        mps[mpid] = cur
                    elif rec_id.startswith("SHAD:"):
                        sdays = sla_st.setdefault("shadowing_days", [])
                        if day_tag_sla not in sdays:
                            sdays.append(day_tag_sla)
                            sdays[:] = sorted(sdays)[-60:]
                    elif rec_id.startswith("RET432:"):
                        rdays = sla_st.setdefault("retell_432_days", [])
                        if day_tag_sla not in rdays:
                            rdays.append(day_tag_sla)
                            rdays[:] = sorted(rdays)[-60:]
                    elif rec_id.startswith("READ:"):
                        rid = rec_id.split(":", 1)[1]
                        mrs = sla_st.setdefault("micro_readings", {})
                        mrs[rid] = {"ok": bool(is_correct), "note": choice[:48], "last_date": day_tag_sla}
                    elif rec_id.startswith("TUTOR_USE:"):
                        expr = pt or rec_id.split(":", 1)[1]
                        tu = sla_st.setdefault("tutor_used", {})
                        tu[expr] = day_tag_sla
                        # Using an expression in real human conversation clears any pending speaking slip!
                        spk_slips = (state.get("speaking_practice") or {}).get("slips") or {}
                        spk_slips.pop(expr, None)
                    elif rec_id.startswith("CLINIC:"):
                        cid = rec_id.split(":", 1)[1]
                        dcs = sla_st.setdefault("dialogue_clinics", {})
                        cur = dcs.get(cid) or {"plays": 0, "last_date": ""}
                        cur["plays"] = int(cur.get("plays") or 0) + 1
                        cur["last_date"] = max(str(cur.get("last_date") or ""), day_tag_sla)
                        dcs[cid] = cur
                    elif rec_id.startswith("DICT:"):
                        d_word = (pt or rec_id.split(":", 1)[1]).strip()
                        dst = sla_st.setdefault("dictation", {"total": 0, "ok": 0, "recent": [], "missed": {}, "days": [], "last_date": ""})
                        dst["total"] = int(dst.get("total") or 0) + 1
                        rec_list = list(dst.get("recent") or [])
                        rec_list.append(1 if is_correct else 0)
                        dst["recent"] = rec_list[-20:]
                        if is_correct:
                            dst["ok"] = int(dst.get("ok") or 0) + 1
                        elif d_word:
                            mm = dst.setdefault("missed", {})
                            mm[d_word] = int(mm.get(d_word) or 0) + 1
                            wl = state.setdefault("word_lookups", {})
                            wrec = wl.get(d_word) or {"count": 0, "last_date": "", "sources": []}
                            wrec["count"] = int(wrec.get("count") or 0) + 1
                            wrec["last_date"] = max(str(wrec.get("last_date") or ""), day_tag_sla)
                            srcs = list(wrec.get("sources") or [])
                            if "dictation" not in srcs:
                                srcs.append("dictation")
                            wrec["sources"] = srcs[-6:]
                            wl[d_word] = wrec
                        ddays = dst.setdefault("days", [])
                        if day_tag_sla and day_tag_sla not in ddays:
                            ddays.append(day_tag_sla)
                            ddays[:] = sorted(ddays)[-60:]
                        dst["last_date"] = max(str(dst.get("last_date") or ""), day_tag_sla)
                    continue

                # External AI Tutor Diagnosis Bridge ("GPT_OK:<pt>" / "GPT_WEAK:<pt>" / "GROK_OK:<pt>" / "GROK_WEAK:<pt>" / "GPT_LOG:<meta>"):
                # Syncs ChatGPT / Gemini / Grok / Google Doc sparring outcomes cleanly into the master ledger!
                if rec_id.startswith(("GPT_OK:", "GPT_WEAK:", "GROK_OK:", "GROK_WEAK:", "GPT_LOG:")):
                    day_tag_g = _iso_to_day_tag(ts, fallback_day_tag)
                    ext_log = state.setdefault("external_ai_diagnoses", [])
                    ch_low = choice.lower()
                    if rec_id.startswith(("GROK_OK:", "GROK_WEAK:")) or src == "grok" or "grok" in ch_low:
                        ai_src = "grok"
                    elif src == "gemini" or "gemini" in ch_low:
                        ai_src = "gemini"
                    else:
                        ai_src = "chatgpt"
                    if rec_id.startswith("GPT_LOG:"):
                        note_txt = choice[:72].strip()
                        if note_txt and "@" not in note_txt:
                            dup_note = any(
                                e.get("date") == day_tag_g and e.get("source") == ai_src and e.get("kind") == "note" and e.get("note") == note_txt
                                for e in ext_log[-40:]
                            )
                            if not dup_note:
                                ext_log.append({
                                    "date": day_tag_g,
                                    "source": ai_src,
                                    "kind": "note",
                                    "point": pt or ai_src,
                                    "note": note_txt,
                                })
                                ext_log[:] = ext_log[-240:]
                                applied += 1
                        continue
                    is_ext_ok = rec_id.startswith(("GPT_OK:", "GROK_OK:"))
                    ext_pt = (pt or rec_id.split(":", 1)[1]).strip()
                    if ext_pt:
                        kind_tag = "ok" if is_ext_ok else "weak"
                        dup_ext = any(
                            e.get("date") == day_tag_g and e.get("source") == ai_src and e.get("kind") == kind_tag and e.get("point") == ext_pt
                            for e in ext_log[-80:]
                        )
                        if not dup_ext:
                            ext_log.append({
                                "date": day_tag_g,
                                "source": ai_src,
                                "kind": kind_tag,
                                "point": ext_pt,
                                "note": choice[:64],
                            })
                            ext_log[:] = ext_log[-240:]
                        applied += 1
                        # 1) Update matching N2 grammar point if present (supports point, name, or id; strip Chinese notes!)
                        raw_key = rec_id.split(":", 1)[1].strip()
                        ext_core = ext_pt.lstrip("〜～").strip()
                        ext_has_kana = bool(re.search(r"[ぁ-んァ-ヶ〜～]", ext_pt))
                        matched_gram = False
                        for gobj in (state.get("n2_grammar_points") or []):
                            gname = str(gobj.get("point") or gobj.get("name") or "")
                            gclean = re.sub(r"[（(](?![ぁ-んァ-ヶー]+[）)])[^）)]*[）)]", "", gname)
                            gclean_parts = [
                                re.sub(r"[〜～~\s（()）]", "", seg).strip()
                                for seg in re.split(r"[/／・|、]", gclean)
                            ]
                            gclean_parts = [seg for seg in gclean_parts if seg]
                            gid = str(gobj.get("id") or "")
                            if (
                                (gid and (gid == raw_key or gid == ext_pt))
                                or gname == ext_pt
                                or (ext_core and ext_core in gclean_parts)
                                or (ext_has_kana and len(ext_core) >= 3 and any(ext_core in seg for seg in gclean_parts))
                            ):
                                matched_gram = True
                                if is_ext_ok:
                                    prev_d = str(gobj.get("last_ok_date") or "").replace("-", "")[:8]
                                    if prev_d != day_tag_g:
                                        gobj["streak"] = min(3, int(gobj.get("streak") or 0) + 1)
                                        gobj["last_ok_date"] = day_tag_g
                                        gobj["status"] = "green" if gobj["streak"] >= 3 else "yellow"
                                else:
                                    gobj["last_ng_date"] = day_tag_g
                                    if gobj.get("status") != "green":
                                        gobj["status"] = "red"
                                        gobj["streak"] = 0
                                break
                        # 2) If not an N2 grammar point, update matching verified vocab word (never enroll free-text ChatGPT grammar error strings with blank meanings!)
                        if not matched_gram and len(ext_pt) <= 10:
                            vp_ext = v_map.get(ext_pt)
                            if vp_ext is None and not is_ext_ok and ext_pt in extra_meta:
                                vp_ext = _enroll_vocab_if_needed(state, v_map, ext_pt, extra_meta, "red")
                            if vp_ext is not None:
                                vp_ext["seen"] = int(vp_ext.get("seen") or 0) + 1
                                if is_ext_ok:
                                    prev_vd = str(vp_ext.get("last_ok_date") or "").replace("-", "")[:8]
                                    if prev_vd != day_tag_g:
                                        vp_ext["streak"] = min(3, int(vp_ext.get("streak") or 0) + 1)
                                        vp_ext["last_ok_date"] = day_tag_g
                                        vp_ext["status"] = "green" if vp_ext["streak"] >= 3 else "yellow"
                                else:
                                    vp_ext["wrong"] = int(vp_ext.get("wrong") or 0) + 1
                                    vp_ext["last_ng_date"] = day_tag_g
                                    if vp_ext.get("status") != "green":
                                        vp_ext["status"] = "red"
                                        vp_ext["streak"] = 0
                    continue

                # Post-Listening 5-Min Contextual Review ("RV:<id>"):
                # - "听后复盘:过": log episodic verification without falsely inflating cross-day 3/3 true green
                # - "听后复盘:重学" / "听后复盘:再过": prioritize into tomorrow's Quiz/Vocab + hold podcast pure-JA lock for 1 gentle re-bridge!
                if rec_id.startswith("RV:") or choice.startswith("听后复盘:"):
                    day_tag_rv = _iso_to_day_tag(ts, fallback_day_tag)
                    day_iso_rv = f"{day_tag_rv[:4]}-{day_tag_rv[4:6]}-{day_tag_rv[6:8]}" if len(day_tag_rv) == 8 else ""
                    if choice in ("听后复盘:重学", "听后复盘:再过") and pt:
                        applied += 1
                        rq = state.setdefault("radio_relearn_queue", {})
                        rq[pt] = max(str(rq.get(pt) or ""), day_tag_rv)
                        _rv_pid = rec_id.split("RVR-", 1)[1] if "RVR-" in rec_id else ""
                        if _rv_pid in n2_g_id_map or pt in n2_g_map:
                            _n2rp = n2_g_id_map.get(_rv_pid) or n2_g_map.get(pt)
                            _n2rp["status"] = "orange"
                            _n2rp["streak"] = min(1, _cur_streak(_n2rp))
                            _n2rp["last_ng_date"] = day_tag_rv
                        elif pt in g_map:
                            g_map[pt]["status"] = "orange"
                            g_map[pt]["streak"] = min(1, _cur_streak(g_map[pt]))
                            g_map[pt]["last_ng_date"] = day_tag_rv
                        elif pt in h_map or pt in h_name_map:
                            hp = h_map.get(pt) or h_name_map.get(pt)
                            hp["status"] = "orange"
                            hp["streak"] = min(1, _cur_streak(hp))
                            hp["last_ng_date"] = day_tag_rv
                        elif pt in l_map or pt in l_name_map:
                            lp = l_map.get(pt) or l_name_map.get(pt)
                            lp["status"] = "orange"
                            lp["streak"] = min(1, _cur_streak(lp))
                            lp["last_ng_date"] = day_tag_rv
                        else:
                            vp = v_map.get(pt) or _enroll_vocab_if_needed(state, v_map, pt, extra_meta, "red")
                            if vp is not None:
                                vp["status"] = "red"
                                vp["streak"] = min(1, _cur_streak(vp))
                                vp["last_ng_date"] = day_tag_rv
                        try:
                            import immersion_vocab_engine as _ive_rv
                            _ive_rv.flag_relearn_words([pt], day_iso_rv or "2026-11-22")
                        except Exception:
                            pass
                    elif pt and choice == "听后复盘:过":
                        rv_ok = state.setdefault("radio_verified_points", {})
                        rv_ok[pt] = max(str(rv_ok.get(pt) or ""), day_tag_rv)
                    elif pt and choice == "听后复盘:快过存疑":
                        rv_fast = state.setdefault("radio_fast_skip_points", {})
                        rv_fast[pt] = max(str(rv_fast.get(pt) or ""), day_tag_rv)
                    continue

                # Grammar Mini-Podcast Completion ("GPOD:<gid>", choice="语法微课:听完")
                if rec_id.startswith("GPOD:") or choice.startswith("语法微课:"):
                    applied += 1
                    gid_gp = rec_id[5:].strip() if rec_id.startswith("GPOD:") else pt
                    day_tag_gp = _iso_to_day_tag(ts, fallback_day_tag)
                    if gid_gp:
                        gp_heard = state.setdefault("gpod_heard", {})
                        gp_heard[gid_gp] = max(str(gp_heard.get(gid_gp) or ""), day_tag_gp)
                    continue

                # Never auto-promote passive timer events
                if choice == "闪卡:顺过":
                    continue

                # Grammar Self-Audit 4-Step Cognitive Spectrum ("GA-<id>", choice="盘点:陌生|易混|看懂|本能")
                is_ga_rec = rec_id.startswith("GA-") or choice.startswith("盘点:")
                if is_ga_rec:
                    applied += 1
                    day_tag = _iso_to_day_tag(ts, fallback_day_tag)
                    ts_sec = 0
                    try:
                        ts_sec = int(datetime.datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp())
                    except Exception:
                        ts_sec = int(datetime.datetime.now(PT_TZ).timestamp())
                    _sub_henkei = {
                        "G-116a": "K-001", "G-116b": "K-003", "G-116c": "K-002",
                        "G-116d": "K-004", "G-116e": "K-005", "G-116f": "K-008",
                        "G-119a": "K-014", "G-119b": "K-013", "G-119c": "K-011",
                        "G-119d": "K-010", "G-119e": "K-012", "G-119f": "K-016",
                        "G-119g": "K-019", "G-119h": "K-017",
                        "G-117a": "K-006", "G-117b": "K-045", "G-117c": "K-023",
                    }
                    _verdict_rank = {"blank": 1, "confuse": 2, "passive": 3, "instinct": 4}
                    gid_only = rec_id[3:].strip() if rec_id.startswith("GA-") else ""
                    base_gid = re.sub(r"[a-z]+$", "", gid_only)
                    is_sub_gid = bool(gid_only and base_gid and base_gid != gid_only)
                    g_item = g_map.get(pt)
                    if g_item is None and gid_only:
                        g_item = next((x for x in state.get("grammar_points", []) if x.get("id") in (gid_only, base_gid)), None)
                    c_verdict = (
                        "blank" if choice in ("盘点:陌生", "盘点:不熟")
                        else ("confuse" if choice in ("盘点:易混", "盘点:模糊")
                              else ("passive" if choice == "盘点:看懂"
                                    else ("instinct" if choice in ("盘点:本能", "盘点:稳熟") else "")))
                    )
                    if g_item is not None and c_verdict:
                        if is_sub_gid:
                            sub_map = g_item.setdefault("sub_audits", {})
                            prev_sub = sub_map.get(gid_only) or {}
                            if ts_sec >= int(prev_sub.get("ts") or 0):
                                sub_map[gid_only] = {
                                    "verdict": c_verdict,
                                    "code": _verdict_rank[c_verdict],
                                    "ts": ts_sec,
                                    "date": day_tag,
                                }
                            hk_id = _sub_henkei.get(gid_only)
                            if hk_id and hk_id in h_map:
                                hp_sub = h_map[hk_id]
                                if c_verdict == "blank":
                                    hp_sub["status"] = "red"; hp_sub["streak"] = 0; hp_sub["last_ng_date"] = day_tag
                                elif c_verdict == "confuse":
                                    hp_sub["status"] = "orange"; hp_sub["streak"] = 0; hp_sub["last_ng_date"] = day_tag
                                elif c_verdict == "passive":
                                    hp_sub["status"] = "yellow"; hp_sub["streak"] = 2; hp_sub["last_ok_date"] = ""
                                elif c_verdict == "instinct":
                                    hp_sub["status"] = "green"; hp_sub["streak"] = 3; hp_sub["last_ok_date"] = day_tag
                            active_subs = [v for v in sub_map.values() if int(v.get("code") or 0) > 0]
                            eff_verdict = min(active_subs, key=lambda v: int(v["code"]))["verdict"] if active_subs else c_verdict
                        else:
                            eff_verdict = c_verdict
                        if eff_verdict == "blank":
                            g_item["status"] = "red"
                            g_item["streak"] = 0
                            g_item["last_ng_date"] = day_tag
                            g_item["audit_verdict"] = "blank"
                            g_item["audit_date"] = day_tag
                            g_item["audit_ts"] = max(int(g_item.get("audit_ts") or 0), ts_sec)
                        elif eff_verdict == "confuse":
                            g_item["status"] = "orange"
                            g_item["streak"] = 0
                            g_item["last_ng_date"] = day_tag
                            g_item["audit_verdict"] = "confuse"
                            g_item["audit_date"] = day_tag
                            g_item["audit_ts"] = max(int(g_item.get("audit_ts") or 0), ts_sec)
                        elif eff_verdict == "passive":
                            g_item["status"] = "yellow"
                            g_item["streak"] = 2
                            g_item["last_ok_date"] = ""
                            g_item["audit_verdict"] = "passive"
                            g_item["audit_date"] = day_tag
                            g_item["audit_ts"] = max(int(g_item.get("audit_ts") or 0), ts_sec)
                        elif eff_verdict == "instinct":
                            g_item["status"] = "green"
                            g_item["streak"] = 3
                            g_item["last_ok_date"] = day_tag
                            g_item["audit_verdict"] = "instinct"
                            g_item["audit_date"] = day_tag
                            g_item["audit_ts"] = max(int(g_item.get("audit_ts") or 0), ts_sec)
                    continue

                applied += 1
                day_tag = _iso_to_day_tag(ts, fallback_day_tag)
                ok = is_correct
                again = str(rec.get("ask_again", "")).lower() == "true" or rec.get("ask_again") is True
                instant_seal = choice in ("记词:太熟", "记词:快筛直过", "闪卡:太熟", "Grok:不用再考")

                _n2_base_id = rec_id.split("-V", 1)[0] if rec_id.startswith("N2G-") else ""
                if (_n2_base_id in n2_g_id_map or (rec_id.startswith("N2G-") and pt in n2_g_map) or (pt in n2_g_map and pt not in g_map)) and not is_vocab_card:
                    _n2p = n2_g_id_map.get(_n2_base_id) or n2_g_map.get(pt)
                    if _n2p is not None:
                        _apply_cross_day_step(_n2p, day_tag, ok, again, instant_seal)
                elif pt in g_map and not is_vocab_card:
                    _apply_cross_day_step(g_map[pt], day_tag, ok, again, instant_seal)
                elif (pt in h_map or pt in h_name_map) and not is_vocab_card:
                    hp = h_map.get(pt) or h_name_map.get(pt)
                    _apply_cross_day_step(hp, day_tag, ok, again, instant_seal)
                elif (rec_id in l_map or pt in l_map or pt in l_name_map) and not is_vocab_card:
                    lp = l_map.get(rec_id) or l_map.get(pt) or l_name_map.get(pt)
                    _apply_cross_day_step(lp, day_tag, ok, again, instant_seal)
                else:
                    vp = v_map.get(pt)
                    if vp is None and (is_vocab_card or src == "grok" or pt in extra_meta):
                        vp = _enroll_vocab_if_needed(state, v_map, pt, extra_meta, "red")
                    if vp is not None:
                        vp["seen"] = vp.get("seen", 0) + 1
                        if not ok and not instant_seal:
                            vp["wrong"] = vp.get("wrong", 0) + 1
                        _apply_cross_day_step(vp, day_tag, ok, again, instant_seal)

    # Reconcile latest post-epoch masteryOverrides, grammarAudit, tappedWords & ritual progress from cloud_state_snapshot.json
    if os.path.exists(SNAPSHOT_PATH):
        try:
            with open(SNAPSHOT_PATH, encoding="utf-8") as sf:
                snap = json.load(sf)
            g_id_map = {p["id"]: p for p in state.get("grammar_points", []) if p.get("id")}
            _code_to_verdict = {1: "blank", 2: "confuse", 3: "passive", 4: "instinct"}
            _sub_henkei_snap = {
                "G-116a": "K-001", "G-116b": "K-003", "G-116c": "K-002",
                "G-116d": "K-004", "G-116e": "K-005", "G-116f": "K-008",
                "G-119a": "K-014", "G-119b": "K-013", "G-119c": "K-011",
                "G-119d": "K-010", "G-119e": "K-012", "G-119f": "K-016",
                "G-119g": "K-019", "G-119h": "K-017",
                "G-117a": "K-006", "G-117b": "K-045", "G-117c": "K-023",
            }
            for gk, gv in (snap.get("grammarAudit") or {}).items():
                if not (isinstance(gv, list) and len(gv) >= 2):
                    continue
                code_i = int(gv[0] or 0)
                ts_i = int(gv[1] or 0)
                day_s = str(gv[2] if len(gv) >= 3 else "") or fallback_day_tag
                base_gk = re.sub(r"[a-z]+$", "", gk)
                is_sub = bool(base_gk and base_gk != gk)
                g_item = g_id_map.get(gk) or g_id_map.get(base_gk) or g_map.get(gk)
                if g_item is None or ts_i < MIN_REAL_TS:
                    continue
                if is_sub:
                    sub_map = g_item.setdefault("sub_audits", {})
                    prev_sub = sub_map.get(gk) or {}
                    if ts_i <= int(prev_sub.get("ts") or 0):
                        continue
                    if code_i in _code_to_verdict:
                        sub_map[gk] = {"verdict": _code_to_verdict[code_i], "code": code_i, "ts": ts_i, "date": day_s}
                    elif code_i == 0:
                        sub_map[gk] = {"verdict": "", "code": 0, "ts": ts_i, "date": day_s}
                    hk_id = _sub_henkei_snap.get(gk)
                    if hk_id and hk_id in h_map and code_i in _code_to_verdict:
                        hp_sub = h_map[hk_id]
                        if code_i == 1:
                            hp_sub["status"] = "red"; hp_sub["streak"] = 0; hp_sub["last_ng_date"] = day_s
                        elif code_i == 2:
                            hp_sub["status"] = "orange"; hp_sub["streak"] = 0; hp_sub["last_ng_date"] = day_s
                        elif code_i == 3:
                            hp_sub["status"] = "yellow"; hp_sub["streak"] = 2; hp_sub["last_ok_date"] = ""
                        elif code_i == 4:
                            hp_sub["status"] = "green"; hp_sub["streak"] = 3; hp_sub["last_ok_date"] = day_s
                    active_codes = [int(v.get("code") or 0) for v in sub_map.values() if int(v.get("code") or 0) > 0]
                    eff_code = min(active_codes) if active_codes else 0
                else:
                    if ts_i <= int(g_item.get("audit_ts") or 0):
                        continue
                    eff_code = code_i
                if eff_code == 1:
                    g_item["audit_verdict"] = "blank"
                    g_item["status"] = "red"
                    g_item["streak"] = 0
                    g_item["last_ng_date"] = day_s
                elif eff_code == 2:
                    g_item["audit_verdict"] = "confuse"
                    g_item["status"] = "orange"
                    g_item["streak"] = 0
                    g_item["last_ng_date"] = day_s
                elif eff_code == 3:
                    g_item["audit_verdict"] = "passive"
                    g_item["status"] = "yellow"
                    g_item["streak"] = 2
                    g_item["last_ok_date"] = ""
                elif eff_code == 4:
                    g_item["audit_verdict"] = "instinct"
                    g_item["status"] = "green"
                    g_item["streak"] = 3
                    g_item["last_ok_date"] = day_s
                elif eff_code == 0:
                    g_item.pop("audit_verdict", None)
                g_item["audit_date"] = day_s
                g_item["audit_ts"] = max(int(g_item.get("audit_ts") or 0), ts_i)
                applied += 1

            # Build ground-truth (key, day_tag) outcomes from practice_log.jsonl so a stale or buggy
            # client masteryOverride can NEVER overwrite a verified clean pass back to 0/3 or downgrade streak!
            log_day_outcomes: dict[tuple[str, str], dict[str, int]] = {}
            if os.path.exists(LOG_PATH):
                try:
                    with open(LOG_PATH, encoding="utf-8") as _lf_chk:
                        for _raw_ln in _lf_chk:
                            _raw_ln = _raw_ln.strip()
                            if not _raw_ln:
                                continue
                            try:
                                _rec_c = json.loads(_raw_ln)
                            except Exception:
                                continue
                            _rid_c = str(_rec_c.get("id") or "")
                            if not _rid_c or _rid_c.startswith(("LK:", "HES:", "SPK:", "SLIP:", "MP:", "SHAD:", "RET432:", "READ:", "TUTOR_USE:", "CLINIC:", "DICT:", "RADIO_FB:", "ENG:", "N3_SCORE:", "GPT_OK:", "GPT_WEAK:", "GROK_OK:", "GROK_WEAK:", "GPT_LOG:")):
                                continue
                            _ts_c = str(_rec_c.get("ts") or "")
                            if not _ts_c or not _ts_c[0].isdigit():
                                continue
                            _d_c = _iso_to_day_tag(_ts_c, "")
                            if not _d_c:
                                continue
                            _pt_c = str(_rec_c.get("point") or "").strip()
                            _ch_c = str(_rec_c.get("choice") or "").strip()
                            if _rid_c.startswith("GA-"):
                                if _ch_c in ("盘点:陌生", "盘点:易混", "盘点:不熟", "盘点:模糊"):
                                    for _k_c in (_pt_c, _rid_c[3:]):
                                        if _k_c:
                                            _slot = log_day_outcomes.setdefault((_k_c, _d_c), {"ok": 0, "ng": 0})
                                            _slot["ng"] += 1
                                continue
                            _ok_c = (str(_rec_c.get("correct", "")).lower() == "true" or _rec_c.get("correct") is True) and not (str(_rec_c.get("ask_again", "")).lower() == "true" or _rec_c.get("ask_again") is True)
                            if _ch_c in ("不确定", "记词:没记住", "闪卡:没记住", "听后复盘:重学", "听后复盘:再过"):
                                _ok_c = False
                            _keys_c = {_pt_c} if _pt_c else set()
                            if _rid_c.startswith("VC-"):
                                _keys_c.add(_rid_c[3:])
                            for _k_c in _keys_c:
                                _slot = log_day_outcomes.setdefault((_k_c, _d_c), {"ok": 0, "ng": 0})
                                if _ok_c:
                                    _slot["ok"] += 1
                                else:
                                    _slot["ng"] += 1
                except Exception:
                    pass

            ov_seen = state.setdefault("_applied_override_ts", {})
            for mk, mv in (snap.get("masteryOverrides") or {}).items():
                if not (isinstance(mv, list) and len(mv) >= 2):
                    continue
                tier = str(mv[0] or "")
                ts_i = int(mv[1] or 0)
                if ts_i < TRUE_GREEN_EPOCH or ts_i <= int(ov_seen.get(mk) or 0):
                    continue
                target_item = None
                if mk in n2_g_id_map or (mk in n2_g_map and mk not in g_map):
                    target_item = n2_g_id_map.get(mk) or n2_g_map.get(mk)
                elif mk in g_map:
                    target_item = g_map[mk]
                elif mk in h_map or mk in h_name_map:
                    target_item = h_map.get(mk) or h_name_map.get(mk)
                elif mk in l_map or mk in l_name_map:
                    target_item = l_map.get(mk) or l_name_map.get(mk)
                else:
                    target_item = v_map.get(mk) or _enroll_vocab_if_needed(state, v_map, mk, extra_meta, "red")
                if target_item is not None:
                    _item_keys = tuple(
                        x for x in (
                            mk,
                            str(target_item.get("id") or ""),
                            str(target_item.get("name") or ""),
                            str(target_item.get("word") or ""),
                            str(target_item.get("point") or ""),
                        ) if x
                    )
                    if _apply_tier_override(target_item, tier, log_day_outcomes=log_day_outcomes, item_keys=_item_keys):
                        applied += 1
                    ov_seen[mk] = ts_i

            for surf, lobj in (snap.get("wordLookups") or {}).items():
                if isinstance(lobj, dict) and surf:
                    wlk = state.setdefault("word_lookups", {})
                    cur_lk = wlk.get(surf) or {"count": 0, "last_ts": "", "contexts": []}
                    ctxs = list(dict.fromkeys(list(cur_lk.get("contexts") or []) + list(lobj.get("contexts") or [])))[-12:]
                    wlk[surf] = {
                        "count": max(int(cur_lk.get("count") or 0), int(lobj.get("count") or 0)),
                        "last_ts": max(str(cur_lk.get("last_ts") or ""), str(lobj.get("last_ts") or "")),
                        "contexts": ctxs,
                    }

            dates = snap.get("dates") or {}
            if dates:
                latest_d = sorted(dates.keys())[-1]
                day = dates.get(latest_d) or {}
                for tw in day.get("tappedWords") or []:
                    tw_s = str(tw or "").strip()
                    if tw_s:
                        wlk = state.setdefault("word_lookups", {})
                        wlk.setdefault(tw_s, {"count": 1, "last_ts": latest_d, "contexts": [f"date:{latest_d}"]})
                r_at = int(day.get("resetAt") or 0)
                g_cnt = sum(
                    1
                    for pid, gts in (day.get("greenAt") or {}).items()
                    if int(gts or 0) >= MIN_REAL_TS
                    and int(gts or 0) > r_at
                    and int(gts or 0) >= int((day.get("retestAt") or {}).get(pid) or 0)
                )
                fp = day.get("flashProg") if isinstance(day.get("flashProg"), list) else [0, 0, 0, 0]
                fp = [int(x or 0) for x in (fp + [0, 0, 0, 0])[:4]]
                gp = day.get("gaProg") if isinstance(day.get("gaProg"), list) else [0, 0, 0, 0]
                gp = [int(x or 0) for x in (gp + [0, 0, 0, 0])[:4]]
                ga_total = sum(1 for x in state.get("grammar_points", []) if x.get("audit_verdict"))
                state["daily_rituals"] = {
                    "date": latest_d,
                    "quiz_green": g_cnt,
                    "radio_max_sec": int(day.get("radioMaxSec") or 0),
                    "flash_seen": fp[0],
                    "flash_target": fp[1],
                    "flash_done": bool(fp[2] > 0),
                    "ga_seen": gp[0],
                    "ga_target": gp[1],
                    "ga_done": bool(gp[2] > 0),
                    "ga_total_audited": ga_total,
                }
        except Exception:
            pass

    state["_processed_log_ts"] = sorted(seen_ts)[-5000:]
    reconcile_adaptive_telemetry(state, fallback_day_tag)

    # Compile live 14-day cross-AI progress summary (ChatGPT + Grok + Gemini) for App, Researcher & Grok Brief
    ext_diag = state.get("external_ai_diagnoses") or []
    try:
        ref_d = datetime.date(int(fallback_day_tag[:4]), int(fallback_day_tag[4:6]), int(fallback_day_tag[6:8]))
    except Exception:
        ref_d = datetime.datetime.now(PT_TZ).date()
    ext_sum: dict[str, dict] = {
        "chatgpt": {"ok": [], "weak": [], "notes": [], "days": set(), "last_date": ""},
        "grok": {"ok": [], "weak": [], "notes": [], "days": set(), "last_date": ""},
    }
    def _sanitize_external_point(raw_pt: str) -> str:
        s = str(raw_pt or "").strip().strip("「」『』()（） ")
        s = re.sub(r"^(?:词汇早间|词汇晚间|词汇午间|词汇|语法|读音坑|单词)\s+", "", s).strip()
        if not s or len(s) > 16:
            return ""
        noise_tokens = (
            "缺失", "未答", "题卡", "轮次", "未確認", "新規確認", "造句", "の使い方",
            "返答", "説明", "の区別", "の助詞", "文化 ", "po0", "sp0", "t45s", "语法", "词汇",
            "先生は", "この一文", "意味の", "意味は", "文法を使", "无题",
        )
        if any(nt in s for nt in noise_tokens):
            return ""
        if re.fullmatch(r"\d+", s):
            return ""
        if not re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", s):
            return ""
        return s

    pit_words_all: list[str] = []
    for e in ext_diag:
        if not isinstance(e, dict):
            continue
        ed = str(e.get("date") or "").replace("-", "")[:8]
        if len(ed) == 8 and ed.isdigit():
            try:
                if (ref_d - datetime.date(int(ed[:4]), int(ed[4:6]), int(ed[6:8]))).days > 14:
                    continue
            except Exception:
                pass
        esrc = str(e.get("source") or "chatgpt").lower()
        bkt = ext_sum["grok"] if esrc == "grok" else ext_sum["chatgpt"]
        ekind = str(e.get("kind") or "")
        ept = _sanitize_external_point(str(e.get("point") or ""))
        enote = str(e.get("note") or "").strip()
        if ed:
            bkt["days"].add(ed)
            if ed > bkt["last_date"]:
                bkt["last_date"] = ed
        if ekind == "ok" and ept:
            if ept not in bkt["ok"]:
                bkt["ok"].append(ept)
        elif ekind == "weak" and ept:
            if ept not in bkt["weak"]:
                bkt["weak"].append(ept)
            if len(ept) <= 8 and not ept.startswith(("〜", "～")) and " " not in ept and ept not in pit_words_all:
                pit_words_all.append(ept)
        elif ekind == "note" and enote:
            if enote not in bkt["notes"]:
                bkt["notes"].append(enote)
    # Remove items from weak if later cleared on a newer date by the same source
    state["external_ai_summary"] = {
        "chatgpt": {
            "days": len(ext_sum["chatgpt"]["days"]),
            "ok": ext_sum["chatgpt"]["ok"][-24:],
            "weak": ext_sum["chatgpt"]["weak"][-16:],
            "notes": ext_sum["chatgpt"]["notes"][-5:],
            "last_date": ext_sum["chatgpt"]["last_date"],
        },
        "grok": {
            "days": len(ext_sum["grok"]["days"]),
            "ok": ext_sum["grok"]["ok"][-24:],
            "weak": ext_sum["grok"]["weak"][-16:],
            "notes": ext_sum["grok"]["notes"][-5:],
            "last_date": ext_sum["grok"]["last_date"],
        },
        "pit_words": pit_words_all[-16:],
    }
    return applied


def reconcile_adaptive_telemetry(state: dict, fallback_day_tag: str = "") -> None:
    """
    Adaptive Engine v7.0 Closed-Loop Hygiene:
    1. Auto-decay `radio_relearn_queue`, `hesitant_points`, `radio_fast_skip_points`, and resolved `speaking_practice.slips`
       once the learner cleanly passes on a later study date or reaches True Green (3/3) — zero permanent stale scars!
    2. Build active `confusion_pairs` from real wrong quiz choices in `practice_log.jsonl` (excluding "不确定")
       so Quiz, Speaking, Auto-Authoring, and Grok target the EXACT distractor he actually confuses!
    """
    item_by_key: dict[str, dict] = {}
    for p in state.get("grammar_points", []):
        if p.get("name"):
            item_by_key[p["name"]] = p
    for p in state.get("n2_grammar_points", []):
        if not isinstance(p, dict):
            continue
        if p.get("id"):
            item_by_key[p["id"]] = p
        if p.get("point"):
            item_by_key[p["point"]] = p
        if p.get("name"):
            item_by_key[p["name"]] = p
    for p in state.get("henkei_points", []):
        if p.get("id"):
            item_by_key[p["id"]] = p
        if p.get("name"):
            item_by_key[p["name"]] = p
    for p in state.get("listening_points", []):
        if p.get("id"):
            item_by_key[p["id"]] = p
        if p.get("name"):
            item_by_key[p["name"]] = p
    for p in state.get("vocab_tracked", []):
        if p.get("word"):
            item_by_key[p["word"]] = p

    def _is_green_or_later_clean_pass(key: str, ref_day: str) -> bool:
        it = item_by_key.get(key)
        if not it:
            return False
        if it.get("status") == "green":
            return True
        ok_d = str(it.get("last_ok_date") or "").replace("-", "")[:8]
        ng_d = str(it.get("last_ng_date") or "").replace("-", "")[:8]
        ref_clean = str(ref_day or "").replace("-", "")[:8]
        return bool(ok_d and ref_clean and ok_d > ref_clean and (not ng_d or ok_d > ng_d))

    # 1) Auto-decay radio_relearn_queue
    rq = state.get("radio_relearn_queue")
    if isinstance(rq, dict):
        for k in list(rq.keys()):
            if _is_green_or_later_clean_pass(k, str(rq.get(k) or "")):
                rq.pop(k, None)

    # 2) Auto-decay hesitant_points once green or answered fast on a later study date
    hes = state.get("hesitant_points")
    if isinstance(hes, dict):
        for k in list(hes.keys()):
            if _is_green_or_later_clean_pass(k, str(hes.get(k) or "")):
                hes.pop(k, None)

    # 3) Auto-decay radio_fast_skip_points once green, verified, or passed cleanly later
    rv_ok = state.get("radio_verified_points") or {}
    rv_fast = state.get("radio_fast_skip_points")
    if isinstance(rv_fast, dict):
        for k in list(rv_fast.keys()):
            f_day = str(rv_fast.get(k) or "").replace("-", "")[:8]
            v_day = str(rv_ok.get(k) or "").replace("-", "")[:8]
            if _is_green_or_later_clean_pass(k, f_day) or (v_day and f_day and v_day >= f_day):
                rv_fast.pop(k, None)

    # 4) Rebuild active `confusion_pairs` (real wrong option selections, never "不确定", never ★ star-order chunks, never correct answers, retired once green)
    _star_qids: set[str] = set()
    _ans_by_qid: dict[str, str] = {}
    try:
        import adaptive_bank as _ab_cp
        for _c in (
            list(getattr(_ab_cp, "EXTRA_PRIMARY_CARDS", []))
            + list(getattr(_ab_cp, "NEW_PRIMARY_CARDS", []))
            + list(getattr(_ab_cp, "VARIANT_CARDS", []))
            + list(getattr(_ab_cp, "NEW_VARIANT_CARDS", []))
        ):
            if isinstance(_c, dict) and _c.get("id"):
                _cid = str(_c["id"])
                if "★" in str(_c.get("prompt") or ""):
                    _star_qids.add(_cid)
                if _c.get("answer"):
                    _ans_by_qid[_cid] = str(_c["answer"]).strip()
    except Exception:
        pass
    conf_counts: dict[str, dict[str, int]] = {}
    conf_last_day: dict[str, str] = {}
    skip_choice_prefixes = ("记词:", "闪卡:", "盘点:", "听后复盘:", "语法微课:", "开口:", "试读:", "Grok:", "N3实考:")
    if os.path.exists(LOG_PATH):
        try:
            with open(LOG_PATH, encoding="utf-8") as lf:
                for line in lf:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        rec = json.loads(line)
                    except Exception:
                        continue
                    rec_id = str(rec.get("id") or rec.get("question_id") or "").strip()
                    if not rec_id or rec_id.startswith(("LK:", "HES:", "SPK:", "RV:", "GPOD:", "RADIO_FB:", "ENG:", "N3_SCORE:", "GA-", "VC-", "FLASH-", "GROK-", "N3L-", "N3-L", "L-", "CLINIC:", "DICT:", "MP:", "SL:", "CD:", "MR:", "R432:")):
                        continue
                    inner_id = rec_id[5:].strip() if rec_id.startswith("MOCK:") else rec_id
                    if inner_id.startswith(("N3L-", "N3-L", "L-")) or inner_id in _star_qids:
                        continue
                    is_ok = str(rec.get("correct", "")).lower() == "true" or rec.get("correct") is True
                    if is_ok:
                        continue
                    pt = str(rec.get("point") or "").strip()
                    ch = str(rec.get("choice") or "").strip()
                    if ch.startswith("模拟错:"):
                        ch = ch[len("模拟错:"):].strip()
                    if not pt or not ch or ch in ("不确定", "未作答") or ch.startswith(skip_choice_prefixes) or len(ch) > 14 or "。" in ch:
                        continue
                    if inner_id in _ans_by_qid and ch == _ans_by_qid[inner_id]:
                        continue
                    if pt in SKIP_VOCAB_ENROLL or pt.startswith("N3L-"):
                        continue
                    # Must contain at least one kana character (filters out old Chinese translation choices)
                    if not re.search(r"[\u3040-\u30ff]", ch):
                        continue
                    # Ignore self-echo (normalized without 〜 / punctuation / trailing だ)
                    pt_norm = re.sub(r"[〜～\-－（）\(\)・／/\s]", "", pt)
                    ch_norm = re.sub(r"[〜～\-－（）\(\)・／/\s]", "", ch)
                    if (
                        ch == pt
                        or ch_norm == pt_norm
                        or (pt_norm.rstrip("だ") and ch_norm.rstrip("だ") == pt_norm.rstrip("だ"))
                        or (len(ch_norm) >= 3 and ch_norm in pt_norm)
                    ):
                        continue
                    d_tag = _iso_to_day_tag(str(rec.get("ts") or ""), fallback_day_tag)
                    cm = conf_counts.setdefault(pt, {})
                    cm[ch] = cm.get(ch, 0) + 1
                    conf_last_day[pt] = max(conf_last_day.get(pt, ""), d_tag)
        except Exception:
            pass

    active_conf: dict[str, dict] = {}
    for pt, cmap in conf_counts.items():
        it = item_by_key.get(pt)
        if it and it.get("status") == "green":
            continue
        best_ch, best_n = max(cmap.items(), key=lambda kv: (kv[1], kv[0]))
        active_conf[pt] = {
            "top_wrong": best_ch,
            "top_count": best_n,
            "total": sum(cmap.values()),
            "counts": dict(sorted(cmap.items(), key=lambda kv: (-kv[1], kv[0]))[:4]),
            "last_date": conf_last_day.get(pt, ""),
        }
    state["confusion_pairs"] = active_conf


def recompute_summary(state: dict) -> None:
    try:
        from fsrs_engine import backfill_all_fsrs
        backfill_all_fsrs(state, str(state.get("study_date") or "").replace("-", "")[:8])
    except Exception:
        pass
    if "vocab_tracked" in state:
        state["vocab_tracked"] = [
            x for x in state["vocab_tracked"]
            if x.get("word") and x.get("word") not in SKIP_VOCAB_ENROLL
        ]
    summary = state.setdefault("summary", {})
    groups = [
        ("grammar", "grammar_points"),
        ("henkei", "henkei_points"),
        ("listening", "listening_points"),
        ("vocab", "vocab_tracked"),
    ]
    if state.get("n2_grammar_points"):
        groups.append(("n2_grammar", "n2_grammar_points"))
    for key, arr_key in groups:
        items = state.get(arr_key, [])
        sec = summary.setdefault(key, {})
        for st in ("green", "yellow", "orange", "red", "gray"):
            cnt = sum(1 for x in items if x.get("status") == st)
            sec[st] = cnt
        sec["total"] = len(items)


def write_cloud_grok_brief(state: dict) -> None:
    """
    Writes a 100% Zero-PII, live cloud briefing (`grok_daily_brief.md` + `.json`)
    served on GitHub Pages (`https://tango13ucla.github.io/n3-audio-tutor/grok_daily_brief.md`)
    so Grok's 07:30 PT morning planner ALWAYS gets fresh cross-channel mastery priorities
    even if Mac mini is asleep!
    """
    cfg = {}
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, encoding="utf-8") as f:
                cfg = json.load(f)
        except Exception:
            pass
    grok_topic = str(cfg.get("grok_ntfy_topic") or "").strip()

    def bucket(items, fmt_fn):
        res = {"red": [], "orange": [], "yellow_1": [], "yellow_2": [], "green": []}
        for x in items:
            st = x.get("status", "gray")
            lbl = fmt_fn(x)
            if st == "red":
                res["red"].append(lbl)
            elif st == "orange":
                res["orange"].append(lbl)
            elif st == "yellow":
                if int(x.get("streak") or 1) >= 2:
                    res["yellow_2"].append(lbl)
                else:
                    res["yellow_1"].append(lbl)
            elif st == "green":
                res["green"].append(lbl)
        return res

    g_b = bucket(state.get("grammar_points", []), lambda x: x["name"])
    h_b = bucket(
        [x for x in state.get("henkei_points", []) if x.get("status") != "gray"],
        lambda x: f"{x['id']} {x['name']}",
    )
    l_b = bucket(
        [x for x in state.get("listening_points", []) if x.get("status") != "gray"],
        lambda x: f"{x['id']} {x['name']}",
    )
    v_b = bucket(state.get("vocab_tracked", []), lambda x: x["word"])

    ga_counts = {"blank": 0, "confuse": 0, "passive": 0, "instinct": 0}
    for x in state.get("grammar_points", []):
        av = str(x.get("audit_verdict") or "")
        if av in ga_counts:
            ga_counts[av] += 1
    ga_audited = sum(ga_counts.values())

    conf_raw = state.get("confusion_pairs") or {}
    top_conf = [
        {"point": k, "wrong_choice": v.get("top_wrong", ""), "count": int(v.get("total", 1))}
        for k, v in sorted(
            conf_raw.items(),
            key=lambda kv: (-int((kv[1] or {}).get("total") or 0), kv[0]),
        )[:15]
        if isinstance(v, dict) and v.get("top_wrong")
    ]

    study_date_str = str(state.get("study_date") or datetime.datetime.now(PT_TZ).date().isoformat())[:10]
    phase_info = {"phase": "n3_sprint", "track_label": "N3", "days_to_exam": int(state.get("days_left") or 0), "n2_day": 0, "is_travel_floor": False, "exam_date": "2026-12-06"}
    n2_new_grammar: list[dict] = []
    n2_review_grammar: list[dict] = []
    n2_reading_targets: list[dict] = []
    try:
        from n2_prep.n2_curriculum_engine import (
            get_phase_info as _get_pi,
            get_today_canonical_n2_grammar_plan as _get_canon_gplan,
        )
        from n2_prep.n2_grammar_syllabus import N2_GRAMMAR_SYLLABUS as _N2_SYL_LIST
        from n2_prep.n2_listening_studio import get_all_n2_kanji_reading_bank as _get_n2_rb
        from n2_prep.n2_vocab_architecture import (
            N2_COMPOUND_VERB_FAMILIES as _n2_comp_fams,
            N2_KANA_ADVERBS_AND_CONJUNCTIONS as _n2_kana_adv,
            N3_CARRYOVER_READING_WORDS as _n3_carry,
            get_kanji_onyomi_rule as _get_onyomi,
        )
        _n2_rb = _get_n2_rb()
        phase_info = _get_pi(study_date_str)
        if phase_info.get("phase") in ("n2_climb", "n1_sprint"):
            n2_day = max(1, int(phase_info.get("n2_day") or 1))
            day_tag_compact = study_date_str.replace("-", "")[:8]
            is_sprint_now = (
                ("20270613" <= day_tag_compact <= "20270704")
                or ("20271115" <= day_tag_compact <= "20271205")
            )
            n2_st_map = {
                str(p.get("point") or ""): p
                for p in (state.get("n2_grammar_points") or [])
                if isinstance(p, dict) and p.get("point")
            }
            canon_gplan = _get_canon_gplan(
                n2_day=n2_day,
                grammar_pool=_N2_SYL_LIST,
                n2_status_map=n2_st_map,
                is_travel_floor=bool(phase_info.get("is_travel_floor")),
                is_final_sprint=is_sprint_now,
                study_date_tag=study_date_str,
                is_busy_weekday=bool(phase_info.get("is_busy_weekday")),
            )
            n2_new_grammar = list(canon_gplan.get("new_grammar") or [])
            n2_review_grammar = list(canon_gplan.get("review_grammar") or [])

            green_words = set(v_b["green"])
            seen_w: set[str] = set()

            def _clean_word_token(raw_w: object) -> str:
                s = re.sub(r"^(?:词汇|读音坑|单词)\s+", "", str(raw_w or "").strip())
                s = s.strip("「」『』()（） ")
                if not s or s.startswith(("〜", "～")) or len(s) > 6 or " " in s or "の助詞" in s:
                    return ""
                if not re.fullmatch(r"[\u3040-\u30ff\u4e00-\u9fffー]+", s):
                    return ""
                return s

            # 0) Recent Grok & ChatGPT missed reading words first (up to 4 words)
            ext_sum_b = state.get("external_ai_summary") or {}
            for ew in list(ext_sum_b.get("pit_words") or []) + list((ext_sum_b.get("grok") or {}).get("weak") or []) + list((ext_sum_b.get("chatgpt") or {}).get("weak") or []):
                ws = _clean_word_token(ew)
                if ws and ws not in green_words and ws not in seen_w and re.search(r"[\u4e00-\u9fff]", ws):
                    seen_w.add(ws)
                    n2_reading_targets.append({"word": ws, "kana": "", "rule": _get_onyomi(ws, "") or "抓长音、促音与清浊音", "src": "外脑错词复抽"})
                if len(n2_reading_targets) >= 4:
                    break
            # 1) Recent App deaf-words / lookups next (up to 5 total)
            wl_raw = state.get("word_lookups") or {}
            for w_k, _ in sorted(wl_raw.items(), key=lambda kv: (-int((kv[1] or {}).get("count") or 1), kv[0])):
                ws = _clean_word_token(w_k)
                if ws and ws not in green_words and ws not in seen_w and re.search(r"[\u4e00-\u9fff]", ws):
                    seen_w.add(ws)
                    n2_reading_targets.append({"word": ws, "kana": "", "rule": _get_onyomi(ws, "") or "抓长音、促音与清浊音", "src": "耳聋词"})
                if len(n2_reading_targets) >= 5:
                    break
            # 1.5) Recent App vocab misses (cross-context repetition, up to 7 total)
            app_red_v = [
                v for v in (state.get("vocab_tracked") or [])
                if isinstance(v, dict)
                and v.get("status") in ("red", "orange")
                and _clean_word_token(v.get("word")) not in green_words
                and _clean_word_token(v.get("word")) not in seen_w
            ]
            app_red_v.sort(key=lambda v: (str(v.get("last_ng_date") or ""), int(v.get("wrong") or 0)), reverse=True)
            for rv in app_red_v[:3]:
                ws = _clean_word_token(rv.get("word"))
                if ws and ws not in seen_w and len(n2_reading_targets) < 7:
                    seen_w.add(ws)
                    n2_reading_targets.append({
                        "word": ws,
                        "kana": "",
                        "rule": _get_onyomi(ws, "") or "App记词错词跨场景复抽 · 抓读音与画面",
                        "src": "App记词错词复抽",
                    })
            # 2) N3 carryover reading traps not yet green (up to 9 total)
            for cw in _n3_carry:
                if isinstance(cw, (list, tuple)) and len(cw) >= 5:
                    ws, wk, wr = _clean_word_token(cw[0]), str(cw[1]).strip(), str(cw[4]).strip()
                elif isinstance(cw, dict):
                    ws = _clean_word_token(cw.get("word"))
                    wk = str(cw.get("kana") or "").strip()
                    wr = str(cw.get("onyomi_rule") or "").strip()
                else:
                    continue
                if ws and ws not in green_words and ws not in seen_w:
                    seen_w.add(ws)
                    n2_reading_targets.append({
                        "word": ws,
                        "kana": wk,
                        "rule": wr or _get_onyomi(ws, wk) or "抓长音、促音与清浊音",
                        "src": "N3读音清坑",
                    })
                if len(n2_reading_targets) >= 9:
                    break
            # 3) Rotating N2 Kanji reading snipers for today's n2_day (up to 13 Kanji words total -> ~70%)
            if _n2_rb:
                start_idx = ((n2_day - 1) * 5) % len(_n2_rb)
                for off in range(len(_n2_rb)):
                    rb = _n2_rb[(start_idx + off) % len(_n2_rb)]
                    ws = _clean_word_token(rb.get("word"))
                    if ws and ws not in green_words and ws not in seen_w:
                        seen_w.add(ws)
                        n2_reading_targets.append({
                            "word": ws,
                            "kana": str(rb.get("kana") or ""),
                            "rule": str(rb.get("onyomi_rule") or rb.get("why_line") or "抓长音、促音与清浊音"),
                            "src": "N2高频读音",
                        })
                    if len(n2_reading_targets) >= 13:
                        break
            # 4) Pure-Kana adverbs (3 words/day) + N2 compound verbs (2 words/day) -> fulfill Goal #3 (~30%, total 18 words/day!)
            if _n2_kana_adv:
                kana_start = ((n2_day - 1) * 3) % len(_n2_kana_adv)
                kana_added = 0
                for off in range(len(_n2_kana_adv)):
                    row = _n2_kana_adv[(kana_start + off) % len(_n2_kana_adv)]
                    ws = _clean_word_token(row[0]) if isinstance(row, (list, tuple)) and len(row) >= 3 else ""
                    if ws and ws not in green_words and ws not in seen_w:
                        seen_w.add(ws)
                        mean_zh = str(row[2]).strip()
                        ex_ja = str(row[3]).strip() if len(row) >= 4 else ""
                        n2_reading_targets.append({
                            "word": ws,
                            "kana": ws,
                            "rule": f"纯假名一秒出画面：{mean_zh}" + (f"（例：{ex_ja}）" if ex_ja else ""),
                            "src": "纯假名副词",
                        })
                        kana_added += 1
                    if kana_added >= 3:
                        break
            if isinstance(_n2_comp_fams, dict) and _n2_comp_fams:
                comp_flat = []
                for fam_lbl, fam_obj in _n2_comp_fams.items():
                    fam_short = str(fam_lbl).split("（")[0].strip()
                    for it in (fam_obj.get("items") or []):
                        if isinstance(it, (list, tuple)) and len(it) >= 3:
                            comp_flat.append((it[0], it[1], it[2], fam_short))
                if comp_flat:
                    comp_start = ((n2_day - 1) * 2) % len(comp_flat)
                    comp_added = 0
                    for off in range(len(comp_flat)):
                        cw_w, cw_k, cw_m, cw_f = comp_flat[(comp_start + off) % len(comp_flat)]
                        ws = _clean_word_token(cw_w)
                        if ws and ws not in green_words and ws not in seen_w:
                            seen_w.add(ws)
                            n2_reading_targets.append({
                                "word": ws,
                                "kana": str(cw_k).strip(),
                                "rule": f"复合动词 {cw_f} 族 · 画面：{cw_m}（先考读音再看画面）",
                                "src": "N2复合动词",
                            })
                            comp_added += 1
                        if comp_added >= 2 or len(n2_reading_targets) >= 18:
                            break
    except Exception:
        pass

    is_n2_mode = phase_info.get("phase") in ("n2_climb", "n1_sprint")
    n2_day_num = max(1, int(phase_info.get("n2_day") or 1)) if is_n2_mode else 0
    is_travel_light = bool(phase_info.get("is_travel_floor"))
    is_restart_ramp = bool(phase_info.get("is_restart_ramp"))
    is_busy_wd = bool(phase_info.get("is_busy_weekday"))
    is_lighter_sched = study_date_str >= "2026-12-22"
    weekday_zh = str(phase_info.get("weekday_zh") or "")
    if study_date_str <= "2027-02-28":
        n2_stage_name = "阶段一 · 筑基与读音清坑期（2026-12 至 2027-02）"
    elif study_date_str <= "2027-05-31":
        n2_stage_name = "阶段二 · 高频易混读音与耳聋词狙击期（2027-03 至 2027-05）"
    else:
        n2_stage_name = "阶段三 · 考前 30 天轻快保温期（2027-06 至 2027-07-04）"

    n2_g_b = bucket(state.get("n2_grammar_points", []), lambda x: str(x.get("point") or x.get("name") or x.get("id") or ""))
    grok_targets = [
        "目标一（清零 600+ 高频汉字读音盲区）：专治看汉字猜意思但读音发虚的 N3 遗留与 N2 职场财经词，练到看字 1 秒报出精确平假名（零长音/促音/清浊音错误），跨 3 天稳过即踢出词池。",
        "目标二（48 小时清剿手机 App 耳聋词）：用户在手机 App 听写精听与随身听里点出的听卡生词，次日自动进当日词池，48 小时内连抽打熟。",
        "目标三（250+ 纯假名副词与复合动词 1 秒画面）：每日固定混入纯假名副词与复合动词（占每轮约 30%），练出 1 秒中文画面直觉。",
        "目标四（紧扣唯一清单巩固 150 条新 N2 语法）：100% 对齐手机 App 当日语法与 ChatGPT 清单（短句接续填空 + 轻快二选一辨析），绝不出 200 字长阅读与偏难四选一。",
    ]

    def _fmt_gram_list(items: list[dict]) -> list[dict]:
        out = []
        for g in items:
            g_meaning = str(g.get("soul_meaning") or g.get("meaning") or "").strip()
            g_hook = str(g.get("connection") or g.get("vs_twin") or g.get("hook") or "").strip()
            out.append({
                "id": str(g.get("id") or ""),
                "point": str(g.get("point") or ""),
                "meaning": g_meaning,
                "hook": g_hook,
                "vs_twin": str(g.get("vs_twin") or "").strip(),
                "example_ja": str(g.get("example_ja") or ""),
            })
        return out

    formatted_light_grammar = _fmt_gram_list(n2_new_grammar)
    formatted_review_grammar = _fmt_gram_list(n2_review_grammar)

    ext_sum_live = state.get("external_ai_summary") or {}
    gpt_sum_live = ext_sum_live.get("chatgpt") or {}
    grok_sum_live = ext_sum_live.get("grok") or {}

    if is_lighter_sched:
        _gpt_role_txt = "重启热身期（12/22 至 12/25）休眠免打卡；旅途与常态围绕当日 1 条 N2 新语法走路聊 5 分钟，周二周三选修 3 分钟轻聊"
        _grok_role_txt = "轻装可持续节奏：重启热身（12/22 至 12/25）仅 1 轮 5 词；欧洲旅途（12/26 至 01/09）词汇 1 轮 5 题 + 语法 1 轮 2 题；回旧金山常态每天仅 2 轮（上午词汇 6 题 + 晚间语法与红词 4 题）；每周二、周三最忙轻触日仅 1 轮 5 题保手感不断档"
        _active_bots_txt = [
            "3. JLPT 词汇 Bot（常态上午 1 轮 6 题；周二周三与重启/旅途仅 1 轮 5 题）",
            "1. JLPT 语法 Bot（常态晚间 1 轮 4 题紧扣当日 1 条新语法与复习；旅途 1 轮 2 题；重启热身 12/22 至 12/25 暂休 3 天）",
        ]
    else:
        _gpt_role_txt = "常态每日 8 到 10 分钟全程 N3〜N5 简单日语互动/走路聊（围绕当日 2 条 N2 新语法）；每周二、周三最忙轻触日缩至 4 到 5 分钟轻聊当日 1 条新语法，聊完回流总账"
        _grok_role_txt = "常态每天 3 轮词汇读音与假名副词快抽（每轮 6 到 8 题）+ 每天 2 轮今日新语法与近日红点巩固微测（每轮 3 到 4 题）；每周二、周三最忙轻触日自动减为词汇 1 轮 6 题 + 语法 1 轮 2 题保手感不断档"
        _active_bots_txt = [
            "3. JLPT 词汇 Bot（常态每日 3 轮 09:00 / 14:00 / 19:00 PT，每轮 6 到 8 题；每周二、周三最忙日仅 1 轮 6 题；旅行期每日 1 轮 5 题）",
            "1. JLPT 语法 Bot（常态每日 2 轮 11:30 / 20:00 PT，每轮 3 到 4 题，与 App 今日新语法 100% 同步；每周二、周三最忙日与旅行期均仅 1 轮 2 题）",
        ]

    n2_grok_plan = {
        "director": "Antigravity + 手机 App（唯一打卡圆相与总账、听写精听、随身听、记词主阵地）",
        "chatgpt_role": _gpt_role_txt,
        "grok_role": _grok_role_txt,
        "grok_targets": grok_targets,
        "stage": n2_stage_name,
        "is_restart_ramp": is_restart_ramp,
        "is_travel_light": is_travel_light,
        "is_busy_weekday": is_busy_wd,
        "weekday_zh": weekday_zh,
        "busy_weekdays": ["周二", "周三"],
        "active_bots": _active_bots_txt,
        "dormant_bots": ["2. JLPT 单词变形 Bot（休眠）", "4. JLPT 听力 Bot（休眠，听写精听归手机 App）", "5. JLPT 日本文化 Bot（静默）"],
        "today_reading_words": n2_reading_targets,
        "today_light_grammar": formatted_light_grammar,
        "today_review_grammar": formatted_review_grammar,
        "sync_doc_title": "N2 外脑学习日志（GPT · Gemini · Grok 同步给总导演）",
    }

    brief_obj = {
        "schema": "n2-grok-cloud-brief/2" if is_n2_mode else "n3-grok-cloud-brief/1",
        "phase": phase_info.get("phase", "n3_sprint"),
        "track_label": phase_info.get("track_label", "N3"),
        "exam_date": phase_info.get("exam_date", "2026-12-06"),
        "n2_day": n2_day_num,
        "n2_stage": n2_stage_name if is_n2_mode else "",
        "is_restart_ramp": is_restart_ramp,
        "is_travel_light": is_travel_light,
        "is_busy_weekday": is_busy_wd,
        "weekday_zh": weekday_zh,
        "study_date": study_date_str,
        "updated_at": state.get("updated_at", ""),
        "days_left": int(phase_info.get("days_to_exam", state.get("days_left", 0))),
        "grok_cloud_ingest_url": f"https://ntfy.sh/{grok_topic}" if grok_topic else "",
        "n2_grok_plan": n2_grok_plan if is_n2_mode else None,
        "external_ai_summary": ext_sum_live,
        "n2_grammar": n2_g_b,
        "grammar": g_b,
        "grammar_audit": {
            "audited": ga_audited,
            "total": len(state.get("grammar_points", [])),
            **ga_counts,
        },
        "top_confusion_pairs": top_conf,
        "henkei": h_b,
        "listening": l_b,
        "vocab": v_b,
    }
    json_txt = json.dumps(brief_obj, ensure_ascii=False, indent=2) + "\n"
    assert_zero_pii_text(json_txt, "grok_daily_brief.json")
    with open(GROK_BRIEF_JSON_PATH, "w", encoding="utf-8") as f:
        f.write(json_txt)

    def join_or_none(arr: list[str]) -> str:
        return "、".join(arr) if arr else "（当前无）"

    if is_n2_mode:
        if is_restart_ramp:
            cadence_txt = (
                "重启热身期（12/22 至 12/25，找回手感优先）：词汇 Bot 今天仅推 1 轮 5 题（3 汉字读音 + 2 纯假名副词，约 90 秒），"
                "语法 Bot 暂休 3 天不发新课，绝不叠楼催更。"
            )
            vocab_sec_head = f"## 三、 今日 `3. JLPT 词汇 Bot` 优先抽查池（{len(n2_reading_targets)} 词 · 重启热身 1 轮 5 题）"
            gram_sec_head = "## 四、 今日 `1. JLPT 语法 Bot` 轻热身状态（重启期暂休 3 天 · 仅列 App 复习参考）"
            gram_r1_head = "### 今日无新语法（重启热身免新课，12/26 起恢复每天 1 条）"
            gram_r2_head = "### App 今日复习语法参考（不主动推送，避免压力）"
        elif is_lighter_sched:
            if is_busy_wd:
                cadence_txt = (
                    f"{weekday_zh or '周二/周三'}最忙轻触日（少一些但仍要碰）：今天全天仅推 1 轮 5 题（3 词汇读音 + 2 语法微测紧扣当日 1 条新语法，约 90 秒），"
                    "轻触不断档、绝不连发刷屏。"
                )
                vocab_sec_head = f"## 三、 今日 `3. JLPT 词汇 Bot` 优先抽查池（{len(n2_reading_targets)} 词 · {weekday_zh or '周二/周三'}轻触 1 轮 3 词）"
                gram_sec_head = f"## 四、 今日 `1. JLPT 语法 Bot` 轻触巩固池（{weekday_zh or '周二/周三'}并入 1 轮 2 题 · 与 App《今日新语法》100% 一致）"
                gram_r1_head = "### 今日唯一轮（当日 1 条新语法，1 道接续填空 + 1 道二选一辨析，共 2 题）"
                gram_r2_head = "### 备用复习参考（今日轻触不额外开第 2 轮）"
            elif is_travel_light:
                cadence_txt = (
                    "欧洲旅途轻保鲜模式（12/26 至 01/09）：词汇 Bot 每天 1 轮 5 题（3 汉字读音 + 2 纯假名副词），"
                    "语法 Bot 每天 1 轮 2 题（围绕当日 1 条新语法），约 2 分钟完成，绝不叠楼催更。"
                )
                vocab_sec_head = f"## 三、 今日 `3. JLPT 词汇 Bot` 优先抽查池（{len(n2_reading_targets)} 词 · 旅途轻量 1 轮 5 题）"
                gram_sec_head = "## 四、 今日 `1. JLPT 语法 Bot` 轻量巩固池（旅途 1 轮 2 题 · 与 App《今日新语法》100% 一致）"
                gram_r1_head = "### 今日唯一轮（今日 1 条新语法，1 道接续填空 + 1 道二选一辨析，共 2 题）"
                gram_r2_head = "### 备用复习参考（旅途轻装不额外开第 2 轮）"
            else:
                cadence_txt = (
                    "轻装可持续常态（周一/四/五/六/日）：全天仅 2 轮（约 3 分钟）：上午词汇 Bot 1 轮 6 题（4 汉字读音 + 2 纯假名副词）；"
                    "晚间语法 Bot 1 轮 4 题（2 题紧扣今日 1 条新语法 + 2 题复查近日巩固与红语法）。"
                    "（每周二、周三最忙日自动缩至全天仅 1 轮 5 题保手感）"
                )
                vocab_sec_head = f"## 三、 今日 `3. JLPT 词汇 Bot` 优先抽查池（{len(n2_reading_targets)} 词 · 上午 1 轮 6 题）"
                gram_sec_head = "## 四、 今日 `1. JLPT 语法 Bot` 晚间巩固池（晚间 1 轮 4 题 · 与 App《今日新语法》100% 一致）"
                gram_r1_head = "### 今日新语法（1 条，1 道接续填空 + 1 道二选一辨析，共 2 题）"
                gram_r2_head = "### 近日巩固与红语法回访（共 2 题）"
        elif is_busy_wd:
            cadence_txt = (
                f"{weekday_zh or '周二/周三'}最忙轻触日（少一些但仍要碰）：词汇 Bot 今天仅推 1 轮 6 题（4 汉字读音 + 2 纯假名副词，约 2 分钟），"
                "语法 Bot 今天仅推 1 轮 2 题（紧扣当日 1 条新语法），轻触不断档、绝不连发刷屏。"
            )
            vocab_sec_head = f"## 三、 今日 `3. JLPT 词汇 Bot` 优先抽查池（{len(n2_reading_targets)} 词 · {weekday_zh or '周二/周三'}轻触仅抽 1 轮 6 题）"
            gram_sec_head = f"## 四、 今日 `1. JLPT 语法 Bot` 轻触巩固池（{weekday_zh or '周二/周三'}仅 1 轮 2 题 · 与 App《今日新语法》100% 一致）"
            gram_r1_head = "### 今日唯一轮（11:30 或晚间顺手 · 今日 1 条新语法，1 道接续填空 + 1 道二选一辨析，共 2 题）"
            gram_r2_head = "### 备用复习参考（今日轻触不额外开第 2 轮，仅作顺带照应）"
        elif is_travel_light:
            cadence_txt = (
                "欧洲旅途轻量模式（12/14 至 01/09）：词汇 Bot 每天 1 轮 5 题（3 汉字读音 + 2 纯假名副词），"
                "语法 Bot 每天 1 轮 2 题（围绕当日 1 条新语法），绝不叠楼催更。"
            )
            vocab_sec_head = f"## 三、 今日 `3. JLPT 词汇 Bot` 优先抽查池（{len(n2_reading_targets)} 词 · 旅途轻量 1 轮 5 题）"
            gram_sec_head = "## 四、 今日 `1. JLPT 语法 Bot` 轻量巩固池（旅途 1 轮 2 题 · 与 App《今日新语法》100% 一致）"
            gram_r1_head = "### 今日唯一轮（今日 1 条新语法，1 道接续填空 + 1 道二选一辨析，共 2 题）"
            gram_r2_head = "### 备用复习参考（旅途轻装不额外开第 2 轮）"
        else:
            cadence_txt = (
                "常态充实节奏（周一/四/五/六/日）：词汇 Bot 每天 3 轮（09:00 / 14:00 / 19:00 PT，每轮 6 到 8 题，全天 18 到 24 题）；"
                "语法 Bot 每天 2 轮（11:30 午间巩固今日新语法 3 到 4 题 + 20:00 晚间复查近日巩固与红语法 3 到 4 题）。"
                "（每周二、周三最忙日自动切为词汇 1 轮 6 题 + 语法 1 轮 2 题保手感）"
            )
            vocab_sec_head = f"## 三、 今日 `3. JLPT 词汇 Bot` 优先抽查池（{len(n2_reading_targets)} 词 · 每天 3 轮，每轮 6 到 8 题）"
            gram_sec_head = "## 四、 今日 `1. JLPT 语法 Bot` 两轮巩固池（与 App《今日新语法》100% 一致）"
            gram_r1_head = "### 午间第 1 轮（11:30 PT · 今日新语法，每条 1 道接续填空 + 1 道二选一辨析，共 3 到 4 题）"
            gram_r2_head = "### 晚间第 2 轮（20:00 PT · 今日巩固复习 + 近日红语法回访，共 3 到 4 题）"
        word_bullets = [
            f"  - `{it['word']}`（{it['src']} | 规律提示：{it['rule']}）"
            for it in n2_reading_targets
        ] or ["  - `懸念`、`傾向`、`撤退`、`象徴`、`不採算`、`納得`、`予算`、`実施`"]
        if is_restart_ramp:
            gram_bullets = ["  - （重启热身 12/22 至 12/25 暂不推新语法，把 100% 心力留给找回手感）"]
        else:
            gram_bullets = [
                f"  - `{g['point']}`：{g['meaning']}" + (f"（接续：{g['hook']}）" if g["hook"] else "")
                for g in formatted_light_grammar
            ] or ["  - `〜ざるを得ない`：心里不情愿但客观形势逼着不得不做"]
        rev_gram_bullets = [
            f"  - `{g['point']}`：{g['meaning']}" + (f"（接续：{g['hook']}）" if g["hook"] else "")
            for g in formatted_review_grammar
        ]
        if is_lighter_sched:
            _redline_txt = (
                "- **总导演定位红线（铁律）**：Antigravity + 手机 App 负责唯一打卡圆相、总账、听写精听与随身听；ChatGPT（未来 Gemini）负责围绕当日 1 条新语法 5 分钟全程 N3〜N5 简单日语轻聊；**Grok 轻装可持续节奏：常态每天仅 2 轮（上午词汇 1 轮 6 题 + 晚间语法 1 轮 4 题，全天约 3 分钟），每周二、周三最忙轻触日缩至全天仅 1 轮 5 题，重启热身（12/22 至 12/25）仅推 1 轮 5 词且语法暂休 3 天，一次一题、绝不刷屏、严禁 200 字长阅读与偏难怪题。**"
            )
            _bot1_line = "- **✅ 主力激活 ① `3. JLPT 词汇 Bot`**：常态（周一/四/五/六/日）上午 **1 轮 6 题**（`09:00 PT`，约 2 分钟）；**重启热身（12/22 至 12/25）、欧洲旅途（12/26 至 01/09）与周二/周三轻触日仅推 1 轮 5 题（周二周三为 3 词 + 2 语法）**。固定配比「汉字精准平假名读音（70%，抓长音/促音/清浊音，答完一句话用普通话/粤语/上海话音读规律点破，题干严禁标假名）」+「纯假名副词与复合动词一秒画面（30%）」。严禁考中文一眼看懂的汉字字义。"
            _bot2_line = "- **✅ 主力激活 ② `1. JLPT 语法 Bot`**：常态（周一/四/五/六/日）晚间 **1 轮 4 题**（`19:30 PT`，2 题紧扣当日 1 条新语法 + 2 题复查近日巩固与红语法）；欧洲旅途（12/26 至 01/09）仅推 **1 轮 2 题**；周二/周三并入唯一轻触轮（2 题）；**重启热身（12/22 至 12/25）暂休 3 天**。**严禁出 200 字长阅读与复杂易混四选一难题**。"
            _stage1_line = "1. **阶段一 · 轻装重启与筑基清坑期（2026-12 至 2027-02）**：`12/22 至 12/25` 重启热身仅推 1 轮 5 词；`12/26 至 01/09` 欧洲旅途每天词汇 1 轮 5 题 + 语法 1 轮 2 题；`01/10` 回旧金山后每天仅 2 轮（上午词汇 6 题 + 晚间语法 4 题），周二周三仅 1 轮 5 题保手感。"
        else:
            _redline_txt = (
                "- **总导演定位红线（铁律）**：Antigravity + 手机 App 负责唯一打卡圆相、总账、听写精听与随身听；ChatGPT（未来 Gemini）负责全程 N3〜N5 简单日语互动/走路聊深挖新语法；**Grok 常态负责每天 3 轮词读音与假名副词快抽 + 每天 2 轮语法微测巩固（与 App《今日新语法》100% 同源对齐），每周二、周三最忙轻触日自动减为词汇 1 轮 6 题 + 语法 1 轮 2 题保手感不断档，一次一题、节奏明快，严禁 200 字长阅读与偏难怪题。**"
            )
            _bot1_line = "- **✅ 主力激活 ① `3. JLPT 词汇 Bot`**：常态（周一/四/五/六/日）每天 **3 轮**（`09:00 / 14:00 / 19:00 PT`），每轮 **6 到 8 题**（约 2 到 3 分钟，全天 **18 到 24 题**）；**每周二、周三最忙轻触日仅推 1 轮 6 题**（旅途期 1 轮 5 题）。固定配比「汉字精准平假名读音（70%，抓长音/促音/清浊音，答完一句话用普通话/粤语/上海话音读规律点破，题干严禁标假名）」+「纯假名副词与复合动词一秒画面（30%）」。严禁考中文一眼看懂的汉字字义。"
            _bot2_line = "- **✅ 主力激活 ② `1. JLPT 语法 Bot`**：常态（周一/四/五/六/日）每天 **2 轮**（`11:30 / 20:00 PT`），每轮 **3 到 4 题**（约 2 到 3 分钟，全天 **6 到 8 题**）；**每周二、周三最忙轻触日与旅途期均仅推 1 轮 2 题**（紧扣当日 1 条新语法）。午间轮紧扣与 App《今日新语法》完全一致的当日新语法（先 2 句画面与接续，再出短句接续填空与轻快二选一辨析）；晚间轮复查今日巩固复习与近 3 天红语法。**严禁出 200 字长阅读与复杂易混四选一难题**。"
            _stage1_line = "1. **阶段一 · 筑基与读音清坑期（2026-12 至 2027-02）**：清完 N3 遗留高频读音坑 + N2 高频职场财经词与纯假名副词；常态每日 2 轮紧扣新语法与近日巩固，每周二、周三最忙日自动降为词汇 1 轮 6 题 + 语法 1 轮 2 题，`12/14 至 01/09` 欧洲旅途非周二三切为词汇 1 轮 5 题 + 语法 1 轮 2 题。"
        lines = [
            "# JLPT N2 总导演云端实时指令单 · Grok 高频快抽执行版（Zero-PII Cloud Live Brief）",
            "",
            f"- **基准学习日**：`{study_date_str}`（{weekday_zh + ' · ' if weekday_zh else ''}N2 第 `{n2_day_num}` 天 · 距 `{brief_obj['exam_date']}` 正式 N2 考期还剩 `{brief_obj['days_left']}` 天）",
            f"- **当前所属阶段**：{n2_stage_name}",
            f"- **今日推送节律**：{cadence_txt}",
            f"- **云端自动合流更新时间**：`{brief_obj['updated_at']}`",
            _redline_txt,
            "",
            "## 一、 Grok N2 四大硬目标（2026-12-06 至 2027-07-04）",
            *[f"- {t}" for t in grok_targets],
            "",
            "## 二、 Grok N2 编制定案（2 主力激活 + 3 休眠减法 + 1 后台回流）",
            _bot1_line,
            _bot2_line,
            "- **⏸️ 休眠减负**：`2. JLPT 单词变形 Bot`、`4. JLPT 听力 Bot`、`5. JLPT 日本文化 Bot` 全部休眠，不刷屏、不制造多头欠账。",
            "- **🔄 后台协调 `0. JLPT 群`**：早 `07:30 PT` 读取本指令单分发给 2 个激活 Bot；晚 `20:45 PT` 汇总当日读错词与语法战绩回流总账。",
            "",
            vocab_sec_head,
            *word_bullets,
            f"- **🔴 历史待清红词（优先复抽）**：{join_or_none(v_b['red'])}",
            f"- **🟢 已过关免考（3/3，14 天内严禁重复出题）**：{join_or_none(v_b['green'][:40])}" + (f" 等共 {len(v_b['green'])} 词" if len(v_b["green"]) > 40 else ""),
            "",
            gram_sec_head,
            gram_r1_head,
            *gram_bullets,
            *(["", gram_r2_head, *rev_gram_bullets] if rev_gram_bullets else []),
            f"- **🔴 N2 待补红语法池（晚间轮优先复测）**：{join_or_none(n2_g_b['red'])}",
            f"- **🟢 N2 已稳过免提醒**：{join_or_none(n2_g_b['green'])}",
            f"- **🔁 近 14 天 ChatGPT 互动/走路聊联动**：稳过 {join_or_none((gpt_sum_live.get('ok') or [])[-8:])} | 待补 {join_or_none((gpt_sum_live.get('weak') or [])[-8:])}",
            f"- **🔁 近 14 天 Grok 战绩回流**：稳过 {len(grok_sum_live.get('ok') or [])} 项 | 待补优先复抽 {join_or_none((grok_sum_live.get('weak') or [])[-10:])}",
            "",
            "## 五、 210 天三阶段 Grok 演进路线（2026-12-06 至 2027-07-04）",
            _stage1_line,
            "2. **阶段二 · 易混读音与耳聋词狙击期（2027-03 至 2027-05）**：专打手机 App 听写精听与随身听点出来的真实耳聋词 + 长短音/浊音对立词；晚间轮加入近似 N2 句型轻快二选一对比，每周二、周三继续保持 1 轮轻触不断档。",
            "3. **阶段三 · 考前 30 天轻快保温期（2027-06 至 2027-07-04）**：只抽历史顽固读音红名单与高频接续快闪，把主要精力留给真题模考。",
            "",
            "## 六、 每日回流给总导演的双通道（20:45 PT）",
            "- **通道 1（Google Drive 外脑总日志）**：将当日简报按固定格式追加写入 Google Doc《N2 外脑学习日志（GPT · Gemini · Grok 同步给总导演）》：",
            "  `[N2诊断] 稳过: ... | 待补: ... | 读音坑: 词1, 词2`",
            f"- **通道 2（云端脱敏直传）**：如继续使用原直传通道，照常向 `{brief_obj['grok_cloud_ingest_url']}` 发送纯考点 JSON（严禁含任何个人隐私）：",
            '  `{"a":"n3g","r":[[表行号,"YYYY-MM-DD HH:MM","科目","题目ID","考点","对/错","还是要考/不用再考/快速题不问"]]}`',
            "",
        ]
    else:
        ga_line = (
            f"- **全表语法 4 档光谱盘点进度**：已盘 `{ga_audited}/{len(state.get('grammar_points', []))}` 条（陌生 `{ga_counts['blank']}` · 易混 `{ga_counts['confuse']}` · 看懂 `{ga_counts['passive']}` · 本能 `{ga_counts['instinct']}`）"
            if ga_audited > 0
            else ""
        )
        conf_line = (
            "- **高频真实错因对（优先做对比辨析）**："
            + "；".join(f"{c['point']} 易误选「{c['wrong_choice']}」" for c in top_conf[:8])
            if top_conf
            else ""
        )

        lines = [
            "# JLPT N3 中央大脑云端实时教务指令单（Zero-PII Cloud Live Brief）",
            "",
            f"- **基准学习日**：`{brief_obj['study_date']}`（距 `2026-12-06` 考试还剩 `{brief_obj['days_left']}` 天）",
            f"- **云端自动合流更新时间**：`{brief_obj['updated_at']}`",
            "- **跨日 3/3 真掌握铁律**：同一天答对多次最多推进 `+1` 格；跨 3 个不同学习日答对（或明确点击「不用再考了 / 太熟 / 本能」）才进入 🟢 已过关免考名单。",
            *( [ga_line] if ga_line else [] ),
            *( [conf_line] if conf_line else [] ),
            "",
            "## 一、 语法 Bot（1. JLPT 语法）今日优先级",
            f"- **🔴 P0 急需攻克（0/3，优先出正式题）**：{join_or_none(g_b['red'])}",
            f"- **🟠 P1 重点复测（答对但要求再考 / 易混，0/3）**：{join_or_none(g_b['orange'])}",
            f"- **🟡 P2 跨日巩固（2/3 临门一脚）**：{join_or_none(g_b['yellow_2'])}",
            f"- **🟡 P2 跨日巩固（1/3 待隔日验证）**：{join_or_none(g_b['yellow_1'][:35])}" + (f" 等共 {len(g_b['yellow_1'])} 项" if len(g_b["yellow_1"]) > 35 else ""),
            f"- **🟢 已过关免考（3/3，14 天内严禁重复出题）**：{join_or_none(g_b['green'])}",
            "",
            "## 二、 变形活用与敬语 Bot（2. JLPT 单词变形）今日优先级",
            f"- **🔴 P0 急需攻克（0/3）**：{join_or_none(h_b['red'])}",
            f"- **🟠 P1 重点复测（要求再考，0/3）**：{join_or_none(h_b['orange'])}",
            f"- **🟡 P2 跨日巩固（2/3 与 1/3）**：{join_or_none(h_b['yellow_2'] + h_b['yellow_1'])}",
            f"- **🟢 已过关免考（3/3，严禁重复出题）**：{join_or_none(h_b['green'])}",
            "",
            "## 三、 词汇与读音陷阱 Bot（3. JLPT 词汇）今日优先级",
            f"- **🔴 P0 急需攻克（0/3，优先辨析双胞胎假名副词与促音/浊音/训读陷阱）**：{join_or_none(v_b['red'])}",
            f"- **🟠 P1 重点复测（要求再考，0/3）**：{join_or_none(v_b['orange'])}",
            f"- **🟡 P2 跨日巩固（2/3 与 1/3）**：{join_or_none(v_b['yellow_2'] + v_b['yellow_1'])}",
            f"- **🟢 已过关免考（3/3，严禁重复出题）**：{join_or_none(v_b['green'])}",
            "",
            "## 四、 听力口语缩约 Bot（4. JLPT 听力）今日优先级",
            f"- **🔴 P0 急需攻克（0/3）**：{join_or_none(l_b['red'])}",
            f"- **🟠 P1 重点复测（要求再考，0/3）**：{join_or_none(l_b['orange'])}",
            f"- **🟡 P2 跨日巩固（2/3 与 1/3）**：{join_or_none(l_b['yellow_2'] + l_b['yellow_1'])}",
            f"- **🟢 已过关免考（3/3，严禁重复出题）**：{join_or_none(l_b['green'])}",
            "",
            "## 五、 Grok -> 云端大脑免中转直传通道（20:45 PT 归档时同步 POST）",
            f"- 除照常写入 Google Sheet《N3答题总账（Bot练习）》外，`0. JLPT 群` 每次归档可同步向 `{brief_obj['grok_cloud_ingest_url']}` 发送纯考点 JSON（严禁含任何姓名/邮箱等个人信息）：",
            '  `{"a":"n3g","r":[[表行号,"YYYY-MM-DD HH:MM","科目","题目ID","考点","对/错","还是要考/不用再考/快速题不问"]]}`',
            "- 云端 GitHub Actions 每 4 小时及每日清晨自动拉取该通道并合成次日约 40 分钟《锵锵三人行》电台、每日靶向新卷与 24 词闪卡，彻底免除本地电脑中转依赖。",
            "",
        ]
    md_txt = "\n".join(lines)
    assert_zero_pii_text(md_txt, "grok_daily_brief.md")
    with open(GROK_BRIEF_MD_PATH, "w", encoding="utf-8") as f:
        f.write(md_txt)


def write_cloud_lookup_ledger(state: dict) -> None:
    word_lookups = state.get("word_lookups") or {}
    sorted_lookups = sorted(
        word_lookups.items(),
        key=lambda kv: (-int((kv[1] or {}).get("count") or 1), str((kv[1] or {}).get("last_ts") or "")),
    )
    ledger_lines = [
        "# Cloud Lookup & Weakness Telemetry Ledger",
        "",
        f"- Updated: `{state.get('updated_at', '')}`",
        f"- Study Date: `{state.get('study_date', '')}`",
        f"- Total Looked-Up Words/Phrases: `{len(sorted_lookups)}`",
        "",
        "| Word / Phrase | Lookups | Last Seen | Contexts |",
        "| :--- | :---: | :--- | :--- |",
    ]
    for surf, lobj in sorted_lookups[:200]:
        cnt = int((lobj or {}).get("count") or 1)
        lts = str((lobj or {}).get("last_ts") or "")[:16].replace("T", " ")
        ctxs = ", ".join((lobj or {}).get("contexts") or [])[:72]
        ledger_lines.append(f"| `{surf}` | {cnt} | `{lts}` | {ctxs} |")
    ledger_txt = "\n".join(ledger_lines) + "\n"
    assert_zero_pii_text(ledger_txt, "lookup_weakness_ledger.md")
    with open(os.path.join(BASE_DIR, "lookup_weakness_ledger.md"), "w", encoding="utf-8") as f:
        f.write(ledger_txt)


def main():
    import sys
    sync_only = ("--sync-only" in sys.argv) or ("--drain-only" in sys.argv)
    quiz_only = ("--quiz-only" in sys.argv)
    radio_only = ("--radio-only" in sys.argv)

    subprocess.run([sys.executable, os.path.join(BASE_DIR, "sync_cloud_store.py")], check=True)

    with open(STATE_PATH, encoding="utf-8") as f:
        state = json.load(f)

    now_pt = datetime.datetime.now(PT_TZ)
    study_dt = (now_pt - datetime.timedelta(hours=4)).date()
    _force_d = os.environ.get("FORCE_STUDY_DATE", "").strip()
    if _force_d:
        try:
            study_dt = datetime.date.fromisoformat(_force_d[:10])
        except Exception:
            pass
    study_date_s = study_dt.strftime("%Y-%m-%d")
    try:
        from n2_prep.n2_curriculum_engine import get_phase_info as _get_phase_info
        from n2_prep.n2_grammar_syllabus import N2_GRAMMAR_SYLLABUS as _N2_SYL
        _pinfo = _get_phase_info(study_date_s)
    except Exception:
        _N2_SYL = []
        _pinfo = {
            "phase": "n3_sprint",
            "track_label": "N3",
            "exam_date": EXAM_DATE.isoformat(),
            "days_to_exam": max(0, (EXAM_DATE - study_dt).days),
            "n2_day": 0,
            "is_travel_floor": False,
        }
    days_left = int(_pinfo.get("days_to_exam", max(0, (EXAM_DATE - study_dt).days)))
    state["phase"] = _pinfo.get("phase", "n3_sprint")
    state["track_label"] = _pinfo.get("track_label", "N3")
    state["exam_date"] = _pinfo.get("exam_date", EXAM_DATE.isoformat())
    state["days_left"] = days_left
    state["n2_day"] = int(_pinfo.get("n2_day", 0))
    state["is_travel_floor"] = bool(_pinfo.get("is_travel_floor", False))
    state["study_date"] = study_date_s
    state["updated_at"] = now_pt.strftime("%Y-%m-%d %H:%M PT")
    state["_baked_epoch"] = int(now_pt.timestamp())

    # Lazily initialize 190 N2 grammar mastery slots & N2L long listening mastery slots upon entering N2 climb (100% preserving N3 records!)
    if state["phase"] in ("n2_climb", "n1_sprint") and _N2_SYL:
        n2_pts = state.setdefault("n2_grammar_points", [])
        n2_seen = {p.get("point") for p in n2_pts if isinstance(p, dict)}
        for g in _N2_SYL:
            if g["point"] not in n2_seen:
                n2_pts.append({
                    "id": g["id"],
                    "day": g["day"],
                    "family": g["family"],
                    "point": g["point"],
                    "meaning": g["soul_meaning"],
                    "status": "gray",
                    "streak": 0,
                    "ok_days": [],
                })
                n2_seen.add(g["point"])
        try:
            from n2_prep.n2_listening_studio import get_all_n2_long_listening_bank as _get_n2l_bank
            lp_list = state.setdefault("listening_points", [])
            lp_seen = {str(x.get("id") or "") for x in lp_list if isinstance(x, dict)}
            new_n2l_added = 0
            for _litem in _get_n2l_bank():
                _lid = str(_litem.get("id") or "").strip()
                if _lid and _lid not in lp_seen:
                    lp_list.append({
                        "id": _lid,
                        "name": str(_litem.get("point") or _lid),
                        "category": str(_litem.get("qtype_label") or "N2长对话"),
                        "meaning": str(_litem.get("zh_meaning") or ""),
                        "trap": str(_litem.get("why_line") or ""),
                        "level": "N2",
                        "is_n2_long": True,
                        "is_core165": True,
                        "status": "gray",
                        "streak": 0,
                    })
                    lp_seen.add(_lid)
                    new_n2l_added += 1
            # One-time backfill of any historical N2L-* attempts recorded before N2L slots were enrolled
            if (new_n2l_added > 0 or not state.get("_n2l_init_v1")) and os.path.exists(LOG_PATH):
                n2l_by_id = {str(x.get("id") or ""): x for x in lp_list if isinstance(x, dict) and str(x.get("id") or "").startswith("N2L-")}
                _seen_ts_prev = set(state.get("_processed_log_ts", []))
                _replayed_n2l = 0
                with open(LOG_PATH, encoding="utf-8") as _lf_n2l:
                    for _ln in _lf_n2l:
                        _ln = _ln.strip()
                        if not _ln:
                            continue
                        try:
                            _ev = json.loads(_ln)
                        except Exception:
                            continue
                        _eid = str(_ev.get("id") or _ev.get("question_id") or "").strip()
                        _ept = str(_ev.get("point") or "").strip()
                        _target_id = _eid if _eid in n2l_by_id else (_ept if _ept in n2l_by_id else "")
                        if not _target_id:
                            continue
                        _ets = str(_ev.get("ts") or "").strip()
                        _ech = str(_ev.get("choice") or "").strip()
                        _dkey = f"{_ets}|{_eid}|{_ept}|{_ech}" if _ets else ""
                        # Only replay lines ALREADY in _processed_log_ts so apply_practice_logs() won't double-count unprocessed lines
                        if _dkey and _dkey in _seen_ts_prev:
                            _ok = str(_ev.get("correct", "")).lower() == "true" or _ev.get("correct") is True
                            _ag = str(_ev.get("ask_again", "")).lower() == "true" or _ev.get("ask_again") is True
                            _dtag = _iso_to_day_tag(_ets, study_dt.strftime("%Y%m%d"))
                            _apply_cross_day_step(n2l_by_id[_target_id], _dtag, _ok, _ag, False)
                            _replayed_n2l += 1
                state["_n2l_init_v1"] = True
                if new_n2l_added or _replayed_n2l:
                    print(f"[n2l-init] enrolled {new_n2l_added} N2L listening slots, backfilled {_replayed_n2l} historical events.")
        except Exception as _n2l_err:
            print(f"[n2l-init] warn: {_n2l_err}")
        try:
            from n2_prep.n2_history_carryover import apply_n2_historical_carryover as _apply_n2_carryover
            _co_res = _apply_n2_carryover(state)
            if _co_res.get("grammar_applied") or _co_res.get("vocab_applied") or _co_res.get("cleaned_fp"):
                print(f"[n2-carryover] merged history: {_co_res}")
        except Exception as _co_err:
            print(f"[n2-carryover] warn: {_co_err}")

    count = apply_practice_logs(state, study_dt.strftime("%Y%m%d"))
    recompute_summary(state)
    write_cloud_grok_brief(state)
    write_cloud_lookup_ledger(state)

    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)

    # Same-day episode lock: once he has started (or finished) today's episode, never swap it mid-day for a
    # re-rendered cut with different content/length (that made a fully-heard night look "unfinished").
    radio_locked = False
    if os.environ.get("FORCE_RADIO_REGEN", "").strip() != "1":
        try:
            with open(os.path.join(BASE_DIR, "audio", "daily_radio_meta.json"), encoding="utf-8") as f:
                _cur_meta = json.load(f)
            with open(os.path.join(BASE_DIR, "cloud_state_snapshot.json"), encoding="utf-8") as f:
                _snap_day = (json.load(f).get("dates") or {}).get(study_date_s) or {}
            _heard = int(_snap_day.get("radioMaxSec") or 0) > 90 or int(_snap_day.get("radioDone") or 0) > 0
            radio_locked = (str(_cur_meta.get("date") or "") == study_date_s) and _heard \
                and os.path.exists(os.path.join(BASE_DIR, "audio", "daily_radio.mp3"))
        except Exception:
            radio_locked = False
    if radio_locked:
        print(f"[radio-lock] {study_date_s} episode already in progress/finished; keeping it unchanged.")

    def _run_optional_sidecar(cmd: list[str], label: str, timeout_sec: int = 420) -> None:
        try:
            subprocess.run(cmd, check=False, timeout=timeout_sec)
        except subprocess.TimeoutExpired:
            print(f"[fault-isolation] Optional sidecar {label} exceeded {timeout_sec}s timeout; continuing core build cleanly.", flush=True)
        except Exception as _side_err:
            print(f"[fault-isolation] Optional sidecar {label} warn ({_side_err}); continuing core build cleanly.", flush=True)

    _jpdeep_script = os.path.join(BASE_DIR, "n2_prep", "jp_deep_talk_studio.py")
    # v139 (2026-12-07): 语法微课 retired from active N2+ UI per user feedback (all 59 episodes were legacy N3; skip daily batch).
    RETIRE_GRAMMAR_PODS = True
    if quiz_only:
        subprocess.run([sys.executable, os.path.join(BASE_DIR, "generate_neural_audio.py")], check=True)
    elif radio_only:
        if not radio_locked:
            subprocess.run([sys.executable, os.path.join(BASE_DIR, "generate_daily_radio.py")], check=True)
        if not RETIRE_GRAMMAR_PODS and os.path.exists(os.path.join(BASE_DIR, "generate_grammar_pods.py")):
            _run_optional_sidecar([sys.executable, os.path.join(BASE_DIR, "generate_grammar_pods.py"), "--daily-batch", "4"], "grammar-pods")
        if state["phase"] in ("n2_climb", "n1_sprint") and os.path.exists(_jpdeep_script):
            _run_optional_sidecar([sys.executable, _jpdeep_script, "--ensure-today"], "jp-deep-talk")
        if os.path.exists(os.path.join(BASE_DIR, "sleep_story_builder.py")):
            _run_optional_sidecar([sys.executable, os.path.join(BASE_DIR, "sleep_story_builder.py"), "--ensure-today", "--soft-fail"], "sleep-story")
    elif not sync_only:
        subprocess.run([sys.executable, os.path.join(BASE_DIR, "generate_neural_audio.py")], check=True)
        if not radio_locked:
            subprocess.run([sys.executable, os.path.join(BASE_DIR, "generate_daily_radio.py")], check=True)
        if not RETIRE_GRAMMAR_PODS and os.path.exists(os.path.join(BASE_DIR, "generate_grammar_pods.py")):
            _run_optional_sidecar([sys.executable, os.path.join(BASE_DIR, "generate_grammar_pods.py"), "--daily-batch", "4"], "grammar-pods")
        if state["phase"] in ("n2_climb", "n1_sprint") and os.path.exists(_jpdeep_script):
            _run_optional_sidecar([sys.executable, _jpdeep_script, "--ensure-today"], "jp-deep-talk")
        if os.path.exists(os.path.join(BASE_DIR, "sleep_story_builder.py")):
            _run_optional_sidecar([sys.executable, os.path.join(BASE_DIR, "sleep_story_builder.py"), "--ensure-today", "--soft-fail"], "sleep-story")

    if not sync_only:
        _build_cmd = [sys.executable, os.path.join(BASE_DIR, "build_html.py")]
        try:
            subprocess.run(_build_cmd, check=True)
        except subprocess.CalledProcessError:
            # v145 Permanent Fault Isolation (Playbook #61/#74): never let an optional newly-relayed sidecar
            # (auto_n2_vocab_bank.json, auto_generated_n2_*.json, auto_jpdeep_scripts.json, audio/sleep/)
            # stall today's core radio/quiz/vocab launch. Roll back optional sidecars and retry cleanly!
            _optional_sidecars = [
                "n2_prep/auto_n2_vocab_bank.json",
                "audio/auto_generated_n2_variants.json",
                "audio/auto_generated_n2_listening.json",
                "audio/auto_generated_n2_reading.json",
                "audio/jpdeep/auto_jpdeep_scripts.json",
                "audio/sleep",
            ]
            _reverted = []
            for _rel_p in _optional_sidecars:
                _abs_p = os.path.join(BASE_DIR, _rel_p)
                if not os.path.exists(_abs_p):
                    continue
                _chk = subprocess.run(["git", "ls-files", "--error-unmatch", _rel_p], cwd=BASE_DIR, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                if _chk.returncode == 0:
                    subprocess.run(["git", "checkout", "HEAD", "--", _rel_p], cwd=BASE_DIR, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
                else:
                    if os.path.isdir(_abs_p):
                        import shutil as _sh_iso
                        _sh_iso.rmtree(_abs_p, ignore_errors=True)
                    else:
                        try:
                            os.remove(_abs_p)
                        except OSError:
                            pass
                _reverted.append(_rel_p)
            print(f"[fault-isolation] build_html.py failed; rolled back optional sidecars {_reverted} and retrying core daily build...", flush=True)
            subprocess.run(_build_cmd, check=True)
    print(f"Brain algorithm v7 synced {count} records (phase={state['phase']}, track={state['track_label']}, sync_only={sync_only}, quiz_only={quiz_only}, radio_only={radio_only}); days_left={days_left}.")


if __name__ == "__main__":
    main()
