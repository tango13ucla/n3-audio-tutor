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

# v51 Sweet-Spot Mid-Story Woven Architecture (2026-12-09 listener calibration):
#   - Kill the boring 25-min end-of-act drill wall & cold zero-Chinese yesterday opener.
#   - Weave ultra-slow clear Tokyo native JA (-26%) -> immediate vivid Mandarin (-8%)
#     -> repeated slow clear Tokyo native JA (-22%) RIGHT INSIDE the juicy story banter!
ENABLE_END_OF_ACT_DRILL = False
ENABLE_COLD_YESTERDAY_OPENER = False

SLOW_JA_RATE = "-26%"
REPEAT_JA_RATE = "-22%"
NAT_JA_RATE = "-2%"
ZH_EXPLAIN_RATE = "-8%"

PAUSE_AFTER_FIRST_JA = 0.78
PAUSE_AFTER_ZH_CUE = 0.62
PAUSE_AFTER_SECOND_JA = 1.08
PAUSE_BETWEEN_NAT_BEATS = 0.82
PAUSE_BETWEEN_YESTERDAY_BEATS = 0.86
PAUSE_DUAL_LEAD = 0.45
PAUSE_DUAL_MID = 0.72
PAUSE_DUAL_TAIL = 0.50

PAUSE_QUOTE_LEAD = 0.45
PAUSE_QUOTE_AFTER_SLOW = 0.65
PAUSE_QUOTE_AFTER_ZH = 0.55
PAUSE_QUOTE_TAIL = 0.50

# Rotating warm host intros & Pass-2 cues (kept only for explicit legacy `force=True` callers)
_ACT_ECHO_INTROS: tuple[tuple[str, str], ...] = (
    ("ECHO_ZH_D", "这一段画面感太强了，咱们趁热，把刚才的故事用日语慢慢过一遍耳朵。每句先听日语，再听中文，最后再慢听一遍。"),
    ("ECHO_ZH_W", "聊完这一幕，咱们趁热放慢节奏，一句一句先听日语，再对中文，再重听一遍，把这几个画面彻底留进耳朵里。"),
    ("ECHO_ZH_D", "趁刚才的故事还热乎，咱们把这幕里最耐嚼的几句日语，按一遍日语、一遍中文、再一遍日语的节奏，慢慢听透。"),
    ("ECHO_ZH_W", "切进下一段之前，咱们照例留一段日文回味。每句先盲听日语，再听中文印证，最后再顺一遍。"),
    ("ECHO_ZH_D", "这一段的细节真耐嚼，咱们趁热用日语把整个脉络再走一遍。先听日语，再对中文，最后再听一遍。"),
)

_WORLD_ECHO_INTRO: tuple[str, str] = (
    "ECHO_ZH_D",
    "临收尾闲聊前，咱们趁热把刚才这盘全球大棋用日语慢慢过一遍耳朵。每句先听日语，再对中文，再重听一遍。",
)

_PASS2_CUES: tuple[tuple[str, str], ...] = (
    ("ECHO_ZH_D", "好，现在去掉中文，把刚才这一整段连着纯听一遍。"),
    ("ECHO_ZH_W", "接下来不加中文，咱们把这几句连成一整段，纯日语再听一遍。"),
    ("ECHO_ZH_D", "现在去掉中文，闭着眼把刚才这一段纯日语从头到尾顺一遍。"),
    ("ECHO_ZH_W", "好，每一句都听透了，现在不插中文，连着走完这一段。"),
)

_PII_RE = re.compile(
    r"(?:yangfan|wu\s+yangfan|吴杨帆|tango13ucla|anna\s+yang|tzu\s+hsien|nakaizumi|"
    r"shuri|ibj|lyan-rose|hashimoto|@gmail\.com|\b\d{3}[-.\s]\d{3}[-.\s]\d{4}\b)",
    re.IGNORECASE,
)

# Rare Chinese-only Kanji that Japanese TTS voices misread (e.g. 春熙路 -> はるきろ)
_BAD_JA_TTS_KANJI_RE = re.compile(r"[熙麓嬢俩咱啥嘛哪儿]")


def is_n2_triple_enabled(today_str: str, imm_profile: dict[str, Any] | None = None) -> bool:
    """Activate N2 Mid-Story Woven Listening starting 2026-12-09 (while still in bilingual climb < 75% JA)."""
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


def sanitize_n2_quote_anchors(raw_anchors: Any, require_zh: bool = True) -> list[dict[str, str]]:
    """
    Validate and normalize v51 mid-story Japanese quote & N2 study anchors.
    Every anchor plays right inside the story as:
      Ultra-slow Tokyo JA (-26%) -> Immediate vivid Mandarin (-8%) -> Repeated slow Tokyo JA (-22%).
    Up to 6 woven moments per act; mandatory non-empty `zh` by default so Japanese is NEVER left untranslated!
    """
    if not isinstance(raw_anchors, list):
        return []
    out: list[dict[str, str]] = []
    for idx, item in enumerate(raw_anchors):
        if not isinstance(item, dict):
            continue
        after_sub = str(item.get("after_turn_contains") or "").replace("——", "，").replace("—", "，").strip()
        ja = str(item.get("ja") or "").replace("——", "、").replace("—", "、").strip()
        zh = str(item.get("zh") or "").replace("——", "，").replace("—", "，").strip()
        gender = str(item.get("gender") or ("F" if idx % 2 == 0 else "M")).strip().upper()
        kind = str(item.get("kind") or "quote").strip().lower()
        if kind not in ("quote", "n2_study"):
            kind = "quote"
        speaker_zh = str(item.get("speaker_zh") or "").replace("—", "").strip()
        zh_spk = str(item.get("zh_spk") or "").strip()
        if len(ja) < 5 or not re.search(r"[\u3040-\u30ff]", ja):
            continue
        if require_zh and len(zh) < 3:
            continue
        if _BAD_JA_TTS_KANJI_RE.search(ja) or _PII_RE.search(ja) or _PII_RE.search(zh) or _PII_RE.search(after_sub):
            continue
        if ja[-1] not in "。！？":
            ja = ja + "。"
        if zh and zh[-1] not in "。！？":
            zh = zh + "。"
        if gender not in ("F", "M"):
            gender = "F" if idx % 2 == 0 else "M"
        ent: dict[str, str] = {
            "after_turn_contains": after_sub,
            "ja": ja,
            "zh": zh,
            "gender": gender,
            "kind": kind,
        }
        if speaker_zh:
            ent["speaker_zh"] = speaker_zh
        if zh_spk in ("ECHO_ZH_D", "ECHO_ZH_W"):
            ent["zh_spk"] = zh_spk
        out.append(ent)
    return out[:6]


def build_act_n2_echo_events(
    beats: list[dict[str, str]],
    ch_idx: int = 0,
    is_world_finale: bool = False,
    force: bool = False,
) -> list[tuple[str, object]]:
    """
    End-of-act drill wall is DISABLED by default in v51 (`ENABLE_END_OF_ACT_DRILL = False`).
    Japanese + immediate Chinese + slow repeat now live organically mid-story via `build_quote_anchor_events`.
    """
    if not ENABLE_END_OF_ACT_DRILL and not force:
        return []
    clean_beats = sanitize_n2_echo_beats(beats)
    if len(clean_beats) < 2:
        return []

    evs: list[tuple[str, object]] = [("PAUSE", 0.65)]
    intro_spk, intro_txt = _WORLD_ECHO_INTRO if is_world_finale else _ACT_ECHO_INTROS[ch_idx % len(_ACT_ECHO_INTROS)]
    evs.append((intro_spk, intro_txt))
    evs.append(("PAUSE", 0.70))

    zh_spk = "ECHO_ZH_D" if (ch_idx % 2 == 0 or is_world_finale) else "ECHO_ZH_W"
    for b in clean_beats:
        g = b["gender"]
        evs.append((f"ECHO_JA_{g}_SLOW", b["ja"]))
        evs.append(("PAUSE", PAUSE_AFTER_FIRST_JA))
        evs.append((zh_spk, b["zh"]))
        evs.append(("PAUSE", PAUSE_AFTER_ZH_CUE))
        evs.append((f"ECHO_JA_{g}_REPEAT", b["ja"]))
        evs.append(("PAUSE", PAUSE_AFTER_SECOND_JA))

    p2_spk, p2_txt = _PASS2_CUES[ch_idx % len(_PASS2_CUES)]
    evs.append((p2_spk, p2_txt))
    evs.append(("PAUSE", 0.62))
    for i, b in enumerate(clean_beats):
        g = b["gender"]
        evs.append((f"ECHO_JA_{g}_REPEAT", b["ja"]))
        evs.append(("PAUSE", PAUSE_BETWEEN_NAT_BEATS if i + 1 < len(clean_beats) else 0.78))

    return evs


def build_quote_anchor_events(anchor: dict[str, str], ch_idx: int = 0) -> list[tuple[str, object]]:
    """
    v51 Mid-Story Woven Sweet Spot (Quotes & Today's N2 Study Moments):
      0.45s -> Ultra-slow clear Tokyo native JA (-26%)
      -> 0.65s -> Immediate vivid plain Mandarin (-8%)
      -> 0.55s -> Repeated slow clear Tokyo native JA (-22%)
      -> 0.50s -> Hosts jump right back into the banter!
    """
    ja = str(anchor.get("ja") or "").strip()
    zh = str(anchor.get("zh") or "").strip()
    if not ja:
        return []
    if ja[-1] not in "。！？":
        ja = ja + "。"
    if zh and zh[-1] not in "。！？":
        zh = zh + "。"
    g = str(anchor.get("gender") or "M").strip().upper()
    if g not in ("F", "M"):
        g = "M"
    zh_spk = str(anchor.get("zh_spk") or "").strip()
    if zh_spk not in ("ECHO_ZH_D", "ECHO_ZH_W"):
        zh_spk = "ECHO_ZH_D" if (ch_idx % 2 == 0) else "ECHO_ZH_W"
    evs: list[tuple[str, object]] = [
        ("PAUSE", PAUSE_QUOTE_LEAD),
        (f"ECHO_JA_{g}_SLOW", ja),
    ]
    if zh:
        evs.append(("PAUSE", PAUSE_QUOTE_AFTER_SLOW))
        evs.append((zh_spk, zh))
        evs.append(("PAUSE", PAUSE_QUOTE_AFTER_ZH))
    else:
        evs.append(("PAUSE", PAUSE_DUAL_MID))
    evs.append((f"ECHO_JA_{g}_REPEAT", ja))
    evs.append(("PAUSE", PAUSE_QUOTE_TAIL))
    return evs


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
    force: bool = False,
) -> tuple[list[tuple[str, object]], dict[str, Any]]:
    """
    Cold zero-Chinese 40-second yesterday opener is DISABLED by default in v51
    (`ENABLE_COLD_YESTERDAY_OPENER = False`) so the episode jumps straight into
    lively banter with slow JA -> ZH -> repeat JA woven organically mid-story.
    """
    if not ENABLE_COLD_YESTERDAY_OPENER and not force:
        return [], {}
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
        evs.append((f"ECHO_JA_{g}_REPEAT", b["ja"]))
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
    """Pick 1 vivid N2 sentence from each act (5-6 total) for archive continuity."""
    picked: list[dict[str, str]] = []
    seen_ja: set[str] = set()
    tabs: list[str] = []
    n2_pts: list[str] = []

    ordered_blocks = [
        b for b in story_blocks if not str(b.get("id") or "").startswith("live_nhk_news_")
    ] + [
        b for b in story_blocks if str(b.get("id") or "").startswith("live_nhk_news_")
    ]

    def _block_candidates(b: dict[str, Any]) -> list[dict[str, str]]:
        cands = sanitize_n2_quote_anchors(b.get("n2_quote_anchors") or [])
        if not cands:
            cands = sanitize_n2_echo_beats(b.get("n2_echo_beats") or [])
        return cands

    for b in ordered_blocks:
        tab = str(b.get("short_tab") or "").strip()
        if tab and tab not in tabs and len(tabs) < 3 and not str(b.get("id") or "").startswith("live_nhk_news_"):
            tabs.append(tab)
        for pid in (b.get("point_ids") or []):
            ps = str(pid).strip()
            if ps.startswith("N2G-") and ps not in n2_pts:
                n2_pts.append(ps)
        for bt in _block_candidates(b):
            if bt.get("ja") and bt.get("zh") and bt["ja"] not in seen_ja:
                seen_ja.add(bt["ja"])
                picked.append({
                    "zh": bt["zh"],
                    "ja": bt["ja"],
                    "gender": "F" if len(picked) % 2 == 0 else "M",
                })
                break
        if len(picked) >= 6:
            break

    if len(picked) < 5:
        for b in ordered_blocks:
            for bt in _block_candidates(b):
                if bt.get("ja") and bt.get("zh") and bt["ja"] not in seen_ja:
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


# ==============================================================================
# v52 Live Synced Japanese Original Text Timeline Compiler (`ja_cues`)
# Captures 100% of spoken Japanese in 《锵锵三人行》:
#   - Mid-story real-person quotes & N2 study sentences (`n2_quote_anchors`: JA -> ZH -> JA)
#   - Standalone Japanese demonstration sentences & pure-JA turns (`*_JA`, `*_JA_SLOW/REPEAT`)
#   - Inline Japanese words/grammar spoken inside Mandarin turns (`{{carrier|kana}}`)
# ==============================================================================

_INLINE_SWAP_RE = re.compile(r"\{\{([^|]+)\|([^}]+)\}\}")
_ALL_KATAKANA_RE = re.compile(r"^[\u30a0-\u30ffー・]+$")
_HAS_KANJI_RE = re.compile(r"[\u4e00-\u9fff々]")

# Broadcast/cultural/grammatical terms that occasionally appear as bare kana in scripts
_EXTRA_RADIO_JA_TERMS: dict[str, tuple[str, str]] = {
    "こうていぶあい": ("公定歩合", "央行基准利率"),
    "ガマガエル": ("ガマガエル", "蟾蜍、蛤蟆"),
    "ワリコー": ("ワリコー", "日本兴业银行贴现金融债"),
    "ともなって": ("〜に伴って", "伴随着……"),
    "にしたがって": ("〜にしたがって", "随着……；按照……"),
    "かねない": ("〜かねない", "弄不好会引发坏结果"),
    "かぎりは": ("〜限りは", "只要……就一直"),
    "ざるをえない": ("〜ざるを得ない", "不得不……"),
    "わけにはいかない": ("〜わけにはいかない", "绝不能……"),
    "たちまち": ("たちまち", "转眼之间、瞬间"),
    "ろくに": ("ろくに", "（加否定）根本没好好地"),
    "せいぜい": ("せいぜい", "顶多、充其量"),
    "しゅっせ": ("出世", "晋升、出人头地"),
    "ぎょうじ": ("行事", "活动、仪式"),
    "しょうちょう": ("象徴", "象征"),
    "くふう": ("工夫", "巧思、下功夫"),
    "ひきこむ": ("引き込む", "拉入、卷入"),
    "なっとく": ("納得", "理解、信服"),
    "のみこむ": ("飲み込む", "吞下、领会"),
    "うばう": ("奪う", "夺取、剥夺"),
    "ます": ("ます形", "动词礼貌体词干"),
    "てけい": ("て形", "动词て形"),
    "たけい": ("た形", "动词た形"),
    "ないけい": ("ない形", "动词否定形"),
}

# Ensures 100% tap-to-lookup coverage on high-frequency N2 broadcast & story Japanese terms
RADIO_JA_TAP_LEXICON: dict[str, dict[str, str]] = {
    "大銀行": {"head": "大銀行", "kana": "だいぎんこう", "pos": "名词", "zh": "大型银行"},
    "幹部": {"head": "幹部", "kana": "かんぶ", "pos": "名词", "zh": "高管、干部"},
    "観葉植物": {"head": "観葉植物", "kana": "かんようしょくぶつ", "pos": "名词", "zh": "观叶植物、室内盆栽"},
    "葉": {"head": "葉", "kana": "は", "pos": "名词", "zh": "叶子"},
    "裏側": {"head": "裏側", "kana": "うらがわ", "pos": "名词", "zh": "背面、内侧"},
    "拭く": {"head": "拭く", "kana": "ふく", "pos": "五段动词", "zh": "擦拭"},
    "ルール": {"head": "ルール", "kana": "ルール", "pos": "名词", "zh": "规矩、规则"},
    "不祥事": {"head": "不祥事", "kana": "ふしょうじ", "pos": "名词", "zh": "丑闻、不光彩事件"},
    "バブル": {"head": "バブル", "kana": "バブル", "pos": "名词", "zh": "泡沫（经济）"},
    "限りは": {"head": "〜限りは", "kana": "かぎりは", "pos": "N2 语法", "zh": "只要……就一直"},
    "ろくに": {"head": "ろくに", "kana": "ろくに", "pos": "副词", "zh": "（加否定）根本没好好地"},
    "たちまち": {"head": "たちまち", "kana": "たちまち", "pos": "副词", "zh": "转眼之间、瞬间"},
    "資金": {"head": "資金", "kana": "しきん", "pos": "名词", "zh": "资金"},
    "頻繁": {"head": "頻繁", "kana": "ひんぱん", "pos": "な形容词", "zh": "频繁"},
    "罪": {"head": "罪", "kana": "つみ", "pos": "名词", "zh": "罪行、过错"},
    "犯す": {"head": "犯す", "kana": "おかす", "pos": "五段动词", "zh": "犯（罪、错）"},
    "尊厳": {"head": "尊厳", "kana": "そんげん", "pos": "名词", "zh": "尊严"},
    "勝手": {"head": "勝手", "kana": "かって", "pos": "な形容词", "zh": "擅自、随随便便"},
    "見栄え": {"head": "見栄え", "kana": "みばえ", "pos": "名词", "zh": "外观、表面好看程度"},
    "崩れる": {"head": "崩れる", "kana": "くずれる", "pos": "一段动词", "zh": "崩塌、瓦解"},
    "元": {"head": "元", "kana": "もと", "pos": "名词", "zh": "原始、原本"},
    "データ": {"head": "データ", "kana": "データ", "pos": "名词", "zh": "数据"},
    "作り話": {"head": "作り話", "kana": "つくりばなし", "pos": "名词", "zh": "编造的故事、谎话"},
    "いずれ": {"head": "いずれ", "kana": "いずれ", "pos": "副词", "zh": "早晚、迟早"},
    "見抜く": {"head": "見抜く", "kana": "みぬく", "pos": "五段动词", "zh": "看穿、识破"},
    "信じ込む": {"head": "信じ込む", "kana": "しんじこむ", "pos": "五段动词", "zh": "深信不疑、轻信"},
    "引き込む": {"head": "引き込む", "kana": "ひきこむ", "pos": "五段动词", "zh": "拉入、卷入"},
    "飲み込む": {"head": "飲み込む", "kana": "のみこむ", "pos": "五段动词", "zh": "吞下、领会"},
    "ガマガエル": {"head": "ガマガエル", "kana": "ガマガエル", "pos": "名词", "zh": "蟾蜍、蛤蟆"},
    "ワリコー": {"head": "ワリコー", "kana": "ワリコー", "pos": "名词", "zh": "日本兴业银行贴现金融债"},
    "公定歩合": {"head": "公定歩合", "kana": "こうていぶあい", "pos": "名词", "zh": "央行基准利率"},
    "出世": {"head": "出世", "kana": "しゅっせ", "pos": "名词", "zh": "晋升、出人头地"},
    "行事": {"head": "行事", "kana": "ぎょうじ", "pos": "名词", "zh": "活动、仪式"},
    "せいぜい": {"head": "せいぜい", "kana": "せいぜい", "pos": "副词", "zh": "顶多、充其量"},
    "ます形": {"head": "ます形", "kana": "ますけい", "pos": "语法", "zh": "动词礼貌体词干"},
    "金融": {"head": "金融", "kana": "きんゆう", "pos": "名词", "zh": "金融"},
    "数字": {"head": "数字", "kana": "すうじ", "pos": "名词", "zh": "数字"},
    "教授": {"head": "教授", "kana": "きょうじゅ", "pos": "名词", "zh": "教授"},
    "論文": {"head": "論文", "kana": "ろんぶん", "pos": "名词", "zh": "论文"},
}

_PURE_KANA_PREF: set[str] = {
    "たちまち", "ろくに", "せいぜい", "たまたま", "うっかり", "すっかり",
    "じっくり", "はっきり", "ゆっくり", "ぴったり", "ぐっすり", "ばったり",
    "こっそり", "あっさり", "わざわざ", "わざと", "せっかく", "なかなか",
    "ますます", "どんどん", "そろそろ", "いきなり", "いつのまにか",
    "とりあえず", "とにかく", "なるほど", "やっぱり", "やはり", "もっとも",
    "なおさら", "いっそう", "かえって", "むしろ", "まるで", "あたかも",
}


def _clean_cue_zh(zh: Any, max_len: int = 34) -> str:
    if isinstance(zh, (list, tuple)):
        s = "、".join(str(x).strip() for x in zh if str(x).strip())
    else:
        s = str(zh or "")
    s = s.replace("——", "：").replace("—", "：").strip()
    if not s:
        return ""
    if len(s) > max_len:
        parts = re.split(r"[；;。]", s)
        s = parts[0].strip() if parts and parts[0].strip() else s[:max_len]
    if len(s) > max_len:
        s = s[: max_len - 1].rstrip("，、：； ") + "…"
    return s


def build_inline_ja_lookup(story_blocks: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Build a lightweight context-aware kana -> (Japanese original surface, short zh) lookup context."""
    imm_by_kana: dict[str, dict[str, str]] = {}
    grammar_by_kana: dict[str, tuple[str, str]] = {}
    lex_by_kana: dict[str, list[tuple[str, str]]] = {}
    spotlight_words: set[str] = set()

    def _add_lex(kana_k: str, surf: str, zh_v: Any) -> None:
        kk = str(kana_k or "").strip("〜～ ")
        sf = str(surf or "").strip()
        zv = _clean_cue_zh(zh_v, max_len=28)
        if not kk or not sf:
            return
        bucket = lex_by_kana.setdefault(kk, [])
        for idx, (esf, ezh) in enumerate(bucket):
            if esf == sf:
                if (not ezh) and zv:
                    bucket[idx] = (esf, zv)
                return
        bucket.append((sf, zv))

    try:
        import immersion_vocab_engine as _ive
        for k, ent in (_ive.VOCAB_BY_KANA or {}).items():
            if isinstance(ent, dict):
                raw_zh = ent.get("zh") or ent.get("carrier") or ""
                clean_zh = _clean_cue_zh(raw_zh, max_len=24)
                imm_by_kana[str(k)] = {
                    "kanji": str(ent.get("kanji") or k),
                    "kana": str(k),
                    "zh": clean_zh,
                    "carrier": str(ent.get("carrier") or ""),
                }
                _add_lex(k, str(ent.get("kanji") or k), raw_zh)
    except Exception:
        pass

    try:
        from n2_prep.n2_grammar_syllabus import N2_GRAMMAR_SYLLABUS
        for g in N2_GRAMMAR_SYLLABUS:
            if not isinstance(g, dict):
                continue
            pt = str(g.get("point") or "").strip()
            soul = _clean_cue_zh(str(g.get("soul_meaning") or ""), max_len=28)
            for part in re.split(r"\s*[/／・]\s*", pt):
                clean_pt = part.strip()
                if not clean_pt:
                    continue
                bare = re.sub(r"[（(][^）)]*[）)]", "", clean_pt).lstrip("〜～").strip()
                full_opt = clean_pt.replace("（", "").replace("）", "").replace("(", "").replace(")", "").lstrip("〜～").strip()
                for cand in (bare, full_opt):
                    if cand and not _HAS_KANJI_RE.search(cand):
                        grammar_by_kana.setdefault(cand, (clean_pt if clean_pt.startswith(("〜", "～")) else f"〜{clean_pt}", soul))
    except Exception:
        pass

    try:
        from n2_prep.n2_full_lexicon import N2_FULL_LEXICON
        for surf, info in N2_FULL_LEXICON.items():
            if isinstance(info, dict):
                _add_lex(str(info.get("kana") or ""), str(info.get("head") or surf), info.get("zh") or "")
    except Exception:
        pass

    try:
        from vocab_cards import VOCAB_CARDS
        for surf, info in VOCAB_CARDS.items():
            if isinstance(info, dict):
                _add_lex(str(info.get("kana") or ""), str(surf), info.get("zh") or "")
    except Exception:
        pass

    try:
        from tutor_data import WORD_DICT
        for surf, info in WORD_DICT.items():
            if isinstance(info, dict):
                _add_lex(str(info.get("kana") or ""), str(info.get("head") or surf), info.get("zh") or "")
    except Exception:
        pass

    for blk in (story_blocks or []):
        if not isinstance(blk, dict):
            continue
        for t in (blk.get("today_vocab_spotlights") or []):
            if t:
                spotlight_words.add(str(t).strip())

    return {
        "imm_by_kana": imm_by_kana,
        "grammar_by_kana": grammar_by_kana,
        "lex_by_kana": lex_by_kana,
        "spotlight_words": spotlight_words,
    }


def resolve_inline_ja_term(
    kana: str,
    carrier_zh: str = "",
    context_txt: str = "",
    lookup_ctx: dict[str, Any] | None = None,
) -> dict[str, str]:
    """Resolve an inline spoken `{{carrier|kana}}` token to authentic Japanese original text (`ja`, `kana`, `zh`)."""
    k = re.sub(r"\s+", "", str(kana or "")).strip("。！？、・「」『』（）() ")
    carrier = str(carrier_zh or "").strip()
    ctx = str(context_txt or "")
    if not k:
        return {"ja": "", "kana": "", "zh": ""}

    if lookup_ctx is None:
        lookup_ctx = build_inline_ja_lookup()

    imm_map: dict[str, dict[str, str]] = lookup_ctx.get("imm_by_kana") or {}
    gram_map: dict[str, tuple[str, str]] = lookup_ctx.get("grammar_by_kana") or {}
    lex_map: dict[str, list[tuple[str, str]]] = lookup_ctx.get("lex_by_kana") or {}
    spotlights: set[str] = lookup_ctx.get("spotlight_words") or set()

    if k == "ます" and ("ます形" in ctx or "ます 形" in ctx or "形后头" in ctx or "动词" in ctx):
        return {"ja": "ます形", "kana": "ますけい", "zh": "动词礼貌体词干"}
    if k == "りは" and ("かぎりは" in ctx or "限字" in ctx or "限り" in ctx):
        return {"ja": "〜限りは", "kana": "かぎりは", "zh": "只要……就一直"}

    # 1. Exact immersion Carrier-Swap match (carrier matches immersion entry)
    if k in imm_map:
        ie = imm_map[k]
        if carrier and carrier not in ("这词", "这字", "这话") and (
            carrier == ie["carrier"] or carrier in ie["zh"] or carrier == ie["kanji"]
        ):
            return {"ja": ie["kanji"], "kana": k, "zh": ie["zh"]}

    # 2. Pure Katakana loanword / proper noun -> keep original Katakana intact!
    if _ALL_KATAKANA_RE.match(k):
        if k in _EXTRA_RADIO_JA_TERMS:
            sf, zv = _EXTRA_RADIO_JA_TERMS[k]
            return {"ja": sf, "kana": k, "zh": zv}
        cands = lex_map.get(k) or []
        zv = cands[0][1] if cands else ""
        return {"ja": k, "kana": k, "zh": zv}

    # 3. Curated broadcast/N2 grammar & cultural terms
    if k in _EXTRA_RADIO_JA_TERMS:
        sf, zv = _EXTRA_RADIO_JA_TERMS[k]
        return {"ja": sf, "kana": k, "zh": zv}

    # 4. Exact N2 grammar point match
    if k in gram_map:
        gsf, gzh = gram_map[k]
        return {"ja": gsf, "kana": k, "zh": gzh}

    # 5. Pure kana adverbs/expressions should stay authentic kana (never archaic kanji!)
    if k in _PURE_KANA_PREF:
        cands = lex_map.get(k) or []
        zv = next((z for s, z in cands if s == k and z), cands[0][1] if cands else "")
        return {"ja": k, "kana": k, "zh": zv}

    # 6. Context-scored homophone disambiguation across N2 + N3 lexicons
    cands = list(lex_map.get(k) or [])
    if k in imm_map:
        ie = imm_map[k]
        if not any(s == ie["kanji"] for s, _ in cands):
            cands.insert(0, (ie["kanji"], ie["zh"]))

    if cands:
        best_sf, best_zh = cands[0]
        best_score = -999
        for sf, zv in cands:
            sc = 0
            if sf in spotlights:
                sc += 60
            if _HAS_KANJI_RE.search(sf):
                sc += 6
            if carrier and carrier not in ("这词", "这字", "这话"):
                if carrier == sf or carrier in zv:
                    sc += 50
                elif any(ch in sf for ch in carrier if "\u4e00" <= ch <= "\u9fff"):
                    sc += 18
            if zv and ctx:
                for seg_z in re.split(r"[、，,;；/／（）() ]+", zv):
                    seg_z = seg_z.strip()
                    if len(seg_z) >= 2 and seg_z in ctx:
                        sc += 35
            if sf and ctx and sf in ctx:
                sc += 40
            if sc > best_score:
                best_score = sc
                best_sf, best_zh = sf, zv
        return {"ja": best_sf, "kana": k, "zh": best_zh}

    return {"ja": k, "kana": k, "zh": ""}


def _is_full_ja_event_key(ev_key: str) -> bool:
    k = str(ev_key or "")
    if k.startswith("ECHO_JA_"):
        return True
    if k.endswith("_JA_INLINE"):
        return False
    return k.endswith(("_JA", "_JA_SLOW", "_JA_REPEAT", "_JA_NAT"))


def compile_radio_ja_cues(
    raw_ja_events: list[dict[str, Any]],
    story_blocks: list[dict[str, Any]] | None = None,
    total_dur: float = 0.0,
) -> list[dict[str, Any]]:
    """
    Compile exact timeline `raw_ja_events` from `generate_daily_radio.py` into clean,
    zero-flicker, non-overlapping `ja_cues` for real-time Japanese original text display.
    """
    if not raw_ja_events:
        return []

    anchor_meta: dict[str, dict[str, str]] = {}
    for blk in (story_blocks or []):
        if not isinstance(blk, dict):
            continue
        for anc in (blk.get("n2_quote_anchors") or []):
            if not isinstance(anc, dict):
                continue
            aja = str(anc.get("ja") or "").replace("——", "、").replace("—", "、").strip()
            if aja and aja[-1] not in "。！？":
                aja += "。"
            if aja:
                anchor_meta[aja] = {
                    "kind": str(anc.get("kind") or "quote").strip().lower(),
                    "zh": str(anc.get("zh") or "").replace("——", "，").replace("—", "，").strip(),
                }
        for bt in (blk.get("n2_echo_beats") or []):
            if isinstance(bt, dict):
                bja = str(bt.get("ja") or "").replace("——", "、").replace("—", "、").strip()
                if bja and bja[-1] not in "。！？":
                    bja += "。"
                if bja and bja not in anchor_meta:
                    anchor_meta[bja] = {
                        "kind": "n2_study",
                        "zh": str(bt.get("zh") or "").replace("——", "，").replace("—", "，").strip(),
                    }

    lookup_ctx = build_inline_ja_lookup(story_blocks)
    out: list[dict[str, Any]] = []
    n = len(raw_ja_events)
    i = 0

    while i < n:
        ev = raw_ja_events[i]
        k = str(ev.get("ev_key") or "")
        ch = int(ev.get("chapter", 0))
        t0 = float(ev.get("start", 0.0))
        t1 = float(ev.get("end", t0))
        if t1 <= t0:
            i += 1
            continue

        # 1) Full Japanese sentences, mid-story quote anchors & N2 study moments
        if _is_full_ja_event_key(k):
            ja_txt = str(ev.get("text") or "").replace("——", "、").replace("—", "、").strip()
            if not ja_txt or _PII_RE.search(ja_txt):
                i += 1
                continue
            zh_txt = ""
            zh_start: float | None = None
            end_t = t1
            j = i + 1
            if j < n and str(raw_ja_events[j].get("ev_key") or "").startswith("ECHO_ZH_"):
                z_ev = raw_ja_events[j]
                if float(z_ev.get("start", 0.0)) - end_t <= 3.0:
                    zh_cand = str(z_ev.get("text") or "").replace("——", "，").replace("—", "，").strip()
                    if zh_cand and not _PII_RE.search(zh_cand):
                        zh_txt = zh_cand
                        zh_start = float(z_ev.get("start", end_t))
                        end_t = max(end_t, float(z_ev.get("end", end_t)))
                        j += 1
            if j < n and _is_full_ja_event_key(str(raw_ja_events[j].get("ev_key") or "")):
                nxt_ja = str(raw_ja_events[j].get("text") or "").replace("——", "、").replace("—", "、").strip()
                if nxt_ja == ja_txt and float(raw_ja_events[j].get("start", 0.0)) - end_t <= 5.0:
                    end_t = max(end_t, float(raw_ja_events[j].get("end", end_t)))
                    j += 1

            meta_hit = anchor_meta.get(ja_txt) or anchor_meta.get(ja_txt + "。") or {}
            if not zh_txt and meta_hit.get("zh"):
                zh_txt = meta_hit["zh"]
            kind = meta_hit.get("kind") or ("quote" if k.startswith("ECHO_JA_") else "sentence")
            if kind not in ("quote", "n2_study", "sentence"):
                kind = "sentence"

            cue_obj: dict[str, Any] = {
                "chapter": ch,
                "kind": kind,
                "ja": ja_txt,
                "zh": zh_txt,
                "start": round(t0, 2),
                "end": round(max(end_t, t0 + 0.4), 2),
            }
            if zh_start is not None:
                cue_obj["zh_start"] = round(zh_start, 2)
            out.append(cue_obj)
            i = j
            continue

        # 2) Skip standalone ECHO_ZH_ narration (e.g., legacy act intro not attached to a JA sentence)
        if k.startswith("ECHO_ZH_"):
            i += 1
            continue

        # 3) Inline Japanese words / grammar spoken inside Mandarin turns (`{{carrier|kana}}`)
        if k == "INLINE_SWAP":
            raw_s = str(ev.get("text") or "")
            turn_ctx = str(ev.get("turn_raw") or raw_s)
            matches = list(_INLINE_SWAP_RE.finditer(raw_s))
            if matches:
                plain_chars = 0
                last_pos = 0
                tok_items: list[tuple[float, dict[str, str]]] = []
                plain_total = len(_INLINE_SWAP_RE.sub(lambda m: m.group(2), raw_s))
                dur = max(0.4, t1 - t0)
                for m in matches:
                    plain_chars += len(raw_s[last_pos : m.start()])
                    carrier_s = m.group(1).strip()
                    kana_s = m.group(2).strip()
                    res = resolve_inline_ja_term(kana_s, carrier_s, turn_ctx, lookup_ctx)
                    if res.get("ja") and not _PII_RE.search(res["ja"]) and not _PII_RE.search(res.get("zh", "")):
                        est_t = t0 + dur * (plain_chars / float(max(1, plain_total)))
                        tok_items.append((est_t, res))
                    plain_chars += len(kana_s)
                    last_pos = m.end()

                if tok_items:
                    clusters: list[list[tuple[float, dict[str, str]]]] = [[tok_items[0]]]
                    for item in tok_items[1:]:
                        if item[0] - clusters[-1][-1][0] < 2.2:
                            clusters[-1].append(item)
                        else:
                            clusters.append([item])
                    n_cl = len(clusters)
                    for ci_idx, cl in enumerate(clusters):
                        first_t = cl[0][0]
                        last_t = cl[-1][0]
                        # Center tightly around exact interpolated speech offset so terms NEVER light up 10s early!
                        c_start = max(t0, first_t - 0.85)
                        if ci_idx > 0:
                            prev_mid = clusters[ci_idx - 1][-1][0]
                            c_start = max(c_start, 0.5 * (prev_mid + first_t))
                        term_span = sum(max(0.6, len(tr.get("kana") or tr.get("ja") or "") * 0.22) for _, tr in cl)
                        c_end = min(t1, last_t + max(2.2, term_span + 1.5))
                        if ci_idx + 1 < n_cl:
                            nxt_mid = clusters[ci_idx + 1][0][0]
                            c_end = min(c_end, 0.5 * (last_t + nxt_mid))
                        c_end = max(c_end, c_start + 0.6)
                        uniq_terms: list[dict[str, str]] = []
                        seen_ja: set[str] = set()
                        for _, tr in cl:
                            if tr["ja"] not in seen_ja:
                                seen_ja.add(tr["ja"])
                                uniq_terms.append(tr)
                        if uniq_terms:
                            if len(uniq_terms) == 1:
                                t_one = uniq_terms[0]
                                out.append({
                                    "chapter": ch,
                                    "kind": "term",
                                    "ja": t_one["ja"],
                                    "kana": t_one["kana"],
                                    "zh": t_one["zh"],
                                    "terms": uniq_terms,
                                    "start": round(c_start, 2),
                                    "end": round(c_end, 2),
                                })
                            else:
                                out.append({
                                    "chapter": ch,
                                    "kind": "term",
                                    "ja": " · ".join(t["ja"] for t in uniq_terms),
                                    "kana": " · ".join(t["kana"] for t in uniq_terms if t.get("kana")),
                                    "zh": "；".join(t["zh"] for t in uniq_terms if t.get("zh")),
                                    "terms": uniq_terms,
                                    "start": round(c_start, 2),
                                    "end": round(c_end, 2),
                                })
            i += 1
            continue

        i += 1

    # Post-pass: sort chronologically, merge immediate duplicate terms, prevent term bleed into full sentences
    out.sort(key=lambda c: (float(c["start"]), 0 if c["kind"] != "term" else 1))
    merged: list[dict[str, Any]] = []
    for c in out:
        if (
            merged
            and c["kind"] == "term"
            and merged[-1]["kind"] == "term"
            and c["chapter"] == merged[-1]["chapter"]
            and c["ja"] == merged[-1]["ja"]
            and float(c["start"]) - float(merged[-1]["end"]) <= 2.0
        ):
            merged[-1]["end"] = round(max(float(merged[-1]["end"]), float(c["end"])), 2)
            continue
        merged.append(c)

    for idx in range(len(merged) - 1):
        cur_c = merged[idx]
        nxt_c = merged[idx + 1]
        if cur_c["kind"] == "term" and nxt_c["kind"] != "term" and float(cur_c["end"]) > float(nxt_c["start"]):
            cur_c["end"] = round(max(float(cur_c["start"]) + 0.3, float(nxt_c["start"])), 2)

    final_cues: list[dict[str, Any]] = []
    for idx, c in enumerate(merged):
        if total_dur > 0:
            c["start"] = round(min(float(c["start"]), total_dur), 2)
            c["end"] = round(min(max(float(c["end"]), float(c["start"]) + 0.3), total_dur), 2)
        c["id"] = f"jc_{idx}"
        final_cues.append(c)
    return final_cues

