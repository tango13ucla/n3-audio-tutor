#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
JLPT N2 Zero-to-120 Live Curriculum Controller & Question/Vocab/Radio Bridge.

Single source of truth for:
1. Phase switching (`n3_sprint` <= 2026-12-05 -> `exam_day` 2026-12-06 -> `n2_climb` 2026-12-07..2027-03-31 -> `n1_sprint` >= 2027-04-01).
2. Complete 190-point JLPT N2 "Teach-First, Then 4-Choice Practice" Question Bank
   (hand-crafted primary + variant pairs for Days 1-14 + verified family-aware 4-choice cards for all 190 points).
3. Complete N2 3-Track Vocabulary Cards (Compound Verb Root Families + False Friends/Reading Traps + Pure-Kana Adverbs)
   with 100% bilingual CN+EN pronunciation mnemonics and concise 4-9 char collocation chunks.
4. N2 Day 1 (`2026-12-07`) Radio Bridge + Documentary Visual Queries + 15-line NHK All-Japanese Short Video Script.

100% Zero-PII public study module. Zero em dashes.
"""
from __future__ import annotations

import datetime
import json
import os
import re
import sys
from typing import Any

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_ROOT_DIR = os.path.dirname(_THIS_DIR)
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)

from n2_grammar_syllabus import N2_GRAMMAR_SYLLABUS, get_day_callback_grammar, get_day_new_grammar
from n2_radio_spaced_callback_engine import plan_n2_episode_pedagogy
from n2_radio_vol1_preview import N2_VOL1_METADATA, SALON_STORIES_N2_VOL1
from n2_radio_vol2_chengdu_special import (
    N2_VOL2_CHENGDU_JP_VIDEO_SCRIPTS,
    N2_VOL2_CHENGDU_METADATA,
    N2_VOL2_CHENGDU_VISUAL_TOPICS,
    SALON_STORIES_N2_VOL2_CHENGDU,
)
from n2_radio_vol2_3 import (
    N2_VOL2_3_JP_VIDEO_SCRIPTS,
    N2_VOL2_3_VISUAL_TOPICS,
    N2_VOL2_METADATA,
    N2_VOL3_METADATA,
    SALON_STORIES_N2_VOL2,
    SALON_STORIES_N2_VOL3,
)
from n2_radio_vol3_onoue_v51 import (
    N2_VOL3_ONOUE_METADATA,
    N2_VOL3_ONOUE_VISUAL_TOPICS,
    SALON_STORIES_N2_VOL3_ONOUE,
)
try:
    from n2_variant_bank import N2_CURATED_VARIANTS_BY_ID
except Exception:
    N2_CURATED_VARIANTS_BY_ID = {}
from n2_vocab_architecture import (
    N2_COMPOUND_VERB_FAMILIES,
    N2_CURATED_MNEMONICS,
    N2_FALSE_FRIENDS_AND_TRAPS,
    N2_FAST_SCREEN_KANJI,
    N2_KANA_ADVERBS_AND_CONJUNCTIONS,
    N2_NATIVE_KUNYOMI_CORE,
    N3_CARRYOVER_READING_WORDS,
    build_n2_daily_vocab_plan,
    get_kanji_onyomi_rule,
)
try:
    from n2_listening_studio import (
        build_n2_kanji_reading_points,
        build_n2_long_listening_points,
    )
except Exception:
    build_n2_long_listening_points = None
    build_n2_kanji_reading_points = None

N3_EXAM_DATE = datetime.date(2026, 12, 6)
# N3 exam completed on 2026-12-06 afternoon PT; enter July-2027 N2 Sound-First Track immediately!
N2_START_DATE = datetime.date(2026, 12, 6)
N2_RADIO_START_DATE = datetime.date(2026, 12, 7)
N2_TARGET_DATE = datetime.date(2027, 7, 4)
N1_TARGET_DATE = datetime.date(2027, 12, 5)
TRAVEL_START_DATE = datetime.date(2026, 12, 14)
TRAVEL_END_DATE = datetime.date(2027, 1, 9)
# Gentle post-France-break restart ramp (2026-12-22..2026-12-25) & sustainable lighter N2 rhythm (2026-12-22+)
RESTART_RAMP_START_DATE = datetime.date(2026, 12, 22)
RESTART_RAMP_END_DATE = datetime.date(2026, 12, 25)
LIGHTER_N2_START_DATE = datetime.date(2026, 12, 22)
# Weekly busiest-day light-touch schedule (Tue=1, Wed=2; confirmed by user 2026-12-12, effective 2026-12-13+)
BUSY_WEEKDAYS: tuple[int, ...] = (1, 2)
BUSY_WEEKDAY_START_DATE = datetime.date(2026, 12, 13)
_WEEKDAY_ZH = ("周一", "周二", "周三", "周四", "周五", "周六", "周日")


def _parse_date_arg(dt_or_str: datetime.date | str | None = None) -> datetime.date:
    if isinstance(dt_or_str, datetime.date):
        return dt_or_str
    s = str(dt_or_str or "").strip()
    if not s:
        s = os.environ.get("FORCE_STUDY_DATE", "").strip()
    if s:
        compact = s.replace("-", "")[:8]
        if len(compact) == 8 and compact.isdigit():
            return datetime.date(int(compact[:4]), int(compact[4:6]), int(compact[6:8]))
        return datetime.date.fromisoformat(s[:10])
    return datetime.date.today()


def is_restart_ramp_date(dt_or_str: datetime.date | str | None = None) -> bool:
    """Return True during the gentle 4-day post-break warm-up ramp (2026-12-22..2026-12-25)."""
    dt = _parse_date_arg(dt_or_str)
    return bool(RESTART_RAMP_START_DATE <= dt <= RESTART_RAMP_END_DATE)


def is_lighter_n2_schedule(dt_or_str: datetime.date | str | None = None) -> bool:
    """Return True from 2026-12-22 onward when the sustainable lighter N2 rhythm is active."""
    dt = _parse_date_arg(dt_or_str)
    return bool(dt >= LIGHTER_N2_START_DATE)


def is_busy_weekday_date(dt_or_str: datetime.date | str | None = None) -> bool:
    """Return True when the date is a scheduled busy weekday (Tue/Wed, effective 2026-12-13+)."""
    dt = _parse_date_arg(dt_or_str)
    return bool(dt >= BUSY_WEEKDAY_START_DATE and dt.weekday() in BUSY_WEEKDAYS)


def get_n2_radio_day(study_date_str: str | None = None) -> int:
    """Canonical N2 radio episode day index (Day 1 = 2026-12-07 N2 Vol.1 premiere; 0 before 2026-12-07)."""
    if not study_date_str:
        study_date_str = os.environ.get("FORCE_STUDY_DATE", "").strip()
    if study_date_str:
        dt = datetime.date.fromisoformat(str(study_date_str)[:10])
    else:
        dt = datetime.date.today()
    if dt < N2_RADIO_START_DATE:
        return 0
    return (dt - N2_RADIO_START_DATE).days + 1


def get_phase_info(study_date_str: str | None = None) -> dict[str, Any]:
    """Resolve active learning phase, track label, countdown target, and N2 day index."""
    if not study_date_str:
        study_date_str = os.environ.get("FORCE_STUDY_DATE", "").strip()
    if study_date_str:
        dt = datetime.date.fromisoformat(str(study_date_str)[:10])
    else:
        dt = datetime.date.today()

    wd = dt.weekday()
    wd_zh = _WEEKDAY_ZH[wd]
    is_busy_wd = is_busy_weekday_date(dt)
    is_restart = is_restart_ramp_date(dt)

    if dt < N3_EXAM_DATE:
        return {
            "study_date": dt.isoformat(),
            "phase": "n3_sprint",
            "track_label": "N3",
            "exam_date": N3_EXAM_DATE.isoformat(),
            "days_to_exam": (N3_EXAM_DATE - dt).days,
            "n2_day": 0,
            "n2_radio_day": 0,
            "is_travel_floor": False,
            "is_restart_ramp": False,
            "is_busy_weekday": False,
            "weekday": wd,
            "weekday_zh": wd_zh,
            "target_score": 120,
        }
    if dt <= N2_TARGET_DATE:
        n2_day = (dt - N2_START_DATE).days + 1
        return {
            "study_date": dt.isoformat(),
            "phase": "n2_climb",
            "track_label": "N2",
            "exam_date": N2_TARGET_DATE.isoformat(),
            "days_to_exam": (N2_TARGET_DATE - dt).days,
            "n2_day": n2_day,
            "n2_radio_day": get_n2_radio_day(dt.isoformat()),
            "is_travel_floor": TRAVEL_START_DATE <= dt <= TRAVEL_END_DATE,
            "is_restart_ramp": is_restart,
            "is_busy_weekday": is_busy_wd,
            "weekday": wd,
            "weekday_zh": wd_zh,
            "target_score": 130,
        }
    return {
        "study_date": dt.isoformat(),
        "phase": "n1_sprint",
        "track_label": "N1",
        "exam_date": N1_TARGET_DATE.isoformat(),
        "days_to_exam": max(0, (N1_TARGET_DATE - dt).days),
        "n2_day": (N2_TARGET_DATE - N2_START_DATE).days + 1,
        "n2_radio_day": get_n2_radio_day(dt.isoformat()),
        "is_travel_floor": False,
        "is_restart_ramp": False,
        "is_busy_weekday": is_busy_wd,
        "weekday": wd,
        "weekday_zh": wd_zh,
        "target_score": 120,
    }


def _clean_text(s: str) -> str:
    """Enforce zero em dashes across all generated N2 copy."""
    return str(s or "").replace("——", "，").replace("—", "，").strip()


# ==============================================================================
# CURATED FLAGSHIP N2 DAY 1-14 QUESTION PAIRS (Primary + Variant = 56 Cards)
# ==============================================================================
# Each key is N2G-xxx -> list of dicts (prompt, choices[4], answer, full_ja, zh_meaning, why_line, form_line, option_notes)
CURATED_N2_CARDS: dict[str, list[dict[str, Any]]] = {
    "N2G-001": [
        {
            "id": "N2G-001",
            "prompt": "赤字が続いており、不採算店を閉め（　　）。",
            "choices": ["ざるを得ない", "わけにはいかない", "かねない", "ほかはない"],
            "answer": "ざるを得ない",
            "full_ja": "赤字が続いており、不採算店を閉めざるを得ない。",
            "zh_meaning": "亏损持续不断，实在不得不关闭不赚钱的门店。",
            "why_line": "前面「閉め」是动词ない形去掉ない的词干，表示心里不情愿但形势所迫只能关店。",
            "form_line": "Vない形去ない + ざるを得ない（する变せざるを得ない）；わけにはいかない与ほかはない须接辞书形。",
            "option_notes": {
                "ざるを得ない": "接在动词ない形去ない词干「閉め」后面，精准表达客观亏损逼迫下的无奈不得不。",
                "わけにはいかない": "表示道义上「绝不能」，且前面必须接辞书形「閉める」，接「閉め」形态错误。",
                "かねない": "接ます形表示「弄不好会出坏事」，这里已是经营决定而非推测风险。",
                "ほかはない": "表示只好，但前面必须接辞书形「閉める」，不能接「閉め」。",
            },
        },
        {
            "id": "N2V-001",
            "prompt": "主要部品の調達が止まり、工場の稼働を一時停止（　　）。",
            "choices": ["せざるを得ない", "しざるを得ない", "するわけにはいかない", "しかねない"],
            "answer": "せざるを得ない",
            "full_ja": "主要部品の調達が止まり、工場の稼働を一時停止せざるを得ない。",
            "zh_meaning": "核心零件断供，工厂实在不得不暂时停产。",
            "why_line": "核心考する动词的唯一特殊变体：停止する接ざるを得ない时，必须变成「せざるを得ない」。",
            "form_line": "する → せざるを得ない（绝不能写成しざるを得ない）。",
            "option_notes": {
                "せざるを得ない": "サ变动词「停止する」接ざるを得ない的标准唯一形态，考场高频送分点。",
                "しざるを得ない": "常见形态陷阱，する接ざるを得ない固定用古语未然形「せ」。",
                "するわけにはいかない": "意为「绝不能停产」，与零件断供被迫停产的语境相反。",
                "しかねない": "表「弄不好会停产」的担忧，不如被迫决定贴切。",
            },
        },
    ],
    "N2G-002": [
        {
            "id": "N2G-002",
            "prompt": "先輩に頼まれた以上、途中で投げ出す（　　）。",
            "choices": ["わけにはいかない", "ざるを得ない", "恐れがある", "に違いない"],
            "answer": "わけにはいかない",
            "full_ja": "先輩に頼まれた以上、途中で投げ出すわけにはいかない。",
            "zh_meaning": "既然受前辈所托，绝不能半途而废。",
            "why_line": "出于对前辈的情义和责任底线「绝不能撂挑子」，用辞书形「投げ出す」直接接わけにはいかない。",
            "form_line": "V辞书形 + わけにはいかない（于情于理绝不能）。",
            "option_notes": {
                "わけにはいかない": "准确表达顾及情义责任「绝不能半途而废」，接辞书形「投げ出す」完全匹配。",
                "ざるを得ない": "意为被迫不得不，不仅意思相反，前面也须接ない形去ない词干。",
                "恐れがある": "表有发生坏事的风险，不用于表达自己的道德底线。",
                "に違いない": "表说话人主观断定「一定」，与前辈嘱托的约束感不符。",
            },
        },
        {
            "id": "N2V-002",
            "prompt": "社外秘の数字なので、たとえ親しい友人でも教える（　　）。",
            "choices": ["わけにはいかない", "ほかはない", "つつある", "一方だ"],
            "answer": "わけにはいかない",
            "full_ja": "社外秘の数字なので、たとえ親しい友人でも教えるわけにはいかない。",
            "zh_meaning": "因为是公司机密数字，就算是铁哥们也绝不能告诉。",
            "why_line": "职业保密底线决定了「绝不能说」，用教える + わけにはいかない。",
            "form_line": "V辞书形 + わけにはいかない表社会常识或职业底线下的「不能」。",
            "option_notes": {
                "わけにはいかない": "最自然表达职业保密原则下的「于理绝不能透露」。",
                "ほかはない": "意为「只好告诉」，语义完全相反。",
                "つつある": "接ます形表「正在逐渐变化」，接辞书形错误且义不符。",
                "一方だ": "表朝单一方向恶化或加剧，语义完全不搭。",
            },
        },
    ],
    "N2G-003": [
        {
            "id": "N2G-003",
            "prompt": "終電を逃し、タクシーもつかまらないので、歩いて帰る（　　）。",
            "choices": ["ほかない", "わけにはいかない", "かねる", "がたい"],
            "answer": "ほかない",
            "full_ja": "終電を逃し、タクシーもつかまらないので、歩いて帰るほかない。",
            "zh_meaning": "错过了末班车又打不到出租，只好走着回家。",
            "why_line": "所有交通工具全堵死了，只剩走路这一条退路，用辞书形 + ほかない（只好）。",
            "form_line": "V辞书形 + ほかない / ほかはない（别无他法只好）。",
            "option_notes": {
                "ほかない": "表达其他选项全灭、只剩唯一退路的「只好」，接辞书形「帰る」完全准确。",
                "わけにはいかない": "意为「绝不能走回去」，与语境相反。",
                "かねる": "接ます形表委婉拒绝或难以办到，接辞书形错误。",
                "がたい": "接ます形表心理上难以做到，接辞书形错误。",
            },
        },
        {
            "id": "N2V-003",
            "prompt": "バックアップが残っていない以上、最初から作り直す（　　）。",
            "choices": ["ほかはない", "わけがない", "ものではない", "べきではない"],
            "answer": "ほかはない",
            "full_ja": "バックアップが残っていない以上、最初から作り直すほかはない。",
            "zh_meaning": "既然没有留备份，只好从头重做。",
            "why_line": "没留备份等于退路全断，只能接受现实从头再来，用作り直す + ほかはない。",
            "form_line": "V辞书形 + ほかはない 强调「除了这一招别无选择」。",
            "option_notes": {
                "ほかはない": "准确表达无路可退、只好重做的无奈。",
                "わけがない": "意为「绝不可能重做」，不符语境。",
                "ものではない": "表常识告诫「不该…」，与客观无备份不搭。",
                "べきではない": "意为「不应该重做」，意思相反。",
            },
        },
    ],
    "N2G-004": [
        {
            "id": "N2G-004",
            "prompt": "恩師の退任パーティーなので、忙しくても出席（　　）。",
            "choices": ["しないわけにはいかない", "するわけにはいかない", "しかねない", "するほかない"],
            "answer": "しないわけにはいかない",
            "full_ja": "恩師の退任パーティーなので、忙しくても出席しないわけにはいかない。",
            "zh_meaning": "是恩师的荣休晚宴，再忙也不能不出席。",
            "why_line": "按情理「不能不去」就是双重否定：Vない形 + わけにはいかない。",
            "form_line": "Vない形 + わけにはいかない（不能不…，按人情职责必须做）。",
            "option_notes": {
                "しないわけにはいかない": "双重否定精准传达顾及师生情谊「不能不出席」。",
                "するわけにはいかない": "意为「绝不能出席」，意思完全反了。",
                "しかねない": "意为「弄不好会出席」，仅用于不良后果，完全不合。",
                "するほかない": "侧重无计可施的唯一退路，少了「顾及人情道义」的味道。",
            },
        },
        {
            "id": "N2V-004",
            "prompt": "お客様から直接ご指摘を受けた以上、誠意を持って対応（　　）。",
            "choices": ["しないわけにはいかない", "するわけにはいかない", "しがたい", "しっこない"],
            "answer": "しないわけにはいかない",
            "full_ja": "お客様から直接ご指摘を受けた以上、誠意を持って対応しないわけにはいかない。",
            "zh_meaning": "既然顾客直接提出了指正，于情于理不能不诚恳应对。",
            "why_line": "面对客户直接反馈，职责与信誉要求「不能不认真处理」，选双重否定。",
            "form_line": "Vない形 + わけにはいかない 考「不得不」的人情职责面。",
            "option_notes": {
                "しないわけにはいかない": "准确表达职责所在「不能不回应」。",
                "するわけにはいかない": "变成「绝不能应对」，逻辑相反。",
                "しがたい": "意为「难以应对」，不符合承接责任的语气。",
                "しっこない": "口语断言「绝对不可能」，既太随意又语义相反。",
            },
        },
    ],
    "N2G-005": [
        {
            "id": "N2G-005",
            "prompt": "高齢化（　　）、医療や介護の社会保障費が年々増えている。",
            "choices": ["に伴って", "に基づいて", "をめぐって", "に限って"],
            "answer": "に伴って",
            "full_ja": "高齢化に伴って、医療や介護の社会保障費が年々増えている。",
            "zh_meaning": "伴随着老龄化，医疗与照护的社会保障费连年攀升。",
            "why_line": "前项「高齢化」是宏观大趋势，后项社保费同步增长，用「に伴って」表伴随引发的变化。",
            "form_line": "N / V辞书形 + に伴って（に伴い）常用于人口、技术、政策等宏观变化。",
            "option_notes": {
                "に伴って": "新闻经济标配，表达前项大变化顺带引出后项同步变化。",
                "に基づいて": "意为「依据某种数据或法规」，老龄化是趋势不是法规依据。",
                "をめぐって": "意为「围绕某争议焦点展开博弈」，后项需有争论或对立。",
                "に限って": "意为「偏偏」或「仅限」，语义完全不符。",
            },
        },
        {
            "id": "N2V-005",
            "prompt": "新路線の開通（　　）、駅周辺の地価が大きく上昇した。",
            "choices": ["に伴い", "に際し", "に反し", "に対し"],
            "answer": "に伴い",
            "full_ja": "新路線の開通に伴い、駅周辺の地価が大きく上昇した。",
            "zh_meaning": "随着新线路开通，车站周边地价大幅上涨。",
            "why_line": "开通新线这一大变化直接伴随地价上涨，书面简练形用「に伴い」。",
            "form_line": "に伴い 是 に伴って 的书面中顿形，N2 财经新闻极高频。",
            "option_notes": {
                "に伴い": "准确表达新线开通所伴随引发的周边地价联动上涨。",
                "に際し": "意为「在…重大仪式之际」，多接致辞或准备工作，不接自然结果。",
                "に反し": "意为「与…相反」，逻辑相反。",
                "に対し": "意为「针对/对比」，不能表达随变化而来的联动结果。",
            },
        },
    ],
    "N2G-006": [
        {
            "id": "N2G-006",
            "prompt": "現場の責任者の指示（　　）、速やかに避難してください。",
            "choices": ["にしたがって", "につれて", "に伴って", "をめぐって"],
            "answer": "にしたがって",
            "full_ja": "現場の責任者の指示にしたがって、速やかに避難してください。",
            "zh_meaning": "请遵照现场负责人的指示，迅速避难。",
            "why_line": "「にしたがって」除了表「随着」，还有独门第二义「遵照指示或规则行事」，につれて没有这个意思。",
            "form_line": "指示・ルール・計画 + にしたがって（遵照/按照）。",
            "option_notes": {
                "にしたがって": "唯一兼有「随着变化」与「遵照指示」双义的句型，此处考「遵照」。",
                "につれて": "只能表自然单向随变，绝对不能接「指示」表遵照。",
                "に伴って": "表宏观变化附带引发另一变化，不能表听从指挥。",
                "をめぐって": "表围绕争议展开讨论，与服从指令避难不符。",
            },
        },
        {
            "id": "N2V-006",
            "prompt": "調査が進む（　　）、当初は見えなかった構造的な課題が浮上してきた。",
            "choices": ["にしたがって", "に基づいて", "をはじめ", "を除いて"],
            "answer": "にしたがって",
            "full_ja": "調査が進むにしたがって、当初は見えなかった構造的な課題が浮上してきた。",
            "zh_meaning": "随着调查推进，最初看不到的结构性课题逐渐浮出水面。",
            "why_line": "动词辞书形「進む」后面接「にしたがって」，表示随着前项推进，后项同步显现。",
            "form_line": "V辞书形 + にしたがって（随着推进）。",
            "option_notes": {
                "にしたがって": "接动词辞书形「進む」表同步推进，完全准确。",
                "に基づいて": "前面须接名词（如調査に基づいて），不能直接接动词「進む」。",
                "をはじめ": "接名词表「以…为首」，接动词错误。",
                "を除いて": "接名词表「除…之外」，接动词错误。",
            },
        },
    ],
    "N2G-007": [
        {
            "id": "N2G-007",
            "prompt": "このまま油断していると、取り返しのつかない事故を起こし（　　）。",
            "choices": ["かねない", "かねる", "がたい", "つつある"],
            "answer": "かねない",
            "full_ja": "このまま油断していると、取り返しのつかない事故を起こしかねない。",
            "zh_meaning": "就这样大意下去，弄不好会引发无法挽回的大事故。",
            "why_line": "「乌鸦嘴警报」担心坏结果真的发生，用动词ます形词干「起こし」+ かねない。",
            "form_line": "Vます形去ます + かねない（严禁用于好事，专表「弄不好会出糟事」）。",
            "option_notes": {
                "かねない": "精准表达「大意下去很可能会酿成大祸」的负面警示。",
                "かねる": "形似义反！表心理或立场上「难以办到/不便答应」。",
                "がたい": "表心理情感上「难以置信/难以原谅」，语义不搭。",
                "つつある": "表「正在逐渐…」，与假设条件「このまま油断していると」不搭。",
            },
        },
        {
            "id": "N2V-007",
            "prompt": "曖昧な表現をそのまま残すと、取引先の誤解を招き（　　）。",
            "choices": ["かねない", "かねる", "抜く", "きる"],
            "answer": "かねない",
            "full_ja": "曖昧な表現をそのまま残すと、取引先の誤解を招きかねない。",
            "zh_meaning": "把含糊措辞原样留着，弄不好会招致合作方误解。",
            "why_line": "「招く」的ます形词干「招き」接 かねない，警示可能引发负面后果「误解」。",
            "form_line": "Vます形 + かねない 常搭配 事故を起こす・誤解を招く・信頼を失う。",
            "option_notes": {
                "かねない": "高频固定搭配「誤解を招きかねない（弄不好会招来误解）」。",
                "かねる": "意为「难以招致误解」，语义完全跑偏。",
                "抜く": "表坚持到底完成，不用于负面误解。",
                "きる": "表彻底做完，不能表对坏结果的担忧。",
            },
        },
    ],
    "N2G-008": [
        {
            "id": "N2G-008",
            "prompt": "その件につきましては、私の一存ではお答えし（　　）。",
            "choices": ["かねます", "かねません", "がたいです", "つつあります"],
            "answer": "かねます",
            "full_ja": "その件につきましては、私の一存ではお答えしかねます。",
            "zh_meaning": "关于那件事，凭我个人实在不便答复。",
            "why_line": "职场最典雅的委婉拒绝「实在不便答应/难以做到」，用ます形词干 + かねる（敬体 かねます）。",
            "form_line": "Vます形去ます + かねる / かねます（不是不会，而是立场/规定上不便）。",
            "option_notes": {
                "かねます": "日本职场与客服天花板级委婉拒绝「お答えしかねます」。",
                "かねません": "变成「弄不好会回答」，完全相反。",
                "がたいです": "偏主观情感难以接受（如信じがたい），不如 かねます 适合礼貌婉拒。",
                "つつあります": "意为「正在逐渐回答」，不符。",
            },
        },
        {
            "id": "N2V-008",
            "prompt": "期限を過ぎておりますので、返品のご要望には応じ（　　）。",
            "choices": ["かねます", "かねません", "ざるを得ません", "一方です"],
            "answer": "かねます",
            "full_ja": "期限を過ぎておりますので、返品のご要望には応じかねます。",
            "zh_meaning": "因为已过期限，实在无法满足您的退货要求。",
            "why_line": "「応じる」ます形词干「応じ」+ かねます，代表规章制度下礼貌而坚定的回绝。",
            "form_line": "ご要望に応じかねます / 引き受けかねます 是 N2 听力与读解必背套装。",
            "option_notes": {
                "かねます": "礼貌委婉拒绝的标准商务表达「无法满足要求」。",
                "かねません": "意为「弄不好会答应」，完全相反。",
                "ざるを得ません": "意为「不得不答应」，逻辑完全反了。",
                "一方です": "表单向加剧，且须接辞书形。",
            },
        },
    ],
    "N2G-009": [
        {
            "id": "N2G-009",
            "prompt": "あんなに誠実な人が嘘をついたとは信じ（　　）。",
            "choices": ["がたい", "かねない", "ほかない", "一方だ"],
            "answer": "がたい",
            "full_ja": "あんなに誠実な人が嘘をついたとは信じがたい。",
            "zh_meaning": "那么诚实的人竟然撒了谎，实在令人难以置信。",
            "why_line": "「信じる」属于心理感受动词，表达内心「很难相信」用ます形词干 + がたい。",
            "form_line": "信じ・許し・理解し・受け入れ + がたい（心理情感上很难，区分物理难 にくい）。",
            "option_notes": {
                "がたい": "心理动词固定高分搭档「信じがたい（难以置信）」。",
                "かねない": "意为「弄不好会相信」，意思反了。",
                "ほかない": "接辞书形表只好，此处形态与意思双错。",
                "一方だ": "接辞书形表单向变化，完全不符。",
            },
        },
        {
            "id": "N2V-009",
            "prompt": "長年支えてくれた仲間を裏切る行為は、到底許し（　　）。",
            "choices": ["がたい", "かねない", "やすい", "つつある"],
            "answer": "がたい",
            "full_ja": "長年支えてくれた仲間を裏切る行為は、到底許しがたい。",
            "zh_meaning": "背叛常年支持自己的伙伴这种行径，实在难以原谅。",
            "why_line": "前面副词「到底（无论如何也）」呼应强烈的否定情感，配「許しがたい（难以原谅）」。",
            "form_line": "到底 + Vます形 + がたい 是 N2 经典呼应组合。",
            "option_notes": {
                "がたい": "与「到底」强呼应，精准表达情感底线上的「绝难原谅」。",
                "かねない": "意为「弄不好会原谅」，意思完全相反。",
                "やすい": "意为「容易原谅」，与「到底」呼应错误且义反。",
                "つつある": "意为「正在逐渐原谅」，语义不合。",
            },
        },
    ],
    "N2G-010": [
        {
            "id": "N2G-010",
            "prompt": "強い台風の影響で、今夜は大雨が降る（　　）。",
            "choices": ["恐れがある", "わけにはいかない", "ほかはない", "限りでは"],
            "answer": "恐れがある",
            "full_ja": "強い台風の影響で、今夜は大雨が降る恐れがある。",
            "zh_meaning": "受强台风影响，今晚有下暴雨的危险。",
            "why_line": "气象灾害与新闻官方预警「有发生不良后果的风险」，固定用 V辞书形 / Nの + 恐れがある。",
            "form_line": "V辞书形 / Nの + 恐れがある（比 かねない 更客观官方，NHK 气象/财经标配）。",
            "option_notes": {
                "恐れがある": "NHK 气象与社会新闻最标准风险预警句型。",
                "わけにはいかない": "意为「绝不能下雨」，自然现象不能用道义约束。",
                "ほかはない": "意为「只好下雨」，用于人的无奈选择，不能用于天气。",
                "限りでは": "意为「就…所知范围来看」，不用于结句预告灾害。",
            },
        },
        {
            "id": "N2V-010",
            "prompt": "この橋は老朽化が進んでおり、大きな地震で崩落の（　　）。",
            "choices": ["恐れがある", "わけがない", "一方だ", "どころではない"],
            "answer": "恐れがある",
            "full_ja": "この橋は老朽化が進んでおり、大きな地震で崩落の恐れがある。",
            "zh_meaning": "这座桥老化严重，大地震时有坍塌的隐患。",
            "why_line": "名词「崩落」加「の」直接接「恐れがある」，是公文与防灾报告的核心写法。",
            "form_line": "Nの + 恐れがある（如 崩落の恐れ・延期の恐れ・感染拡大の恐れ）。",
            "option_notes": {
                "恐れがある": "「Nの + 恐れがある」精准传达客观安全隐患。",
                "わけがない": "前面需接句型或辞书形，且语义为「绝无可能」，与老化矛盾。",
                "一方だ": "前面须接动词辞书形，不能接「崩落の」。",
                "どころではない": "意为「根本顾不上…」，语义和接续都不符。",
            },
        },
    ],
    "N2G-011": [
        {
            "id": "N2G-011",
            "prompt": "最新の調査データ（　　）、来年度の予算配分を決定した。",
            "choices": ["に基づいて", "をめぐって", "に伴って", "に限って"],
            "answer": "に基づいて",
            "full_ja": "最新の調査データに基づいて、来年度の予算配分を決定した。",
            "zh_meaning": "基于最新调查数据，决定了下一年度的预算分配。",
            "why_line": "以客观硬数据、法律或调查结果为依据做决策，用 N + に基づいて。",
            "form_line": "N + に基づいて（基づき・基づくN）强调客观权威依据。",
            "option_notes": {
                "に基づいて": "精准表达以客观数据作为决策硬根据。",
                "をめぐって": "意为「围绕某争议焦点」，后面需要多方争论而非依数据拍板。",
                "に伴って": "意为「随着某种变化」，数据本身不是变化过程。",
                "に限って": "意为「偏偏/仅限」，完全不合。",
            },
        },
        {
            "id": "N2V-011",
            "prompt": "契約書の条項（　　）手続きを進めさせていただきます。",
            "choices": ["に基づき", "に際し", "を除き", "に限り"],
            "answer": "に基づき",
            "full_ja": "契約書の条項に基づき手続きを進めさせていただきます。",
            "zh_meaning": "我们将依据合同条款推进相关手续。",
            "why_line": "法律条款和合同依据在商务书面语里常用简洁中顿形「に基づき」。",
            "form_line": "法律・規定・契約 + に基づき（依据…）。",
            "option_notes": {
                "に基づき": "商务合同与公文最高频写法「依据条款」。",
                "に際し": "意为「在…之际」，条款不是时间节点。",
                "を除き": "意为「除了条款之外」，语义相反。",
                "に限り": "意为「仅限于」，与依约办理不符。",
            },
        },
    ],
    "N2G-012": [
        {
            "id": "N2G-012",
            "prompt": "戦後の実在の事件（　　）、その有名な映画が作られた。",
            "choices": ["をもとにして", "を中心にして", "をめぐって", "を問わず"],
            "answer": "をもとにして",
            "full_ja": "戦後の実在の事件をもとにして、その有名な映画が作られた。",
            "zh_meaning": "那部著名电影是以战后真实事件为原型拍出来的。",
            "why_line": "以真实事件、小说或亲身经历作为创作蓝本/素材，固定用「をもとにして」。",
            "form_line": "素材・経験・実話 + をもとに（して）（以…为蓝本创作）。",
            "option_notes": {
                "をもとにして": "电影、小说、艺术创作的标配「以真实事件为原型」。",
                "を中心にして": "意为「以…为中心向外辐射」，多用于人群、地区或议题核心。",
                "をめぐって": "意为「围绕…展开争论」，与创作蓝本不同。",
                "を問わず": "意为「不论…」，前面需接对比性条件名词（如年齢・国籍）。",
            },
        },
        {
            "id": "N2V-012",
            "prompt": "利用者から届いた声（　　）、アプリの使い勝手を一から見直した。",
            "choices": ["をもとに", "を契機に", "を除いて", "を抜きに"],
            "answer": "をもとに",
            "full_ja": "利用者から届いた声をもとに、アプリの使い勝手を一から見直した。",
            "zh_meaning": "以用户反馈为素材，从头重新审视了应用的顺手程度。",
            "why_line": "把用户反馈当作改进产品的直接材料和出发点，用「をもとに」。",
            "form_line": "N + をもとに（して）兼顾文艺创作与产品迭代蓝本。",
            "option_notes": {
                "をもとに": "最贴合以用户声音为蓝本优化产品体验。",
                "を契機に": "强调重大转折事件分水岭，不如「をもとに」贴合「拿反馈当素材」。",
                "を除いて": "意为「排除用户声音」，逻辑相反。",
                "を抜きに": "意为「省掉用户声音」，逻辑相反。",
            },
        },
    ],
    "N2G-013": [
        {
            "id": "N2G-013",
            "prompt": "若い世代（　　）、昭和レトロの喫茶店やレコードが再評価されている。",
            "choices": ["を中心に", "をめぐって", "に基づいて", "を問わず"],
            "answer": "を中心に",
            "full_ja": "若い世代を中心に、昭和レトロの喫茶店やレコードが再評価されている。",
            "zh_meaning": "以年轻一代为核心，昭和复古咖啡馆和黑胶唱片正被重新评价。",
            "why_line": "以某个群体或地区为核心向外扩散流行，用「を中心に（して）」。",
            "form_line": "人/地域/テーマ + を中心に（して） / を中心とした + N。",
            "option_notes": {
                "を中心に": "新闻文化报道高频结构「以年轻群体为核心」。",
                "をめぐって": "强调争端博弈，这里并无对立冲突。",
                "に基づいて": "表依据数据或法规，不能接人群。",
                "を問わず": "意为「不论年龄」，但前面「若い世代」是单一特定群体，不能接を問わず。",
            },
        },
        {
            "id": "N2V-013",
            "prompt": "来月の会議では、新しいAI機能（　　）議論を行う予定だ。",
            "choices": ["を中心とした", "に基づいた", "を除いた", "に限った"],
            "answer": "を中心とした",
            "full_ja": "来月の会議では、新しいAI機能を中心とした議論を行う予定だ。",
            "zh_meaning": "下个月的会议计划展开以新AI功能为核心的讨论。",
            "why_line": "修饰后面的名词「議論」，用连体形「を中心とした」。",
            "form_line": "N1 + を中心とした + N2（以 N1 为核心的 N2）。",
            "option_notes": {
                "を中心とした": "修饰名词「議論」的精准书面连体形。",
                "に基づいた": "意为「基于新AI功能的讨论」，少了「以此为主轴」的聚焦感。",
                "を除いた": "意为「排除新AI功能的讨论」，语义不符。",
                "に限った": "意为「仅限于」，语气过窄生硬。",
            },
        },
    ],
    "N2G-014": [
        {
            "id": "N2G-014",
            "prompt": "消費税の引き下げ（　　）、与野党の激しい議論が続いている。",
            "choices": ["をめぐって", "に基づいて", "に伴って", "をはじめ"],
            "answer": "をめぐって",
            "full_ja": "消費税の引き下げをめぐって、与野党の激しい議論が続いている。",
            "zh_meaning": "围绕下调消费税，执政党与在野党的激烈争论仍在继续。",
            "why_line": "后半句出现「与野党の激しい議論（多方激烈争辩）」，一眼锁死带对立博弈色彩的「をめぐって」。",
            "form_line": "争议焦点 + をめぐって（をめぐるN），后项必有 議論・対立・争い・意見が分かれる。",
            "option_notes": {
                "をめぐって": "N2 新闻阅读与语法绝对王牌，专配多方博弈争论。",
                "に基づいて": "表依据，不能引出两派激烈对立。",
                "に伴って": "表随变化引发另一变化，非争议焦点。",
                "をはじめ": "表举头号代表例子，与执政在野交锋无关。",
            },
        },
        {
            "id": "N2V-014",
            "prompt": "深海資源の開発（　　）国際ルール作りが難航している。",
            "choices": ["をめぐる", "に基づく", "に伴う", "を除く"],
            "answer": "をめぐる",
            "full_ja": "深海資源の開発をめぐる国際ルール作りが難航している。",
            "zh_meaning": "围绕深海资源开发的国际规则制定正陷入僵局。",
            "why_line": "修饰后面的名词「国際ルール作り」，且暗含各国利益博弈与僵局，用连体形「をめぐる」。",
            "form_line": "N1 + をめぐる + N2（围绕 N1 的争端/谈判/规则博弈）。",
            "option_notes": {
                "をめぐる": "修饰名词的标准连体形，完美贴合各国角力的「難航」。",
                "に基づく": "表依据，深海开发不是制定规则的法律依据。",
                "に伴う": "表伴随产生，弱化了各国围绕该焦点争执的核心意味。",
                "を除く": "意为「排除深海开发」，语义相反。",
            },
        },
    ],
}

# Clean morphological distractor pools by connection pattern for all remaining N2G-015..N2G-190 points
_N2_SLOT_POOLS: list[list[str]] = [
    ["限りは", "限りでは", "わけにはいかない", "ほかはない", "どころか", "ものの", "としても"],
    ["に限らず", "に限って", "を除いて", "を問わず", "をはじめ", "をめぐって", "に基づいて", "に伴って", "に際して", "に当たって"],
    ["を契機に", "をきっかけに", "を中心にして", "をもとにして", "抜きで", "をよそに", "を通じて"],
    ["つつある", "一方だ", "かねない", "かねる", "がたい", "つつも", "抜く", "きる"],
    ["次第だ", "次第では", "あまり", "ばかりに", "ものの", "くせに", "といっても", "としても", "にしろ"],
    ["どころか", "どころではない", "ばかりか", "のみならず", "うえに", "に限らず", "はもちろん"],
    ["以上は", "上は", "からには", "限りは", "だけに", "ばかりに", "ものの"],
    ["にわたって", "にかけて", "を通じて", "を通して", "に沿って", "に反して", "に対して", "に関して"],
    ["恐れがある", "わけにはいかない", "ざるを得ない", "に違いない", "に決まっている", "はずがない", "ほかない"],
    ["っこない", "ようがない", "わけがない", "ものではない", "べきではない", "どころではない"],
]


def _extract_primary_surface(point: str, example_ja: str) -> str | None:
    """Find the exact inflected surface of an N2 grammar point inside its example sentence."""
    # Split alternatives like "〜に伴って / 〜に伴い" or "〜限り（は）"
    raw_parts = re.split(r"\s*/\s*", point)
    candidates: list[str] = []
    for rp in raw_parts:
        clean = rp.replace("〜", "").replace("～", "").strip()
        clean = re.sub(r"（[^）]*）", "", clean).strip()
        # Also include variant with optional parenthetical kept
        with_opt = rp.replace("〜", "").replace("～", "").replace("（", "").replace("）", "").strip()
        for c in (with_opt, clean):
            c = re.sub(r"\s+三连总决算.*|\s+四连总决算.*|\s+新闻.*|\s+转折.*", "", c).strip()
            if c and len(c) >= 2 and c not in candidates:
                candidates.append(c)
        # Also try past/polite stems (た / ます / ず)
        if clean.endswith("ない"):
            candidates.append(clean[:-2] + "なかった")
            candidates.append(clean[:-2] + "ず")
        if clean.endswith("る"):
            candidates.append(clean[:-1] + "た")
            candidates.append(clean[:-1] + "ます")
    # Prefer longest exact substring match inside example_ja
    candidates.sort(key=len, reverse=True)
    for c in candidates:
        if c in example_ja:
            return c
    # Fallback: try kana stem or last 3+ chars
    return None


def _pick_n2_distractors(answer: str, family: str, all_items: list[dict]) -> list[str]:
    """Pick 3 natural, distinct N2 distractors matching the slot of `answer`."""
    out: list[str] = []
    seen = {answer}
    # 1) Same slot pool match first
    for pool in _N2_SLOT_POOLS:
        if answer in pool or any(answer.endswith(p) or p.endswith(answer) for p in pool if len(p) >= 3):
            for cand in pool:
                if cand not in seen and len(cand) <= 14:
                    out.append(cand)
                    seen.add(cand)
                if len(out) >= 3:
                    return out
    # 2) Sibling grammar points from same or nearby families
    same_fam = [g for g in all_items if g["family"] == family]
    other_fam = [g for g in all_items if g["family"] != family]
    for grp in (same_fam, other_fam):
        for g in grp:
            raw = re.split(r"\s*/\s*", g["point"])[0]
            cand = re.sub(r"（[^）]*）", "", raw.replace("〜", "").replace("～", "")).strip()
            cand = re.sub(r"\s+.*$", "", cand).strip()
            if not cand or len(cand) < 2 or len(cand) > 12 or cand in seen:
                continue
            # Preserve broad particle start similarity when possible
            if answer.startswith("に") and not cand.startswith(("に", "を", "で", "と")) and len(out) < 2:
                continue
            if answer.startswith("を") and not cand.startswith(("を", "に")) and len(out) < 2:
                continue
            out.append(cand)
            seen.add(cand)
            if len(out) >= 3:
                return out
    # 3) Hard fallback pool
    for fb in ("わけにはいかない", "にもかかわらず", "にしたがって", "をめぐって", "どころか", "ものの"):
        if fb not in seen:
            out.append(fb)
            seen.add(fb)
        if len(out) >= 3:
            break
    return out[:3]


_N2_POOL_GLOSS_EXTRA: dict[str, str] = {
    "限りは": "只要某种状态还持续着，就一直成立",
    "を中心にして": "以……为中心开展或构成",
    "をもとにして": "以……为基础或素材创作/制定",
    "つつも": "虽然心里知道/做着A，却还是B（带自责或无奈）",
    "きる": "彻底做完、做到尽头（接动词ます形）",
    "次第だ": "取决于……，或正式说明事情经过",
    "次第では": "视情况而定，结果可能不同",
    "うえに": "而且、再加上（叠加同类评价）",
    "はもちろん": "A就更不用说了，连B也如此",
    "以上は": "既然已经……，就理应/必须……",
    "上は": "既然已经决定了/成了事实，就必须……",
    "に決まっている": "肯定、毫无疑问（说话人强烈主观断定）",
    "はずがない": "按道理绝不可能……",
}
_N2_GLOSS_CACHE: dict[str, str] | None = None


def _lookup_n2_distractor_gloss(surface: str, all_items: list[dict]) -> str:
    global _N2_GLOSS_CACHE
    if _N2_GLOSS_CACHE is None:
        m: dict[str, str] = dict(_N2_POOL_GLOSS_EXTRA)
        for g in all_items:
            soul = _clean_text(str(g.get("soul_meaning") or g.get("soul") or "")).replace("—", "，").strip()
            if not soul:
                continue
            for part in re.split(r"\s*[/／]\s*", str(g.get("point") or "")):
                k = re.sub(r"[〜～]", "", part).strip()
                k_plain = re.sub(r"[（(][^）)]*[）)]", "", k).strip()
                k_with_opt = k.replace("（", "").replace("）", "").replace("(", "").replace(")", "").strip()
                for kk in (k, k_plain, k_with_opt):
                    if kk and kk not in m:
                        m[kk] = soul
        _N2_GLOSS_CACHE = m
    s = str(surface or "").strip()
    if s in _N2_GLOSS_CACHE:
        return _N2_GLOSS_CACHE[s]
    s_clean = re.sub(r"^[〜～]+", "", s).strip()
    if s_clean in _N2_GLOSS_CACHE:
        return _N2_GLOSS_CACHE[s_clean]
    for k, v in _N2_GLOSS_CACHE.items():
        if len(k) >= 3 and (s_clean.endswith(k) or k.endswith(s_clean)):
            return v
    return ""


# Explicit exact blank spans for inflected / paired N2 syllabus points so 100% of N2 cards blank cleanly with zero spoilers
_N2_EXPLICIT_BLANK_SPANS: dict[str, tuple[str, bool]] = {
    "N2G-028": ("一方で", False),
    "N2G-041": ("がちになる", False),
    "N2G-042": ("気味", False),
    "N2G-044": ("っぽく", False),
    "N2G-045": ("得る", False),
    "N2G-056": ("でならない", False),
    "N2G-076": ("ことは", False),
    "N2G-079": ("かのうちに", False),
    "N2G-085": ("抜いた", False),
    "N2G-086": ("てばかりいても", False),
    "N2G-109": ("だけあって", False),
    "N2G-114": ("と比べ", False),
    "N2G-117": ("ほど", False),
    "N2G-128": ("にかかわる", False),
    "N2G-129": ("抜きにしては", False),
    "N2G-136": ("んばかりの", False),
    "N2G-140": ("というより、むしろ", False),
    "N2G-141": ("というか", True),
    "N2G-142": ("さえ", False),
    "N2G-150": ("どころの騒ぎではなく", False),
    "N2G-158": ("させていただきます", False),
    "N2G-159": ("いただき", False),
    "N2G-160": ("お送りしております", False),
    "N2G-180": ("一方で", False),
    "N2G-181": ("やら", True),
    "N2G-182": ("なり", True),
    "N2G-186": ("ずにはいられなかった", False),
}


def _load_auto_n2_variants_by_gid() -> dict[str, list[dict[str, Any]]]:
    """Load nightly Gemini-authored N2 grammar variants from audio/auto_generated_n2_variants.json."""
    out: dict[str, list[dict[str, Any]]] = {}
    p = os.path.join(_ROOT_DIR, "audio", "auto_generated_n2_variants.json")
    if not os.path.exists(p):
        return out
    try:
        rows = json.loads(open(p, encoding="utf-8").read())
        if not isinstance(rows, list):
            return out
        for it in rows:
            if not isinstance(it, dict):
                continue
            gid = str(it.get("variant_of") or it.get("gid") or "").strip()
            cid = str(it.get("id") or "").strip()
            choices = it.get("choices") or []
            ans = str(it.get("answer") or "").strip()
            if not gid or not cid or not isinstance(choices, list) or len(choices) != 4 or ans not in choices:
                continue
            out.setdefault(gid, []).append({
                "id": cid,
                "prompt": str(it.get("prompt") or ""),
                "choices": [str(x) for x in choices],
                "answer": ans,
                "full_ja": str(it.get("full_ja") or ""),
                "zh_meaning": str(it.get("zh_meaning") or ""),
                "why_line": str(it.get("why_line") or ""),
                "form_line": str(it.get("form_line") or it.get("core_rule") or ""),
                "option_notes": dict(it.get("option_notes") or {}),
            })
    except Exception:
        return {}
    return out


def build_n2_question_bank() -> list[dict[str, Any]]:
    """
    Build complete 190-point JLPT N2 Teach-First 4-Choice Question Bank.
    Merges CURATED_N2_CARDS + N2_CURATED_VARIANTS_BY_ID (Days 1..25 launch-month >=3 scenarios each)
    + audio/auto_generated_n2_variants.json (nightly cloud runway factory).
    Returns list of structured point records directly compatible with `build_html.py`'s DATA.points schema.
    """
    auto_n2_by_gid = _load_auto_n2_variants_by_gid()
    bank: list[dict[str, Any]] = []
    for g in N2_GRAMMAR_SYLLABUS:
        gid = g["id"]
        pt = _clean_text(g["point"])
        fam = _clean_text(g["family"])
        conn = _clean_text(g["connection"])
        soul = _clean_text(g["soul_meaning"])
        twin = _clean_text(g["vs_twin"])
        ex_ja = _clean_text(g["example_ja"])
        ex_zh = _clean_text(g["example_zh"])

        curated = CURATED_N2_CARDS.get(gid)
        if curated:
            prim_raw = curated[0]
            vars_raw = list(curated[1:])
        else:
            explicit_span = _N2_EXPLICIT_BLANK_SPANS.get(gid)
            if explicit_span and explicit_span[0] in ex_ja:
                span_txt, replace_all = explicit_span
                prompt = ex_ja.replace(span_txt, "（　　）") if replace_all else ex_ja.replace(span_txt, "（　　）", 1)
                ans = span_txt
            else:
                surf = _extract_primary_surface(pt, ex_ja)
                if surf and surf in ex_ja:
                    prompt = ex_ja.replace(surf, "（　　）", 1)
                    ans = surf
                else:
                    # Safe structural fallback if syllabus point is a 3-way synthesis card (e.g., N2G-185..190)
                    first_clause = re.split(r"\s*/\s*", pt)[0].replace("〜", "").replace("～", "").strip()
                    first_clause = re.sub(r"（[^）]*）", "", first_clause).strip()
                    first_clause = re.sub(r"\s+.*$", "", first_clause).strip() or "わけにはいかない"
                    if first_clause in ex_ja:
                        prompt = ex_ja.replace(first_clause, "（　　）", 1)
                        ans = first_clause
                    else:
                        # Extract matching sub-token from any slash option
                        found = ""
                        for part in re.split(r"\s*/\s*", pt):
                            pc = re.sub(r"（[^）]*）", "", part.replace("〜", "").replace("～", "")).strip()
                            pc = re.sub(r"\s+.*$", "", pc).strip()
                            if pc and pc in ex_ja:
                                found = pc
                                break
                        if found:
                            prompt = ex_ja.replace(found, "（　　）", 1)
                            ans = found
                        else:
                            prompt = f"「{pt}」に最も近い使い方はどれ？（例：{ex_ja}）"
                            ans = first_clause
            distractors = _pick_n2_distractors(ans, fam, N2_GRAMMAR_SYLLABUS)
            choices = [ans] + distractors
            opt_notes = {ans: (f"接续：{conn}" if conn else soul)}
            for d in distractors:
                gloss = _lookup_n2_distractor_gloss(d, N2_GRAMMAR_SYLLABUS)
                opt_notes[d] = gloss if gloss else f"「{d}」与本句语义或接续不合"
            prim_raw = {
                "id": gid,
                "prompt": prompt,
                "choices": choices,
                "answer": ans,
                "full_ja": ex_ja,
                "zh_meaning": ex_zh,
                "why_line": soul,
                "form_line": f"接续：{conn}。{twin}",
                "option_notes": opt_notes,
            }
            vars_raw = []

        # Append curated Days 1..25 launch-month variants + nightly auto-authored N2 variants (deduped by ID)
        seen_vids = {str(prim_raw["id"])} | {str(v["id"]) for v in vars_raw}
        for extra_v in list(N2_CURATED_VARIANTS_BY_ID.get(gid) or []) + list(auto_n2_by_gid.get(gid) or []):
            ev_id = str(extra_v.get("id") or "").strip()
            if ev_id and ev_id not in seen_vids:
                vars_raw.append(extra_v)
                seen_vids.add(ev_id)

        # Teach card (Zero-to-120 "先教后练"!)
        teach_left_ja = f"{pt.split('/')[0].strip()}"
        teach_right_ja = ""
        teach_right_sub = ""
        m_vs = re.search(r"vs\s*([^（(]+)", twin)
        if m_vs:
            teach_right_ja = m_vs.group(1).strip().rstrip("；。，")
            teach_right_sub = twin
        else:
            teach_right_ja = conn[:28]
            teach_right_sub = twin or soul

        teach_obj = {
            "left": {"ja": teach_left_ja, "sub": soul},
            "right": {"ja": teach_right_ja, "sub": teach_right_sub},
            "connection": conn,
            "vs_twin": twin,
            "example_ja": ex_ja,
            "zh_meaning": ex_zh,
            "rule": f"{conn}。{soul}",
            "audio": f"./audio/{gid}_exp.mp3",
        }

        def _fmt_card(c: dict[str, Any]) -> dict[str, Any]:
            cid = c["id"]
            return {
                "id": cid,
                "prompt": _clean_text(c["prompt"]),
                "choices": [_clean_text(x) for x in c["choices"]],
                "answer": _clean_text(c["answer"]),
                "full_ja": _clean_text(c["full_ja"]),
                "zh_meaning": _clean_text(c["zh_meaning"]),
                "why_line": _clean_text(c["why_line"]),
                "form_line": _clean_text(c["form_line"]),
                "opt_notes": {_clean_text(k): _clean_text(v) for k, v in (c.get("option_notes") or {}).items()},
                "q_audio": f"./audio/{cid}_q.mp3",
                "exp_audio": f"./audio/{cid}_exp.mp3",
                "listen_parts": None,
                "is_listening": False,
            }

        bank.append({
            "id": gid,
            "subject": "语法",
            "point": pt,
            "point_key": pt,
            "family": fam,
            "day": g["day"],
            "kana": g["kana"],
            "modality": "both",
            "exam_weight": 95 if g["day"] <= 34 else 88,
            "roi_score": 9.8 if g["day"] <= 14 else 7.2,
            "is_new_n2": True,
            "teach": teach_obj,
            "primary": _fmt_card(prim_raw),
            "variants": [_fmt_card(v) for v in vars_raw],
        })
    return bank


# ==============================================================================
# N2 3-TRACK VOCABULARY CARD BUILDER (100% Bilingual Mnemonics + 4-9 Char Chunks)
# ==============================================================================
def _compact_chunk(chunk_ja: str, target: str) -> str:
    """Ensure every collocation chunk is concise (<= 10 chars) for calm 1-line Zen display."""
    s = _clean_text(chunk_ja)
    if len(s) <= 10:
        return s
    # Split on punctuation and keep the clause containing target
    for sep in ("。", "、", "，"):
        if sep in s:
            for part in s.split(sep):
                if target in part and 2 <= len(part) <= 10:
                    return part.strip()
    idx = s.find(target)
    if idx >= 0:
        start = max(0, idx - 3)
        end = min(len(s), start + 10)
        sub = s[start:end].strip("。、，")
        if len(sub) >= len(target) and len(sub) <= 10:
            return sub
    return target[:10]


def _make_n2_mnemonic(word: str, kana: str, zh: str, extra: str = "") -> str:
    """Build a crisp, memorable bilingual/root reading lock for every N2 vocab word (ZERO robotic filler)."""
    w = str(word or "").strip()
    if w in N2_CURATED_MNEMONICS:
        return _clean_text(N2_CURATED_MNEMONICS[w])
    try:
        import vocab_cards as _vc
        existing = _vc.get_pronunciation_mnemonic(w, kana)
        if existing:
            return _clean_text(existing)
    except Exception:
        pass
    extra_clean = _clean_text(extra)
    if extra_clean and len(extra_clean) >= 6:
        return extra_clean
    # Root-aware compound verb locks for any newly expanded future compound verb
    suffix_hints = [
        ("込む", "こむ", "往里扎进去、装进或陷入"),
        ("直す", "なおす", "推倒重来、修好或重新审视"),
        ("切る", "きる", "一刀切到底、做到极限"),
        ("切れる", "きれる", "彻底切光耗尽"),
        ("出す", "だす", "从里头冒出、掏出或突然开始"),
        ("合う", "あう", "彼此面对面双向互动"),
        ("抜く", "ぬく", "顶住困难死磕穿到底"),
        ("返す", "かえす", "反手打回去、反复重来"),
        ("返る", "かえる", "回头翻过来看"),
        ("受ける", "うける", "双手稳稳接住承担"),
        ("止める", "とめる", "稳稳停住接住消化"),
        ("入れる", "いれる", "敞开门放进来接纳"),
        ("上げる", "あげる", "往上抬起或打磨收尾"),
        ("下げる", "さげる", "往下拉低降门槛"),
        ("かける", "かける", "主动凑上去搭上动作"),
        ("付く", "つく", "紧紧贴上追上靠拢"),
        ("消す", "けす", "一把抹掉撤销"),
        ("落とす", "おとす", "往下漏掉没抓住"),
        ("送る", "おくる", "目送过去先放一边"),
    ]
    short_zh = re.sub(r"[（(][^）)]*[）)]", "", str(zh or "").split(" · ")[0].split("、")[0]).strip(" ，。")
    for suf_w, suf_k, suf_tip in suffix_hints:
        if w.endswith(suf_w):
            stem_k = kana[:-len(suf_k)] if kana.endswith(suf_k) else kana
            return _clean_text(f"前半 {stem_k} 加上 {suf_k} 表示{suf_tip}，合起来就是「{short_zh}」")
    if extra_clean:
        return extra_clean
    if short_zh:
        return _clean_text(f"「{kana}」记住意思是「{short_zh}」")
    return _clean_text(f"听熟原声「{kana}」，结合语境直接记")


def build_n2_vocab_cards() -> dict[str, dict[str, Any]]:
    """Build complete N2 Sound-First flashcard dictionary (with On-yomi rules + N3 carryover traps)."""
    cards: dict[str, dict[str, Any]] = {}
    day_counter = 0

    # Track B-0: N3 ungraduated high-trap carryover words (retire separate Anki cleanly!)
    for word, kana, red_hint, zh, myth in N3_CARRYOVER_READING_WORDS:
        day_counter += 1
        hl_tok = red_hint.split("·")[0].strip() if "·" in red_hint else kana[:2]
        hl_tag = red_hint.split("·")[1].strip() if "·" in red_hint else "易错拍"
        if hl_tok not in kana:
            hl_tok = kana[:2]
        cards[word] = {
            "mode": "kanji_read",
            "track": "reading_trap",
            "family": "N3高频读音扫雷",
            "day_slot": 1,
            "chunk_ja": word,
            "target": word,
            "kana": kana,
            "trap_hl": [hl_tok],
            "trap_tag": hl_tag,
            "onyomi_rule": _clean_text(get_kanji_onyomi_rule(word, kana)),
            "zh_opaque": True,
            "pitch": "",
            "zh": _clean_text(zh),
            "twin": _clean_text(myth),
            "mnemonic": _make_n2_mnemonic(word, kana, zh, myth),
            "audio": f"./audio/words/n2_{word}.mp3",
        }

    # Track C-1: Compound Verb Root Families
    for fam_name, fam_obj in N2_COMPOUND_VERB_FAMILIES.items():
        core_img = _clean_text(fam_obj.get("core_image", ""))
        for word, kana, zh, chunk_ja, chunk_zh in fam_obj["items"]:
            day_counter += 1
            cards[word] = {
                "mode": "kanji_read",
                "track": "hard_bone",
                "family": _clean_text(fam_name),
                "day_slot": ((day_counter - 1) % 30) + 1,
                "chunk_ja": _compact_chunk(chunk_ja, word),
                "target": word,
                "kana": kana,
                "trap_hl": [kana[:2]] if len(kana) >= 2 else [kana],
                "trap_tag": "复合动词",
                "onyomi_rule": _clean_text(get_kanji_onyomi_rule(word, kana)),
                "zh_opaque": True,
                "pitch": "",
                "zh": _clean_text(f"{zh} · {chunk_zh}"),
                "twin": core_img,
                "mnemonic": _make_n2_mnemonic(word, kana, zh),
                "audio": f"./audio/words/n2_{word}.mp3",
            }

    # Track B: False Friends & Kanji Reading Traps
    for word, kana, red_hint, zh, myth in N2_FALSE_FRIENDS_AND_TRAPS:
        day_counter += 1
        hl_tok = red_hint.split("·")[0].strip() if "·" in red_hint else kana[:2]
        hl_tag = red_hint.split("·")[1].strip() if "·" in red_hint else "易错拍"
        if hl_tok not in kana:
            hl_tok = kana[:2]
        cards[word] = {
            "mode": "kanji_read",
            "track": "reading_trap",
            "family": "假朋友与读音陷阱",
            "day_slot": ((day_counter - 1) % 30) + 1,
            "chunk_ja": word,
            "target": word,
            "kana": kana,
            "trap_hl": [hl_tok],
            "trap_tag": hl_tag,
            "onyomi_rule": _clean_text(get_kanji_onyomi_rule(word, kana)),
            "zh_opaque": True,
            "pitch": "",
            "zh": _clean_text(zh),
            "twin": _clean_text(myth),
            "mnemonic": _make_n2_mnemonic(word, kana, zh, myth),
            "audio": f"./audio/words/n2_{word}.mp3",
        }

    # Track C-2: Pure-Kana Adverbs & Conjunctions
    for word, kana, zh, chunk_ja, chunk_zh in N2_KANA_ADVERBS_AND_CONJUNCTIONS:
        day_counter += 1
        has_kanji = bool(re.search(r"[\u4e00-\u9fff]", word))
        cards[word] = {
            "mode": "kanji_read" if has_kanji else "kana_meaning",
            "track": "hard_bone",
            "family": "假名副词与接续",
            "day_slot": ((day_counter - 1) % 30) + 1,
            "chunk_ja": _compact_chunk(chunk_ja, word),
            "target": word,
            "kana": kana,
            "trap_hl": [kana[:2]] if len(kana) >= 2 else [kana],
            "trap_tag": "语感核心",
            "onyomi_rule": _clean_text(get_kanji_onyomi_rule(word, kana)) if has_kanji else "",
            "zh_opaque": True,
            "pitch": "",
            "zh": _clean_text(f"{zh} · {chunk_zh}"),
            "twin": _clean_text(chunk_zh),
            "mnemonic": _make_n2_mnemonic(word, kana, zh),
            "audio": f"./audio/words/n2_{word}.mp3",
        }

    # Track C-3: Native Kun-yomi Core Verbs & Adjectives (硬骨头和语训读)
    for word, kana, zh, chunk_ja, chunk_zh in N2_NATIVE_KUNYOMI_CORE:
        if word in cards:
            continue
        day_counter += 1
        cards[word] = {
            "mode": "kanji_read",
            "track": "hard_bone",
            "family": "和语核心训读",
            "day_slot": ((day_counter - 1) % 30) + 1,
            "chunk_ja": _compact_chunk(chunk_ja, word),
            "target": word,
            "kana": kana,
            "trap_hl": [kana[:2]] if len(kana) >= 2 else [kana],
            "trap_tag": "和语训读",
            "onyomi_rule": "",
            "zh_opaque": True,
            "pitch": "",
            "zh": _clean_text(f"{zh} · {chunk_zh}"),
            "twin": _clean_text(chunk_zh),
            "mnemonic": _make_n2_mnemonic(word, kana, zh),
            "audio": f"./audio/words/n2_{word}.mp3",
        }

    # Track A: Fast-Screen Regular On-yomi Kanji (1-tap sound verification; miss -> demotes to 3-day deep drill!)
    for word, kana, red_hint, zh, fam_rule in N2_FAST_SCREEN_KANJI:
        if word in cards:
            continue
        day_counter += 1
        hl_tok = red_hint.split("·")[0].strip() if "·" in red_hint else kana[:2]
        hl_tag = red_hint.split("·")[1].strip() if "·" in red_hint else "规律音读"
        if hl_tok not in kana:
            hl_tok = kana[:2]
        rule_txt = _clean_text(fam_rule or get_kanji_onyomi_rule(word, kana))
        cards[word] = {
            "mode": "kanji_read",
            "track": "fast_screen",
            "family": "规律汉字快筛",
            "day_slot": ((day_counter - 1) % 30) + 1,
            "chunk_ja": word[:10],
            "target": word,
            "kana": kana,
            "trap_hl": [hl_tok],
            "trap_tag": hl_tag,
            "onyomi_rule": rule_txt,
            "zh_opaque": False,
            "pitch": "",
            "zh": _clean_text(zh),
            "twin": rule_txt,
            "mnemonic": _make_n2_mnemonic(word, kana, zh, rule_txt),
            "audio": f"./audio/words/n2_{word}.mp3",
        }

    # Dynamic Cloud-Relayed N2 Vocab Runway Expansion (auto_n2_vocab_bank.json, grows smoothly toward 2,000 N2 words)
    auto_vocab_path = os.path.join(_THIS_DIR, "auto_n2_vocab_bank.json")
    if os.path.exists(auto_vocab_path):
        _protected_auto_words: set[str] = {
            "にとって", "について", "によって", "において", "に対して", "に関して",
            "をめぐって", "を通じて", "にわたって", "をもとに", "を中心に", "をはじめ",
            "閉める", "開ける", "未確認", "復習", "確認", "結果", "答え", "意味",
        }
        try:
            from vocab_cards import VOCAB_CARDS as _N3_VC
            _protected_auto_words.update(str(k).strip() for k in _N3_VC.keys() if str(k).strip())
        except Exception:
            pass
        for _g in N2_GRAMMAR_SYLLABUS:
            _gp = re.sub(r"[〜～・\s/／（）()①②③]+", "", str(_g.get("point") or ""))
            if _gp:
                _protected_auto_words.add(_gp)
        try:
            with open(auto_vocab_path, encoding="utf-8") as _avf:
                raw_auto = json.load(_avf)
            if isinstance(raw_auto, list):
                for entry in raw_auto:
                    if not isinstance(entry, dict):
                        continue
                    word = str(entry.get("word") or "").strip()
                    kana = str(entry.get("kana") or "").strip()
                    zh = _clean_text(str(entry.get("zh") or ""))
                    if (
                        not word
                        or not kana
                        or not zh
                        or word in cards
                        or word in _protected_auto_words
                        or word.startswith(("〜", "～"))
                        or len(word) > 10
                    ):
                        continue
                    track = str(entry.get("track") or "reading_trap").strip()
                    if track not in ("fast_screen", "reading_trap", "hard_bone"):
                        track = "reading_trap"
                    has_kanji = bool(re.search(r"[\u4e00-\u9fff]", word))
                    if not has_kanji and track == "fast_screen":
                        track = "hard_bone"
                    chunk_ja = _compact_chunk(str(entry.get("chunk_ja") or word), word)
                    chunk_zh = _clean_text(str(entry.get("chunk_zh") or ""))
                    rule_txt = _clean_text(str(entry.get("onyomi_rule") or (get_kanji_onyomi_rule(word, kana) if has_kanji else "")))
                    twin_txt = _clean_text(str(entry.get("twin") or rule_txt or chunk_zh))
                    hl_raw = str(entry.get("trap_hl") or "").strip()
                    hl_tok = hl_raw if (hl_raw and hl_raw in kana) else (kana[:2] if len(kana) >= 2 else kana)
                    hl_tag = _clean_text(str(entry.get("trap_tag") or ("规律音读" if track == "fast_screen" else ("和语核心" if track == "hard_bone" else "易错拍"))))
                    fam_default = "规律汉字快筛" if track == "fast_screen" else ("N2云端精编词" if track == "hard_bone" else "N2读音狙击")
                    day_counter += 1
                    mn_raw = _clean_text(str(entry.get("mnemonic") or ""))
                    mn_extra = mn_raw or (rule_txt if len(rule_txt) >= 6 else "")
                    cards[word] = {
                        "mode": "kanji_read" if has_kanji else "kana_meaning",
                        "track": track,
                        "is_auto": True,
                        "family": _clean_text(str(entry.get("family") or fam_default)),
                        "day_slot": ((day_counter - 1) % 30) + 1,
                        "chunk_ja": chunk_ja,
                        "target": word,
                        "kana": kana,
                        "trap_hl": [hl_tok],
                        "trap_tag": hl_tag,
                        "onyomi_rule": rule_txt,
                        "zh_opaque": False if track == "fast_screen" else True,
                        "pitch": "",
                        "zh": _clean_text(f"{zh} · {chunk_zh}") if (chunk_zh and chunk_zh not in zh and track == "hard_bone") else zh,
                        "twin": twin_txt,
                        "mnemonic": _make_n2_mnemonic(word, kana, zh, mn_extra),
                        "audio": f"./audio/words/n2_{word}.mp3",
                    }
        except Exception:
            pass

    return cards


# ==============================================================================
# N2 DAY 1 DOCUMENTARY PHOTOGRAPHY TOPICS & NHK SHORT FILM SCRIPT
# ==============================================================================
N2_CURATED_VISUAL_TOPICS: dict[str, dict[str, list[str]]] = {
    "n2_v1_s1_news_fallback": {
        "ja_wiki": ["イトーヨーカ堂", "セブン&アイ・ホールディングス", "東京"],
        "wm_queries": [
            "Ito-Yokado store Japan building",
            "Seven and i Holdings Tokyo",
            "Japanese department store exterior Tokyo",
        ],
    },
    "n2_v1_s2a": {
        "ja_wiki": ["成都市", "イトーヨーカ堂"],
        "wm_queries": [
            "Chengdu Chunxi Road shopping street",
            "Chengdu cityscape modern street",
            "Ito-Yokado supermarket interior",
        ],
    },
    "n2_v1_s2b": {
        "ja_wiki": ["北京市", "百貨店"],
        "wm_queries": [
            "Beijing CBD skyline modern street",
            "Beijing shopping mall evening",
            "Beijing commercial district architecture",
        ],
    },
    "n2_v1_s3a": {
        "ja_wiki": ["日系ペルー人", "リマ", "アルベルト・フジモリ"],
        "wm_queries": [
            "Lima Peru Plaza Mayor historic architecture",
            "Peru Japanese immigration history Lima",
            "Lima Peru city street colonial",
        ],
    },
    "n2_v1_s3b": {
        "ja_wiki": ["セビチェ", "ペルー料理", "リマ"],
        "wm_queries": [
            "Peruvian ceviche dish fresh fish lime",
            "Lima Peru Nikkei cuisine restaurant",
            "Japanese sashimi knife culinary art",
        ],
    },
    "n2_v1_s4_world_rare_earth": {
        "ja_wiki": ["南鳥島", "ちきゅう", "レアアース"],
        "wm_queries": [
            "Chikyu deep sea drilling vessel JAMSTEC",
            "Minamitorishima island Pacific Ocean",
            "Oceanographic research ship Pacific",
        ],
    },
    **N2_VOL2_CHENGDU_VISUAL_TOPICS,
    **N2_VOL2_3_VISUAL_TOPICS,
    **N2_VOL3_ONOUE_VISUAL_TOPICS,
}

N2_CURATED_JP_VIDEO_SCRIPTS: dict[str, dict[str, Any]] = {
    "n2_v1_s2a": {
        "title_ja": "成都のイトーヨーカドーとペルーの日系料理、南鳥島の深海資源",
        "title_zh": "成都伊藤、秘鲁日系料理与南鸟岛深海稀土",
        "lines": [
            {"ch": 0, "v": "M", "ja": "日本の経済が変化するなか、老舗のスーパーも厳しい市場と向き合っています。", "zh": "在日本经济变革之中，老牌超市也正直面严峻的市场。"},
            {"ch": 0, "v": "F", "ja": "かつては駅前のにぎわいを象徴していた大型店舗も、消費の形が変わり、苦戦が続いています。", "zh": "曾经象征车站繁华的大型门店，随着消费形态变化也苦战连连。"},
            {"ch": 0, "v": "M", "ja": "赤字が続く店舗については、経営を見直し、閉めざるを得ない状況です。", "zh": "对于持续亏损的门店，不得不重新审视经营并忍痛关闭。"},
            {"ch": 0, "v": "F", "ja": "国内では縮小が相次ぐ一方で、海外のある街ではまったく違う景色が広がっていました。", "zh": "在国内接连收缩的同时，海外的一座城市里却呈现出截然不同的景象。"},
            {"ch": 1, "v": "M", "ja": "中国の成都に進出した店舗は、四半世紀にわたり地元の家族に深く愛されてきました。", "zh": "进驻中国成都的门店，在四分之一个世纪里深受当地家庭喜爱。"},
            {"ch": 1, "v": "F", "ja": "週末になると三世代で買い物を楽しみ、暮らしの一部のように定着していたのですね。", "zh": "一到周末三代同堂来逛街购物，简直融入了日常生活之中。"},
            {"ch": 1, "v": "M", "ja": "日本のやり方を押し付けるわけにはいかないと、現地の食卓や季節行事をひたすら研究したのです。", "zh": "他们明白绝不能生搬硬套日本做法，于是一门心思研究当地餐桌与节令。"},
            {"ch": 1, "v": "F", "ja": "清潔な売り場と丁寧な接客を守りつつ、地元の市場に近い活気を取り入れた点が支持されました。", "zh": "守住整洁卖场与细致服务的同时，融入了近似本地菜市场的烟火气，因而赢得认可。"},
            {"ch": 1, "v": "M", "ja": "現場の声をすくい上げる地道な工夫が、長い信頼につながっていったのです。", "zh": "倾听一线声音的踏实巧思，最终化作了长久的信任。"},
            {"ch": 2, "v": "F", "ja": "ところが同じ会社でも、北京では時代の流れと激しい競争の中で別の現実を迎えました。", "zh": "然而即便是同一家公司，在北京也因时代大潮与激烈竞争迎来了不同现实。"},
            {"ch": 2, "v": "M", "ja": "ネット通販や即配サービスが一気に普及し、従来の大型店の強みが薄れていったのです。", "zh": "网购与即时配送迅速普及，传统大型商场的优势随之淡化。"},
            {"ch": 2, "v": "F", "ja": "過去の成功に油断すると、どれほど名門の企業であっても、すぐに取り残されてしまいます。", "zh": "一旦沉迷过往成功而掉以轻心，哪怕再响亮的名门企业也会很快掉队。"},
            {"ch": 2, "v": "M", "ja": "時代の変化には逆らえず、苦渋の決断として段階的に撤退せざるを得ませんでした。", "zh": "无法逆转时代潮流，最终作为艰难抉择不得不分阶段撤退。"},
            {"ch": 2, "v": "F", "ja": "守るべき軸と変えるべき仕組みを見極める難しさが、この二つの都市の対比に表れています。", "zh": "该守住什么轴心、该改掉什么机制，这份拿捏之难在两座城市的对比里一览无遗。"},
            {"ch": 3, "v": "M", "ja": "視点を太平洋の向こう側へ移すと、ペルーでもまた別の適応の物語が見つかります。", "zh": "把目光移向太平洋彼岸，在秘鲁也能看到另一段适应与扎根的故事。"},
            {"ch": 3, "v": "F", "ja": "百年以上前に契約移民として海を渡った日系人たちは、言葉も習慣も違う土地でゼロから出発しました。", "zh": "一百多年前作为契约移民渡海的日裔，在语言习俗迥异的土地上从零起步。"},
            {"ch": 3, "v": "M", "ja": "厳しい差別や苦しい暮らしのなかでも、家族を守るために仕事を投げ出すわけにはいきませんでした。", "zh": "即便身处严酷歧视与清苦生活之中，为了守护家人也绝不能半途撂挑子。"},
            {"ch": 3, "v": "F", "ja": "信用を第一に地道に働き続けた結果、やがて地域社会に確かな居場所を築いたのですね。", "zh": "把信用放在首位默默打拼，最终在当地社会站稳了脚跟。"},
            {"ch": 4, "v": "M", "ja": "その歴史がもっとも鮮やかに花開いた分野の一つが、今や世界中で注目される日系料理です。", "zh": "那段历史绽放得最绚丽的领域之一，正是如今享誉全球的日系秘鲁料理。"},
            {"ch": 4, "v": "F", "ja": "故郷の食材が手に入らず、現地の魚やライム、唐辛子を取り入れざるを得なかったのです。", "zh": "买不到故乡食材，他们只能就地取材用上当地海鱼、青柠和辣椒。"},
            {"ch": 4, "v": "M", "ja": "新鮮な魚のうま味を損なうわけにはいかないと、漬け込む時間を極端に短くする工夫が生まれました。", "zh": "秉持绝不能糟蹋鲜鱼本味的匠心，诞生了大幅缩短腌制时间的妙招。"},
            {"ch": 4, "v": "F", "ja": "その制約から生まれた発想が、かえって世界から高く評価される料理の象徴となったのです。", "zh": "因受限而生的巧思，反而化作深受世界高度赞誉的料理象征。"},
            {"ch": 4, "v": "M", "ja": "文化は閉じこもるより、異なる風土と出会うことで新しい構造へ広がっていきます。", "zh": "与其固步自封，文化在邂逅异域风土时反而能生长出全新格局。"},
            {"ch": 5, "v": "F", "ja": "そして今、日本は太平洋の南鳥島で、深海六千メートルの資源開発という難題に挑んでいます。", "zh": "而如今，日本正在太平洋南鸟岛挑战六千米深海资源开发的硬仗。"},
            {"ch": 5, "v": "M", "ja": "ハイテク産業に欠かせない希少金属が、この海域の海底泥に豊富に含まれていると分かったのです。", "zh": "研究发现，高科技产业不可或缺的稀有金属正丰富地蕴藏在这片海域的深海泥中。"},
            {"ch": 5, "v": "F", "ja": "輸入だけに頼り続けるわけにはいかず、高い予算と技術の壁を越えようとしています。", "zh": "绝不能一味依赖进口，正试图跨越高昂预算与技术的重重高墙。"},
            {"ch": 5, "v": "M", "ja": "とはいえ、実験で泥を引き上げることと、商業ベースで採算を取ることはまったく別の話です。", "zh": "虽说如此，实验性抽泥与商业化实现盈利完全是两码事。"},
            {"ch": 5, "v": "F", "ja": "深海の生態系への影響と世界の供給網を見極めながら、慎重に設計を進めることが大切です。", "zh": "一边权衡深海生态影响与全球供应链，一边审慎推进设计至关重要。"},
            {"ch": 5, "v": "M", "ja": "成都の商業も、ペルーの食卓も、南鳥島の科学も、同じ一つの問いに行き着きます。", "zh": "成都的商业、秘鲁的餐桌与南鸟岛的科学，最终都指向同一个问题。"},
            {"ch": 5, "v": "F", "ja": "避けられない現実を受け止め、自らのやり方を見直す姿勢こそが、次の時代をひらくのです。", "zh": "直面无法回避的现实并主动审视自身做法，正是打开下一个时代的关键。"},
        ],
    },
    **N2_VOL2_CHENGDU_JP_VIDEO_SCRIPTS,
    **N2_VOL2_3_JP_VIDEO_SCRIPTS,
}

_CURATED_N2_VOLUMES: dict[int, tuple[dict[str, Any], list[dict[str, Any]]]] = {
    1: (N2_VOL1_METADATA, SALON_STORIES_N2_VOL1),
    2: (N2_VOL2_CHENGDU_METADATA, SALON_STORIES_N2_VOL2_CHENGDU),
    3: (N2_VOL3_ONOUE_METADATA, SALON_STORIES_N2_VOL3_ONOUE),
}


def get_n2_radio_stories_for_day(
    n2_day: int,
    recent_wrong_ids: list[str] | None = None,
    recent_lookup_ids: list[str] | None = None,
    speaking_slip_points: list[str] | None = None,
    confusion_pairs: dict | None = None,
) -> dict[str, Any]:
    """Return N2 radio stories (Days 1-3 curated launch arc + full pedagogy callback brief for Day 4+)."""
    day_i = int(n2_day or 1)
    clamped_day = max(1, min(90, day_i))
    pedagogy = plan_n2_episode_pedagogy(
        day=clamped_day,
        recent_wrong_ids=recent_wrong_ids,
        recent_lookup_ids=recent_lookup_ids,
        speaking_slip_points=speaking_slip_points,
        confusion_pairs=confusion_pairs,
    )
    meta_c, stories_c = _CURATED_N2_VOLUMES.get(day_i, ({"day_index": day_i}, []))
    return {
        "n2_day": day_i,
        "metadata": meta_c,
        "stories": list(stories_c),
        "pedagogy": pedagogy,
        "vocab_plan": build_n2_daily_vocab_plan(clamped_day),
    }


def compute_listening_ladder_stage(
    sla_telemetry: dict[str, Any] | None = None,
    study_date_tag: str = "",
    is_final_sprint: bool = False,
) -> dict[str, Any]:
    """
    Evidence-based 3-stage Listening Decoding Ladder (Matthews & Cheng 2015; Vandergrift & Goh 2012):
      - Stage 1 (dictation_foundation): Short mandatory micro-dictation first, ZERO forced 60-90s N2L long dialogues!
        Auto-unlocks Stage 2 once cumulative dictation ok >= 24 with >= 70% rolling accuracy (or >= 36 ok).
      - Stage 2 (bridge_unlock): Short mandatory dictation + 1 N2L segmented micro-listening placed LAST.
        Auto-unlocks Stage 3 once cumulative dictation ok >= 80 with >= 75% rolling accuracy (or >= 110 ok / final sprint).
      - Stage 3 (n2_exam_ready): Short dictation ear-sharpener + 2-4 N2L authentic long dialogues for JLPT exam stamina.
    """
    day_tag = str(study_date_tag or "").replace("-", "")[:8]
    sprint_flag = bool(
        is_final_sprint
        or ("20270613" <= day_tag <= "20270704")
        or ("20271115" <= day_tag <= "20271205")
    )
    dst = (sla_telemetry or {}).get("dictation") if isinstance(sla_telemetry, dict) else {}
    dst = dst if isinstance(dst, dict) else {}
    dict_ok = max(0, int(dst.get("ok") or 0))
    dict_total = max(dict_ok, int(dst.get("total") or 0))
    recent = [1 if x else 0 for x in (dst.get("recent") or []) if x in (0, 1, True, False)][-20:]
    if len(recent) >= 6:
        dict_acc = round(sum(recent) / len(recent), 3)
    elif dict_total > 0:
        dict_acc = round(dict_ok / dict_total, 3)
    else:
        dict_acc = 0.0

    if sprint_flag or (dict_ok >= 80 and dict_acc >= 0.75) or dict_ok >= 110:
        stage = 3
        code = "n2_exam_ready"
        label = "三阶 · N2 长听实战"
        next_goal_ok = 0
        next_goal_acc = 0.0
        hint = "每天穿插 2 篇短对话保锐度 + 2 篇 N2 考场真题长度（45 到 90 秒）"
    elif (dict_ok >= 24 and dict_acc >= 0.70) or dict_ok >= 36:
        stage = 2
        code = "bridge_unlock"
        label = "二阶 · 逐句精听 + N2 分段"
        next_goal_ok = 80
        next_goal_acc = 0.75
        hint = "每天穿插 3 篇短对话精听 + 1 篇 N2 分段微精听（按 15 到 25 秒切段）"
    else:
        stage = 1
        code = "dictation_foundation"
        label = "一阶 · 短句逐句精听"
        next_goal_ok = 24
        next_goal_acc = 0.70
        hint = "每天穿插 4 篇 10 到 25 秒短对话精听（先空耳后手写），听准 24 词且正确率 ≥70% 解锁 N2 分段"

    return {
        "stage": stage,
        "code": code,
        "label": label,
        "dict_ok": dict_ok,
        "dict_total": dict_total,
        "dict_acc": dict_acc,
        "recent_n": len(recent),
        "next_goal_ok": next_goal_ok,
        "next_goal_acc": next_goal_acc,
        "hint": hint,
    }


def _tag_listening_task(p: dict[str, Any], task_type: str) -> dict[str, Any]:
    """Attach listening_task ('intensive_dictation' | 'micro_long') cleanly without mutating bank."""
    c = dict(p)
    c["listening_task"] = task_type
    if isinstance(c.get("primary"), dict):
        pr = dict(c["primary"])
        pr["listening_task"] = task_type
        c["primary"] = pr
    if isinstance(c.get("variants"), list) and c["variants"]:
        c["variants"] = [
            ({**v, "listening_task": task_type} if isinstance(v, dict) else v)
            for v in c["variants"]
        ]
    return c


def get_today_canonical_n2_grammar_plan(
    n2_day: int,
    grammar_pool: list[dict[str, Any]],
    n2_status_map: dict[str, dict[str, Any]],
    is_travel_floor: bool = False,
    is_final_sprint: bool = False,
    study_date_tag: str = "",
    is_busy_weekday: bool | None = None,
) -> dict[str, Any]:
    """
    SINGLE SOURCE OF TRUTH for today's JLPT N2 daily grammar plan across:
      1) Mobile App Quiz Deck (teach_first gates + quiz review slots)
      2) Mobile App 「今日新语法」 sheet & header count
      3) ChatGPT / Gemini prompts
      4) Grok daily brief (grok_daily_brief.md / .json) & Google Drive Master Doc/Sheet

    Crystal-clear daily rhythm (zero split-brain, zero surprise rogue teach gates):
      - Normal day (Mon/Thu/Fri/Sat/Sun): 2 New N2 Grammar + 2 Review Grammar (4 total)
      - Tue/Wed light-touch busy day (2026-12-13+): 1 New N2 Grammar + 1 Review Grammar (2 total; 1+2 in final sprint)
      - Europe Travel floor: 1 New N2 Grammar + 1 Review Grammar (2 total)
      - Final 21-day sprint: 2 Priority/New N2 Grammar + 4 Review Grammar (6 total)

    Invariants:
      1. `new_grammar` picks today's syllabus day items not yet green/clean-yesterday,
         then fills remaining `new_quota` strictly in ascending syllabus order `(day, id)`
         from brand-new unseen (`gray`) points (or items first started today so mid-day
         rebuilds never drift).
      2. `review_grammar` ONLY picks from previously attempted/unlocked items (never
         sneaking an unannounced brand-new `gray` item into review when any learned
         item exists).
    """
    try:
        from fsrs_engine import item_retrievability_on_day
    except Exception:
        item_retrievability_on_day = None

    raw_day = max(1, int(n2_day or 1))
    clamped_day = max(1, min(90, raw_day))
    day_tag = (
        str(study_date_tag or "").replace("-", "")[:8]
        or (N2_START_DATE + datetime.timedelta(days=max(0, raw_day - 1))).strftime("%Y%m%d")
    )
    busy_wd = is_busy_weekday_date(day_tag) if is_busy_weekday is None else bool(is_busy_weekday)
    is_restart = is_restart_ramp_date(day_tag)
    is_lighter = is_lighter_n2_schedule(day_tag)

    if is_restart:
        new_quota = 0
        n2_gram_budget = 2
    elif is_lighter:
        if busy_wd and is_final_sprint:
            new_quota = 1
            n2_gram_budget = 3
        elif busy_wd or is_travel_floor:
            new_quota = 1
            n2_gram_budget = 2
        elif is_final_sprint:
            new_quota = 1
            n2_gram_budget = 4
        else:
            new_quota = 1
            n2_gram_budget = 3
    elif busy_wd and is_final_sprint:
        new_quota = 1
        n2_gram_budget = 3
    elif busy_wd or is_travel_floor:
        new_quota = 1
        n2_gram_budget = 2
    elif is_final_sprint:
        new_quota = 2
        n2_gram_budget = 6
    else:
        new_quota = 2
        n2_gram_budget = 4
    review_quota = max(0, n2_gram_budget - new_quota)

    by_id = {str(p.get("id") or ""): p for p in grammar_pool if isinstance(p, dict) and p.get("id")}

    def _pt_key(p: dict[str, Any]) -> str:
        return str(p.get("point_key") or p.get("point") or "")

    def _item_meta(p: dict[str, Any]) -> dict[str, Any]:
        st_obj = n2_status_map.get(_pt_key(p)) or {}
        st = str(st_obj.get("status") or "gray")
        streak_n = int(st_obj.get("streak") or 0)
        ok_d = str(st_obj.get("last_ok_date") or "").replace("-", "")[:8]
        ng_d = str(st_obj.get("last_ng_date") or "").replace("-", "")[:8]
        last_seen_d = max(ok_d, ng_d)
        dsl_n = 999
        if last_seen_d and len(last_seen_d) == 8 and last_seen_d.isdigit() and len(day_tag) == 8 and day_tag.isdigit():
            try:
                d_cur = datetime.date(int(day_tag[:4]), int(day_tag[4:6]), int(day_tag[6:8]))
                d_prev = datetime.date(int(last_seen_d[:4]), int(last_seen_d[4:6]), int(last_seen_d[6:8]))
                dsl_n = max(0, (d_cur - d_prev).days)
            except Exception:
                dsl_n = 2
        clean_yesterday = bool(streak_n >= 1 and ok_d and (not ng_d or ok_d > ng_d) and dsl_n == 1)
        started_today = bool(last_seen_d == day_tag and st != "green" and streak_n <= 1)
        if item_retrievability_on_day is not None and st_obj:
            r_now, overdue, _s = item_retrievability_on_day(st_obj, day_tag)
            is_fsrs_due = (overdue >= 0) or (r_now <= 0.88)
        else:
            r_now, overdue, is_fsrs_due = 0.5, 0, (st != "green")
        return {
            "st": st,
            "streak": streak_n,
            "ok_d": ok_d,
            "ng_d": ng_d,
            "last_seen_d": last_seen_d,
            "dsl_n": dsl_n,
            "clean_yesterday": clean_yesterday,
            "started_today": started_today,
            "r_now": r_now,
            "overdue": overdue,
            "is_fsrs_due": is_fsrs_due,
        }

    new_items: list[dict[str, Any]] = []
    chosen_ids: set[str] = set()

    def _pick_new(p: dict[str, Any]) -> None:
        gid = str(p.get("id") or "")
        if gid and gid not in chosen_ids and len(new_items) < new_quota:
            new_items.append(p)
            chosen_ids.add(gid)

    # Pass 1: Today's scheduled syllabus items not yet green and not cleanly passed yesterday
    for g in get_day_new_grammar(clamped_day):
        if len(new_items) >= new_quota:
            break
        cand = by_id.get(str(g.get("id") or ""))
        if not cand:
            continue
        m = _item_meta(cand)
        if m["st"] == "green" or (m["clean_yesterday"] and not is_final_sprint):
            continue
        _pick_new(cand)

    # Pass 2: Fill remaining new_quota strictly in ascending syllabus order (day, id)
    # from unseen (`gray`) points OR points newly started today (`day >= clamped_day` and `started_today`)
    if len(new_items) < new_quota:
        ordered_pool = sorted(
            [p for p in grammar_pool if isinstance(p, dict) and p.get("id") and str(p["id"]) not in chosen_ids],
            key=lambda x: (int(x.get("day") or 999), str(x.get("id") or "")),
        )
        for p in ordered_pool:
            if len(new_items) >= new_quota:
                break
            m = _item_meta(p)
            p_day = int(p.get("day") or 999)
            if m["st"] == "gray" or (p_day >= clamped_day and m["started_today"]):
                _pick_new(p)

    # Pass 3 (Months 4-7 once all 190 N2 items have been seen at least once):
    # Pick ungraduated red/orange first, then yellow not cleanly passed yesterday, in syllabus order
    if len(new_items) < new_quota:
        rem = [p for p in grammar_pool if isinstance(p, dict) and p.get("id") and str(p["id"]) not in chosen_ids]
        rem.sort(
            key=lambda x: (
                0 if _item_meta(x)["st"] in ("red", "orange") else (1 if _item_meta(x)["st"] == "yellow" else 2),
                1 if _item_meta(x)["clean_yesterday"] else 0,
                int(x.get("day") or 999),
                str(x.get("id") or ""),
            )
        )
        for p in rem:
            if len(new_items) >= new_quota:
                break
            m = _item_meta(p)
            if m["st"] == "green":
                continue
            _pick_new(p)

    # Review Grammar Selection (strictly separate from new_grammar; never pulls unseen gray when learned points exist!)
    callback_ids = {str(g.get("id") or "") for g in get_day_callback_grammar(clamped_day)}
    review_items: list[dict[str, Any]] = []

    def _pick_review(p: dict[str, Any]) -> None:
        gid = str(p.get("id") or "")
        if gid and gid not in chosen_ids and len(review_items) < review_quota:
            review_items.append(p)
            chosen_ids.add(gid)

    rem_pool = [p for p in grammar_pool if isinstance(p, dict) and p.get("id") and str(p["id"]) not in chosen_ids]

    def _rev_priority(st: str, streak_n: int) -> int:
        if is_restart:
            # Post-break momentum: harvest familiar 2/3 yellow quick-wins FIRST so restarting feels rewarding!
            if st == "yellow" and streak_n >= 2:
                return 0
            if st == "yellow":
                return 1
            return 2
        return 0 if st in ("red", "orange") else 1

    # Review Pass A: Unlocked (day <= clamped_day) previously attempted non-green items, not cleanly passed yesterday
    rev_a = []
    for p in rem_pool:
        m = _item_meta(p)
        if int(p.get("day") or 999) <= clamped_day and m["st"] in ("red", "orange", "yellow"):
            if m["clean_yesterday"] and not is_final_sprint:
                continue
            rev_a.append((p, m))
    rev_a.sort(
        key=lambda pm: (
            _rev_priority(pm[1]["st"], pm[1]["streak"]),
            0 if pm[1]["dsl_n"] >= 2 else (1 if pm[1]["dsl_n"] == 0 else 2),
            0 if str(pm[0].get("id") or "") in callback_ids else 1,
            -pm[1]["streak"] if is_restart else pm[1]["streak"],
            -pm[1]["dsl_n"],
            int(pm[0].get("day") or 999),
            str(pm[0].get("id") or ""),
        )
    )
    for p, _m in rev_a:
        if len(review_items) >= review_quota:
            break
        _pick_review(p)

    # Review Pass B: Previously seen N3-carryover red/orange/yellow items (day > clamped_day, NEVER gray, NEVER bounce clean_yesterday!)
    if len(review_items) < review_quota:
        rev_b = [
            (p, _item_meta(p))
            for p in rem_pool
            if str(p.get("id") or "") not in chosen_ids
            and _item_meta(p)["st"] in ("red", "orange", "yellow")
            and not (_item_meta(p)["clean_yesterday"] and not is_final_sprint)
        ]
        rev_b.sort(
            key=lambda pm: (
                _rev_priority(pm[1]["st"], pm[1]["streak"]),
                -pm[1]["streak"] if is_restart else pm[1]["streak"],
                -pm[1]["dsl_n"],
                int(pm[0].get("day") or 999),
                str(pm[0].get("id") or ""),
            )
        )
        for p, _m in rev_b:
            if len(review_items) >= review_quota:
                break
            _pick_review(p)

    # Review Pass C: Unlocked (day <= clamped_day) non-gray, non-bounced items (e.g. FSRS-due green)
    if len(review_items) < review_quota:
        rev_c = [
            (p, _item_meta(p))
            for p in rem_pool
            if str(p.get("id") or "") not in chosen_ids
            and int(p.get("day") or 999) <= clamped_day
            and _item_meta(p)["st"] != "gray"
            and not (_item_meta(p)["clean_yesterday"] and not is_final_sprint)
        ]
        rev_c.sort(
            key=lambda pm: (
                1 if pm[1]["st"] == "green" else 0,
                pm[1]["streak"],
                -pm[1]["dsl_n"],
                int(pm[0].get("day") or 999),
                str(pm[0].get("id") or ""),
            )
        )
        for p, _m in rev_c:
            if len(review_items) >= review_quota:
                break
            _pick_review(p)

    # Review Pass D (Cold-start fallback ONLY when n2_status_map has zero eligible learned items, e.g. empty unit test)
    if len(review_items) < review_quota:
        rev_d = [
            p for p in rem_pool
            if str(p.get("id") or "") not in chosen_ids
            and _item_meta(p)["st"] != "green"
            and not (_item_meta(p)["clean_yesterday"] and not is_final_sprint)
        ]
        rev_d.sort(
            key=lambda x: (
                0 if int(x.get("day") or 999) < clamped_day else (1 if int(x.get("day") or 999) == clamped_day else 2),
                int(x.get("day") or 999),
                str(x.get("id") or ""),
            )
        )
        for p in rev_d:
            if len(review_items) >= review_quota:
                break
            _pick_review(p)

    return {
        "n2_day": clamped_day,
        "study_date_tag": day_tag,
        "new_quota": new_quota,
        "review_quota": review_quota,
        "n2_gram_budget": n2_gram_budget,
        "new_grammar": new_items,
        "review_grammar": review_items,
    }


def select_n2_daily_quiz_deck(
    n2_day: int,
    n2_bank: list[dict[str, Any]],
    n2_status_map: dict[str, dict[str, Any]],
    n3_bridge_candidates: list[dict[str, Any]],
    is_travel_floor: bool = False,
    study_date_tag: str = "",
    n2_long_listening: list[dict[str, Any]] | None = None,
    n2_kanji_reading: list[dict[str, Any]] | None = None,
    listening_status_map: dict[str, dict[str, Any]] | None = None,
    vocab_status_map: dict[str, dict[str, Any]] | None = None,
    sla_telemetry: dict[str, Any] | None = None,
    is_busy_weekday: bool | None = None,
) -> list[dict[str, Any]]:
    """
    Build the ultra-focused July-2027 JLPT N2 daily quiz deck with high-frequency interleaved short-burst listening:
      - Stage 1 (dictation_foundation, default until 24 accurate sentence dictations @ >=70%):
          Normal (15 cards): 4 grammar (2 canonical new + 2 review) + 5 Kanji reading + 4 interleaved 10-25s intensive_dictation dialogues (0 forced N2L!) + 1 henkei + 1 vocab.
          Travel (10 cards): 2 grammar (1 canonical new + 1 review) + 3 Kanji reading + 3 intensive_dictation dialogues (0 forced N2L!) + 1 henkei + 1 vocab.
          Tue/Wed Busy (8 cards): 2 grammar (1 canonical new + 1 review) + 2 Kanji reading + 2 intensive_dictation dialogues (0 forced N2L!) + 1 henkei + 1 vocab (all 4 subjects touched!).
      - Stage 2 (bridge_unlock, auto-unlocked once dict_ok >= 24 @ >=70%):
          Normal (15 cards): 4 grammar + 5 Kanji reading + 3 short intensive_dictation + 1 N2L segmented micro-listening (last) + 1 henkei + 1 vocab.
          Travel (10 cards): 2 grammar + 3 Kanji reading + 2 short intensive_dictation + 1 N2L segmented (last) + 1 henkei + 1 vocab.
          Tue/Wed Busy (8 cards): 2 grammar + 2 Kanji reading + 1 short intensive_dictation + 1 N2L segmented (last) + 1 henkei + 1 vocab.
      - Stage 3 (n2_exam_ready / Final 21-day sprint):
          Normal (15 cards): 4 grammar + 5 Kanji reading + 2 short intensive_dictation + 2 N2L + 1 henkei + 1 vocab.
          Tue/Wed Busy (8 cards): 2 grammar + 2 Kanji reading + 1 short intensive_dictation + 1 N2L + 1 henkei + 1 vocab.
          Sprint (24 cards; Tue/Wed Sprint 12 cards): 6/3 grammar + 6/3 Kanji reading + 4/2 short + 4/2 N2L + 2/1 henkei + 2/1 vocab.
    """
    try:
        from fsrs_engine import is_leech_item
    except Exception:
        is_leech_item = None

    raw_day = max(1, int(n2_day or 1))
    clamped_day = max(1, min(90, raw_day))
    day_tag = str(study_date_tag or "").replace("-", "")[:8] or (N2_START_DATE + datetime.timedelta(days=max(0, raw_day - 1))).strftime("%Y%m%d")
    is_final_sprint = (
        ("20270613" <= day_tag <= "20270704")
        or ("20271115" <= day_tag <= "20271205")
    )
    busy_wd = is_busy_weekday_date(day_tag) if is_busy_weekday is None else bool(is_busy_weekday)
    is_restart = is_restart_ramp_date(day_tag)
    is_lighter = is_lighter_n2_schedule(day_tag)
    ladder = compute_listening_ladder_stage(
        sla_telemetry=sla_telemetry,
        study_date_tag=day_tag,
        is_final_sprint=is_final_sprint,
    )
    ladder_stage = int(ladder["stage"])

    if is_restart:
        # Phase 0 (2026-12-22..2026-12-25): Ultra-gentle 6-card warm-up touching all 4 subjects (~5-6 min)
        # 2 familiar review grammar (0 new!) + 2 Kanji reading (词汇) + 1 short intensive listening + 1 henkei
        cap = 6
        kanji_read_quota = 2
        long_lis_quota = 0
        short_int_quota = 1
        bridge_quotas = {"听力": short_int_quota, "活用": 1}
    elif is_lighter:
        # Sustainable Lighter N2 Rhythm (2026-12-22+):
        # Travel (7): 2 gram (1+1) + 2 Kanji + 1 listening + 1 henkei + 1 vocab
        # Tue/Wed Busy (6): 2 gram (1+1) + 1 Kanji + 1 listening + 1 henkei + 1 vocab
        # SF Normal (10): 3 gram (1+2) + 3 Kanji + 2 listening + 1 henkei + 1 vocab
        # Final Sprint (18; Tue/Wed 9): 4/3 gram + 5/2 Kanji + 5/2 listening + 2/1 henkei + 2/1 vocab
        if busy_wd and is_final_sprint:
            cap = 9
            kanji_read_quota = 2
            long_lis_quota = 1
            short_int_quota = 1
            bridge_quotas = {"听力": short_int_quota, "活用": 1, "词汇": 1}
        elif busy_wd:
            cap = 6
            kanji_read_quota = 1
            if ladder_stage == 1:
                long_lis_quota = 0
                short_int_quota = 1
            else:
                long_lis_quota = 1
                short_int_quota = 0
            bridge_quotas = {"听力": short_int_quota, "活用": 1, "词汇": 1}
        elif is_travel_floor:
            cap = 7
            kanji_read_quota = 2
            if ladder_stage == 1:
                long_lis_quota = 0
                short_int_quota = 1
            else:
                long_lis_quota = 1
                short_int_quota = 0
            bridge_quotas = {"听力": short_int_quota, "活用": 1, "词汇": 1}
        elif is_final_sprint:
            cap = 18
            kanji_read_quota = 5
            long_lis_quota = 3
            short_int_quota = 2
            bridge_quotas = {"听力": short_int_quota, "活用": 2, "词汇": 2}
        else:
            cap = 10
            kanji_read_quota = 3
            if ladder_stage == 1:
                long_lis_quota = 0
                short_int_quota = 2
            else:
                long_lis_quota = 1
                short_int_quota = 1
            bridge_quotas = {"听力": short_int_quota, "活用": 1, "词汇": 1}
    elif busy_wd and is_final_sprint:
        cap = 12
        kanji_read_quota = 3
        long_lis_quota = 2
        short_int_quota = 2
        bridge_quotas = {"听力": short_int_quota, "活用": 1, "词汇": 1}
    elif busy_wd:
        cap = 8
        kanji_read_quota = 2
        if ladder_stage == 1:
            long_lis_quota = 0
            short_int_quota = 2
        else:
            long_lis_quota = 1
            short_int_quota = 1
        bridge_quotas = {"听力": short_int_quota, "活用": 1, "词汇": 1}
    elif is_travel_floor:
        cap = 10
        kanji_read_quota = 3
        if ladder_stage == 1:
            long_lis_quota = 0
            short_int_quota = 3
        else:
            long_lis_quota = 1
            short_int_quota = 2
        bridge_quotas = {"听力": short_int_quota, "活用": 1, "词汇": 1}
    elif is_final_sprint:
        cap = 24
        kanji_read_quota = 6
        long_lis_quota = 4
        short_int_quota = 4
        bridge_quotas = {"听力": short_int_quota, "活用": 2, "词汇": 2}
    else:
        cap = 15
        kanji_read_quota = 5
        if ladder_stage == 1:
            long_lis_quota = 0
            short_int_quota = 4
        elif ladder_stage == 2:
            long_lis_quota = 1
            short_int_quota = 3
        else:
            long_lis_quota = 2
            short_int_quota = 2
        bridge_quotas = {"听力": short_int_quota, "活用": 1, "词汇": 1}

    lis_map = listening_status_map if listening_status_map is not None else n2_status_map
    voc_map = vocab_status_map if vocab_status_map is not None else n2_status_map

    def _status_priority_tier(st_obj: dict[str, Any] | None) -> int:
        st_obj = st_obj or {}
        st = str(st_obj.get("status") or "gray")
        streak_n = int(st_obj.get("streak") or 0)
        ok_d = str(st_obj.get("last_ok_date") or "").replace("-", "")[:8]
        ng_d = str(st_obj.get("last_ng_date") or "").replace("-", "")[:8]
        last_seen_d = max(ok_d, ng_d)
        dsl_n = 999
        if last_seen_d and len(last_seen_d) == 8 and last_seen_d.isdigit() and len(day_tag) == 8 and day_tag.isdigit():
            try:
                d_cur = datetime.date(int(day_tag[:4]), int(day_tag[4:6]), int(day_tag[6:8]))
                d_prev = datetime.date(int(last_seen_d[:4]), int(last_seen_d[4:6]), int(last_seen_d[6:8]))
                dsl_n = max(0, (d_cur - d_prev).days)
            except Exception:
                dsl_n = 2
        clean_yesterday = bool(streak_n >= 1 and ok_d and (not ng_d or ok_d > ng_d) and dsl_n == 1)
        if st in ("red", "orange"):
            return 0
        if st == "green":
            return 4
        if clean_yesterday and not is_final_sprint:
            return 3
        if st == "gray":
            return 1
        return 2

    chosen: list[dict[str, Any]] = []
    chosen_ids: set[str] = set()

    def _prepare_card(p: dict[str, Any]) -> dict[str, Any]:
        st_obj = n2_status_map.get(p["point_key"]) or {}
        if is_leech_item is not None and st_obj and is_leech_item(st_obj) and p.get("variant"):
            c = dict(p)
            c["primary"], c["variant"] = p["variant"], p["primary"]
            c["is_leech_rotated"] = True
            return c
        return p

    def _add(p: dict[str, Any], is_today_new: bool = False) -> None:
        if p and p["id"] not in chosen_ids and len(chosen) < cap:
            card = _prepare_card(p)
            if is_today_new:
                card = dict(card)
                card["is_today_new_grammar"] = True
            chosen.append(card)
            chosen_ids.add(p["id"])

    # 1-3. Single-Source-of-Truth Canonical Daily N2 Grammar Plan (exact match with 今日新语法, ChatGPT, and Grok!)
    g_plan = get_today_canonical_n2_grammar_plan(
        n2_day=clamped_day,
        grammar_pool=n2_bank,
        n2_status_map=n2_status_map,
        is_travel_floor=is_travel_floor,
        is_final_sprint=is_final_sprint,
        study_date_tag=day_tag,
        is_busy_weekday=busy_wd,
    )
    for p in g_plan["new_grammar"]:
        _add(p, is_today_new=True)
    for p in g_plan["review_grammar"]:
        _add(p, is_today_new=False)

    # 4. Priority Pillar #1: Chinese-Speaker Kanji Reading Snipers (zero meaning-guess loophole!)
    kr_pool = list(n2_kanji_reading if n2_kanji_reading is not None else (build_n2_kanji_reading_points() if build_n2_kanji_reading_points else []))
    if kr_pool and kanji_read_quota > 0:
        rot_k = ((raw_day - 1) * kanji_read_quota) % len(kr_pool)
        rotated_kr = kr_pool[rot_k:] + kr_pool[:rot_k]
        rotated_kr.sort(
            key=lambda p: _status_priority_tier(voc_map.get(p["point_key"]) or voc_map.get(p["id"]))
        )
        _eligible_kr = [p for p in rotated_kr if _status_priority_tier(voc_map.get(p["point_key"]) or voc_map.get(p["id"])) != 3]
        for p in (_eligible_kr or rotated_kr)[:kanji_read_quota]:
            _add(p)

    # 5. Priority Pillar #2: Short Listening Intensive Sentence-by-Sentence Dictation First
    # Always added BEFORE N2L long listening so the ear decodes short 10-15s dialogues cleanly first!
    for subj, q_need in bridge_quotas.items():
        pool = [p for p in n3_bridge_candidates if p.get("subject") == subj and p["id"] not in chosen_ids]
        added = 0
        for p in pool:
            if added >= q_need or len(chosen) >= cap:
                break
            if subj == "听力":
                _add(_tag_listening_task(p, "intensive_dictation"))
            else:
                _add(p)
            added += 1

    # 6. Priority Pillar #3: N2 Authentic 45-90s Multi-Turn Listening (Stage 2 & 3 ONLY; always AFTER short intensive listening!)
    long_pool = list(n2_long_listening if n2_long_listening is not None else (build_n2_long_listening_points() if build_n2_long_listening_points else []))
    if long_pool and long_lis_quota > 0:
        rot = ((raw_day - 1) * long_lis_quota) % len(long_pool)
        rotated_long = long_pool[rot:] + long_pool[:rot]
        _num_days_l = max(1, len(long_pool) // max(1, long_lis_quota))
        rotated_long.sort(
            key=lambda p: (
                _status_priority_tier(lis_map.get(p["point_key"]) or lis_map.get(p["id"])),
                0 if int(p.get("day") or 1) == ((raw_day - 1) % _num_days_l) + 1 else 1,
            )
        )
        _eligible_long = [p for p in rotated_long if _status_priority_tier(lis_map.get(p["point_key"]) or lis_map.get(p["id"])) != 3]
        for p in (_eligible_long or rotated_long)[:long_lis_quota]:
            _add(_tag_listening_task(p, "micro_long"))

    # 7. Clean spillover if any slot remains (strictly avoid bouncing clean_yesterday items; never sneak N2L into Stage 1!)
    for p in kr_pool:
        if len(chosen) >= cap:
            break
        if _status_priority_tier(voc_map.get(p["point_key"]) or voc_map.get(p["id"])) not in (3, 4):
            _add(p)
    if ladder_stage >= 2:
        for p in long_pool:
            if len(chosen) >= cap:
                break
            if _status_priority_tier(lis_map.get(p["point_key"]) or lis_map.get(p["id"])) not in (3, 4):
                _add(_tag_listening_task(p, "micro_long"))
    if len(chosen) < cap:
        _spill_queues = [
            [p for p in n3_bridge_candidates if p.get("subject") == _s and p["id"] not in chosen_ids]
            for _s in ("听力", "词汇", "活用")
        ]
        while len(chosen) < cap and any(_spill_queues):
            for _q in _spill_queues:
                if len(chosen) >= cap:
                    break
                if _q:
                    _cand_sp = _q.pop(0)
                    if _cand_sp.get("subject") == "听力":
                        _cand_sp = _tag_listening_task(_cand_sp, "intensive_dictation")
                    _add(_cand_sp)

    return chosen[:cap]


if __name__ == "__main__":
    for d in ("2026-12-05", "2026-12-06", "2026-12-07", "2026-12-20", "2027-07-04", "2027-07-05"):
        info = get_phase_info(d)
        print(f"Phase[{d}]: {info}")
    qbank = build_n2_question_bank()
    assert len(qbank) == len(N2_GRAMMAR_SYLLABUS), f"Expected {len(N2_GRAMMAR_SYLLABUS)}, got {len(qbank)}"
    for item in qbank:
        p = item["primary"]
        assert len(p["choices"]) == 4, f"{item['id']} choices != 4: {p['choices']}"
        assert len(set(p["choices"])) == 4, f"{item['id']} duplicate choices: {p['choices']}"
        assert p["answer"] in p["choices"], f"{item['id']} answer not in choices"
        assert "—" not in (p["prompt"] + p["why_line"] + p["form_line"]), f"{item['id']} em dash!"
    vcards = build_n2_vocab_cards()
    assert len(vcards) >= 150, f"Expected >=150 N2 vocab cards, got {len(vcards)}"
    for w, vc in vcards.items():
        assert vc["mnemonic"], f"Missing mnemonic for {w}"
        assert "—" not in (vc["mnemonic"] + vc["zh"] + vc["twin"] + vc.get("onyomi_rule", "")), f"Em dash in {w}"
    day1 = get_n2_radio_stories_for_day(1)
    assert len(day1["stories"]) == 6, f"Expected 6 acts for N2 Day 1, got {len(day1['stories'])}"
    print(f"N2 Curriculum Engine OK: {len(qbank)} 4-choice N2 grammar points, {len(vcards)} N2 sound-first vocab cards, 6-act Day 1 premiere verified!")
