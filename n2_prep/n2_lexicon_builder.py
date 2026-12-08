#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Single-source-of-truth JLPT N2 Tap-Word Lexicon & Bilingual Kanji+Kana -> Hiragana Protector.

Fixes two root causes across the entire N2/N3 study system:
1. Tap-to-Lookup Lexicon (`build_n2_tap_lexicon`):
   Auto-populates ALL 190 N2 grammar patterns, their conjugated variants (e.g. に伴って / に伴い,
   に限って / に限り, をめぐって / をめぐる, に基づいて / に基づき, に際して, に当たって,
   ざるを得ない / せざるを得ない, かねない / かねる / かねます, あり得る / あり得ない, etc.),
   ALL N2 quiz choices & answers, ALL 160 N2 vocab cards, and high-frequency N2 example nouns
   into `DATA.words` AND `generate_neural_audio.py` word synthesis so tapping any grammar phrase
   or N2 word highlights the ENTIRE phrase with exact Kana reading, meaning, and native audio.
2. Zero-Mandarin-Leakage Bilingual TTS (`normalize_bilingual_ja_to_kana`):
   Converts EVERY Japanese Kanji+Kana phrase inside Chinese explanations (`why_line` / `form_line`
   / `N2L` listening explanations) into atomic pure Hiragana BEFORE `JA_SPAN_RE` splits turns,
   so `en-US-BrianMultilingualNeural` NEVER splits Japanese Kanji into Mandarin (no more
   "に・bàn(伴)・って" or "ざるを・dé(得)・ない"!).
"""
from __future__ import annotations

import os
import re
import sys
from typing import Any

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

try:
    import pykakasi as _pykakasi
    _KKS = _pykakasi.kakasi()
except Exception:
    _KKS = None

_HAS_KANJI_RE = re.compile(r"[\u4e00-\u9fff]")
_HAS_KANA_RE = re.compile(r"[\u3040-\u30ff]")
_HAS_JP_PUNCT_OR_KANA = re.compile(r"[\u3040-\u30ffー]")

# Exact Hiragana overrides for tricky Kanji+Kana grammar points & verbs where pykakasi may guess wrong
# or when pykakasi is absent. Every key here MUST contain at least one Hiragana/Katakana char so it
# can NEVER collide with Mandarin Chinese!
JA_EXACT_KANJI_KANA_READINGS: dict[str, str] = {
    # Core N2 grammar families (Days 1..90)
    "に伴って": "にともなって",
    "に伴い": "にともない",
    "に伴う": "にともなう",
    "に基づいて": "にもとづいて",
    "に基づき": "にもとづき",
    "に基づく": "にもとづく",
    "に基づいた": "にもとづいた",
    "基づき": "もとづき",
    "基づく": "もとづく",
    "基づいた": "もとづいた",
    "お会いしましょう": "おあいしましょう",
    "ざるを得ない": "ざるをえない",
    "せざるを得ない": "せざるをえない",
    "しざるを得ない": "しざるをえない",
    "恐れがある": "おそれがある",
    "おそれがある": "おそれがある",
    "を中心に": "をちゅうしんに",
    "を中心にして": "をちゅうしんにして",
    "を中心とした": "をちゅうしんとした",
    "を中心として": "をちゅうしんとして",
    "をめぐって": "をめぐって",
    "をめぐる": "をめぐる",
    "限りは": "かぎりは",
    "限りでは": "かぎりでは",
    "限り": "かぎり",
    "に限らず": "にかぎらず",
    "に限って": "にかぎって",
    "に限り": "にかぎり",
    "を除いて": "をのぞいて",
    "を除き": "をのぞき",
    "を除けば": "をのぞけば",
    "を問わず": "をとわず",
    "抜きで": "ぬきで",
    "抜きに": "ぬきに",
    "抜きにして": "ぬきにして",
    "を抜きにしては": "をぬきにしては",
    "を抜きにして": "をぬきにして",
    "を抜きに": "をぬきに",
    "抜きには": "ぬきには",
    "に際して": "にさいして",
    "に際し": "にさいし",
    "に当たって": "にあたって",
    "に当たり": "にあたり",
    "を契機に": "をけいきに",
    "を契機にして": "をけいきにして",
    "を契機として": "をけいきとして",
    "一方だ": "いっぽうだ",
    "一方で": "いっぽうで",
    "一方では": "いっぽうでは",
    "次第だ": "しだいだ",
    "次第で": "しだいで",
    "次第では": "しだいでは",
    "気味だ": "ぎみだ",
    "気味で": "ぎみで",
    "気味に": "ぎみに",
    "あり得る": "ありうる",
    "あり得ない": "ありえない",
    "起こり得る": "おこりうる",
    "起こり得ない": "おこりえない",
    "起こす": "おこす",
    "失う": "うしなう",
    "許し": "ゆるし",
    "許す": "ゆるす",
    "得る": "うる",
    "得ない": "えない",
    "に応じて": "におうじて",
    "に応じ": "におうじ",
    "に応じた": "におうじた",
    "に応えて": "にこたえて",
    "に応え": "にこたえ",
    "に応える": "にこたえる",
    "に対して": "にたいして",
    "に対する": "にたいする",
    "のに対して": "のにたいして",
    "に関して": "にかんして",
    "に関し": "にかんし",
    "に関する": "にかんする",
    "上で": "うえで",
    "上では": "うえでは",
    "上の": "うえの",
    "上に": "うえに",
    "以上は": "いじょうは",
    "た上で": "たうえで",
    "た途端に": "たとたんに",
    "た途端": "たとたん",
    "途端に": "とたんに",
    "かと思うと": "かとおもうと",
    "かと思ったら": "かとおもったら",
    "切る": "きる",
    "切れる": "きれる",
    "切れない": "きれない",
    "抜く": "ぬく",
    "末に": "すえに",
    "の末に": "のすえに",
    "の末": "のすえ",
    "に加えて": "にくわえて",
    "に加え": "にくわえ",
    "を通して": "をとおして",
    "を通じて": "をつうじて",
    "から見ると": "からみると",
    "から見れば": "からみれば",
    "から見て": "からみて",
    "に沿って": "にそって",
    "に沿い": "にそい",
    "に沿った": "にそった",
    "に反して": "にはんして",
    "に反し": "にはんし",
    "に反する": "にはんする",
    "に反比例して": "にはんぴれいして",
    "とは裏腹に": "とはうらはらに",
    "に比べて": "にくらべて",
    "に比べ": "にくらべ",
    "に比べれば": "にくらべれば",
    "に準じて": "にじゅんじて",
    "に相違ない": "にそういない",
    "に至るまで": "にいたるまで",
    "に越したことはない": "にこしたことはない",
    "に違いない": "にちがいない",
    "に決まっている": "にきまっている",
    "に過ぎない": "にすぎない",
    "にかかわる": "にかかわる",
    "に関わらず": "にかかわらず",
    "とは関係なく": "とはかんけいなく",
    "を皮切りに": "をかわきりに",
    "を皮切りにして": "をかわきりにして",
    "際に": "さいに",
    "折に": "おりに",
    "折には": "おりには",
    "中につき": "ちゅうにつき",
    "をもって": "をもって",
    "のも無理はない": "のもむりはない",
    "どころの騒ぎではない": "どころのさわぎではない",
    "方がましだ": "ほうがましだ",
    "より仕方がない": "よりしかたがない",
    "お送りしております": "おおくりしております",
    # High-frequency N2 explanation verbs/phrases with Kanji+Kana
    "投げ出す": "なげだす",
    "閉め": "しめ",
    "起こし": "おこし",
    "招く": "まねく",
    "招き": "まねき",
    "応じる": "おうじる",
    "応じ": "おうじ",
    "進む": "すすむ",
    "老朽化が進む": "ろうきゅうかがすすむ",
    "修繕費が膨らむ": "しゅうぜんひがふくらむ",
    "力の続く限り": "ちからのつづくかぎり",
    "許しがたい": "ゆるしがたい",
    "気がかりでならない": "きがかりでならない",
    "気がかりだ": "きがかりだ",
    "吹き出す": "ふきだす",
    "遅れ気味": "おくれぎみ",
    "遅れる": "おくれる",
    "太り気味": "ふとりぎみ",
    "疲れ気味": "つかれぎみ",
    "風邪気味": "かぜぎみ",
    "沈みがち": "しずみがち",
    "沈む": "しずむ",
    "沈み": "しずみ",
    "沈みます": "しずみます",
    "忘れがち": "わすれがち",
    "遅れがち": "おくれがち",
    "曇りがち": "くもりがち",
    "病気がち": "びょうきがち",
    "信じる": "しんじる",
    "寂しい": "さびしい",
    "寂しげ": "さびしげ",
    "怪しげ": "あやしげ",
    "言いたげ": "いいたげ",
    "自信ありげ": "じしんありげ",
    "楽しみだ": "たのしみだ",
    "作り直す": "つくりなおす",
    "教える": "おしえる",
    "やり切る": "やりきる",
    "やり切りたい": "やりきりたい",
    "やり抜く": "やりぬく",
    "考え抜く": "かんがえぬく",
    "走り抜く": "はしりぬく",
    "読み切る": "よみきる",
    "言い切る": "いいきる",
    "疲れ切る": "つかれきる",
    "割り切る": "わりきる",
    "数え切れない": "かぞえきれない",
    "お引き受けかねます": "おひきうけかねます",
    "引き受けかねます": "ひきうけかねます",
    "ご要望に応じかねます": "ごようぼうにおうじかねます",
    "お答えしかねます": "おこたえしかねます",
    "お世辞抜きで": "おせじぬきで",
    "わさび抜きで": "わさびぬきで",
    "協力抜きには進まない": "きょうりょくぬきにはすすまない",
    "入りようがない": "はいりようがない",
    "言いようがない": "いいようがない",
    "防ぎようがない": "ふさぎようがない",
    "連絡のしようがない": "れんらくのしようがない",
    "分かり次第": "わかりしだい",
    "分かってい": "わかってい",
    "分析した限りでは": "ぶんせきしたかぎりでは",
    "調べた": "しらべた",
    "聞いた": "きいた",
    "見た": "みた",
    "申し込んだ以上は": "もうしこんだいじょうは",
    "克服され": "こくふくされ",
    "鳴った途端": "なったとたん",
    "どっと疲れが出た": "どっとつかれがでた",
    "思うがまま": "おもうがまま",
    "思うあまり": "おもうあまり",
    "思いつつも": "おもいつつも",
    "知りつつも": "しりつつも",
    "体に悪いと知りつつも": "からだにわるいとしりつつも",
    "良いにつけ悪いにつけ": "よいにつけわるいにつけ",
    "見るにつけ": "みるにつけ",
    "日本国内のみならず": "にほんこくないのみならず",
    "国内のみならず海外でも": "こくないのみならずかいがいでも",
    "昼夜や曜日にかかわりなく": "ちゅうややようびにかかわりなく",
    "二十四時間いつでも": "にじゅうよじかんいつでも",
    "地元の人々": "じもとのひとびと",
    "観光客にも": "かんこうきゃくにも",
    "十分に": "じゅうぶんに",
    "着実に": "ちゃくじつに",
    "仮に": "かりに",
    "以外に": "いがいに",
    "食べる": "たべる",
    "入り": "はいり",
    "立ちっぱなし": "たちっぱなし",
    "出しっぱなし": "だしっぱなし",
    "汗まみれ": "あせまみれ",
    "血まみれ": "ちまみれ",
    "借金まみれ": "しゃっきんまみれ",
    "笑顔だらけ": "えがおだらけ",
    "黒ずくめ": "くろずくめ",
    "散歩がてら": "さんぽがてら",
    "二人っきり": "ふたりっきり",
    "会ったきり": "あったきり",
    "出たきり戻らない": "でたきりもどらない",
    "休ませていただく": "やすませていただく",
    "説明させていただく": "せつめいさせていただく",
    "命にかかわる": "いのちにかかわる",
    "信用にかかわる": "しんようにかかわる",
    "三日間にわたって": "みっかかんにわたって",
    "十年にわたり": "じゅうねんにわたり",
    "一年を通じて": "いちねんをつうじて",
    "昨夜から今朝にかけて": "さくやからけさにかけて",
    "本日をもって": "ほんじつをもって",
    "改装中につき休業": "かいそうちゅうにつききゅうぎょう",
    "帰国の折には": "きこくのおりには",
    "お立ち寄りの折には": "おたちよりのおりには",
    "狭いながらも楽しい": "せまいながらもたのしい",
    "二度と行くものか": "にどといくものか",
    "黙ってはいられない": "だまってはいられない",
    "名前すら知らない": "なまえすらしらない",
    "挨拶すらできない": "あいさつすらできない",
    "行きさえすれば": "いきさえすれば",
    "読みさえすれば": "よみさえすれば",
    "人によって違う": "ひとによってちがう",
    "若さゆえの過ち": "わかさゆえのあやまち",
    "驚くにあたらない": "おどろくにあたらない",
    "驚くのももっともだ": "おどろくのももっともだ",
    "怒るのも無理はない": "おこるのもむりはない",
    "嬉しいやら悲しいやら": "うれしいやらかなしいやら",
    "高いことは高いが": "たかいことはたかいが",
    "戻れるものなら戻りたい": "もどれるものならもどりたい",
    "記念日にふさわしい": "きねんびにふさわしい",
    "誰でも": "だれでも",
    "相談した": "そうだんした",
    "確かめた": "たしかめた",
    "確認した": "かくにんした",
    # N2L listening studio explanation phrases
    "採算が取れなくて": "さいさんがとれなくて",
    "乗り切れた": "のりきれた",
    "立ち上がる": "たちあがる",
    "思い切る": "おもいきる",
    "見送る": "みおくる",
    "黒字へ転じる": "くろじへてんじる",
    "目先の": "めさきの",
    "見落とす": "みおとす",
    "裏目に出る": "うらめにでる",
    "数より質": "かずよりしつ",
    "楽しそうだね": "たのしそうだね",
    "決まりになっている": "きまりになっている",
    "必要はありません": "ひつようはありません",
    "四時から移動しちゃう": "よじからいどうしちゃう",
    "私の方でやっておく": "わたしのほうでやっておく",
    "今は": "いまは",
    "先に": "さきに",
    "大切なのは": "たいせつなのは",
    "止まらず": "とまらず",
}

# High-frequency N2 example sentence words so tapping ANY content word on N2 cards (especially Days 1..30) works cleanly!
N2_SENTENCE_CORE_WORDS: dict[str, dict[str, str]] = {
    "高齢化": {"head": "高齢化", "kana": "こうれいか", "pos": "名詞", "zh": "老龄化"},
    "医療": {"head": "医療", "kana": "いりょう", "pos": "名詞", "zh": "医疗"},
    "医療費": {"head": "医療費", "kana": "いりょうひ", "pos": "名詞", "zh": "医疗费"},
    "介護": {"head": "介護", "kana": "かいご", "pos": "名詞", "zh": "照护、看护、介护"},
    "社会保障費": {"head": "社会保障費", "kana": "しゃかいほしょうひ", "pos": "名詞", "zh": "社会保障费"},
    "年々": {"head": "年々", "kana": "ねんねん", "pos": "副詞", "zh": "逐年、一年比一年"},
    "増えている": {"head": "増える", "kana": "ふえている", "pos": "動詞", "zh": "正在增加"},
    "増える": {"head": "増える", "kana": "ふえる", "pos": "動詞", "zh": "增加"},
    "負担": {"head": "負担", "kana": "ふたん", "pos": "名詞", "zh": "负担"},
    "赤字": {"head": "赤字", "kana": "あかじ", "pos": "名詞", "zh": "亏损、赤字"},
    "不採算店": {"head": "不採算店", "kana": "ふさいさんてん", "pos": "名詞", "zh": "不盈利门店、亏损店"},
    "不採算": {"head": "不採算", "kana": "ふさいさん", "pos": "名詞", "zh": "不划算、亏损"},
    "閉めざるを得ない": {"head": "閉めざるを得ない", "kana": "しめざるをえない", "pos": "N2语法", "zh": "不得不关店"},
    "投げ出す": {"head": "投げ出す", "kana": "なげだす", "pos": "動詞", "zh": "半途而废、撂挑子"},
    "恩師": {"head": "恩師", "kana": "おんし", "pos": "名詞", "zh": "恩师"},
    "老朽化": {"head": "老朽化", "kana": "ろうきゅうか", "pos": "名詞", "zh": "老化、陈旧破损"},
    "維持管理": {"head": "維持管理", "kana": "いじかんり", "pos": "名詞", "zh": "维护管理"},
    "修繕費": {"head": "修繕費", "kana": "しゅうぜんひ", "pos": "名詞", "zh": "修缮费、维修费"},
    "膨らむ": {"head": "膨らむ", "kana": "ふくらむ", "pos": "動詞", "zh": "膨胀、暴增"},
    "油断": {"head": "油断", "kana": "ゆだん", "pos": "名詞", "zh": "大意、疏忽"},
    "一存": {"head": "一存", "kana": "いちぞん", "pos": "名詞", "zh": "个人独断、单方面决定"},
    "誠実": {"head": "誠実", "kana": "せいじつ", "pos": "ナ形容詞", "zh": "诚实、真诚"},
    "調査結果": {"head": "調査結果", "kana": "ちょうさけっか", "pos": "名詞", "zh": "调查结果"},
    "方針": {"head": "方針", "kana": "ほうしん", "pos": "名詞", "zh": "方针、策略"},
    "実在": {"head": "実在", "kana": "じつざい", "pos": "名詞", "zh": "真实存在"},
    "再評価": {"head": "再評価", "kana": "さいひょうか", "pos": "名詞", "zh": "重新评价"},
    "消費税": {"head": "消費税", "kana": "しょうひぜい", "pos": "名詞", "zh": "消费税"},
    "引き下げ": {"head": "引き下げ", "kana": "ひきさげ", "pos": "名詞", "zh": "下调、降低"},
    "与野党": {"head": "与野党", "kana": "よやとう", "pos": "名詞", "zh": "执政党与在野党"},
    "議論": {"head": "議論", "kana": "ぎろん", "pos": "名詞", "zh": "争论、讨论"},
    "中南米": {"head": "中南米", "kana": "ちゅうなんべい", "pos": "名詞", "zh": "拉丁美洲、中南美"},
    "年末年始": {"head": "年末年始", "kana": "ねんまつねんし", "pos": "名詞", "zh": "年末年初"},
    "有無": {"head": "有無", "kana": "うむ", "pos": "名詞", "zh": "有无"},
    "お世辞": {"head": "お世辞", "kana": "おせじ", "pos": "名詞", "zh": "客套话、恭维话"},
    "新店舗": {"head": "新店舗", "kana": "しんてんぽ", "pos": "名詞", "zh": "新门店"},
    "開業": {"head": "開業", "kana": "かいぎょう", "pos": "名詞", "zh": "开业"},
    "商店街": {"head": "商店街", "kana": "しょうてんがい", "pos": "名詞", "zh": "商店街"},
    "役割": {"head": "役割", "kana": "やくわり", "pos": "名詞", "zh": "职责、角色"},
    "明確": {"head": "明確", "kana": "めいかく", "pos": "ナ形容詞", "zh": "明确"},
    "不祥事": {"head": "不祥事", "kana": "ふしょうじ", "pos": "名詞", "zh": "丑闻、不光彩事件"},
    "管理体制": {"head": "管理体制", "kana": "かんりたいせい", "pos": "名詞", "zh": "管理体制"},
    "抜本的": {"head": "抜本的", "kana": "ばっぽんてき", "pos": "ナ形容詞", "zh": "根本性的、彻底的"},
    "空き家": {"head": "空き家", "kana": "あきや", "pos": "名詞", "zh": "空屋、闲置房屋"},
    "深刻化": {"head": "深刻化", "kana": "しんこくか", "pos": "名詞", "zh": "严峻化、恶化"},
    "日程": {"head": "日程", "kana": "にってい", "pos": "名詞", "zh": "日程"},
    "誤解": {"head": "誤解", "kana": "ごかい", "pos": "名詞", "zh": "误解"},
    "招く": {"head": "招く", "kana": "まねく", "pos": "動詞", "zh": "招致、引起；邀请"},
    "夜更かし": {"head": "夜更かし", "kana": "よふかし", "pos": "名詞", "zh": "熬夜"},
    "文句": {"head": "文句", "kana": "もんく", "pos": "名詞", "zh": "牢骚、抱怨"},
    "賛成": {"head": "賛成", "kana": "さんせい", "pos": "名詞", "zh": "赞成"},
    "反対": {"head": "反対", "kana": "はんたい", "pos": "名詞", "zh": "反对"},
    "締め切り": {"head": "締め切り", "kana": "しめきり", "pos": "名詞", "zh": "截止日期"},
    "名場面": {"head": "名場面", "kana": "めいばめん", "pos": "名詞", "zh": "名场面"},
    "不公平": {"head": "不公平", "kana": "ふこうへい", "pos": "ナ形容詞", "zh": "不公平"},
    "長持ち": {"head": "長持ち", "kana": "ながもち", "pos": "名詞", "zh": "耐用、持久"},
    "体力": {"head": "体力", "kana": "たいりょく", "pos": "名詞", "zh": "体力"},
    "調整": {"head": "調整", "kana": "ちょうせい", "pos": "名詞", "zh": "调整"},
    "要望": {"head": "要望", "kana": "ようぼう", "pos": "名詞", "zh": "诉求、要求"},
    "営業時間": {"head": "営業時間", "kana": "えいぎょうじかん", "pos": "名詞", "zh": "营业时间"},
    "社交的": {"head": "社交的", "kana": "しゃこうてき", "pos": "ナ形容詞", "zh": "爱社交的"},
    "専門家": {"head": "専門家", "kana": "せんもんか", "pos": "名詞", "zh": "专家"},
    "引き受け": {"head": "引き受ける", "kana": "ひきうけ", "pos": "動詞", "zh": "承接、接下"},
    "引き受ける": {"head": "引き受ける", "kana": "ひきうける", "pos": "動詞", "zh": "承接、承担"},
    "伴って": {"head": "伴う", "kana": "ともなって", "pos": "動詞", "zh": "伴随着"},
    "伴い": {"head": "伴う", "kana": "ともない", "pos": "動詞", "zh": "伴随着（书面中顿）"},
    "限って": {"head": "限る", "kana": "かぎって", "pos": "動詞", "zh": "偏偏；仅限"},
    "めぐって": {"head": "めぐる", "kana": "めぐって", "pos": "動詞", "zh": "围绕（争议/焦点）"},
}

# Single Kanji or ultra-generic fragments that must NEVER be auto-injected as standalone tap tokens
_UNSAFE_GRAMMAR_TOKENS = {
    "上", "末", "際", "折", "中", "方", "前", "後", "内", "外", "気", "得", "切", "抜",
    "もの", "こと", "わけ", "はず", "まま", "ため", "だけ", "しか", "ほど", "くらい",
    "など", "とか", "より", "まで", "から", "ので", "のに", "けど", "でも", "って",
}


def _to_hiragana_exact(surface: str) -> str:
    s = str(surface or "").strip()
    if not s:
        return ""
    if s in JA_EXACT_KANJI_KANA_READINGS:
        return JA_EXACT_KANJI_KANA_READINGS[s]
    if not _HAS_KANJI_RE.search(s):
        return s
    # Longest-first partial replacement using exact map first
    out = s
    for k in sorted(JA_EXACT_KANJI_KANA_READINGS.keys(), key=len, reverse=True):
        if k in out:
            out = out.replace(k, JA_EXACT_KANJI_KANA_READINGS[k])
    if not _HAS_KANJI_RE.search(out):
        return out
    if _KKS is not None:
        parts = []
        for item in _KKS.convert(out):
            orig = item.get("orig", "")
            if _HAS_KANJI_RE.search(orig):
                parts.append(item.get("hira") or orig)
            else:
                parts.append(orig)
        return "".join(parts)
    return out


def _extract_clean_grammar_surfaces(point_str: str) -> list[str]:
    """Extract clean Japanese surface forms from a syllabus point like '〜に伴って / 〜に伴い'."""
    out: list[str] = []
    # Strip trailing Chinese commentary parens like （本来・感慨・回忆） or （N2深化）
    cleaned_pt = re.sub(r"（[^）]*[\u4e00-\u9fffA-Za-z][^）]*）", lambda m: "" if (not _HAS_KANA_RE.search(m.group(0)) or re.search(r"[N0-9]|深化|总决算|本来|感慨|回忆|原因|反差|程度|举例|复合|公文|书面|限定|收束|指示|辨析|对比|口语", m.group(0))) else m.group(0), str(point_str or ""))
    for raw_part in re.split(r"\s*[/／]\s*", cleaned_pt):
        p = raw_part.replace("〜", "").replace("～", "").strip()
        # Strip trailing spaces + annotations
        p = re.sub(r"\s+.*$", "", p).strip()
        if not p:
            continue
        # Reject tokens containing Latin letters or Chinese-only commentary punctuation
        if re.search(r"[A-Za-z0-9=＝：:・]", p):
            continue
        # Expand optional Japanese parens like をもとに（して） -> をもとに, をもとにして
        cands = []
        if "（" in p and "）" in p:
            c1 = re.sub(r"（[^）]*）", "", p).strip()
            c2 = re.sub(r"[（）]", "", p).strip()
            cands.extend([c1, c2])
        else:
            cands.append(p)
        for c in cands:
            c = c.strip("・、。 ")
            if not c or len(c) < 2:
                continue
            if c in _UNSAFE_GRAMMAR_TOKENS:
                continue
            if not _HAS_KANA_RE.search(c):
                # Pure kanji grammar point: only allow safe >=2 char kanji nouns like 次第, 気味, 反面
                if len(c) < 2 or c not in ("次第", "気味", "反面", "以上"):
                    continue
            if c not in out:
                out.append(c)
    return out


_CACHED_N2_LEXICON: dict[str, dict[str, Any]] | None = None


def build_n2_tap_lexicon() -> dict[str, dict[str, Any]]:
    """
    Build unified N2 tap-word dictionary (190 N2 grammar patterns + variants + all N2 quiz
    answers/choices + 160 N2 vocab cards + core N2 sentence words).
    """
    global _CACHED_N2_LEXICON
    if _CACHED_N2_LEXICON is not None:
        return {k: dict(v) for k, v in _CACHED_N2_LEXICON.items()}

    lex: dict[str, dict[str, Any]] = {}

    # 1) Core N2 sentence words
    for surf, info in N2_SENTENCE_CORE_WORDS.items():
        e = dict(info)
        e["n2"] = 1
        lex[surf] = e

    # 2) All 190 N2 Grammar Syllabus patterns & variants
    try:
        from n2_grammar_syllabus import N2_GRAMMAR_SYLLABUS
        for g in N2_GRAMMAR_SYLLABUS:
            pt = str(g.get("point") or "")
            fam = str(g.get("family") or "语法")
            soul = str(g.get("soul_meaning") or "").replace("——", "：").replace("—", "：").strip()
            conn = str(g.get("connection") or "").replace("——", "：").replace("—", "：").strip()
            twin = str(g.get("vs_twin") or "").replace("——", "：").replace("—", "：").strip()
            syl_kana = str(g.get("kana") or "").strip()
            tip_parts = []
            if conn:
                tip_parts.append(f"接续：{conn}")
            if twin:
                tip_parts.append(twin)
            tip_str = "。".join(tip_parts)
            surfs = _extract_clean_grammar_surfaces(pt)
            for idx_s, surf in enumerate(surfs):
                # Prefer exact override -> pykakasi exact -> syllabus kana (only if pure kana & matches first form)
                if surf in JA_EXACT_KANJI_KANA_READINGS:
                    kana = JA_EXACT_KANJI_KANA_READINGS[surf]
                elif not _HAS_KANJI_RE.search(surf):
                    kana = surf
                elif idx_s == 0 and syl_kana and re.fullmatch(r"[\u3040-\u30ffー]+", syl_kana):
                    kana = syl_kana
                else:
                    kana = _to_hiragana_exact(surf)
                if surf not in lex:
                    lex[surf] = {
                        "head": surf,
                        "kana": kana,
                        "pos": f"N2语法 · {fam}",
                        "zh": soul,
                        "tip": tip_str,
                        "n2": 1,
                    }
    except Exception:
        pass

    # 3) Every single answer and choice across all 294 N2 quiz cards
    try:
        from n2_curriculum_engine import build_n2_question_bank, build_n2_vocab_cards
        qbank = build_n2_question_bank()
        # Index syllabus metadata by normalized form so choices inherit rich meaning/tip
        for pt_obj in qbank:
            fam = str(pt_obj.get("family") or "语法")
            g_soul = str(pt_obj.get("primary", {}).get("why_line") or "").strip()
            g_form = str(pt_obj.get("primary", {}).get("form_line") or "").strip()
            for card in [pt_obj["primary"]] + list(pt_obj.get("variants") or []):
                ans = str(card.get("answer") or "").strip()
                if ans and len(ans) >= 2 and ans not in lex and ans not in _UNSAFE_GRAMMAR_TOKENS and not re.search(r"[/／A-Za-z0-9]", ans):
                    kana = _to_hiragana_exact(ans)
                    lex[ans] = {
                        "head": ans,
                        "kana": kana,
                        "pos": f"N2语法 · {fam}",
                        "zh": str(card.get("why_line") or g_soul).replace("——", "：").replace("—", "：")[:72],
                        "tip": str(card.get("form_line") or g_form).replace("——", "：").replace("—", "："),
                        "n2": 1,
                    }
                for ch in (card.get("choices") or []):
                    chs = str(ch or "").strip()
                    if not chs or len(chs) < 2 or chs in lex or chs in _UNSAFE_GRAMMAR_TOKENS:
                        continue
                    if re.search(r"[/／A-Za-z0-9（）()]", chs):
                        continue
                    # Try to inherit meaning from a matching grammar entry already in lex
                    matched_info = None
                    for existing_k, existing_v in lex.items():
                        if existing_k in chs and len(existing_k) >= 3:
                            matched_info = existing_v
                            break
                    kana = _to_hiragana_exact(chs)
                    lex[chs] = {
                        "head": chs,
                        "kana": kana,
                        "pos": matched_info.get("pos", "N2语法") if matched_info else "N2语法",
                        "zh": matched_info.get("zh", "N2高频语法表达") if matched_info else "N2高频语法表达",
                        "tip": matched_info.get("tip", "") if matched_info else "",
                        "n2": 1,
                    }

        # 4) All 160 N2 Vocab Cards
        for vw, vspec in build_n2_vocab_cards().items():
            if not vw or vw in lex:
                continue
            kana = str(vspec.get("kana") or _to_hiragana_exact(vw)).strip()
            lex[vw] = {
                "head": vw,
                "kana": kana,
                "pos": str(vspec.get("pos") or "N2词汇"),
                "zh": str(vspec.get("zh") or "").replace("——", "：").replace("—", "："),
                "tip": str(vspec.get("chunk_zh") or vspec.get("note") or "").replace("——", "：").replace("—", "："),
                "n2": 1,
            }
    except Exception:
        pass

    _CACHED_N2_LEXICON = lex
    return {k: dict(v) for k, v in lex.items()}


# Chinese connectors/grammar terms that may sit adjacent to Japanese kana in explanations
# and MUST NEVER be absorbed into a Japanese Kanji+Kana span!
_ZH_BOUNDARY_CHARS = set(
    "的一是在不了有和人这中大为上个国我以要他时来用们生到作地于出就分对成会可主发年动同工也能下过子说产种面而方后多定行学法所民得经十三之进着等部度家电力里如水化高自二理起小物现实加量都两体制机当使点从业本去把性好应开它合还因由其些然前外天政四日那社义事平形相全表间样与关各重新线内数正心反你明看原又么利比或但质气第向道命此变条只没结解问意建月公无系军很情者最立代想已通并提直题党程展五果料象员革位入常文总次品式活设及管特件长求老头基资边流路级少图山统接知较将组见计别她手角期根论运农指几九区强放决西被干做必战先回则任取据处队南给色光门即保治北造百规热领七海口东导器压志世金增争济阶油思术极交受联什认六共权收证改清己美再采转更单风切打白教速花带安场身车例真务具万每目至达走积示议声报斗完类八离华名确才科张信马节话米整空元况今集温传土许步群广石记需段研界拉林律叫且究观越织装影算低持音众书布复容儿须际商非验连断深难近矿千周委素技备半办青省列习响约支般史感劳便团往酸历市克何除消构府称太准精值号率族维划选标写存候毛亲快效斯院查江型眼王按格养易置派层片始却专状育厂京识适属圆包火住调满县局照参红细引听该铁价严"
)
# Narrower strict set of Chinese words/chars that commonly touch Kana in explanations (verbs/particles/labels)
_ZH_GLUE_WORDS_BEFORE_KANA = (
    "动词否定形去掉", "动词礼貌形词干", "动词原形", "动词过去形", "动词辞书形",
    "去掉", "变成", "写成", "读作", "叫作", "表示", "强调", "对比", "或者", "等于",
    "前面", "后面", "直接", "必须", "严禁", "常配", "多配", "多接", "只接", "不接", "后接", "前接", "紧接", "连成", "说成", "漏掉", "多加", "无需", "没有", "不是", "就是", "还是", "以及", "并且",
    "用", "接", "变", "写", "加", "去", "和", "与", "或", "是", "的", "把", "在", "对", "从", "表", "常", "多", "配", "只", "不", "没", "无", "前", "后", "比", "更", "如", "连", "成", "说", "读", "考", "偏", "最", "须", "必", "带", "含", "看", "称", "叫", "指", "像", "把", "将", "给", "向", "把", "之", "即",
)
_ZH_GLUE_WORDS_AFTER_KANA = (
    "形去掉", "形词干", "形去", "形", "词干", "形容词", "动词", "名词",
    "去掉", "变成", "写成", "读作", "叫作", "表示", "强调", "对比", "或者", "等于",
    "偏书面", "常用于", "更强调", "是明确", "首项", "没有", "与", "和", "或", "是", "的", "表", "带", "指", "接", "变", "写", "加", "去", "为", "成", "则", "就", "才", "都", "也", "却", "而", "但", "只", "不", "没", "必", "须", "多", "常", "更", "最", "前", "后", "中", "里", "上", "下", "时", "处", "义", "感", "两", "三", "四", "一",
)

# Pre-sorted exact Kanji+Kana keys (length descending)
_EXACT_KK_KEYS: list[str] | None = None
_EXACT_KK_MAP: dict[str, str] | None = None


def _get_exact_kk_table() -> tuple[list[str], dict[str, str]]:
    global _EXACT_KK_KEYS, _EXACT_KK_MAP
    if _EXACT_KK_KEYS is not None and _EXACT_KK_MAP is not None:
        return _EXACT_KK_KEYS, _EXACT_KK_MAP
    table: dict[str, str] = {}
    # Start with curated overrides (highest priority)
    for k, v in JA_EXACT_KANJI_KANA_READINGS.items():
        if _HAS_KANJI_RE.search(k) and _HAS_KANA_RE.search(k):
            table[k] = v
    # Add all Kanji+Kana entries from N2 tap lexicon
    for surf, info in build_n2_tap_lexicon().items():
        if surf not in table and _HAS_KANJI_RE.search(surf) and _HAS_KANA_RE.search(surf):
            kana = str(info.get("kana") or "").strip()
            if kana and not _HAS_KANJI_RE.search(kana):
                table[surf] = re.split(r"[／/・、\s]", kana)[0].strip()
    keys = sorted(table.keys(), key=len, reverse=True)
    _EXACT_KK_KEYS = keys
    _EXACT_KK_MAP = table
    return keys, table


def clean_n2_spoken_zh(raw_s: str) -> str:
    """
    Convert N2 grammar formula shorthand into smooth natural spoken Chinese WITHOUT
    splitting Japanese Kanji from Kana (fixing the v138 bug that turned に伴って into に 伴 って!).
    """
    s = str(raw_s or "").strip()
    if not s:
        return s
    # Replace formula patterns (longest first!)
    for src, dst in (
        ("Vない形(去ない)", " 动词否定形去掉 ない "),
        ("Vない形（去ない）", " 动词否定形去掉 ない "),
        ("Vない形去ない", " 动词否定形去掉 ない "),
        ("Vない干", " 动词否定形词干 "),
        ("Vない形", " 动词否定形 "),
        ("Vます形(去ます)", " 动词 ます 形词干 "),
        ("Vます形（去ます）", " 动词 ます 形词干 "),
        ("Vます形去ます", " 动词 ます 形词干 "),
        ("Vます词干", " 动词 ます 形词干 "),
        ("Vます形", " 动词 ます 形 "),
        ("Vて形", " 动词 て 形 "),
        ("Vた形", " 动词 た 形 "),
        ("V辞书形", " 动词原形 "),
        ("V辞書形", " 动词原形 "),
        ("V原形", " 动词原形 "),
        ("Vこと", " 动词原形加 こと "),
        ("する变", " する 变成 "),
        ("Aい(去い)", " い 形容词去掉 い "),
        ("Aい（去い）", " い 形容词去掉 い "),
        ("Aくない", " い 形容词否定形 "),
        ("Aい", " い 形容词 "),
        ("Na(去な)", " な 形容词词干 "),
        ("Na（去な）", " な 形容词词干 "),
        ("Naではない", " な 形容词否定形 "),
        ("Naな・である", " な 形容词加 な 或者 である "),
        ("Naな", " な 形容词加 な "),
        ("Na・N", " な 形容词和名词 "),
        ("Nである", " 名词加 である "),
        ("Nの", " 名词加 の "),
        ("N1", " 前项名词 "),
        ("N2", "N2"),
        (" + ", " 接 "),
        ("＋", " 接 "),
        ("+", " 接 "),
        ("→", " 变成 "),
        (" / ", " 或者 "),
        ("／", " 或者 "),
        ("/", " 或者 "),
        ("＝", " 等于 "),
        ("=", " 等于 "),
        ("〜", " "),
        ("～", " "),
    ):
        if src == "N2":
            continue
        s = s.replace(src, dst)
    # Handle Vた followed by 接/或者/空间
    s = re.sub(r"Vた(?=\s*(?:接|或者|$|[，。、）)]))", " 动词 た 形 ", s)
    s = re.sub(r"(?i)\bvs\b", " 对比 ", s)
    s = re.sub(r"\bNa\b", " な 形容词 ", s)
    s = re.sub(r"\bN\b", " 名词 ", s)
    s = re.sub(r"\bV\b", " 动词 ", s)
    s = re.sub(r"\bA\b", " 形容词 ", s)
    # Clean stray Chinese morphology markers adjacent to pure Kana
    for src, dst in (
        ("(去ない)", "去掉 ない "),
        ("（去ない）", "去掉 ない "),
        ("(去ます)", "去掉 ます "),
        ("（去ます）", "去掉 ます "),
        ("(去い)", "去掉 い "),
        ("（去い）", "去掉 い "),
        ("(去な)", "去掉 な "),
        ("（去な）", "去掉 な "),
        ("去掉ない", "去掉 ない "),
        ("去ない", "去掉 ない "),
        ("去掉ます", "去掉 ます "),
        ("去ます", "去掉 ます "),
        ("去い加くて", "去掉 い 加 くて "),
        ("去い", "去掉 い "),
        ("去な", "去掉 な "),
        ("去だ", "去掉 だ "),
        ("加だ", "加 だ "),
        ("ます形词干", " ます 形词干"),
        ("ます词干", " ます 词干"),
        ("ない形词干", " ない 形词干"),
        ("ない干", " ない 干"),
        ("ます形", " ます 形"),
        ("ない形", " ない 形"),
        ("た形", " た 形"),
        ("て形", " て 形"),
        ("で形", " で 形"),
    ):
        s = s.replace(src, dst)
    s = s.replace("——", "，").replace("—", "，")
    return re.sub(r"\s{2,}", " ", s).strip()


# Pure-Kanji Japanese-only compounds that appear in N2 grammar explanations and should be read in Japanese
_JP_ONLY_KANJI_IN_EXP: dict[str, str] = {
    "風邪気味": "かぜぎみ",
    "接 次第": "接 しだい",
    "「気味」": "「 ぎみ 」",
    "「気味（ぎみ）」": "「 ぎみ 」",
    "気味（ぎみ）": " ぎみ ",
}

# Simplified-Chinese-only characters that NEVER appear in Japanese Kanji — instant Chinese detector!
_SC_ONLY_RE = re.compile(
    r"[围标则这们发动经进着对会与关从变只没无很并提题员常总设管长头边级统较组见计别论运指区强决干战据处队给门保造规热领电压增争济阶术联认权证清采转单风打教带场车务万达积议声报斗类离华确张节话整况温传许广记需研律究观织装低众书复须际验连断难矿委备办列习响约劳团历克构称准号维划选写候亲效查眼按养层却专状厂识适属圆调满县照参红细听该铁价严缓亏盈漏误驳结暂扭气么为]"
)


def normalize_bilingual_ja_to_kana(text: str) -> str:
    """
    Convert ALL Japanese Kanji+Kana phrases inside a Chinese teacher explanation into
    space-padded pure Hiragana so `JA_SPAN_RE` keeps them 100% atomic in `T_JA`
    and NEVER splits Japanese Kanji into Mandarin Chinese!
    Safe for N2, N2L, N2R, and N3 explanations (pure Chinese text and `撤(てつ)` glosses are untouched).
    """
    s = str(text or "")
    if not s:
        return s

    # Step 0: Explicit Japanese-only pure-Kanji compounds in N2 grammar explanations
    for jk, jv in _JP_ONLY_KANJI_IN_EXP.items():
        if jk in s:
            s = s.replace(jk, f" {jv} ")

    if not (_HAS_KANJI_RE.search(s) and _HAS_KANA_RE.search(s)):
        return re.sub(r"\s{2,}", " ", s).strip()

    # Step 1: Protect N2R pronunciation glosses like 「撤(てつ)」 or 「氛围（ふん・い・き）」 -> stash
    gloss_stash: list[str] = []
    def _stash_gloss(m: re.Match) -> str:
        idx = len(gloss_stash)
        gloss_stash.append(m.group(0))
        return f" __GLOSS_{idx}__ "
    s = re.sub(r"[\u4e00-\u9fff]{1,4}\s*[（(][\u3040-\u30ffー・]+[）)]", _stash_gloss, s)

    # Step 2: Longest-first exact Kanji+Kana grammar & phrase replacement (100% zero Chinese collision)
    keys, table = _get_exact_kk_table()
    for k in keys:
        if k in s:
            s = s.replace(k, f" {table[k]} ")

    # Step 3: Quoted spans 「...」: split around Chinese connectors & parenthetical glosses first,
    # then convert ONLY sub-chunks that are genuine Japanese Kanji+Kana (never simplified Chinese!)
    _CH_SPLIT_RE = re.compile(r"([（(][^（）()]*[）)]|\s*(?:或者|对比|等于|变成|接|去掉|变|→)\s*)")
    def _convert_quoted_ja(m: re.Match) -> str:
        inner = m.group(1)
        if not (_HAS_KANJI_RE.search(inner) and _HAS_KANA_RE.search(inner)):
            return m.group(0)
        parts = _CH_SPLIT_RE.split(inner)
        rebuilt: list[str] = []
        for idx_p, part in enumerate(parts):
            if not part:
                continue
            if idx_p % 2 == 1:
                # Parenthetical gloss or Chinese connector — preserve Chinese, convert pure JP inside parens if needed
                if part.startswith(("（", "(")) and not _SC_ONLY_RE.search(part):
                    p_inner = part[1:-1]
                    if _HAS_KANJI_RE.search(p_inner) and _HAS_KANA_RE.search(p_inner) and not any(w in p_inner for w in ("或者", "对比", "等于", "变成", "去掉", "动词", "名词", "形容词", "词干", "原形", "表示", "强调", "容易", "规定", "不用", "不能", "一定", "只要", "因为", "所以", "就是", "不是", "偏偏", "仅限", "暂缓", "扭亏", "短期", "看漏", "反驳", "结论", "目标", "原则")):
                        _h_paren = re.sub(r"\s+", "", _to_hiragana_exact(p_inner))
                        rebuilt.append(f"（ {_h_paren} ）")
                        continue
                rebuilt.append(part)
            else:
                seg = part.strip()
                if (
                    _HAS_KANJI_RE.search(seg)
                    and _HAS_KANA_RE.search(seg)
                    and not _SC_ONLY_RE.search(seg)
                    and not any(w in seg for w in ("动词", "名词", "形容词", "词干", "原形", "辞书形", "否定形", "礼貌形", "过去形", "普通形", "不能", "一定", "只要", "因为", "所以", "就是", "不是", "表示", "目标", "原则", "氛围", "规定", "必须", "不用", "感情", "心理", "状态", "常理", "感慨", "书面", "口语"))
                ):
                    _h_seg = re.sub(r"\s+", "", _to_hiragana_exact(seg))
                    rebuilt.append(f" {_h_seg} ")
                else:
                    rebuilt.append(part)
        return "「" + "".join(rebuilt) + "」"

    s = re.sub(r"「([^「」]{2,48})」", _convert_quoted_ja, s)

    # Step 4: Unquoted inline Japanese Kanji+Kana spans
    # 4a) Indisputable Kana + 1..4 Kanji + Kana sandwiches (NEVER valid Chinese unless middle Kanji is a Chinese connector!)
    _ZH_MID_CONNECTORS = {
        "与", "和", "或", "或者", "接", "变", "变成", "写", "写成", "加", "去", "去掉",
        "形", "形去", "形去掉", "词干", "形词干", "是", "的", "表", "没有", "对比", "等于",
        "用", "配", "带", "含", "偏", "只", "不", "须", "必", "连成", "说成", "漏掉", "多加",
        "再接", "就是", "不是", "还是", "以及", "并且", "指", "即", "则", "就", "才", "都",
        "也", "却", "而", "但", "像", "比", "更", "前", "后", "中", "紧接", "后接", "前接",
        "常配", "多配", "多接", "只接", "不接", "必须", "直接", "无需",
    }
    def _conv_kk_sandwich(m: re.Match) -> str:
        seg = m.group(0)
        kanji_mid = m.group(2)
        if kanji_mid in _ZH_MID_CONNECTORS or _SC_ONLY_RE.search(kanji_mid):
            return seg
        return f" {_to_hiragana_exact(seg)} "

    s = re.sub(r"([\u3040-\u30ffー]+)([\u4e00-\u9fff]{1,4})([\u3040-\u30ffー]+)", _conv_kk_sandwich, s)

    # 4b) Delimited Japanese word: Kanji(1..3) + Hiragana(1..6) between delimiters (e.g. 変わ・増え・失われ・回復し)
    def _conv_delimited_jp(m: re.Match) -> str:
        prefix = m.group(1)
        word = m.group(2)
        if _SC_ONLY_RE.search(word):
            return m.group(0)
        for gw in _ZH_GLUE_WORDS_BEFORE_KANA:
            if word.startswith(gw):
                return m.group(0)
        if any(w in word for w in ("动词", "名词", "形容词", "词干", "原形", "辞书形", "否定形", "礼貌形", "普通形", "过去形", "使役", "接续", "双胞胎", "书面", "口语", "主语", "宾语", "句型", "意思", "语境", "结果", "程度", "心情", "情绪", "状态", "动作", "事件", "条件", "趋势", "频率", "时间", "范围", "数量", "目标", "原则", "氛围")):
            return m.group(0)
        return f"{prefix} {_to_hiragana_exact(word)} "

    s = re.sub(r"(^|[\s、，。！？・（(「：:])([\u4e00-\u9fff]{1,3}[\u3040-\u309f]{1,6})(?=$|[\s、，。！？・）)」：:])", _conv_delimited_jp, s)

    # Restore stashed N2R pronunciation glosses
    for idx, orig in enumerate(gloss_stash):
        s = s.replace(f"__GLOSS_{idx}__", orig)

    return re.sub(r"\s{2,}", " ", s).strip()


if __name__ == "__main__":
    lex = build_n2_tap_lexicon()
    print(f"n2_lexicon_builder: {len(lex)} N2 tap entries built.")
    for probe in ("に伴って", "に伴い", "に限って", "をめぐって", "に基づいて", "ざるを得ない", "高齢化", "社会保障費"):
        print(f"  {probe:8s} -> {lex.get(probe)}")
    for sample in (
        "前项「高齢化」是宏观大趋势，后项社保费同步增长，用「に伴って」表伴随引发的变化。 N / V辞书形 + に伴って（に伴い）常用于人口、技术、政策等宏观变化。",
        "前面「閉め」是动词ない形去掉ない的词干，表示心里不情愿但形势所迫只能关店。 Vない形去ない + ざるを得ない（する变せざるを得ない）；わけにはいかない与ほかはない须接辞书形。",
        "出于对前辈的情义和责任底线「绝不能撂挑子」，用辞书形「投げ出す」直接接わけにはいかない。 V辞书形 + わけにはいかない（于情于理绝不能）。",
        "只接表变化的动词（変わ・増え・失われ・回復し），不接 食べる 等瞬间动作",
        "多接 信じ・許し・理解し・受け入れ 等心理动词；vs 〜にくい（物理难）",
        "「見送る（暂缓）」「黒字へ転じる（扭亏为盈）」「撤(てつ)」",
    ):
        cleaned = clean_n2_spoken_zh(sample)
        normed = normalize_bilingual_ja_to_kana(cleaned)
        print("\nRAW :", sample)
        print("NORM:", normed)
