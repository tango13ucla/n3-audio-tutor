#!/usr/bin/env python3
"""
Verified historical mastery carryover for JLPT N2 (from N3 App 156 grammar + N3 Henkei + TRY! N3 / Bunpro / Quartet archive).

Zero inflation, zero false positives:
- Exact 1-to-1 grammar overlaps inherit live N3 status (0/3 red, 1/3 or 2/3 yellow, 3/3 true green).
- Deepened/paired N2 points (where N2 adds a new partner or formal nuance) inherit live N3 progress capped at 2/3
  so the N2 nuance is still verified once without erasing prior work.
- Points tested in Yangfan's TRY! N3 / Bunpro archive (not in the N3 156 ledger) inherit conservative 0/3 (if missed)
  or 1/3..2/3 (capped at 2/3) status.
- Never downgrades newer N2 practice recorded on or after 2026-12-06.
"""
from __future__ import annotations

import datetime
from typing import Any

# Each entry:
#   n2_id: {
#       "kind": "exact" | "deepen" | "archive",
#       "n3_g": [G-xxx, ...],
#       "n3_h": [K-xxx, ...],
#       "archive": (seen, wrong, distinct_ok_days, last_ymd) or None,
#       "cap": 3 or 2,
#       "force_red_if_archive_miss": bool (optional),
#       "provenance": str (plain Chinese, zero em dashes, zero jargon),
#   }
N2_HISTORICAL_CARRYOVER: dict[str, dict[str, Any]] = {
    # === Exact 1-to-1 & deepened overlaps with N3 156 grammar / Henkei ledger ===
    "N2G-002": {
        "kind": "exact", "n3_g": ["G-104"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 语法记录（〜わけにはいかない）",
    },
    "N2G-006": {
        "kind": "exact", "n3_g": ["GX-06"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 语法记录（〜にしたがって）",
    },
    "N2G-009": {
        "kind": "exact", "n3_g": ["G-043"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 已掌握记录（〜がたい）",
    },
    "N2G-011": {
        "kind": "exact", "n3_g": ["G-080"], "n3_h": [], "archive": (1, 1, 0, "20261020"), "cap": 3,
        "provenance": "承接自 N3 已掌握记录（〜に基づいて）",
    },
    "N2G-013": {
        "kind": "exact", "n3_g": ["G-106"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 语法记录（〜を中心に）",
    },
    "N2G-021": {
        "kind": "exact", "n3_g": ["G-105"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 语法记录（〜をはじめ）",
    },
    "N2G-028": {
        "kind": "exact", "n3_g": ["G-108"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 已掌握记录（〜一方だ）",
    },
    "N2G-029": {
        "kind": "deepen", "n3_g": ["G-049"], "n3_h": [], "archive": None, "cap": 2,
        "provenance": "承接自 N3（〜しだい），N2 补齐「全取决于」义后满绿",
    },
    "N2G-031": {
        "kind": "exact", "n3_g": ["G-011"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 待攻克记录（〜あまりに）",
    },
    "N2G-032": {
        "kind": "exact", "n3_g": ["GB-10"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 语法记录（〜ばかりに）",
    },
    "N2G-035": {
        "kind": "exact", "n3_g": ["G-015"], "n3_h": [], "archive": (1, 1, 0, "20261011"), "cap": 3,
        "provenance": "承接自 N3 语法记录（〜くせに）",
    },
    "N2G-036": {
        "kind": "exact", "n3_g": ["G-126"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 语法记录（〜といっても）",
    },
    "N2G-037": {
        "kind": "deepen", "n3_g": ["G-075"], "n3_h": [], "archive": None, "cap": 2,
        "provenance": "承接自 N3（〜にしても），N2 合练 〜としても",
    },
    "N2G-039": {
        "kind": "exact", "n3_g": ["G-129"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 待攻克记录（〜どころか）",
    },
    "N2G-041": {
        "kind": "exact", "n3_g": ["G-002"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 语法记录（〜がちだ）",
    },
    "N2G-042": {
        "kind": "exact", "n3_g": ["G-112"], "n3_h": [], "archive": (1, 0, 1, "20261011"), "cap": 3,
        "provenance": "承接自 N3 语法记录（〜気味）",
    },
    "N2G-044": {
        "kind": "exact", "n3_g": ["G-022"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 已掌握记录（〜っぽい）",
    },
    "N2G-049": {
        "kind": "deepen", "n3_g": ["G-032", "G-059"], "n3_h": [], "archive": (1, 1, 0, "20260724"), "cap": 2,
        "provenance": "承接自 N3（〜ものだ 与 〜たものだ），N2 统一多义复核",
    },
    "N2G-053": {
        "kind": "exact", "n3_g": ["G-121"], "n3_h": [], "archive": (1, 1, 0, "20261011"), "cap": 3,
        "provenance": "承接自 N3 语法记录（〜ずにはいられない）",
    },
    "N2G-055": {
        "kind": "exact", "n3_g": ["G-025"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 待攻克记录（〜てたまらない）",
    },
    "N2G-058": {
        "kind": "exact", "n3_g": ["G-072"], "n3_h": [], "archive": (1, 1, 0, "20260724"), "cap": 3,
        "provenance": "承接自 N3 已掌握记录（〜ないことはない）",
    },
    "N2G-059": {
        "kind": "deepen", "n3_g": ["G-103"], "n3_h": [], "archive": None, "cap": 2,
        "provenance": "承接自 N3（〜わけではない），N2 强化书面体 〜というわけではない",
    },
    "N2G-060": {
        "kind": "exact", "n3_g": ["G-035"], "n3_h": [], "archive": (1, 0, 1, "20261011"), "cap": 3,
        "provenance": "承接自 N3 语法记录（〜わけがない）",
    },
    "N2G-063": {
        "kind": "exact", "n3_g": ["G-081"], "n3_h": [], "archive": (6, 1, 1, "20261014"), "cap": 3,
        "provenance": "承接自 N3 已掌握记录（〜に対して）",
    },
    "N2G-064": {
        "kind": "exact", "n3_g": ["G-083"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 已掌握记录（〜に関して）",
    },
    "N2G-065": {
        "kind": "exact", "n3_g": ["G-012"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 语法记录（〜うえで）",
    },
    "N2G-066": {
        "kind": "exact", "n3_g": ["GX-03"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 语法记录（〜うえに）",
    },
    "N2G-069": {
        "kind": "exact", "n3_g": ["G-031"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 待攻克记录（〜ばかりか）",
    },
    "N2G-072": {
        "kind": "deepen", "n3_g": ["GX-10"], "n3_h": [], "archive": None, "cap": 2,
        "provenance": "承接自 N3（〜にもかかわらず），N2 双胞胎加入 〜にかかわらず",
    },
    "N2G-077": {
        "kind": "exact", "n3_g": ["G-055"], "n3_h": [], "archive": (7, 2, 1, "20261011"), "cap": 3,
        "provenance": "承接自 N3 语法记录（〜たとたん）",
    },
    "N2G-081": {
        "kind": "deepen", "n3_g": ["G-120"], "n3_h": [], "archive": (8, 4, 0, "20261025"), "cap": 2,
        "provenance": "承接自 N3（〜うちに），N2 专项辨析否定侧 〜ないうちに",
    },
    "N2G-082": {
        "kind": "exact", "n3_g": ["G-023"], "n3_h": [], "archive": (3, 1, 1, "20261018"), "cap": 3,
        "provenance": "承接自 N3 语法记录（〜ついでに）",
    },
    "N2G-084": {
        "kind": "exact", "n3_g": ["G-045"], "n3_h": [], "archive": (7, 3, 0, "20261019"), "cap": 3,
        "provenance": "承接自 N3 待攻克记录（〜きる／きれない）",
    },
    "N2G-086": {
        "kind": "exact", "n3_g": ["G-065", "G-090"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 语法记录（〜てばかりいる 与 〜ばかりだ）",
    },
    "N2G-087": {
        "kind": "exact", "n3_g": ["GX-02"], "n3_h": [], "archive": (1, 1, 0, "20261011"), "cap": 3,
        "provenance": "承接自 N3 已掌握记录（〜っぱなし）",
    },
    "N2G-091": {
        "kind": "exact", "n3_g": ["GB-07"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 已掌握记录（〜ことから）",
    },
    "N2G-093": {
        "kind": "exact", "n3_g": ["G-013"], "n3_h": [], "archive": (3, 2, 1, "20261011"), "cap": 3,
        "provenance": "承接自 N3 待攻克记录（〜からこそ）",
    },
    "N2G-096": {
        "kind": "exact", "n3_g": ["G-008"], "n3_h": [], "archive": (11, 4, 1, "20261021"), "cap": 3,
        "provenance": "承接自 N3 已掌握记录（〜ばかりでなく）",
    },
    "N2G-107": {
        "kind": "exact", "n3_g": ["G-027"], "n3_h": [], "archive": (1, 1, 0, "20261020"), "cap": 3,
        "provenance": "承接自 N3 语法记录（〜にしては）",
    },
    "N2G-114": {
        "kind": "exact", "n3_g": ["G-082"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 已掌握记录（〜に比べて）",
    },
    "N2G-122": {
        "kind": "deepen", "n3_g": ["G-087", "G-102"], "n3_h": [], "archive": (10, 2, 1, "20261022"), "cap": 2,
        "provenance": "承接自 N3（〜はずだ 与 〜わけだ），N2 深度辨析",
    },
    "N2G-123": {
        "kind": "exact", "n3_g": ["G-061"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 语法记录（〜だらけ）",
    },
    "N2G-126": {
        "kind": "exact", "n3_g": ["GB-09"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 语法记录（〜にかけて）",
    },
    "N2G-134": {
        "kind": "exact", "n3_g": ["G-046"], "n3_h": [], "archive": (9, 2, 2, "20261018"), "cap": 3,
        "provenance": "承接自 N3 待攻克记录（〜くらい／ぐらい）",
    },
    "N2G-136": {
        "kind": "deepen", "n3_g": ["G-030", "G-090"], "n3_h": [], "archive": (5, 0, 1, "20261015"), "cap": 2,
        "provenance": "承接自 N3（〜ばかり 与 〜ばかりだ），N2 补齐高阶义",
    },
    "N2G-138": {
        "kind": "exact", "n3_g": ["G-028"], "n3_h": [], "archive": (3, 1, 1, "20261018"), "cap": 3,
        "provenance": "承接自 N3 待攻克记录（〜にちがいない）",
    },
    "N2G-142": {
        "kind": "exact", "n3_g": ["G-021"], "n3_h": [], "archive": (1, 0, 1, "20261020"), "cap": 3,
        "provenance": "承接自 N3 已掌握记录（〜さえ〜ば）",
    },
    "N2G-143": {
        "kind": "exact", "n3_g": ["G-048"], "n3_h": [], "archive": (1, 0, 1, "20261011"), "cap": 3,
        "provenance": "承接自 N3 已掌握记录（〜さえ）",
    },
    "N2G-146": {
        "kind": "deepen", "n3_g": ["G-041", "G-052"], "n3_h": [], "archive": (8, 0, 2, "20261019"), "cap": 2,
        "provenance": "承接自 N3（〜おかげで 与 〜せいで 均已掌握），N2 补反话讽刺陷阱",
    },
    "N2G-149": {
        "kind": "deepen", "n3_g": ["G-067"], "n3_h": [], "archive": (6, 1, 2, "20261014"), "cap": 2,
        "provenance": "承接自 N3（〜ということだ），N2 合练 〜とか",
    },
    "N2G-152": {
        "kind": "deepen", "n3_g": ["G-120"], "n3_h": [], "archive": (8, 4, 0, "20261025"), "cap": 2,
        "provenance": "承接自 N3（〜うちに），N2 深化不知不觉变化义",
    },
    "N2G-154": {
        "kind": "exact", "n3_g": ["G-056"], "n3_h": [], "archive": (6, 0, 2, "20261022"), "cap": 3,
        "provenance": "承接自 N3 已掌握记录（〜たびに）",
    },
    "N2G-158": {
        "kind": "deepen", "n3_g": ["GB-01"], "n3_h": [], "archive": (1, 1, 0, "20261011"), "cap": 2,
        "force_red_if_archive_miss": True,
        "provenance": "承接自 TRY! N3 实错记录（〜させていただく）与 N3（〜させてもらう）",
    },
    "N2G-159": {
        "kind": "deepen", "n3_g": ["G-117"], "n3_h": ["K-045", "K-006", "K-012"], "archive": None, "cap": 2,
        "provenance": "承接自 N3 授受敬语与活用记录（〜ていただく／てくださる）",
    },
    "N2G-160": {
        "kind": "deepen", "n3_g": ["G-116", "G-119"], "n3_h": ["K-025"], "archive": None, "cap": 2,
        "provenance": "承接自 N3 尊谦敬语与活用记录（お〜になる／お〜する）",
    },
    "N2G-162": {
        "kind": "exact", "n3_g": ["GX-11"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 语法记录（〜としたら）",
    },
    "N2G-165": {
        "kind": "deepen", "n3_g": ["G-003"], "n3_h": [], "archive": None, "cap": 2,
        "provenance": "承接自 N3（〜しかない），N2 合练 〜より仕方がない",
    },
    "N2G-166": {
        "kind": "deepen", "n3_g": ["G-090", "G-030"], "n3_h": [], "archive": None, "cap": 2,
        "provenance": "承接自 N3（〜ばかりだ），N2 限定收束对比",
    },
    "N2G-169": {
        "kind": "deepen", "n3_g": ["G-057", "G-058"], "n3_h": [], "archive": (10, 3, 1, "20261014"), "cap": 2,
        "provenance": "承接自 N3（〜ために 原因待攻克），N2 补书面因果 〜ゆえに",
    },
    "N2G-170": {
        "kind": "deepen", "n3_g": ["G-079"], "n3_h": [], "archive": (12, 1, 2, "20261020"), "cap": 2,
        "provenance": "承接自 N3（〜によって）与 TRY! N3（〜につき）",
    },
    "N2G-172": {
        "kind": "exact", "n3_g": ["G-092", "G-093"], "n3_h": [], "archive": (7, 6, 0, "20261023"), "cap": 3,
        "provenance": "承接自 N3 待攻克记录（〜べきだ）与 TRY! N3 实错",
    },
    "N2G-173": {
        "kind": "deepen", "n3_g": ["G-023"], "n3_h": [], "archive": (3, 1, 1, "20261018"), "cap": 2,
        "provenance": "承接自 N3（〜ついでに），N2 补书面斜杠句型 〜かたわら",
    },
    "N2G-174": {
        "kind": "exact", "n3_g": ["G-026"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 已掌握记录（〜ながらも）",
    },
    "N2G-177": {
        "kind": "exact", "n3_g": ["G-044"], "n3_h": [], "archive": None, "cap": 3,
        "provenance": "承接自 N3 语法记录（〜きり）",
    },
    "N2G-178": {
        "kind": "deepen", "n3_g": ["G-096"], "n3_h": [], "archive": (6, 3, 1, "20261019"), "cap": 2,
        "provenance": "承接自 N3 已掌握记录（〜まま），N2 补书面深化用法",
    },

    # === Archive-only verified overlaps (TRY! N3 / Bunpro mocks / ChatGPT) ===
    "N2G-004": {
        "kind": "archive", "n3_g": [], "n3_h": [], "archive": (1, 0, 1, "20261020"), "cap": 2,
        "provenance": "承接自 Bunpro 模考与 ChatGPT 练习记录（〜ないわけにはいかない）",
    },
    "N2G-022": {
        "kind": "archive", "n3_g": [], "n3_h": [], "archive": (1, 0, 1, "20261018"), "cap": 2,
        "provenance": "承接自 TRY! N3 实测记录（N＋ぬきで，1/1 正确）",
    },
    "N2G-047": {
        "kind": "archive", "n3_g": [], "n3_h": [], "archive": (1, 1, 0, "20261011"), "cap": 2,
        "provenance": "承接自 TRY! N3 实错记录（〜っこない）",
    },
    "N2G-052": {
        "kind": "archive", "n3_g": [], "n3_h": [], "archive": (3, 1, 0, "20261025"), "cap": 2,
        "provenance": "承接自 TRY! N3 实错记录（〜もので／ものですから）",
    },
    "N2G-090": {
        "kind": "archive", "n3_g": [], "n3_h": [], "archive": (1, 0, 1, "20261014"), "cap": 2,
        "provenance": "承接自 TRY! N3 实测记录（N＋につき，1/1 正确）",
    },
    "N2G-092": {
        "kind": "archive", "n3_g": [], "n3_h": [], "archive": (1, 0, 1, "20261011"), "cap": 2,
        "provenance": "承接自 TRY! N3 实测记录（N＋のことだから，1/1 正确）",
    },
    "N2G-101": {
        "kind": "archive", "n3_g": [], "n3_h": [], "archive": (3, 1, 1, "20261014"), "cap": 2,
        "provenance": "承接自 TRY! N3 实测记录（〜を通じて／を通して，3 中 2 对）",
    },
    "N2G-117": {
        "kind": "archive", "n3_g": [], "n3_h": [], "archive": (1, 0, 1, "20261018"), "cap": 2,
        "provenance": "承接自 TRY! N3 实测记录（〜ほど…はない，1/1 正确）",
    },
    "N2G-148": {
        "kind": "archive", "n3_g": [], "n3_h": [], "archive": (6, 1, 2, "20261014"), "cap": 2,
        "provenance": "承接自 TRY! N3 实测记录（〜とのことだ，6 中 5 对）",
    },
    "N2G-167": {
        "kind": "archive", "n3_g": [], "n3_h": [], "archive": (11, 1, 3, "20261023"), "cap": 2,
        "provenance": "承接自 TRY! N3 实测记录（〜といえば 10/10，〜といったら 待复核）",
    },
    "N2G-168": {
        "kind": "archive", "n3_g": [], "n3_h": [], "archive": (12, 1, 3, "20261023"), "cap": 2,
        "provenance": "承接自 TRY! N3 与 Bunpro 实测记录（〜というと／というのは）",
    },
}

# Verified extra N2 vocab records from learning-events.json / App review logs missing from vocab_tracked
N2_VOCAB_ARCHIVE_CARRYOVER: list[dict[str, Any]] = [
    {
        "word": "落ち着く",
        "category": "N2 复合与动作词汇",
        "status": "yellow",
        "streak": 2,
        "seen": 6,
        "wrong": 0,
        "last_ok_date": "20261025",
        "note": "承接自历史词测记录（4/4 正确）",
    },
    {
        "word": "我慢",
        "category": "N2 汉字读音与假朋友",
        "status": "red",
        "streak": 0,
        "seen": 3,
        "wrong": 2,
        "last_ng_date": "20261022",
        "note": "承接自历史实错记录（3 测 2 错）",
    },
    {
        "word": "徹底",
        "category": "N2 汉字读音狙击",
        "status": "yellow",
        "streak": 2,
        "seen": 2,
        "wrong": 0,
        "last_ok_date": "20261128",
        "note": "承接自听后复盘通过记录（2/2）",
    },
    {
        "word": "わざと",
        "category": "N2 纯假名副词",
        "status": "red",
        "streak": 0,
        "seen": 6,
        "wrong": 3,
        "last_ng_date": "20261024",
        "note": "承接自历史实错记录（易与 わざわざ 混）",
    },
]


def _norm_ymd(val: Any) -> str:
    s = str(val or "").replace("-", "").strip()[:8]
    return s if len(s) == 8 and s.isdigit() else ""


def _add_days(ymd: str, delta: int) -> str:
    if len(ymd) != 8 or not ymd.isdigit():
        return "20261207"
    try:
        d = datetime.date(int(ymd[:4]), int(ymd[4:6]), int(ymd[6:8]))
        return (d + datetime.timedelta(days=delta)).strftime("%Y%m%d")
    except Exception:
        return "20261207"


def _compute_carryover_for_point(
    n2_id: str,
    spec: dict[str, Any],
    n3_g_map: dict[str, dict[str, Any]],
    n3_h_map: dict[str, dict[str, Any]],
) -> tuple[str, int, str, str, str]:
    """Return (status, streak, last_ok_date, last_ng_date, provenance)."""
    cap = int(spec.get("cap") or 3)
    prov = str(spec.get("provenance") or "")
    comps: list[tuple[str, int]] = []
    ok_dates: list[str] = []
    ng_dates: list[str] = []

    for gid in (spec.get("n3_g") or []):
        g = n3_g_map.get(gid)
        if not g:
            continue
        comps.append((str(g.get("status") or "gray"), int(g.get("streak") or 0)))
        okd = _norm_ymd(g.get("last_ok_date"))
        ngd = _norm_ymd(g.get("last_ng_date"))
        if okd:
            ok_dates.append(okd)
        if ngd:
            ng_dates.append(ngd)

    for hid in (spec.get("n3_h") or []):
        h = n3_h_map.get(hid)
        if not h:
            continue
        comps.append((str(h.get("status") or "gray"), int(h.get("streak") or 0)))
        okd = _norm_ymd(h.get("last_ok_date"))
        ngd = _norm_ymd(h.get("last_ng_date"))
        if okd:
            ok_dates.append(okd)
        if ngd:
            ng_dates.append(ngd)

    arch = spec.get("archive")
    if spec.get("force_red_if_archive_miss") and arch and int(arch[1] or 0) > 0:
        arch_d = _norm_ymd(arch[3])
        return "red", 0, (max(ok_dates) if ok_dates else ""), (max(ng_dates + ([arch_d] if arch_d else [])) if (ng_dates or arch_d) else ""), prov

    if comps:
        last_ok = max(ok_dates) if ok_dates else ""
        last_ng = max(ng_dates) if ng_dates else ""
        if any(st in ("red", "orange") for st, _ in comps):
            return "red", 0, last_ok, last_ng, prov
        min_sk = min(sk for _, sk in comps)
        eff_sk = min(cap, min_sk)
        if eff_sk >= 3:
            return "green", 3, last_ok, last_ng, prov
        if eff_sk >= 1:
            return "yellow", eff_sk, last_ok, last_ng, prov
        return "gray", 0, last_ok, last_ng, prov

    if arch:
        seen, wrong, ok_days, arch_d = int(arch[0] or 0), int(arch[1] or 0), int(arch[2] or 0), _norm_ymd(arch[3])
        if seen <= 0:
            return "gray", 0, "", "", prov
        if ok_days == 0 or (wrong > 0 and wrong * 2 >= seen):
            return "red", 0, "", arch_d, prov
        eff_sk = max(1, min(cap, ok_days))
        st = "green" if eff_sk >= 3 else "yellow"
        return st, eff_sk, arch_d, "", prov

    return "gray", 0, "", "", prov


def apply_n2_historical_carryover(state: dict[str, Any]) -> dict[str, int]:
    """
    Idempotently merge verified historical N3 / TRY! / Bunpro mastery into state['n2_grammar_points']
    and state['vocab_tracked'], and clean up the N2G-171 false-positive '指示' match.
    Never downgrades real N2 progress recorded on or after 2026-12-06.
    """
    n2_pts = state.get("n2_grammar_points") or []
    if not n2_pts:
        return {"grammar_applied": 0, "vocab_applied": 0, "cleaned_fp": 0}

    n3_g_map = {str(g.get("id") or ""): g for g in (state.get("grammar_points") or []) if isinstance(g, dict) and g.get("id")}
    n3_h_map = {str(h.get("id") or ""): h for h in (state.get("henkei_points") or []) if isinstance(h, dict) and h.get("id")}

    cleaned_fp = 0
    grammar_applied = 0

    for gobj in n2_pts:
        if not isinstance(gobj, dict):
            continue
        gid = str(gobj.get("id") or "")

        # Clean up known false-positive where Grok vocab "指示" matched Chinese note "（公文指示）" in N2G-171
        if gid == "N2G-171":
            fsrs_obj = gobj.get("fsrs") if isinstance(gobj.get("fsrs"), dict) else {}
            if (
                gobj.get("status") == "yellow"
                and int(gobj.get("streak") or 0) == 1
                and int(fsrs_obj.get("reps") or 0) == 0
                and not str(fsrs_obj.get("last_review") or "")
            ):
                gobj["status"] = "gray"
                gobj["streak"] = 0
                gobj.pop("last_ok_date", None)
                cleaned_fp += 1

        spec = N2_HISTORICAL_CARRYOVER.get(gid)
        if not spec:
            continue

        # Always keep provenance attached so the ledger explains why the point carries prior history
        st, sk, ok_d, ng_d, prov = _compute_carryover_for_point(gid, spec, n3_g_map, n3_h_map)
        gobj["carryover_note"] = prov
        gobj["carryover_kind"] = spec["kind"]

        if gobj.get("_carryover_v1"):
            continue

        cur_st = str(gobj.get("status") or "gray")
        cur_sk = int(gobj.get("streak") or 0)
        cur_ok = _norm_ymd(gobj.get("last_ok_date"))
        cur_ng = _norm_ymd(gobj.get("last_ng_date"))
        has_live_n2_activity = bool(
            (cur_ok and cur_ok >= "20261206")
            or (cur_ng and cur_ng >= "20261206")
        )

        if has_live_n2_activity:
            # Preserve today's/newer live N2 progress, only upgrading if historical status is strictly stronger
            if st == "green" and cur_st != "green" and not (cur_ng and cur_ng >= "20261206"):
                gobj["status"] = "green"
                gobj["streak"] = 3
            elif st == "yellow" and cur_st == "yellow" and sk > cur_sk:
                gobj["streak"] = sk
        else:
            gobj["status"] = st
            gobj["streak"] = sk
            if ok_d:
                gobj["last_ok_date"] = ok_d
            if ng_d:
                gobj["last_ng_date"] = ng_d
            # Seed honest FSRS state aligned with carried-over mastery
            if st == "green":
                s_val, d_val, reps_val, due_d = 18.0, 4.5, 3, _add_days(ok_d or "20261128", 18)
            elif st == "yellow" and sk >= 2:
                s_val, d_val, reps_val, due_d = 6.0, 5.0, 2, _add_days(ok_d or "20261128", 6)
            elif st == "yellow":
                s_val, d_val, reps_val, due_d = 3.2, 5.2, 1, _add_days(ok_d or "20261128", 3)
            elif st == "red":
                s_val, d_val, reps_val, due_d = 0.8, 7.2, 1, "20261207"
            else:
                s_val, d_val, reps_val, due_d = 1.0, 5.0, 0, "20261207"
            gobj["fsrs"] = {
                "s": s_val,
                "d": d_val,
                "reps": reps_val,
                "lapses": 1 if st == "red" else 0,
                "last_review": ok_d or ng_d or "",
                "due": due_d,
            }

        gobj["_carryover_v1"] = True
        grammar_applied += 1

    # Seed verified N2 vocab archive entries if not yet tracked
    vocab_applied = 0
    v_list = state.setdefault("vocab_tracked", [])
    v_existing = {str(v.get("word") or "") for v in v_list if isinstance(v, dict)}
    for entry in N2_VOCAB_ARCHIVE_CARRYOVER:
        w = entry["word"]
        if w in v_existing:
            continue
        item = dict(entry)
        st = item["status"]
        ld = item.get("last_ok_date") or item.get("last_ng_date") or "20261025"
        item["fsrs"] = {
            "s": 6.0 if st == "yellow" else 0.8,
            "d": 5.0 if st == "yellow" else 7.2,
            "reps": int(item.get("seen") or 1),
            "lapses": int(item.get("wrong") or 0),
            "last_review": ld,
            "due": "20261207" if st == "red" else _add_days(ld, 6),
        }
        v_list.append(item)
        v_existing.add(w)
        vocab_applied += 1

    state["_n2_history_carryover_v1"] = True
    return {"grammar_applied": grammar_applied, "vocab_applied": vocab_applied, "cleaned_fp": cleaned_fp}
