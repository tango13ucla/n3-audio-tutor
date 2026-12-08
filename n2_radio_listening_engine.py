#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
JLPT N2 Triple-Listening Engine for 《锵锵三人行》 (n2_radio_listening_engine.py).

Blends the three bedtime-story-inspired comprehensible-input mechanisms requested by
Yangfan (`2026-12-08 08:24 PT`: "123 都可以，都用N2的听力水平") into 《锵锵三人行》
starting `2026-12-09`, while keeping 100% of the authentic 3-host roundtable banter
and pure-Chinese unfinished Phoenix fade-out ending completely intact:

  1. End-of-Act Extended N2 Listening Echo (`每幕收尾加长版 N2 日文留声 · 日→中→日`):
     After each act's lively banter finishes (or right before the final pure-Chinese
     fade-out banter in the World Finale), replay 6-9 vivid, story-anchored JLPT N2
     listening-level sentences in two effortless passes:
       - Pass 1 (逐句日→中→日): Crystal-clear slow Tokyo native Japanese (-18%, alternating
         Nanami & Keita) -> 0.88s blind-ear breath -> warm plain Mandarin confirmation (-11%)
         -> 0.68s -> natural N2 listening speed (-2%, same Tokyo speaker) -> 1.32s breath.
       - Pass 2 (整段纯日文自然连播): Zero Chinese, continuous natural N2 listening speed
         (-2%, 0.82s inter-sentence breath) so the entire mini-story plays through smoothly.
  2. Mid-Banter Real-Person Original Quotes & N2 Sentence Slow-then-Natural Dual Read
     (`正片真实原话与核心 N2 例句慢拍双读`):
     - Standalone N2 example sentences inside banter slow-read (-18%) -> 0.85s ->
       natural N2 speed (-2%) with clean 0.55s breaths on both sides.
     - Iconic real-person Japanese original quotes (`n2_quote_anchors`) play right after
       the host's Mandarin quote in the speaker's matched Tokyo gender voice (-18% -> -2%).
  3. Next-Day 40-Second Yesterday Pure-Japanese N2 Opener (`次日开场 40 秒昨日纯日文回音`):
     Persists each episode's top 5-6 N2 listening sentences into
     `audio/radio_n2_echo_archive.json` (rolling 30 days, Zero-PII) so the next morning's
     《锵锵三人行》 opens with 40 seconds of zero-Chinese natural-speed N2 replay of
     yesterday's stories — delivering instant spaced repetition and effortless pure-Japanese
     comprehension right out of the gate.

Content quality & N2 listening clarity are the ONLY hard constraints (durations are soft).
100% Zero-PII public study module. Zero em dashes.
"""
from __future__ import annotations

import datetime
import json
import os
import re
from typing import Any

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(BASE_DIR, "audio")
ECHO_ARCHIVE_PATH = os.path.join(AUDIO_DIR, "radio_n2_echo_archive.json")

# Strictly activates starting 2026-12-09 so 2026-12-08 and earlier episodes remain 100% locked.
N2_TRIPLE_START_DATE = "2026-12-09"

# Acoustic pacing calibrated by real-ear audition (2026-12-08)
SLOW_JA_RATE = "-18%"
NAT_JA_RATE = "-2%"

PAUSE_AFTER_FIRST_JA = 0.88
PAUSE_AFTER_ZH_CUE = 0.68
PAUSE_AFTER_SECOND_JA = 1.32
PAUSE_BETWEEN_NAT_BEATS = 0.82
PAUSE_BETWEEN_YESTERDAY_BEATS = 0.86
PAUSE_DUAL_LEAD = 0.55
PAUSE_DUAL_MID = 0.85
PAUSE_DUAL_TAIL = 0.55

# Rotating warm host intros & Pass-2 cues (zero Azure word-split seams, zero em-dashes)
_ACT_ECHO_INTROS: tuple[tuple[str, str], ...] = (
    ("ECHO_ZH_D", "这一段画面感太强了，咱们趁热，把刚才的故事用日语慢慢过一遍耳朵。每句先听日语，再听中文，最后按正常语速再听一遍。"),
    ("ECHO_ZH_W", "聊完这一幕，咱们趁热放慢节奏，一句一句先听日语，再对中文，再按正常语速重听一遍，把这几个画面彻底留进耳朵里。"),
    ("ECHO_ZH_D", "趁刚才的故事还热乎，咱们把这幕里最耐嚼的几句日语，按一遍日语、一遍中文、再一遍日语的节奏，慢慢听透。"),
    ("ECHO_ZH_W", "切进下一段之前，咱们照例留一段日文回味。每句先盲听日语，再听中文印证，最后正常语速顺一遍。"),
    ("ECHO_ZH_D", "这一段的细节真耐嚼，咱们趁热用日语把整个脉络再走一遍。先听日语，再对中文，最后听一遍原速日语。"),
)

_WORLD_ECHO_INTRO: tuple[str, str] = (
    "ECHO_ZH_D",
    "临收尾闲聊前，咱们趁热把刚才这盘全球大棋用日语慢慢过一遍耳朵。每句先听日语，再对中文，再按正常语速听一遍。",
)

_PASS2_CUES: tuple[tuple[str, str], ...] = (
    ("ECHO_ZH_D", "好，现在去掉中文，把刚才这一整段用正常语速连着纯听一遍。"),
    ("ECHO_ZH_W", "接下来不加中文，咱们把这几句连成一整段，正常语速纯日语再听一遍。"),
    ("ECHO_ZH_D", "现在去掉中文，闭着眼把刚才这一段纯日语从头到尾顺一遍。"),
    ("ECHO_ZH_W", "好，每一句都听透了，现在不插中文，正常语速连着走完这一段。"),
)

_PII_RE = re.compile(
    r"(?:yangfan|wu\s+yangfan|吴杨帆|tango13ucla|anna\s+yang|tzu\s+hsien|nakaizumi|"
    r"shuri|ibj|lyan-rose|hashimoto|@gmail\.com|\b\d{3}[-.\s]\d{3}[-.\s]\d{4}\b)",
    re.IGNORECASE,
)

# Rare Chinese-only Kanji that Japanese TTS voices misread (e.g. 春熙路 -> はるきろ)
_BAD_JA_TTS_KANJI_RE = re.compile(r"[熙麓嬢俩咱啥嘛哪儿]")


def is_n2_triple_enabled(today_str: str, imm_profile: dict[str, Any] | None = None) -> bool:
    """Activate N2 Triple-Listening starting 2026-12-09 (while still in bilingual climb < 72% JA)."""
    if str(today_str or "")[:10] < N2_TRIPLE_START_DATE:
        return False
    if isinstance(imm_profile, dict) and float(imm_profile.get("ja_ratio", 0.15)) >= 0.75:
        return False
    return True


def sanitize_n2_echo_beats(raw_beats: Any) -> list[dict[str, str]]:
    """Validate and normalize a list of N2 listening beats (`zh`, `ja`, `gender`)."""
    if not isinstance(raw_beats, list):
        return []
    out: list[dict[str, str]] = []
    for idx, item in enumerate(raw_beats):
        if isinstance(item, (list, tuple)) and len(item) >= 2:
            zh = str(item[0] or "").strip()
            ja = str(item[1] or "").strip()
            gender = str(item[2] if len(item) >= 3 else ("F" if idx % 2 == 0 else "M")).strip().upper()
        elif isinstance(item, dict):
            zh = str(item.get("zh") or "").strip()
            ja = str(item.get("ja") or "").strip()
            gender = str(item.get("gender") or ("F" if idx % 2 == 0 else "M")).strip().upper()
        else:
            continue
        zh = zh.replace("——", "，").replace("—", "，").strip()
        ja = ja.replace("——", "、").replace("—", "、").strip()
        if not zh or not ja:
            continue
        if len(zh) < 4 or len(ja) < 8:
            continue
        if not re.search(r"[\u3040-\u30ff]", ja):
            continue
        if _BAD_JA_TTS_KANJI_RE.search(ja):
            continue
        if _PII_RE.search(zh) or _PII_RE.search(ja):
            continue
        if ja[-1] not in "。！？":
            ja = ja + "。"
        if zh[-1] not in "。！？":
            zh = zh + "。"
        if gender not in ("F", "M"):
            gender = "F" if idx % 2 == 0 else "M"
        out.append({"zh": zh, "ja": ja, "gender": gender})
    return out[:10]


def sanitize_n2_quote_anchors(raw_anchors: Any) -> list[dict[str, str]]:
    """Validate and normalize mid-banter real-person Japanese quote anchors."""
    if not isinstance(raw_anchors, list):
        return []
    out: list[dict[str, str]] = []
    for item in raw_anchors:
        if not isinstance(item, dict):
            continue
        after_sub = str(item.get("after_turn_contains") or "").strip()
        ja = str(item.get("ja") or "").replace("——", "、").replace("—", "、").strip()
        gender = str(item.get("gender") or "M").strip().upper()
        speaker_zh = str(item.get("speaker_zh") or "").replace("—", "").strip()
        if not after_sub or len(ja) < 8 or not re.search(r"[\u3040-\u30ff]", ja):
            continue
        if _BAD_JA_TTS_KANJI_RE.search(ja) or _PII_RE.search(ja) or _PII_RE.search(after_sub):
            continue
        if ja[-1] not in "。！？":
            ja = ja + "。"
        if gender not in ("F", "M"):
            gender = "M"
        ent = {"after_turn_contains": after_sub, "ja": ja, "gender": gender}
        if speaker_zh:
            ent["speaker_zh"] = speaker_zh
        out.append(ent)
    return out[:3]


def build_act_n2_echo_events(
    beats: list[dict[str, str]],
    ch_idx: int = 0,
    is_world_finale: bool = False,
) -> list[tuple[str, object]]:
    """
    Feature #1: Build extended end-of-act N2 listening echo events (`一遍日文 → 一遍中文 → 一遍日文`):
      - Pass 1 (逐句日→中→日):
          Slow clear N2 Tokyo Japanese (-18%) -> 0.88s blind-ear breath
          -> Warm plain Mandarin (-11%) -> 0.68s
          -> Natural N2 Tokyo Japanese (-2%, same speaker) -> 1.32s breath
      - Pass 2 (整段去中文纯日文自然连播):
          Zero-Chinese continuous natural N2 listening speed (-2%, 0.82s between beats)
    """
    clean_beats = sanitize_n2_echo_beats(beats)
    if len(clean_beats) < 2:
        return []

    evs: list[tuple[str, object]] = [("PAUSE", 0.65)]
    intro_spk, intro_txt = _WORLD_ECHO_INTRO if is_world_finale else _ACT_ECHO_INTROS[ch_idx % len(_ACT_ECHO_INTROS)]
    evs.append((intro_spk, intro_txt))
    evs.append(("PAUSE", 0.70))

    zh_spk = "ECHO_ZH_D" if (ch_idx % 2 == 0 or is_world_finale) else "ECHO_ZH_W"
    # Pass 1: Beat-by-beat JA slow (-18%) -> ZH (-11%) -> JA natural (-2%)
    for b in clean_beats:
        g = b["gender"]
        evs.append((f"ECHO_JA_{g}_SLOW", b["ja"]))
        evs.append(("PAUSE", PAUSE_AFTER_FIRST_JA))
        evs.append((zh_spk, b["zh"]))
        evs.append(("PAUSE", PAUSE_AFTER_ZH_CUE))
        evs.append((f"ECHO_JA_{g}_NAT", b["ja"]))
        evs.append(("PAUSE", PAUSE_AFTER_SECOND_JA))

    # Pass 2: Immediate pure-Japanese continuous N2 listening pass (zero Chinese!)
    p2_spk, p2_txt = _PASS2_CUES[ch_idx % len(_PASS2_CUES)]
    evs.append((p2_spk, p2_txt))
    evs.append(("PAUSE", 0.62))
    for i, b in enumerate(clean_beats):
        g = b["gender"]
        evs.append((f"ECHO_JA_{g}_NAT", b["ja"]))
        evs.append(("PAUSE", PAUSE_BETWEEN_NAT_BEATS if i + 1 < len(clean_beats) else 0.78))

    return evs


def build_quote_anchor_events(anchor: dict[str, str]) -> list[tuple[str, object]]:
    """
    Feature #2b: Real-person Japanese original quote played right after host's Chinese quote:
      0.55s -> Slow clear Tokyo native (-18%) -> 0.85s -> Natural N2 speed (-2%) -> 0.55s
    """
    ja = str(anchor.get("ja") or "").strip()
    if not ja:
        return []
    if ja[-1] not in "。！？":
        ja = ja + "。"
    g = str(anchor.get("gender") or "M").strip().upper()
    if g not in ("F", "M"):
        g = "M"
    return [
        ("PAUSE", PAUSE_DUAL_LEAD),
        (f"ECHO_JA_{g}_SLOW", ja),
        ("PAUSE", PAUSE_DUAL_MID),
        (f"ECHO_JA_{g}_NAT", ja),
        ("PAUSE", PAUSE_DUAL_TAIL),
    ]


def find_world_finale_echo_split_index(raw_turns: list[tuple[str, object]]) -> int:
    """
    Find the clean insertion point for the World Finale's Feature #1 N2 echo:
    ALWAYS placed BEFORE the final 8-12 turns of pure-Chinese Phoenix fade-out banter,
    so the show still finishes on 100% pure-Chinese relaxed conversation.
    """
    n = len(raw_turns)
    if n <= 6:
        return n
    ja_re = re.compile(r"[\u3040-\u30ffー]|\{\{[^|]+\|[^}]+\}\}")
    last_ja_idx = -1
    for i, (spk, txt) in enumerate(raw_turns):
        if spk in ("PAUSE", "LATCH"):
            continue
        if ja_re.search(str(txt or "")):
            last_ja_idx = i
    # Keep at least the final 8 turns purely Chinese whenever the script provides them
    pure_tail_start = max(4, n - 10)
    if last_ja_idx >= 0 and last_ja_idx + 1 <= n - 6:
        return max(last_ja_idx + 1, min(pure_tail_start, n - 8))
    return pure_tail_start


def load_echo_archive(archive_path: str = ECHO_ARCHIVE_PATH) -> dict[str, Any]:
    if not os.path.exists(archive_path):
        return {"schema": "qq_n2_echo_archive_v1", "episodes": {}}
    try:
        data = json.load(open(archive_path, encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("episodes"), dict):
            return data
    except Exception:
        pass
    return {"schema": "qq_n2_echo_archive_v1", "episodes": {}}


def get_yesterday_echo_entry(
    today_str: str,
    archive_path: str = ECHO_ARCHIVE_PATH,
    max_lookback_days: int = 5,
) -> tuple[str, dict[str, Any]] | tuple[None, None]:
    """Return the most recent prior episode strictly before `today_str` (within `max_lookback_days`)."""
    arch = load_echo_archive(archive_path)
    eps = arch.get("episodes") or {}
    try:
        t_dt = datetime.date.fromisoformat(str(today_str)[:10])
    except Exception:
        return None, None
    cands: list[tuple[datetime.date, str, dict[str, Any]]] = []
    for d_str, entry in eps.items():
        if not isinstance(entry, dict):
            continue
        try:
            d_dt = datetime.date.fromisoformat(str(d_str)[:10])
        except Exception:
            continue
        delta = (t_dt - d_dt).days
        if 1 <= delta <= max_lookback_days:
            beats = sanitize_n2_echo_beats(entry.get("beats") or [])
            if len(beats) >= 3:
                cands.append((d_dt, str(d_str)[:10], {**entry, "beats": beats}))
    if not cands:
        return None, None
    cands.sort(key=lambda x: x[0], reverse=True)
    return cands[0][1], cands[0][2]


def build_yesterday_echo_events(
    today_str: str,
    archive_path: str = ECHO_ARCHIVE_PATH,
) -> tuple[list[tuple[str, object]], dict[str, Any]]:
    """
    Feature #3: Next-day 40-second Pure-Japanese N2 Yesterday Echo opener.
    Opens authentically with Wentao ("《锵锵三人行》。"), introduces yesterday's topic in 1 sentence,
    replays yesterday's 5-6 N2 Japanese beats at natural N2 listening speed (-2%, ZERO Chinese),
    and hands straight into today's Story 0.
    """
    prev_date, entry = get_yesterday_echo_entry(today_str, archive_path=archive_path)
    if not prev_date or not entry:
        return [], {}
    beats = entry["beats"][:6]
    topic_zh = str(entry.get("topic_zh") or "昨天聊的故事").replace("—", "").strip()
    if len(topic_zh) > 22:
        topic_zh = topic_zh[:22]

    evs: list[tuple[str, object]] = [
        ("W_JAB", "《锵锵三人行》。"),
        ("PAUSE", 0.34),
        (
            "W_MID",
            f"正式开聊前，先花四十秒，把昨天「{topic_zh}」里最戳心的几句日语原声顺一遍，看看闭着眼是不是全听懂了。",
        ),
        ("PAUSE", 0.70),
    ]
    for i, b in enumerate(beats):
        g = b["gender"]
        evs.append((f"ECHO_JA_{g}_NAT", b["ja"]))
        evs.append(("PAUSE", PAUSE_BETWEEN_YESTERDAY_BEATS if i + 1 < len(beats) else 0.78))

    evs.append(("W_MID", "好，昨日回音听完，咱们直接进今天的故事。"))
    evs.append(("PAUSE", 0.60))

    meta = {
        "from_date": prev_date,
        "topic_zh": topic_zh,
        "beat_count": len(beats),
        "sentences_ja": [b["ja"] for b in beats],
    }
    return evs, meta


def collect_episode_archive_entry(
    today_str: str,
    story_blocks: list[dict[str, Any]],
) -> dict[str, Any] | None:
    """Pick 1 vivid N2 sentence from each act (5-6 total) to power tomorrow's 40s pure-JA opener."""
    picked: list[dict[str, str]] = []
    seen_ja: set[str] = set()
    tabs: list[str] = []
    n2_pts: list[str] = []

    # Round-robin across non-live-news story blocks first, then fill up to 6
    ordered_blocks = [
        b for b in story_blocks if not str(b.get("id") or "").startswith("live_nhk_news_")
    ] + [
        b for b in story_blocks if str(b.get("id") or "").startswith("live_nhk_news_")
    ]

    for b in ordered_blocks:
        tab = str(b.get("short_tab") or "").strip()
        if tab and tab not in tabs and len(tabs) < 3 and not str(b.get("id") or "").startswith("live_nhk_news_"):
            tabs.append(tab)
        for pid in (b.get("point_ids") or []):
            ps = str(pid).strip()
            if ps.startswith("N2G-") and ps not in n2_pts:
                n2_pts.append(ps)
        beats = sanitize_n2_echo_beats(b.get("n2_echo_beats") or [])
        for bt in beats:
            if bt["ja"] not in seen_ja:
                seen_ja.add(bt["ja"])
                picked.append({
                    "zh": bt["zh"],
                    "ja": bt["ja"],
                    "gender": "F" if len(picked) % 2 == 0 else "M",
                })
                break
        if len(picked) >= 6:
            break

    # If fewer than 5 acts had beats, take a second beat from earlier acts to reach 5-6
    if len(picked) < 5:
        for b in ordered_blocks:
            for bt in sanitize_n2_echo_beats(b.get("n2_echo_beats") or []):
                if bt["ja"] not in seen_ja:
                    seen_ja.add(bt["ja"])
                    picked.append({
                        "zh": bt["zh"],
                        "ja": bt["ja"],
                        "gender": "F" if len(picked) % 2 == 0 else "M",
                    })
                    if len(picked) >= 6:
                        break
            if len(picked) >= 6:
                break

    if len(picked) < 3:
        return None

    topic_zh = "、".join(tabs[:2]) if tabs else "昨天那期故事"
    return {
        "date": str(today_str)[:10],
        "topic_zh": topic_zh,
        "n2_points": n2_pts[:4],
        "beats": picked[:6],
    }


def save_episode_echo_archive(
    today_str: str,
    story_blocks: list[dict[str, Any]],
    archive_path: str = ECHO_ARCHIVE_PATH,
    max_days: int = 30,
) -> dict[str, Any] | None:
    """Persist today's N2 echo highlights so tomorrow's episode opens with 40s pure-JA replay."""
    entry = collect_episode_archive_entry(today_str, story_blocks)
    if not entry:
        return None
    arch = load_echo_archive(archive_path)
    eps = dict(arch.get("episodes") or {})
    eps[str(today_str)[:10]] = entry
    # Keep newest `max_days` entries chronologically
    sorted_keys = sorted(eps.keys(), reverse=True)[:max_days]
    arch["schema"] = "qq_n2_echo_archive_v1"
    arch["episodes"] = {k: eps[k] for k in sorted(sorted_keys)}
    os.makedirs(os.path.dirname(archive_path), exist_ok=True)
    tmp_p = archive_path + ".tmp"
    with open(tmp_p, "w", encoding="utf-8") as f:
        json.dump(arch, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp_p, archive_path)
    return entry
