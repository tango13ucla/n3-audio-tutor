#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Live Japanese & World News Ingestion + 700-Day (`1/700`) Dynamic 《锵锵三人行》 Roundtable Generator.

1) Fetches live daily headlines & summaries from official NHK News Web RSS feeds:
   - 主要 (cat0), 政治 (cat6), 経済 (cat5), 科学・文化 (cat2), 国際 (cat3)
2) When an inference token is available in CI (`GITHUB_MODELS_TOKEN` via GitHub Models,
   `GEMINI_API_KEY`, or `OPENAI_API_KEY`), scripts a fresh Act-1 《锵锵三人行》 current-affairs
   roundtable (`文涛 · 文道 · 子东`) calibrated to today's exact `immersion_profile(day)`:
   - Pre-N3 (<= 2026-12-06): ~10% Japanese (pure Kana in speech spans for 100% clean TTS),
     weaving today's real news with top N3 weak points and foreshadowing later chapters ("前后照应").
   - Post-N3 (2026-12-07 .. Post-N3 Day 700): gently escalates Japanese ratio by `1/700` per day
     (10% -> ~35% at N2 -> ~53% at N1 -> 92% at Day 700) until the show organically becomes a near-all-Japanese podcast!
3) Enforces a strict phonetic & style gate (zero Kanji-Kana collisions, zero fake laughs,
   zero date/countdown pressure). Gracefully returns None if offline or unavailable.
"""
from __future__ import annotations
import json
import os
import re
import urllib.request
import xml.etree.ElementTree as ET

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(BASE_DIR, "audio")
CORPUS_KB_PATH = os.path.join(BASE_DIR, "qq_corpus_knowledge.json")
NIGHT_SUMMARY_PATH = os.path.join(BASE_DIR, "night_summary.json")

NHK_FEEDS = [
    ("主要", "https://www.nhk.or.jp/rss/news/cat0.xml"),
    ("政治", "https://www.nhk.or.jp/rss/news/cat4.xml"),
    ("経済", "https://www.nhk.or.jp/rss/news/cat5.xml"),
    ("科学文化", "https://www.nhk.or.jp/rss/news/cat3.xml"),
    ("国際", "https://www.nhk.or.jp/rss/news/cat6.xml"),
]

WORLD_FROM_JAPAN_FEEDS = [
    ("国際", "https://www.nhk.or.jp/rss/news/cat6.xml"),
    ("科学", "https://news.google.com/rss/headlines/section/topic/SCIENCE?hl=ja&gl=JP&ceid=JP:ja"),
    ("世界", "https://news.google.com/rss/headlines/section/topic/WORLD?hl=ja&gl=JP&ceid=JP:ja"),
    ("科技", "https://news.google.com/rss/headlines/section/topic/TECHNOLOGY?hl=ja&gl=JP&ceid=JP:ja"),
    ("医学健康", "https://news.google.com/rss/headlines/section/topic/HEALTH?hl=ja&gl=JP&ceid=JP:ja"),
    ("全球财经", "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=ja&gl=JP&ceid=JP:ja"),
    ("科学文化", "https://www.nhk.or.jp/rss/news/cat3.xml"),
]


def load_qq_corpus_exemplars(day_seed: str, count: int = 2) -> list[dict]:
    if not os.path.exists(CORPUS_KB_PATH):
        return []
    try:
        kb = json.load(open(CORPUS_KB_PATH, encoding="utf-8"))
        exs = kb.get("few_shot_trio_exchanges") or []
        if not exs:
            return []
        offset = sum(ord(c) for c in str(day_seed)) % len(exs)
        return [exs[(offset + i) % len(exs)] for i in range(min(count, len(exs)))]
    except Exception:
        return []


def load_last_night_signals() -> dict:
    if not os.path.exists(NIGHT_SUMMARY_PATH):
        return {}
    try:
        return json.load(open(NIGHT_SUMMARY_PATH, encoding="utf-8"))
    except Exception:
        return {}


def fetch_live_nhk_news(max_items: int = 8, timeout: float = 8.0) -> list[dict]:
    items: list[dict] = []
    seen_titles: set[str] = set()
    for cat, url in NHK_FEEDS:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 N3SalonBot/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read()
            root = ET.fromstring(raw)
            count_cat = 0
            for it in root.findall(".//item"):
                title = (it.findtext("title") or "").strip()
                desc = (it.findtext("description") or "").strip()
                if not title or title in seen_titles:
                    continue
                seen_titles.add(title)
                items.append({"category": cat, "title": title, "summary": desc[:180]})
                count_cat += 1
                if count_cat >= 2 or len(items) >= max_items:
                    break
        except Exception:
            continue
        if len(items) >= max_items:
            break
    if len(items) < 3:
        # Fallback to Google News Japan RSS if NHK RSS is throttled or unreachable
        try:
            g_url = "https://news.google.com/rss?hl=ja&gl=JP&ceid=JP:ja"
            req = urllib.request.Request(g_url, headers={"User-Agent": "Mozilla/5.0 N3SalonBot/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read()
            root = ET.fromstring(raw)
            for it in root.findall(".//item"):
                title = (it.findtext("title") or "").strip()
                if not title or title in seen_titles:
                    continue
                seen_titles.add(title)
                items.append({"category": "日本総合", "title": title, "summary": title[:180]})
                if len(items) >= max_items:
                    break
        except Exception:
            pass
    return items


def fetch_live_world_from_japan_news(max_items: int = 10, timeout: float = 8.0) -> list[dict]:
    """Fetches non-Japan world, science, tech, medicine & global economy headlines as reported by Japanese media."""
    items: list[dict] = []
    seen_titles: set[str] = set()
    for cat, url in WORLD_FROM_JAPAN_FEEDS:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 N3SalonBot/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read()
            root = ET.fromstring(raw)
            count_cat = 0
            for it in root.findall(".//item"):
                title = (it.findtext("title") or "").strip()
                desc = (it.findtext("description") or "").strip()
                desc = re.sub(r"<[^>]+>", " ", desc)
                desc = re.sub(r"\s+", " ", desc).strip()
                if not title or title in seen_titles:
                    continue
                seen_titles.add(title)
                items.append({"category": cat, "title": title, "summary": desc[:180]})
                count_cat += 1
                if count_cat >= 2 or len(items) >= max_items:
                    break
        except Exception:
            continue
        if len(items) >= max_items:
            break
    return items


# Zero-PII editorial taste scoring keywords (3-year Japanese learner depth floor:
# AI/neuroscience/physics, global finance, non-Golden-Route deep regional history like Kanazawa/Hokuriku/Tohoku/Kyushu,
# cinema/literature/architecture & sports — NO generic Kyoto/Osaka tourist fluff)
_EDITORIAL_TASTE_JP_KEYWORDS: tuple[tuple[str, int], ...] = (
    ("AI", 3), ("人工知能", 3), ("脳", 3), ("睡眠", 3), ("量子", 3), ("半導体", 3), ("宇宙", 3),
    ("日銀", 3), ("金利", 2), ("円安", 2), ("株価", 2), ("インフレ", 2), ("投資", 2), ("経済", 1),
    ("金沢", 3), ("北陸", 3), ("北海道", 2), ("東北", 2), ("長崎", 2), ("九州", 2), ("沖縄", 2),
    ("映画", 3), ("ドラマ", 2), ("文学", 2), ("歌舞伎", 3), ("工芸", 3), ("建築", 2),
    ("バスケ", 3), ("NBA", 3), ("野球", 2), ("歴史", 2), ("最高裁", 3), ("ガバナンス", 3),
)

# Zero-PII tourist / Japan-101 cliché penalty keywords (learner has studied Japanese 3 years & visited Japan extensively)
_TOURIST_CLICHE_PENALTY_JP_KEYWORDS: tuple[tuple[str, int], ...] = (
    ("オーバーツーリズム", 8), ("観光公害", 8), ("観光客", 6), ("訪日客", 6), ("インバウンド", 6),
    ("宿泊税", 6), ("免税", 5), ("清水寺", 8), ("嵐山", 8), ("祇園", 6), ("道頓堀", 8),
    ("ぶぶづけ", 10), ("県民性", 8), ("ハチ公", 8), ("お辞儀印", 8), ("報連相", 8),
    ("抹茶", 5), ("回転寿司", 4), ("ケンタッキー", 6), ("紅白", 5), ("除夜の鐘", 6),
)

# Zero-PII blind-spot / growth-horizon keywords (counter-balances comfort zone with life sciences,
# art/architecture/classical music, micro-institutions/law/labor/manufacturing & climate/ecology)
_GROWTH_HORIZON_JP_KEYWORDS: tuple[tuple[str, int], ...] = (
    ("免疫", 3), ("細胞", 3), ("遺伝子", 3), ("新薬", 3), ("医療", 2), ("がん", 2), ("生物", 3), ("進化", 3),
    ("核融合", 3), ("電池", 2), ("材料", 3), ("エネルギー", 2), ("気候", 2), ("海洋", 2), ("生態", 3), ("農業", 2), ("漁業", 2),
    ("建築", 3), ("美術", 3), ("芸術", 3), ("音楽", 2), ("美術館", 3), ("文化財", 2), ("彫刻", 3),
    ("裁判", 3), ("法律", 3), ("労働", 2), ("賃金", 2), ("介護", 3), ("少子化", 2), ("防災", 3), ("地震", 2),
    ("中小企業", 3), ("町工場", 3), ("サプライチェーン", 3), ("インフラ", 2), ("自治体", 2),
)


def rank_headlines_by_editorial_taste(items: list[dict], limit: int = 8) -> list[dict]:
    """Balance ~70% editorial taste resonance with ~30% growth-horizon diversity while penalizing tourist/Japan-101 clichés."""
    if not items:
        return []
    scored_rows: list[tuple[int, int, int, dict]] = []
    for idx, it in enumerate(items):
        blob = f"{it.get('category', '')} {it.get('title', '')} {it.get('summary', '')}"
        penalty = sum(wt for kw, wt in _TOURIST_CLICHE_PENALTY_JP_KEYWORDS if kw in blob)
        taste_sc = sum(wt for kw, wt in _EDITORIAL_TASTE_JP_KEYWORDS if kw in blob) - penalty
        horizon_sc = sum(wt for kw, wt in _GROWTH_HORIZON_JP_KEYWORDS if kw in blob) - penalty
        scored_rows.append((taste_sc, horizon_sc, idx, it))

    horizon_quota = max(1, round(limit * 0.30))
    taste_quota = max(1, limit - horizon_quota)

    # Pick top taste items first
    taste_sorted = sorted(scored_rows, key=lambda x: (-x[0], -x[1], x[2]))
    picked_taste: list[dict] = []
    picked_idx: set[int] = set()
    for _ts, _hs, idx, it in taste_sorted:
        if len(picked_taste) >= taste_quota:
            break
        picked_taste.append(it)
        picked_idx.add(idx)

    # Reserve ~30% slots for highest growth-horizon / underrepresented topics (anti-echo-chamber)
    horizon_sorted = sorted(
        [r for r in scored_rows if r[2] not in picked_idx],
        key=lambda x: (-x[1], x[0], x[2]),
    )
    picked_horizon: list[dict] = []
    for _ts, _hs, idx, it in horizon_sorted:
        if len(picked_horizon) >= horizon_quota:
            break
        picked_horizon.append(it)
        picked_idx.add(idx)

    # Interleave 2 taste : 1 horizon so LLM sees both resonance and fresh intellectual stretch
    out: list[dict] = []
    ti = hi = 0
    while len(out) < limit and (ti < len(picked_taste) or hi < len(picked_horizon)):
        for _ in range(2):
            if ti < len(picked_taste) and len(out) < limit:
                out.append(picked_taste[ti])
                ti += 1
        if hi < len(picked_horizon) and len(out) < limit:
            out.append(picked_horizon[hi])
            hi += 1
    return out[:limit]


BANNED_CLASSROOM_RE = re.compile(
    r"第[一二三四]个语法|下面我们学习|请大家跟读|本课重点|今天我们来学习"
)
BANNED_TOURIST_CLICHE_RE = re.compile(
    r"ぶぶづけ|茶泡饭|观光公害|オーバーツーリズム|清水寺|岚山渡月桥|祇园花见小路|道顿堀|指枪|报联相|ほうれんそう|鞠躬章|鞠躬印|おじぎいん|忠犬八公|平安夜.*肯德基|肯德基.*平安夜|一百零八下"
)
LIGHT_EXPLAIN_CUE_RE = re.compile(
    r"日语|日文|念|读作|缩成|缩音|省成|别跟|弄混|口语里|说法|尊敬语|谦让语"
)


def _strip_json_fence(text: str) -> str:
    s = (text or "").strip()
    if s.startswith("```"):
        s = re.sub(r"^```(?:json)?\s*", "", s, flags=re.IGNORECASE)
        s = re.sub(r"\s*```$", "", s)
    start = s.find("{")
    end = s.rfind("}")
    if start != -1 and end != -1 and end > start:
        return s[start : end + 1].strip()
    return s


_DIGIT_ZH = str.maketrans("0123456789", "零一二三四五六七八九")


_FULLWIDTH_DIGIT_ZH = str.maketrans("０１２３４５６７８９", "零一二三四五六七八九")


def _sanitize_generated_turns(turns: list) -> list[tuple[str, str]]:
    """Lightly normalize harmless LLM formatting slips (nested speakers, em-dashes, digits, accidental Hanzi+の, 1-char kana-adjacent particles, Katakana spacing, banned translits) without masking genuine Kanji+Hiragana word glue."""
    cleaned: list[tuple[str, str]] = []
    _trail_map = {"啊": "是啊", "呢": "对吧", "吧": "对吧", "嘛": "对嘛", "了": "得了", "呀": "是呀", "哦": "是哦"}
    for entry in turns or []:
        if not isinstance(entry, (list, tuple)) or len(entry) != 2:
            continue
        spk_raw = entry[0]
        while isinstance(spk_raw, (list, tuple)) and spk_raw:
            spk_raw = spk_raw[0]
        spk = str(spk_raw).strip()
        txt = str(entry[1]).strip()
        txt = txt.replace("——", "，").replace("—", "，")
        txt = re.sub(r"哈哈+", "哎呀", txt)
        txt = txt.replace("噗嗤", "笑出声").replace("噗", "哎")
        txt = txt.replace("人工智能", "AI").replace("油管", "YouTube").replace("脸书", "Facebook")
        txt = txt.replace("蓝光二极管", "蓝光 LED").replace("发光二极管", "LED")
        txt = txt.translate(_FULLWIDTH_DIGIT_ZH)
        txt = re.sub(r"(\d+)%", lambda m: "百分之" + m.group(1).translate(_DIGIT_ZH), txt)
        txt = re.sub(r"(?<![A-Za-z-])\d+(?![A-Za-z])", lambda m: m.group(0).translate(_DIGIT_ZH), txt)
        txt = re.sub(r"([\u4e00-\u9fff])の([\u4e00-\u9fff])", r"\1的\2", txt)
        txt = re.sub(r"([\u4e00-\u9fff])の(?=[，。！？、\s]|$)", r"\1的", txt)
        txt = re.sub(r"([\u4e00-\u9fff])([\u30a0-\u30ff])", r"\1 \2", txt)
        txt = re.sub(r"([\u30a0-\u30ff])([\u4e00-\u9fff])", r"\1 \2", txt)
        txt = re.sub(
            r"([\u3040-\u30ffー・])\s*([啊呢吧嘛了呀哦])([。！？，、]?)(?=$|\s*[\u3040-\u30ffー・])",
            lambda m: f"{m.group(1)} {_trail_map.get(m.group(2), '是' + m.group(2))}{m.group(3)}",
            txt,
        )
        txt = re.sub(r"([\u3040-\u30ffー・])\s*的\s*([\u3040-\u30ffー・])", r"\1 里面的 \2", txt)
        txt = re.sub(r"([\u3040-\u30ffー・])\s*和\s*([\u3040-\u30ffー・])", r"\1 以及 \2", txt)
        txt = re.sub(r"\s{2,}", " ", txt).strip()
        cleaned.append((spk, txt))
    return cleaned


BANNED_AWKWARD_TRANSLIT_RE = re.compile(
    r"萨拉托加|诺伊谷|索萨利托|普雷西迪奥|塔萨哈拉|吉拉德里|笛洋|海耶斯谷|自边缘|潘尼斯之家|"
    r"露丝·浅泽|加里·斯奈德|艾伦·瓦茨|朱莉娅·摩根|乔治·卢卡斯|法兰克·盖里|布鲁诺·陶特|威廉·莫里斯|"
    r"人工智能|发光二极管|蓝光二极管|交叉层压木材|新免税投资账户|减重神药|核酸新疫苗|油管|脸书"
)


def diagnose_generated_story(st: dict, require_light_explain: bool = True, min_chars: int = 0, min_turns: int = 8) -> tuple[bool, str]:
    """Validate an auto-authored 《锵锵》 chapter and return (ok, diagnostic_reason)."""
    if not isinstance(st, dict):
        return False, "story is not a dict"
    turns = st.get("turns")
    min_t = max(4, int(min_turns))
    if not isinstance(turns, list) or not (min_t <= len(turns) <= 160):
        return False, f"turns length out of range ({min_t}..160): {len(turns) if isinstance(turns, list) else type(turns)}"
    if min_chars > 0:
        tot_chars = sum(len(str(e[1])) for e in turns if isinstance(e, (list, tuple)) and len(e) == 2)
        if tot_chars < min_chars:
            return False, f"total chars {tot_chars} < min_chars {min_chars}"
    explain_hits = 0
    # v51 mid-story woven bilingual anchors explicitly deliver the N2 teaching moments!
    q_anchors = st.get("n2_quote_anchors") or []
    valid_v51_anchors = sum(
        1 for a in q_anchors
        if isinstance(a, dict) and str(a.get("ja") or "").strip() and str(a.get("zh") or "").strip()
    )
    if valid_v51_anchors >= 2:
        explain_hits += 2
    for idx, entry in enumerate(turns):
        if not isinstance(entry, (list, tuple)) or len(entry) != 2:
            return False, f"turn[{idx}] malformed"
        spk, txt = str(entry[0]).strip(), str(entry[1]).strip()
        if spk not in ("W", "D", "X") or len(txt) < 2:
            return False, f"turn[{idx}] invalid speaker/len: spk={spk!r} len={len(txt)}"
        m_ban = re.search(r"哈哈|噗|倒计时|还有\d+天考试|—|(?<![A-Za-z-])\d+(?![A-Za-z])", txt)
        if m_ban:
            return False, f"turn[{idx}] forbidden token {m_ban.group(0)!r} in {txt[:40]!r}"
        m_tr = BANNED_AWKWARD_TRANSLIT_RE.search(txt)
        if m_tr:
            return False, f"turn[{idx}] banned awkward translit {m_tr.group(0)!r}"
        m_cls = BANNED_CLASSROOM_RE.search(txt)
        if m_cls:
            return False, f"turn[{idx}] banned classroom tone {m_cls.group(0)!r}"
        m_cliche = BANNED_TOURIST_CLICHE_RE.search(txt)
        if m_cliche:
            return False, f"turn[{idx}] banned tourist cliche {m_cliche.group(0)!r}"
        if LIGHT_EXPLAIN_CUE_RE.search(txt):
            explain_hits += 1
        # Zero Kanji immediately glued to Kana (guarantees clean multilingual G2P)
        m_glue = re.search(r"[\u4e00-\u9fff][\u3040-\u30ff]+|[\u3040-\u30ff]+[\u4e00-\u9fff]", txt)
        if m_glue:
            return False, f"turn[{idx}] kanji glued to kana: {m_glue.group(0)!r} (must use pure hiragana/katakana with spaces!)"
        # Zero single-character Mandarin orphans between Japanese spans
        parts = re.split(r"([\u3040-\u30ffー・]+(?:[、。！？\s]+[\u3040-\u30ffー・]+)*[。！？]?)", txt)
        for p_i, pt in enumerate(parts):
            if p_i % 2 == 0:
                zh_core = re.sub(r"[^\u4e00-\u9fffA-Za-z]", "", pt)
                if 0 < len(zh_core) <= 1:
                    return False, f"turn[{idx}] single-char Mandarin orphan {pt.strip()!r} next to kana in {txt[:50]!r}"
    if require_light_explain and explain_hits < 2:
        return False, f"explain_hits={explain_hits} < 2 (include natural Japanese wording reference or >=2 bilingual n2_quote_anchors)"
    return True, "ok"


def validate_generated_story(st: dict, require_light_explain: bool = True, min_chars: int = 0, min_turns: int = 8) -> bool:
    ok, _ = diagnose_generated_story(st, require_light_explain=require_light_explain, min_chars=min_chars, min_turns=min_turns)
    return ok


def _discover_gemini_models(api_key: str) -> list[str]:
    """Query /v1beta/models so Gemini 3.x / 2.5 upgrades work without hardcoded 404s."""
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
        req = urllib.request.Request(url, headers={"User-Agent": "n3-audio-tutor/8.0"})
        with urllib.request.urlopen(req, timeout=12.0) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
        cands: list[tuple[tuple[int, int, int], str]] = []
        for m in data.get("models") or []:
            name = str(m.get("name") or "")
            methods = m.get("supportedGenerationMethods") or []
            if "generateContent" not in methods:
                continue
            short = name.replace("models/", "")
            if not short.startswith("gemini-") or any(
                bad in short for bad in ("embedding", "tts", "image", "audio", "robotics", "computer-use")
            ):
                continue
            vm = re.search(r"gemini-(\d+)(?:\.(\d+))?", short)
            maj = int(vm.group(1)) if vm else 0
            mnr = int(vm.group(2)) if (vm and vm.group(2)) else 0
            tier = 3 if "-pro" in short else (2 if "-flash" in short and "lite" not in short else 1)
            if "exp" in short or "preview" in short:
                tier -= 1
            cands.append(((maj, mnr, tier), short))
        cands.sort(key=lambda x: x[0], reverse=True)
        out: list[str] = []
        for _, short in cands:
            if short not in out:
                out.append(short)
        return out[:6]
    except Exception:
        return []


def _call_chat_llm(system_prompt: str, user_prompt: str) -> str | None:
    openai_key = (os.environ.get("OPENAI_API_KEY") or "").strip()
    gemini_key = (os.environ.get("GEMINI_API_KEY") or "").strip()

    if openai_key:
        url = "https://api.openai.com/v1/chat/completions"
        for model in ("gpt-4o", "gpt-4o-mini"):
            payload = json.dumps({
                "model": model,
                "temperature": 0.65,
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            }).encode("utf-8")
            try:
                req = urllib.request.Request(
                    url,
                    data=payload,
                    headers={
                        "Authorization": f"Bearer {openai_key}",
                        "Content-Type": "application/json",
                    },
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=45.0) as resp:
                    raw_body = resp.read().decode("utf-8", errors="replace").strip()
                if not raw_body:
                    continue
                data = json.loads(raw_body)
                content = _strip_json_fence((data.get("choices") or [{}])[0].get("message", {}).get("content") or "")
                if content:
                    json.loads(content)
                    return content
            except Exception as e:
                print(f"[info] live news LLM endpoint ({model}) skipped: {e}")

    if gemini_key:
        discovered = _discover_gemini_models(gemini_key)
        preferred = (os.environ.get("GEMINI_MODEL") or "").strip()
        model_order: list[str] = []
        for m in [preferred, "gemini-3.8-flash", "gemini-4-hydrogen", "gemini-3.7-flash", "gemini-3.6-flash", "gemini-3.5-flash", "gemini-4-carbon", "gemini-4-neon", *discovered]:
            if m and m not in model_order:
                model_order.append(m)
        for g_model in model_order[:10]:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{g_model}:generateContent?key={gemini_key}"
                payload = json.dumps({
                    "systemInstruction": {"parts": [{"text": system_prompt}]},
                    "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                    "generationConfig": {"responseMimeType": "application/json", "temperature": 0.6},
                }).encode("utf-8")
                req = urllib.request.Request(
                    url,
                    data=payload,
                    headers={"Content-Type": "application/json", "User-Agent": "n3-audio-tutor/8.0"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=65.0) as resp:
                    raw_body = resp.read().decode("utf-8", errors="replace").strip()
                if not raw_body:
                    continue
                data = json.loads(raw_body)
                cands = data.get("candidates") or []
                if not cands:
                    continue
                parts = ((cands[0].get("content") or {}).get("parts")) or []
                # Skip Gemini 3.x thinking parts cleanly
                raw_txt = "".join(str(p.get("text") or "") for p in parts if not p.get("thought")).strip()
                content = _strip_json_fence(raw_txt)
                if content:
                    json.loads(content)
                    return content
            except Exception as e:
                print(f"[info] Gemini live news generation ({g_model}) skipped: {e}")

    # Note: GitHub Models inference API (models.github.ai) was permanently retired on 2026-07-30
    # and now returns HTTP 200 text/plain "OK". Only invoke configured live LLM keys above.
    return None


def load_cloud_qq_style_exemplars(seed_key: str = "") -> dict:
    """Load real 3,124-episode《锵锵三人行》trio style stats & rotating openings directly in the cloud."""
    corpus_path = os.path.join(BASE_DIR, "qiangqiang_trio_corpus.json")
    if not os.path.exists(corpus_path):
        return {}
    try:
        data = json.load(open(corpus_path, encoding="utf-8"))
        samples = data.get("sample_authentic_trio_openings") or []
        picked = []
        if samples:
            offset = sum(ord(c) for c in str(seed_key)) % len(samples)
            picked = [samples[(offset + i) % len(samples)] for i in range(min(3, len(samples)))]
        return {
            "wentao_opening_stats": data.get("wentao_opening_stats") or {},
            "speaker_turn_char_length": data.get("speaker_turn_char_length") or {},
            "signature_phrases": data.get("signature_phrases") or {},
            "authentic_trio_opening_exemplars": picked,
        }
    except Exception:
        return {}


def bilingual_ramp_guidance(imm_profile: dict) -> str:
    """Four-stage 700-day ear-conditioning director for smooth 10% -> 92% Japanese progression."""
    ja_ratio = float(imm_profile.get("ja_ratio", 0.14))
    ja_pct = int(round(ja_ratio * 100))
    ramp_days = int(imm_profile.get("ramp_days", 700))
    day_num = int(imm_profile.get("day_of_365", 1))
    phase = str(imm_profile.get("phase", "n3_sprint"))
    if ja_ratio < 0.20:
        return (
            f"当前处于 {ramp_days} 天双语计划第 {day_num} 天（阶段：{phase}，目标日语占比约 {max(ja_pct, 14)}%）："
            "保持中文茶桌主骨架，每章在情绪最饱满处自然抛出一句完整日语示范句并用一两句大白话点透，顺手穿插已学高频词。"
        )
    if ja_ratio < 0.44:
        return (
            f"当前处于 {ramp_days} 天双语计划第 {day_num} 天（阶段：{phase}，目标日语占比约 {ja_pct}% · N2 连续日语微对话期）："
            "保持中文深度剖析骨架，但绝不仅仅在中文里散嵌单个词，每章必须安排 1 到 2 段连续 4 到 6 轮不切回中文的纯日语微对话（如引述日本新闻现场、当事人争论或三人用自然东京口语交锋，刻意包含日语动词在句尾的完整长句），说完再自然滑回中文纵深点评。"
        )
    if ja_ratio < 0.72:
        return (
            f"当前处于 {ramp_days} 天双语计划第 {day_num} 天（阶段：{phase}，目标日语占比约 {ja_pct}% · N1 双轨沉浸期）："
            "采用中日双轨交替叙事，约一半以上对话段落直接以自然东京语速连续纯日语推进讨论（每段连续 8 到 12 轮不中断，练透真实语速下的 SOV 句法与委婉语气），中文仅保留给精妙典故类比、冷幽默吐槽与高阶微妙语感点拨。"
        )
    return (
        f"当前处于 {ramp_days} 天双语计划第 {day_num} 天（阶段：{phase}，目标日语占比约 {ja_pct}% · 准母语沙龙期）："
        "全章以自然地道的东京原生日语知识分子圆桌为主体，保留文涛、文道、子东原味节奏与锋利洞察，仅在极少量中式典故处轻点中文。"
    )


def _format_n2_pedagogy_instruction(n2_pedagogy: dict | None, act_role: str = "story") -> str:
    if not isinstance(n2_pedagogy, dict):
        return ""
    new_g = list(n2_pedagogy.get("primary_new_grammar") or [])
    cbs = list(n2_pedagogy.get("spaced_callbacks") or [])
    if not new_g and not cbs:
        return ""
    lines = ["【N2 零基础爬坡与间隔故事回声任务（严格融入故事，严禁课堂感！）】："]
    if new_g:
        g_desc = "；".join(
            f"{g.get('point', '')}（接续：{g.get('connection', '')}；核心感：{g.get('soul_meaning', '')}；双胞胎对比：{g.get('vs_twin', '')}）"
            for g in new_g[:2]
        )
        if act_role == "news":
            lines.append(f"- 本期核心新 N2 语法（首出深教）：{g_desc}。请在本章情绪到位处用约 40 到 60 秒大白话把情绪差异、接续和双胞胎讲透并给出一句完整日语示范。")
        else:
            lines.append(f"- 本期核心新 N2 语法（自然复现）：{g_desc}。请顺着本幕真实人物处境自然复现 1 到 2 次，不再重复长篇讲接续。")
    if cbs:
        cb_desc = "；".join(
            f"{c.get('point', '')}（{c.get('days_ago', 1)}天前学过：{c.get('delivery_rule', '')}）"
            for c in cbs[:3]
        )
        lines.append(f"- 间隔回声老朋友（轻点 3 到 8 秒，绝不打断故事流）：{cb_desc}。")
    return "\n".join(lines) + "\n"


CLOUD_SYNC_CONFIG_PATH = os.path.join(BASE_DIR, "cloud_sync_config.json")


def _load_live_news_ntfy_topic() -> str:
    env_t = (os.environ.get("LIVE_NEWS_NTFY_TOPIC") or "").strip()
    if env_t:
        return env_t
    if os.path.exists(CLOUD_SYNC_CONFIG_PATH):
        try:
            cfg = json.load(open(CLOUD_SYNC_CONFIG_PATH, encoding="utf-8"))
            return str(cfg.get("live_news_ntfy_topic") or "").strip()
        except Exception:
            return ""
    return ""


def encode_ntfy_news_chunks(story: dict, today_str: str, chunk_size: int = 2600) -> list[str]:
    """Compress a validated live-news story into <=3KB ntfy.sh JSON chunks with SHA integrity."""
    import base64
    import gzip
    import hashlib

    raw = json.dumps(story, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    sha12 = hashlib.sha256(raw).hexdigest()[:12]
    b64 = base64.b64encode(gzip.compress(raw, compresslevel=9)).decode("ascii")
    parts = [b64[i : i + chunk_size] for i in range(0, len(b64), chunk_size)] or [""]
    total = len(parts)
    return [
        json.dumps(
            {"v": 1, "date": str(today_str)[:10], "uid": sha12[:8], "sha": sha12, "i": idx, "n": total, "d": ch},
            ensure_ascii=False,
            separators=(",", ":"),
        )
        for idx, ch in enumerate(parts)
    ]


def decode_ntfy_news_chunks(messages: list[str], today_str: str) -> dict | None:
    """Reassemble newest complete SHA-verified chunked live-news story for `today_str`."""
    import base64
    import gzip
    import hashlib

    target_d = str(today_str)[:10]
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
        # Handle both ntfy event wrapper (`{"event":"message","message":"{...}"}`) and raw payload JSON
        if isinstance(obj, dict) and obj.get("event") == "message" and isinstance(obj.get("message"), str):
            try:
                obj = json.loads(obj["message"])
            except Exception:
                continue
        if not isinstance(obj, dict) or obj.get("v") != 1 or str(obj.get("date") or "")[:10] != target_d:
            continue
        uid = str(obj.get("uid") or "").strip()
        sha = str(obj.get("sha") or "").strip()
        idx = int(obj.get("i", -1))
        total = int(obj.get("n", 0))
        chunk = str(obj.get("d") or "")
        if not uid or not sha or total <= 0 or not (0 <= idx < total):
            continue
        if uid not in buckets:
            buckets[uid] = {"n": total, "sha": sha, "parts": {}}
            order.append(uid)
        buckets[uid]["parts"][idx] = chunk

    for uid in reversed(order):
        b = buckets[uid]
        if len(b["parts"]) != b["n"]:
            continue
        try:
            b64 = "".join(b["parts"][i] for i in range(b["n"]))
            raw = gzip.decompress(base64.b64decode(b64.encode("ascii")))
            if hashlib.sha256(raw).hexdigest()[:12] != b["sha"]:
                continue
            story = json.loads(raw.decode("utf-8"))
            if isinstance(story, dict) and isinstance(story.get("turns"), list):
                story["turns"] = _sanitize_generated_turns(story["turns"])
                try:
                    import n2_radio_listening_engine as _n2le
                    if story.get("n2_echo_beats"):
                        story["n2_echo_beats"] = _n2le.sanitize_n2_echo_beats(story.get("n2_echo_beats"))
                    if story.get("n2_quote_anchors"):
                        story["n2_quote_anchors"] = _n2le.sanitize_n2_quote_anchors(story.get("n2_quote_anchors"))
                except Exception:
                    pass
                return story
        except Exception:
            continue
    return None


def fetch_relayed_live_news_from_ntfy(today_str: str, timeout: float = 10.0) -> dict | None:
    """Pull today's pre-authored Gemini live NHK news from private workspace ntfy relay (zero-PII)."""
    topic = _load_live_news_ntfy_topic()
    if not topic:
        return None
    url = f"https://ntfy.sh/{topic}/json?poll=1&since=all"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "N3LiveNewsRelay/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            lines = resp.read().decode("utf-8", errors="replace").splitlines()
    except Exception as e:
        print(f"[info] live news ntfy relay poll skipped: {e}")
        return None
    story = decode_ntfy_news_chunks(lines, today_str)
    if not story:
        return None
    story.setdefault("id", f"live_nhk_news_{today_str}")
    story["tier"] = "live_news"
    story["is_news_slot"] = True
    story["additive_news_opener"] = True
    story["short_tab"] = str(story.get("short_tab") or "今日新闻")[:6]
    ok, reason = diagnose_generated_story(story, require_light_explain=False, min_chars=300, min_turns=5)
    if ok:
        return story
    print(f"[info] Relayed live news failed strict phonetic/depth gate ({reason}); skipping.")
    return None


def maybe_generate_live_news_story(
    today_str: str,
    imm_profile: dict,
    focus_points: list[str],
    companion_titles: list[str],
    dry_test: bool = False,
    n2_pedagogy: dict | None = None,
) -> dict | None:
    cache_path = os.path.join(AUDIO_DIR, f"live_news_{today_str}.json")
    if dry_test:
        if os.environ.get("ALLOW_CACHED_LIVE_NEWS_IN_DRY_TEST") == "1" and os.path.exists(cache_path):
            try:
                cached = json.load(open(cache_path, encoding="utf-8"))
                cached["turns"] = _sanitize_generated_turns(cached.get("turns") or [])
                if validate_generated_story(cached, require_light_explain=False, min_chars=300, min_turns=5):
                    return cached
            except Exception:
                pass
        return None
    if os.path.exists(cache_path):
        try:
            cached = json.load(open(cache_path, encoding="utf-8"))
            cached["turns"] = _sanitize_generated_turns(cached.get("turns") or [])
            if validate_generated_story(cached, require_light_explain=False, min_chars=300, min_turns=5):
                return cached
        except Exception:
            pass

    # Priority 1: Pull freshly Gemini-authored live Japan news from private brain ntfy relay
    relayed = fetch_relayed_live_news_from_ntfy(today_str)
    if relayed:
        os.makedirs(AUDIO_DIR, exist_ok=True)
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(relayed, f, ensure_ascii=False, indent=2)
        print(f"[live-news] Loaded validated daily Japan news via cloud relay: {relayed.get('title')}")
        return relayed

    raw_headlines = fetch_live_nhk_news(max_items=10)
    headlines = rank_headlines_by_editorial_taste(raw_headlines, limit=6)
    if not headlines:
        return None

    night_sig = load_last_night_signals()
    night_missed = (night_sig.get("missed_or_unsure_points") or [])[:4]
    night_vocab = (night_sig.get("missed_vocab_words") or [])[:3]
    night_lookups = (night_sig.get("looked_up_expressions") or [
        x.get("surface") for x in (night_sig.get("top_looked_up_words") or [])[:3] if isinstance(x, dict) and x.get("surface")
    ])[:3]
    combined_targets = []
    for x in night_missed + night_vocab + night_lookups + list(focus_points):
        if x and x not in combined_targets:
            combined_targets.append(x)

    exemplars = load_qq_corpus_exemplars(today_str, count=2)
    try:
        import immersion_vocab_engine as _ive
        vocab_brief = _ive.get_prompt_vocab_brief(today_str=today_str)
    except Exception:
        vocab_brief = {}

    recent_fb = (night_sig.get("recent_radio_feedback") or [])[:5]
    n2_block = _format_n2_pedagogy_instruction(n2_pedagogy, act_role="news")
    ramp_line = bilingual_ramp_guidance(imm_profile)
    sys_prompt = (
        "你是凤凰卫视《锵锵三人行》原班总撰稿（对标《山口百惠武道馆放下白色麦克风》《常盘庄四叠半拉面》的巅峰听感：故事抓人、有人性张力、三人真性情聊天）。\n"
        "三位老友（严格还原真实《锵锵三人行》2005-2017原版说话DNA）：\n"
        "- 窦文涛(W)：俗人真性情、爱自嘲出糗、开场第一轮短平快抛悬念钩子（35到60字，五秒内让嘉宾插话），常蹦出4到15字短反应（『真的假的？』『等会儿』『哪儿啊』），绝不当捧哏报幕员；\n"
        "- 梁文道(D)：港台温厚书卷腔、慢火铺陈画面与来龙去脉，爱自然带出『其实你想想看啊』『某种程度上讲』『说起来挺吊诡的』；\n"
        "- 许子东(X)：冷幽默世情大师、敢随时打断抬杠泼冷水，爱用『不不不，我的问题是』『对不对？』一句点破荒诞与体面背后的算盘。\n"
        "请从今日真实日本新闻里【只挑 1 件最有现实反差与社会肌理的当日日本真新闻（政经/科技/企业治理/地方社会）】像老友刚坐下喝头口茶一样快嘴点破（v52 一期一会节奏：参考约 2 分钟、5–9 轮、420–680 字，但分钟数、字数、轮数都只是软参考而非硬约束，核心硬标准只有一个：快准狠有锋芒、绝不注水，把重头戏留给后面正片）。\n"
        "【听众底线：学过三年日语的内行听众，严禁一切游客科普与入门老梗！】：\n"
        "听众已系统学日语三年、深度游历过日本多地并常看日本电视原版节目。绝对禁止聊任何游客/入门老梗（京都茶泡饭逐客令、京都人夸手表钢琴阴阳怪气、京都公交挤行李/清水寺/岚山/艺伎观光公害、大阪阿姨炫耀砍价/指枪喊砰、敬语内外科普或报联相=菠菜或鞠躬章、平安夜吃肯德基、红白跨年荞麦面一百零八下钟声、忠犬八公基础科普、便利店拉面樱花鞠躬常识）。\n"
        "欢迎深挖真正有历史纵深与权力/产业肌理的非京阪东地方史（如北陆金泽加贺百万石、长崎出岛、北海道东北铁道与过疏、九州冲绳地方史）及日本真实政经、法制、公司治理、土木防灾、医疗免疫、建筑艺术与科技暗流。\n"
        "如果输入里带有 `recent_listener_feedback`（听众近期 30 秒听后反馈），必须认真照办：放大他夸过的方向，彻底避开他点出的毛病，并优先呼应他留言点名想听的话题！\n"
        + n2_block +
        "核心铁律（死守故事感与聊天人味）：\n"
        "1. 【写活人，严禁百科流水账与鸡汤感叹】：绝不报菜名、绝不堆干巴巴的数据年表、绝不喊『血脉偾张』『拼出底色』这类播音腔口号！多用句号和问号，每两三轮最多出现一个感叹号；三人要有互相打趣、轻微拌嘴和人情冷暖的留白。\n"
        "2. 【100% 真实当日日本新闻，严禁编造人物】：只能聊输入里的真实新闻与真实日本社会脉络，绝对不允许虚构任何假朋友、假同事、假邻居故事！\n"
        "3. 【开篇与收束自然衔接】：开篇第一轮 W 直接以『《锵锵三人行》！』短钩子切入今日最热日本新闻，第二轮立即由 X 或 D 调侃接茬；最后两轮由 D/W 自然收束新闻、把话头引向紧接着的本期重头长故事（参考 companion_titles），千万不要说『广告之后见』或『进广告』（本段后不进广告，直接顺入第一幕长故事）。\n"
        "4. 【轻盈自然的日语节奏（数量软参考，绝不急刹车上课！）】：让新闻聊天一气呵成，只在情绪到位处自然抛出一句完整日文表达并一两句大白话点透。\n"
        "5. 【零洋泾浜碎词 · 自然带出高价值词账】：严禁在中文句里像撒胡椒面一样乱塞 `いえ / くるま / じかん / おかね / せかい / くに / みせ` 这类入门小词把句子切碎！只保留真正带日式文化质感的新闻专词。\n"
        f"6. {ramp_line}\n"
        "7. 【语音合成与直称原词铁律】：对白文本中凡出现日文词句，必须 100% 写成纯平假名或纯片假名（前后留空格或中文标点），严禁汉字紧贴假名，严禁夹杂单字中文孤岛，严禁破折号（—/——）与『哈哈』『噗』或考试倒计时；凡地名、街区、地标、欧美/国际人名、品牌、科技与金融术语（如 Saratoga、Berkeley、San Jose、Google、Apple、AI、LED、NISA、PBR、CLT、mRNA、GLP-1、MoMA、Blue Bottle、きっさてん），一律直接写原词英文或日文，严禁生硬中文音译！年份和数量词写中文（如『二零二六年』『百分之三十八』）。\n"
        "输出严格为 JSON：{\"short_tab\": \"今日新闻\", \"title\": \"...\", \"ja_focus\": \"...(此处可正常写日文汉字假名供屏幕显示)\", "
        "\"turns\": [[\"W\", \"...\"], [\"X\", \"...\"], [\"D\", \"...\"], ...]}"
    )
    usr_prompt = json.dumps({
        "today_date": today_str,
        "nhk_live_headlines": headlines,
        "last_night_priority_targets": combined_targets[:4],
        "n2_episode_pedagogy": n2_pedagogy or {},
        "recent_listener_feedback": recent_fb,
        "immersion_vocab_ledger": vocab_brief,
        "later_chapters_for_callbacks": companion_titles[:4],
        "authentic_qqsrx_style_reference": load_cloud_qq_style_exemplars(today_str),
        "authentic_qiangqiang_cadence_examples": exemplars,
    }, ensure_ascii=False, indent=2)

    raw = _call_chat_llm(sys_prompt, usr_prompt)
    if not raw:
        return None
    try:
        parsed = json.loads(raw)
        n2_pids = []
        if isinstance(n2_pedagogy, dict):
            n2_pids = [
                str(x.get("id"))
                for x in (list(n2_pedagogy.get("primary_new_grammar") or []) + list(n2_pedagogy.get("spaced_callbacks") or []))
                if isinstance(x, dict) and x.get("id")
            ][:4]
        story = {
            "id": f"live_nhk_news_{today_str}",
            "tier": "live_news",
            "is_news_slot": True,
            "additive_news_opener": True,
            "short_tab": str(parsed.get("short_tab") or "今日新闻")[:6],
            "tags": ["今日日本时局", "N2新语法首秀" if n2_pids else "真实日本公共记忆", "润物细无声N3"],
            "title": str(parsed.get("title") or "今日日本时局观察"),
            "point_ids": n2_pids or ["N3-G74", "N3-G67"],
            "ja_focus": str(parsed.get("ja_focus") or ""),
            "turns": _sanitize_generated_turns(parsed.get("turns") or []),
        }
        if validate_generated_story(story, require_light_explain=False, min_chars=300, min_turns=5):
            os.makedirs(AUDIO_DIR, exist_ok=True)
            with open(cache_path, "w", encoding="utf-8") as f:
                json.dump(story, f, ensure_ascii=False, indent=2)
            print(f"[live-news] Generated validated NHK current-affairs opener: {story['title']}")
            return story
        print("[info] Generated live news story did not pass strict phonetic/depth gate; using curated Uchi bank.")
    except Exception as e:
        print(f"[info] Failed to parse live news JSON: {e}")
    return None


def maybe_generate_live_world_finale_story(
    today_str: str,
    imm_profile: dict,
    focus_points: list[str],
    companion_titles: list[str],
    dry_test: bool = False,
    n2_pedagogy: dict | None = None,
) -> dict | None:
    """
    Generates the 'World From Japan's Perspective' finale segment (v52 soft ~6-8 min guide, quality first):
    covers non-Japan global news across science, AI, medicine, space, energy, global economy,
    climate, tech & geopolitics through Japanese media/society's eyes, with Vol.6/7 golden storycraft
    (calm N3/N2 points, zero Wikipedia lists, zero N5 clutter) and authentic unfinished fade-out banter.
    """
    if dry_test:
        return None
    cache_path = os.path.join(AUDIO_DIR, f"live_world_finale_{today_str}.json")
    if os.path.exists(cache_path):
        try:
            cached = json.load(open(cache_path, encoding="utf-8"))
            if validate_generated_story(cached, require_light_explain=(imm_profile.get("ja_ratio", 0.14) < 0.45), min_chars=650):
                return cached
        except Exception:
            pass

    raw_world_headlines = fetch_live_world_from_japan_news(max_items=14)
    world_headlines = rank_headlines_by_editorial_taste(raw_world_headlines, limit=10)
    if not world_headlines:
        return None

    night_sig = load_last_night_signals()
    night_missed = (night_sig.get("missed_or_unsure_points") or [])[:4]
    recent_fb = (night_sig.get("recent_radio_feedback") or [])[:5]
    combined_targets = []
    for x in night_missed + list(focus_points):
        if x and x not in combined_targets:
            combined_targets.append(x)

    exemplars = load_qq_corpus_exemplars(f"world:{today_str}", count=2)
    try:
        import immersion_vocab_engine as _ive
        vocab_brief = _ive.get_prompt_vocab_brief(today_str=today_str)
    except Exception:
        vocab_brief = {}

    n2_block = _format_n2_pedagogy_instruction(n2_pedagogy, act_role="world")
    ramp_line = bilingual_ramp_guidance(imm_profile)
    sys_prompt = (
        "你是凤凰卫视《锵锵三人行》原班总撰稿，现在负责节目压轴板块【从日本的角度看世界】（v52 一期一会节奏：参考约 6–8 分钟、12–16 轮，但分钟数、字数、轮数都只是软参考而非硬约束，内容质量与洞察深度是唯一硬标准：绝不为凑分钟注水，讲透精彩处可自然展开）。\n"
        "核心定位：绝对不要锁死在日本本土，也绝对不要局限于文史哲！优先挑选【科学、前沿科技、人工智能、数学物理、国际医学、新能源材料、太空探索、全球财经、气候环境、国际地缘】等非文史哲广谱真新闻！\n"
        "独特视角：只挑一件最有料、最能看出人性与文明反差的世界大事彻底剥洋葱讲透（绝不走马观花报两条流水账！），讲清楚背后的具体人物困境、反转和『日本媒体、学者或普通老百姓为什么跟欧美中国反应完全不同』，听完让人回味无穷！\n"
        "听众底线（学日语三年的内行听众）：严禁游客观光类肤浅话题与入门常识科普；优先吸收 `recent_listener_feedback` 里听众近期反馈的口味偏好与改进建议。\n"
        "编辑品味（知己与拓界并重）：不仅聊热门科技财经，也主动破界去聊生命科学/免疫演化、艺术与建筑史、微观制造供应链、防灾工程与底层制度细节；文风冷静锋利克制有余味，绝不喊口号、绝不灌鸡汤、多用句号少用感叹号。\n"
        "三位老友（严格还原原版说话DNA）：窦文涛(W，真性情好奇、爱自嘲、多4到15字短反应把前沿科学拉回普通人尴尬)、梁文道(D，港台温厚书卷腔、善用『其实你想想看啊』『某种程度上讲』『挺吊诡的』织出好故事)、许子东(X，犀利冷幽默、敢用『不不不，我的问题是』『对不对？』抬杠拆台)。\n"
        + n2_block +
        "硬性铁律：\n"
        "1. 【100% 真实国际/科学新闻，严禁编造人物】：只聊输入里的真实世界/科学/科技/医疗/经济新闻，把具体人物与戏剧性反差讲透。\n"
        "2. 【凤凰卫视原版《锵锵》真实收尾制式·聊天不停自然收束】：开篇第一轮由 W 自然承接前面日本往事把镜头拉出日本看世界（不出现『《锵锵三人行》』开场）；所有日语语法点拨在收尾前讲完，结尾留一段纯中文活络闲聊（参考约 8–10 轮、不含日文假名，方便周日片尾音乐叠入而不盖住日语点拨）！三人完全不搞总结回顾、绝不出现『今天学了什么』『一壶茶喝完』『咱们明天见』，顺着话题幽默细节意犹未尽地收束。\n"
        "3. 【呼吸感黄金文法节奏（数量软参考，参考自然带出 2 个核心语法点，绝不急刹车上课！）】：先让三人把世界大事和各国心态聊出火花，再由 D/X 顺嘴抛出一句地道日文示范并用一两句大白话点透，保持老友茶桌谈笑的丝滑节奏。\n"
        "4. 【零洋泾浜碎词 · 自然带出高价值词账】：严禁把 `いえ / くるま / じかん / せかい / くに / おかね` 这类幼儿园小词撒胡椒面一样切进中文句子！参考 `immersion_vocab_ledger` 的 `priority_to_introduce` 与 `learning_in_progress` 自然提到 1 到 2 个高价值 N3/N2 实词即可。\n"
        f"5. {ramp_line}\n"
        "6. 【语音合成与直称原词铁律】：对白文本中所有日文必须 100% 纯平假名或纯片假名（前后空格或标点隔开），严禁汉字紧贴假名，严禁单字中文孤岛，严禁破折号（—/——）与『哈哈』『噗』或考试倒计时；凡地名、地标、欧美/国际人名、品牌、科技医学与财经原词（如 AI、LED、CLT、NISA、mRNA、GLP-1、Saratoga、Berkeley、Google、Apple、MoMA、きっさてん），一律直接用原词英文或日文，严禁生硬中文音译！年份与数量词写中文（如『百分之三十八』）。\n"
        "输出严格为 JSON：{\"short_tab\": \"日本看世界\", \"title\": \"...\", \"ja_focus\": \"...(此处可正常写日文汉字假名供屏幕显示)\", "
        "\"turns\": [[\"W\", \"...\"], [\"D\", \"...\"], [\"X\", \"...\"], ...]}"
    )
    usr_prompt = json.dumps({
        "japan_reported_world_and_science_headlines": world_headlines,
        "priority_grammar_targets": combined_targets[:6],
        "n2_episode_pedagogy": n2_pedagogy or {},
        "recent_listener_feedback": recent_fb,
        "immersion_vocab_ledger": vocab_brief,
        "earlier_japan_stories_today": companion_titles[:4],
        "authentic_qqsrx_style_reference": load_cloud_qq_style_exemplars(f"world:{today_str}"),
        "authentic_qiangqiang_cadence_examples": exemplars,
    }, ensure_ascii=False, indent=2)

    raw = _call_chat_llm(sys_prompt, usr_prompt)
    if not raw:
        return None
    try:
        parsed = json.loads(raw)
        n2_pids = []
        if isinstance(n2_pedagogy, dict):
            n2_pids = [
                str(x.get("id"))
                for x in (list(n2_pedagogy.get("primary_new_grammar") or []) + list(n2_pedagogy.get("spaced_callbacks") or []))
                if isinstance(x, dict) and x.get("id")
            ][:4]
        story = {
            "id": f"live_world_finale_{today_str}",
            "tier": "world_from_japan",
            "is_world_finale": True,
            "short_tab": str(parsed.get("short_tab") or "日本看世界")[:6],
            "tags": ["日本看世界", "科学科技国际", "N2复现" if n2_pids else "润物细无声N3"],
            "title": str(parsed.get("title") or "从日本看今天的世界科学和国际大事"),
            "point_ids": n2_pids or ["N3-G69", "N3-G65", "N3-G19", "N3-G67", "N3-G71", "N3-G127"],
            "ja_focus": str(parsed.get("ja_focus") or ""),
            "turns": _sanitize_generated_turns(parsed.get("turns") or []),
        }
        if validate_generated_story(story, require_light_explain=(imm_profile.get("ja_ratio", 0.14) < 0.45), min_chars=650):
            os.makedirs(AUDIO_DIR, exist_ok=True)
            with open(cache_path, "w", encoding="utf-8") as f:
                json.dump(story, f, ensure_ascii=False, indent=2)
            print(f"[world-finale] Generated validated Japanese-angle world/science finale: {story['title']}")
            return story
        print("[info] Generated world finale did not pass strict phonetic/depth gate; using curated World-from-Japan finale.")
    except Exception as e:
        print(f"[info] Failed to parse world finale JSON: {e}")
    return None
