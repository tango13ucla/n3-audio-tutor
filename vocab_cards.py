#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Curated Dual-Mode N3 Micro-Chunk Vocabulary Cards + Bilingual Audio Spec (vocab_cards.py).

Cognitive Science Design:
1. Mode B ("kanji_read"): For Kanji words where Chinese readers get meaning for free via visual Kanji
   but fall into Japanese reading traps (long/short vowels, sokuon っ, rendaku 连浊, kun-yomi).
   - Front: Silent Kanji micro-chunk (zero audio spoiler -> forces active reading generation).
   - Reveal: Native Japanese word+chunk audio + crisp Mandarin meaning & reading trap contrast.
2. Mode A ("kana_meaning"): For pure kana verbs, mimetic ~っ~り / ABAB adverbs, and N3 degree adverbs.
   - Front: Native Japanese word+chunk audio + visual micro-chunk -> forces mental meaning recall.
   - Reveal: Crisp Mandarin meaning + twin contrast note.
"""
from __future__ import annotations
import re

HAS_KANJI_RE = re.compile(r"[\u4e00-\u9fff]")

VOCAB_CARDS = {
    # ==================== KANJI READING & KUN-YOMI TRAPS (kanji_read) ====================
    "書類": {
        "mode": "kanji_read",
        "chunk_ja": "書類を出す",
        "target": "書類",
        "kana": "しょるい",
        "trap_hl": ["しょ"],
        "trap_tag": "短音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "文件资料 · 提交文件",
        "twin": "短音 しょ 无长音（对比：種類 しゅるい 种类）",
        "mnemonic": "短拍 “Show(しょ)” 一下文件就收，绝不拉长；種類(しゅるい)像“树(しゅ)”的品种",
        "ja_speak": "しょるい。しょるいをだす。",
        "zh_speak": "短音しょ，没有长音。",
    },
    "出張": {
        "mode": "kanji_read",
        "chunk_ja": "海外に出張する",
        "target": "出張",
        "kana": "しゅっちょう",
        "trap_hl": ["っ"],
        "trap_tag": "促音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "出差 · 去海外出差",
        "twin": "中间必带促音 っ（对比：主張 しゅちょう 主张，无促音）",
        "mnemonic": "出差赶飞机 “Shoot!(しゅっ) 冲(ちょう)” 顿半拍起飞；主張(しゅちょう)无顿挫",
        "ja_speak": "しゅっちょう。かいがいに、しゅっちょうする。",
        "zh_speak": "注意中间有促音。",
    },
    "内緒": {
        "mode": "kanji_read",
        "chunk_ja": "みんなには内緒だ",
        "target": "内緒",
        "kana": "ないしょ",
        "trap_hl": ["しょ"],
        "trap_tag": "短音",
        "zh_opaque": True,
        "pitch": "⓪",
        "zh": "秘密、保密 · 对大家保密",
        "twin": "尾音是短音 しょ，绝不是 しょう 或 しゅ",
        "mnemonic": "“Nice, shh!(ないしょ)” 嘘！短促收尾保密，尾音绝不拉长",
        "ja_speak": "ないしょ。みんなには、ないしょだ。",
        "zh_speak": "秘密，保密。",
    },
    "貯める": {
        "mode": "kanji_read",
        "chunk_ja": "お金を貯める",
        "target": "貯める",
        "kana": "ためる",
        "trap_hl": ["ため"],
        "trap_tag": "训读",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "攒钱、积攒 · 把钱存起来",
        "twin": "训读 ためる（音读：貯金 ちょきん 存款）",
        "mnemonic": "“他(た)没(め)花” → ためる，工资一分没花全攒下来",
        "ja_speak": "ためる。おかねをためる。ためる。",
        "zh_speak": "",
    },
    "備える": {
        "mode": "kanji_read",
        "chunk_ja": "地震に備える",
        "target": "備える",
        "kana": "そなえる",
        "trap_hl": ["そな"],
        "trap_tag": "训读",
        "zh_opaque": False,
        "pitch": "③",
        "zh": "防备、未雨绸缪 · 防备地震",
        "twin": "固定助词用 に（对比：準備する 办具体事务）",
        "mnemonic": "“Sonar(そな)” 声呐提前扫描预警防备 → そなえる",
        "ja_speak": "そなえる。じしんにそなえる。そなえる。",
        "zh_speak": "",
    },
    "沈む": {
        "mode": "kanji_read",
        "chunk_ja": "夕日が沈む",
        "target": "沈む",
        "kana": "しずむ",
        "trap_hl": ["しず"],
        "trap_tag": "训读浊音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "下沉、落下；心情低落",
        "twin": "気持ちが沈む（情绪低落）· 浊音 ず",
        "mnemonic": "沉入水底 “Shh... zoom(しずむ)” 悄声往深处坠，注意浊音 ず",
        "ja_speak": "しずむ。ゆうひがしずむ。しずむ。",
        "zh_speak": "",
    },
    "許す": {
        "mode": "kanji_read",
        "chunk_ja": "失敗を許す",
        "target": "許す",
        "kana": "ゆるす",
        "trap_hl": ["ゆる"],
        "trap_tag": "训读",
        "zh_opaque": False,
        "pitch": "②",
        "zh": "原谅；允许 · 原谅失误",
        "twin": "時間が許せば（如果时间允许的话）",
        "mnemonic": "“You loose(ゆるす)” 松绑放你一马，原谅允许",
        "ja_speak": "ゆるす。しっぱいをゆるす。ゆるす。",
        "zh_speak": "",
    },
    "輝く": {
        "mode": "kanji_read",
        "chunk_ja": "夜空に星が輝く",
        "target": "輝く",
        "kana": "かがやく",
        "trap_hl": ["かがや"],
        "trap_tag": "训读",
        "zh_opaque": False,
        "pitch": "③",
        "zh": "闪耀、发光 · 夜空星光闪耀",
        "twin": "目が輝く（两眼放光）",
        "mnemonic": "首清次浊 “卡(か)嘎(が)耀(や)酷(く)” → かがやく，像闪光灯咔嘎闪耀",
        "ja_speak": "かがやく。よぞらに、ほしがかがやく。かがやく。",
        "zh_speak": "",
    },
    "余る": {
        "mode": "kanji_read",
        "chunk_ja": "料理が余る",
        "target": "余る",
        "kana": "あまる",
        "trap_hl": ["あま"],
        "trap_tag": "训读",
        "zh_opaque": False,
        "pitch": "②",
        "zh": "剩下、富余 · 饭菜剩下了",
        "twin": "自动词（对比：残る のこる 留下来未走/未用）",
        "mnemonic": "“A more(あま)” 多出一点剩下了 → あまる",
        "ja_speak": "あまる。りょうりがあまる。あまる。",
        "zh_speak": "",
    },
    "慰める": {
        "mode": "kanji_read",
        "chunk_ja": "友達を慰める",
        "target": "慰める",
        "kana": "なぐさめる",
        "trap_hl": ["なぐさ"],
        "trap_tag": "训读",
        "zh_opaque": False,
        "pitch": "④",
        "zh": "安慰 · 安慰朋友",
        "twin": "常用搭配：落ち込む友達を慰める（安慰沮丧的朋友）",
        "mnemonic": "安慰完 “那股(なぐ) sad 没(さめ)了” → なぐさめる",
        "ja_speak": "なぐさめる。ともだちをなぐさめる。",
        "zh_speak": "",
    },
    "任せる": {
        "mode": "kanji_read",
        "chunk_ja": "私に任せる",
        "target": "任せる",
        "kana": "まかせる",
        "trap_hl": ["まか"],
        "trap_tag": "训读",
        "zh_opaque": True,
        "pitch": "③",
        "zh": "交给、委托 · 托付给我",
        "twin": "常配助词 に：人に任せる（托付给别人）",
        "mnemonic": "日料喊 Omakase(お任せ) 主厨全权包办，去掉お就是 まか(maka)せる",
        "ja_speak": "まかせる。わたしにまかせる。",
        "zh_speak": "交给，委托。",
    },
    "代表": {
        "mode": "kanji_read",
        "chunk_ja": "代表に選ぶ",
        "target": "代表",
        "kana": "だいひょう",
        "trap_hl": ["ひょう"],
        "trap_tag": "不浊",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "代表 · 选为代表",
        "twin": "ひょう 清音不连浊（对比：発表 はっぴょう 半浊音）",
        "mnemonic": "大读 だい、表读清音 ひょう 不浊化，挺身代表发言（発表才是半浊 ぴょう）",
        "ja_speak": "だいひょう。だいひょうにえらぶ。",
        "zh_speak": "注意ひょう不浊化。",
    },
    "減る": {
        "mode": "kanji_read",
        "chunk_ja": "体重が減る",
        "target": "減る",
        "kana": "へる",
        "trap_hl": ["へ"],
        "trap_tag": "训读",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "减少；肚子饿 · 体重下降",
        "twin": "おなかが減る（肚子饿）↔ 増える（ふえる 增加）",
        "mnemonic": "饿到去 “Hell(へる)” 或体重掉进谷底 → へる（反义 増える 像 Fuel）",
        "ja_speak": "へる。たいじゅうがへる。へる。",
        "zh_speak": "",
    },
    "続く": {
        "mode": "kanji_read",
        "chunk_ja": "雨が三日続く",
        "target": "続く",
        "kana": "つづく",
        "trap_hl": ["づ"],
        "trap_tag": "连浊",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "持续、接着 · 雨连下三天",
        "twin": "第二个假名连浊 づ（他动词：続ける つづける）",
        "mnemonic": "前清 つ 后浊 づ 连步紧跟不停歇，第二拍必连浊 → つづく",
        "ja_speak": "つづく。あめがみっかつづく。",
        "zh_speak": "第二个字连浊づ。",
    },
    "囲む": {
        "mode": "kanji_read",
        "chunk_ja": "食卓を囲む",
        "target": "囲む",
        "kana": "かこむ",
        "trap_hl": ["かこ"],
        "trap_tag": "训读",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "围住、围绕 · 围坐餐桌",
        "twin": "周りを囲む（四周围住）",
        "mnemonic": "像蚕茧 Cocoon(かこむ) 或守住“卡口(かこ)”把四周团团围住 → かこむ",
        "ja_speak": "かこむ。しょくたくをかこむ。",
        "zh_speak": "",
    },
    "仲直り": {
        "mode": "kanji_read",
        "chunk_ja": "友達と仲直り",
        "target": "仲直り",
        "kana": "なかなおり",
        "trap_hl": ["なお"],
        "trap_tag": "训读",
        "zh_opaque": True,
        "pitch": "③",
        "zh": "和好、言归于好 · 和朋友言归于好",
        "twin": "仲がいい（关系好）＋ 直る（恢复）",
        "mnemonic": "仲(なか 关系) + 直(なお 修好)：吵“闹(なお)”完重新修好 → なかなおり",
        "ja_speak": "なかなおり。ともだちとなかなおり。",
        "zh_speak": "和好，言归于好。",
    },
    "次々に": {
        "mode": "kanji_read",
        "chunk_ja": "次々に質問が出る",
        "target": "次々に",
        "kana": "つぎつぎに",
        "trap_hl": ["つぎつぎ"],
        "trap_tag": "训读不浊",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "接二连三地、陆续 · 问题接连涌出",
        "twin": "读 つぎつぎに（第二个次不额外连浊）",
        "mnemonic": "两个“次(つぎ)”原样连读，中间绝不额外连浊 → つぎ・つぎ・に",
        "ja_speak": "つぎつぎに。つぎつぎに、しつもんがでる。つぎつぎに。",
        "zh_speak": "",
    },
    "組む": {
        "mode": "kanji_read",
        "chunk_ja": "予定を組む",
        "target": "組む",
        "kana": "くむ",
        "trap_hl": ["く"],
        "trap_tag": "训读",
        "zh_opaque": False,
        "pitch": "①",
        "zh": "编排、搭档、交叉 · 排定日程",
        "twin": "足を組む（翘二郎腿）· ペアを組む（组搭档）",
        "mnemonic": "“Crew(く)” 组团搭班子，或“库(く)木(む)”拼搭组合 → くむ",
        "ja_speak": "くむ。よていをくむ。",
        "zh_speak": "",
    },
    "加える": {
        "mode": "kanji_read",
        "chunk_ja": "塩を少し加える",
        "target": "加える",
        "kana": "くわえる",
        "trap_hl": ["くわ"],
        "trap_tag": "训读",
        "zh_opaque": False,
        "pitch": "③",
        "zh": "加入、添加 · 加一点点盐",
        "twin": "他动词 くわえる（自动词：加わる くわわる 参加）",
        "mnemonic": "往菜里撒把盐喊 “酷哇(くわ)” 加点料 → くわえる",
        "ja_speak": "くわえる。しおをすこしくわえる。くわえる。",
        "zh_speak": "",
    },
    "やり直す": {
        "mode": "kanji_read",
        "chunk_ja": "最初からやり直す",
        "target": "やり直す",
        "kana": "やりなおす",
        "trap_hl": ["なお"],
        "trap_tag": "训读",
        "zh_opaque": True,
        "pitch": "④",
        "zh": "重做、推倒重来 · 从头重做",
        "twin": "Vます干 ＋ 直す ＝ 重新做某事（考え直す 重新考虑）",
        "mnemonic": "做(やり)砸了喊 “Now(なお) 马上重修！” → やりなおす",
        "ja_speak": "やりなおす。さいしょから、やりなおす。",
        "zh_speak": "重做，推倒重来。",
    },
    "疑問": {
        "mode": "kanji_read",
        "chunk_ja": "疑問を持つ",
        "target": "疑問",
        "kana": "ぎもん",
        "trap_hl": ["ぎ"],
        "trap_tag": "短音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "疑问 · 抱有疑问",
        "twin": "ぎ 短音浊音（疑問に思う 觉得疑惑）",
        "mnemonic": "“Geek(ぎ) man(もん)?” 极客老兄满脸问号追问，首音浊短 ぎ → ぎもん",
        "ja_speak": "ぎもん。ぎもんをもつ。",
        "zh_speak": "开头短音ぎ。",
    },
    "恐ろしい": {
        "mode": "kanji_read",
        "chunk_ja": "恐ろしい事故",
        "target": "恐ろしい",
        "kana": "おそろしい",
        "trap_hl": ["おそ"],
        "trap_tag": "训读",
        "zh_opaque": False,
        "pitch": "④",
        "zh": "可怕的、惊人的 · 骇人事故",
        "twin": "比 怖い（こわい）更客观沉重",
        "mnemonic": "看到惊悚一幕倒吸气 “Oh! So raw(おそろ)!” 太骇人了 → おそろしい",
        "ja_speak": "おそろしい。おそろしいじこ。",
        "zh_speak": "",
    },
    "指示": {
        "mode": "kanji_read",
        "chunk_ja": "指示に従う",
        "target": "指示",
        "kana": "しじ",
        "trap_hl": ["しじ"],
        "trap_tag": "短音",
        "zh_opaque": False,
        "pitch": "①",
        "zh": "指示、指令 · 听从指示",
        "twin": "两个都是短音 しじ（对比：支持 しじ 同音不同字）",
        "mnemonic": "前清 し 后浊 じ 两拍干脆短音，发号施令绝不拖长（对比：支持 しじ 同音）",
        "ja_speak": "しじ。しじにしたがう。",
        "zh_speak": "两拍都是短音。",
    },
    "慣れる": {
        "mode": "kanji_read",
        "chunk_ja": "生活に慣れる",
        "target": "慣れる",
        "kana": "なれる",
        "trap_hl": ["な"],
        "trap_tag": "训读",
        "zh_opaque": False,
        "pitch": "②",
        "zh": "习惯、适应 · 适应生活",
        "twin": "前面对象必用助词 に",
        "mnemonic": "“Natural(なれ)” 习惯成自然 → なれる",
        "ja_speak": "なれる。せいかつになれる。",
        "zh_speak": "",
    },
    "守る": {
        "mode": "kanji_read",
        "chunk_ja": "約束を守る",
        "target": "守る",
        "kana": "まもる",
        "trap_hl": ["まも"],
        "trap_tag": "训读",
        "zh_opaque": False,
        "pitch": "②",
        "zh": "遵守；保护 · 遵守约定",
        "twin": "ルールを守る（守规矩）· 家族を守る（守护家人）",
        "mnemonic": "“Mom(まも)” 妈妈把孩子护在身后 → まもる（守护、遵守）",
        "ja_speak": "まもる。やくそくをまもる。",
        "zh_speak": "",
    },
    "増える": {
        "mode": "kanji_read",
        "chunk_ja": "荷物が増える",
        "target": "増える",
        "kana": "ふえる",
        "trap_hl": ["ふ"],
        "trap_tag": "训读",
        "zh_opaque": False,
        "pitch": "②",
        "zh": "增加、增多 · 行李增多",
        "twin": "自动词 ふえる（他动词：増やす ふやす 增加…）",
        "mnemonic": "“Fuel(ふえる)” 加满燃料数字一路飙升 → ふえる",
        "ja_speak": "ふえる。にもつがふえる。",
        "zh_speak": "",
    },
    "予算": {
        "mode": "kanji_read",
        "chunk_ja": "予算が足りない",
        "target": "予算",
        "kana": "よさん",
        "trap_hl": ["よ"],
        "trap_tag": "短音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "预算 · 预算不够",
        "twin": "よ 短音无う（对比：予想 よそう 预测）",
        "mnemonic": "短促喊一声 “Yo(よ) 算(さん)账！” → よさん，よ 绝不拖长",
        "ja_speak": "よさん。よさんがたりない。",
        "zh_speak": "开头短音よ。",
    },
    "遅れる": {
        "mode": "kanji_read",
        "chunk_ja": "会議に遅れる",
        "target": "遅れる",
        "kana": "おくれる",
        "trap_hl": ["おく"],
        "trap_tag": "训读",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "迟到、晚点 · 开会迟到",
        "twin": "迟到对象用助词 に（会議に遅れる）",
        "mnemonic": "迟到错过飞机 “哦(お)哭(く)了(れ)” → おくれる",
        "ja_speak": "おくれる。かいぎにおくれる。",
        "zh_speak": "",
    },
    "通勤": {
        "mode": "kanji_read",
        "chunk_ja": "電車で通勤",
        "target": "通勤",
        "kana": "つうきん",
        "trap_hl": ["つう"],
        "trap_tag": "长音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "上下班通勤 · 坐电车通勤",
        "twin": "开头有长音 つう（对比：通学 つうがく 上学）",
        "mnemonic": "通勤路长，首拍 つう 拖长不读短，后接 きん → つうきん",
        "ja_speak": "つうきん。でんしゃでつうきん。",
        "zh_speak": "开头つう有长音。",
    },
    "発表": {
        "mode": "kanji_read",
        "chunk_ja": "結果を発表する",
        "target": "発表",
        "kana": "はっぴょう",
        "trap_hl": ["っぴょ"],
        "trap_tag": "促音+半浊",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "发表、公布 · 公布结果",
        "twin": "对比：代表 だいひょう（清音不浊，无促音）",
        "mnemonic": "公布喜讯超 “Happy(はっぴ)” → はっぴょう，促音+半浊ぴょ一起爆破",
        "ja_speak": "はっぴょう。けっかをはっぴょうする。",
        "zh_speak": "促音加半浊音。",
    },
    "有料": {
        "mode": "kanji_read",
        "chunk_ja": "有料の施設",
        "target": "有料",
        "kana": "ゆうりょう",
        "trap_hl": ["ゆう", "りょう"],
        "trap_tag": "长音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "收费、付费 · 收费设施",
        "twin": "两边都是长音 ゆう・りょう ↔ 無料（むりょう 免费）",
        "mnemonic": "“You(ゆう) Load(りょう)” 你来扛单掏钱付费，两拍都拖长 → ゆうりょう",
        "ja_speak": "ゆうりょう。ゆうりょうのしせつ。",
        "zh_speak": "两字都是长音。",
    },
    "払う": {
        "mode": "kanji_read",
        "chunk_ja": "代金を払う",
        "target": "払う",
        "kana": "はらう",
        "trap_hl": ["はら"],
        "trap_tag": "训读",
        "zh_opaque": True,
        "pitch": "②",
        "zh": "支付、付钱 · 支付费用",
        "twin": "五段动词：払わない（はらわない）· 払って",
        "mnemonic": "买单时爽快喊 “Ha-la(はら)” 哗啦刷卡付钱 → はらう",
        "ja_speak": "はらう。だいきんをはらう。",
        "zh_speak": "支付，付钱。",
    },
    "封筒": {
        "mode": "kanji_read",
        "chunk_ja": "封筒に入れる",
        "target": "封筒",
        "kana": "ふうとう",
        "trap_hl": ["ふう", "とう"],
        "trap_tag": "长音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "信封 · 装进信封",
        "twin": "两拍长音 う 都别漏写：ふう＋とう",
        "mnemonic": "“Food(ふう) Tote(とう)” 纸袋封口装信封，前后双长音拉满 → ふうとう",
        "ja_speak": "ふうとう。ふうとうにいれる。",
        "zh_speak": "两拍都是长音。",
    },
    "終電": {
        "mode": "kanji_read",
        "chunk_ja": "終電に間に合う",
        "target": "終電",
        "kana": "しゅうでん",
        "trap_hl": ["しゅう"],
        "trap_tag": "长音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "末班电车 · 赶上末班车",
        "twin": "しゅう 有长音 ↔ 始発（しはつ 首班车）",
        "mnemonic": "末班车 “咻(しゅう)” 拉长音开走，再接 でん → しゅうでん，しゅう 必拖长",
        "ja_speak": "しゅうでん。しゅうでんにまにあう。",
        "zh_speak": "开头しゅう有长音。",
    },
    "一日中": {
        "mode": "kanji_read",
        "chunk_ja": "一日中雨が降る",
        "target": "一日中",
        "kana": "いちにちじゅう",
        "trap_hl": ["じゅう"],
        "trap_tag": "浊音",
        "zh_opaque": False,
        "pitch": "④",
        "zh": "一整天 · 下了一整天雨",
        "twin": "表「整个期间」读浊音 じゅう（今週中 こんしゅうじゅう）",
        "mnemonic": "“Juice(じゅう)” 浸满一整天，表整段期间必浊读 じゅう",
        "ja_speak": "いちにちじゅう。いちにちじゅう、あめがふる。",
        "zh_speak": "尾音读浊音じゅう。",
    },
    "前もって": {
        "mode": "kanji_read",
        "chunk_ja": "前もって予約",
        "target": "前もって",
        "kana": "まえもって",
        "trap_hl": ["まえ", "っ"],
        "trap_tag": "训读+促音",
        "zh_opaque": True,
        "pitch": "④",
        "zh": "事先、提前 · 提前预约",
        "twin": "常与 〜ておく（提前做好准备）呼应",
        "mnemonic": "提“前(まえ)”手里“拿着(もって)”准备好，中间带促音 っ → まえもって",
        "ja_speak": "まえもって。まえもってよやく。",
        "zh_speak": "事先，提前。",
    },
    "後にして": {
        "mode": "kanji_read",
        "chunk_ja": "印刷は後にして",
        "target": "後にして",
        "kana": "あとにして",
        "trap_hl": ["あと"],
        "trap_tag": "训读",
        "zh_opaque": True,
        "pitch": "①",
        "zh": "先放一放、留到后面再做",
        "twin": "听力先后顺序题头号反转词（先别做这件！）",
        "mnemonic": "“After(あと)” 放后面再办 → あとにして（先别做这件）",
        "ja_speak": "あとにして。いんさつは、あとにして。",
        "zh_speak": "先放一放，留到后面做。",
    },
    "暖簾": {
        "mode": "kanji_read",
        "chunk_ja": "老舗の暖簾を守る",
        "target": "暖簾",
        "kana": "のれん",
        "trap_hl": ["のれん"],
        "trap_tag": "熟字训",
        "zh_opaque": True,
        "pitch": "⓪",
        "zh": "暖帘；百年老字号招牌信誉",
        "twin": "延伸义：百年老字号的招牌与信誉",
        "mnemonic": "日料门口挂布帘挡雨 “No rain(のれん)” → のれん",
        "ja_speak": "のれん。しにせののれんをまもる。",
        "zh_speak": "门帘，老字号招牌。",
    },
    "象徴": {
        "mode": "kanji_read",
        "chunk_ja": "平和の象徴",
        "target": "象徴",
        "kana": "しょうちょう",
        "trap_hl": ["しょう", "ちょう"],
        "trap_tag": "双长音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "象征",
        "twin": "同音对比：省庁(しょうちょう · 中央省厅) · 所長(しょちょう · 短音)",
        "mnemonic": "“Show(しょう) Torch(ちょう)” 高举火炬象征精神，前后双长音拉满 → しょうちょう",
        "ja_speak": "しょうちょう。へいわのしょうちょう。",
        "zh_speak": "",
    },

    # ==================== PURE KANA VERBS & ADVERBS (kana_meaning) ====================
    "こっそり": {
        "mode": "kana_meaning",
        "chunk_ja": "こっそり抜け出す",
        "target": "こっそり",
        "kana": "こっそり",
        "pitch": "③",
        "zh": "悄悄地、偷偷地 · 偷偷溜出去",
        "twin": "对比：ばったり（迎面撞见）· うっかり（一走神忘事）",
        "mnemonic": "猫着腰 “扣(こっ)锁(そ)溜(り)” 半夜悄悄溜出去 → こっそり",
        "ja_speak": "こっそり。こっそりぬけだす。",
        "zh_speak": "悄悄地，偷偷地。",
    },
    "ばったり": {
        "mode": "kana_meaning",
        "chunk_ja": "友達にばったり会う",
        "target": "ばったり",
        "kana": "ばったり",
        "pitch": "③",
        "zh": "迎面偶遇、撞个正着 · 偶遇朋友",
        "twin": "铁板搭配：〜にばったり会う（绝不选 こっそり）",
        "mnemonic": "“Bump!(ばっ)” 街头啪嗒一声迎面撞个正着 → ばったり",
        "ja_speak": "ばったり。ともだちにばったりあう。",
        "zh_speak": "迎面偶遇，撞个正着。",
    },
    "ぎりぎり": {
        "mode": "kana_meaning",
        "chunk_ja": "ぎりぎり間に合う",
        "target": "ぎりぎり",
        "kana": "ぎりぎり",
        "pitch": "⓪",
        "zh": "卡着极限、勉强赶上 · 勉强赶上",
        "twin": "对比：ぴったり（严丝合缝不差一秒）",
        "mnemonic": "踩线刹车磨地 “吱哩吱哩(ぎりぎり)” 差一毫米卡点过关",
        "ja_speak": "ぎりぎり。ぎりぎりまにあう。",
        "zh_speak": "卡着死线，勉强赶上。",
    },
    "うっかり": {
        "mode": "kana_meaning",
        "chunk_ja": "うっかり忘れる",
        "target": "うっかり",
        "kana": "うっかり",
        "pitch": "③",
        "zh": "一不留神、犯迷糊 · 一不小心忘了",
        "twin": "对比：すっかり忘れた（忘得一干二净）",
        "mnemonic": "拍脑门喊 “Oops!(うっ) 卡(か)壳了” 一走神忘事 → うっかり",
        "ja_speak": "うっかり。うっかりわすれる。",
        "zh_speak": "一不留神，犯迷糊。",
    },
    "すっかり": {
        "mode": "kana_meaning",
        "chunk_ja": "すっかり忘れた",
        "target": "すっかり",
        "kana": "すっかり",
        "pitch": "③",
        "zh": "完全彻底地 · 忘得一干二净",
        "twin": "也用于季节彻底变化：すっかり春になった",
        "mnemonic": "“Sweep(すっ)” 一把扫得干干净净彻底清零 → すっかり",
        "ja_speak": "すっかり。すっかりわすれた。",
        "zh_speak": "完全彻底地。",
    },
    "しっかり": {
        "mode": "kana_meaning",
        "chunk_ja": "しっかりつかまる",
        "target": "しっかり",
        "kana": "しっかり",
        "pitch": "③",
        "zh": "牢牢地、踏实认真地 · 牢牢抓紧",
        "twin": "しっかり勉強する（踏实学习）· しっかり者（靠谱的人）",
        "mnemonic": "“实(しっ)卡(か)死” 牢牢抓紧踏实靠谱 → しっかり",
        "ja_speak": "しっかり。しっかりつかまる。",
        "zh_speak": "牢牢地，踏实认真地。",
    },
    "はっきり": {
        "mode": "kana_meaning",
        "chunk_ja": "はっきり言う",
        "target": "はっきり",
        "kana": "はっきり",
        "pitch": "③",
        "zh": "清清楚楚、明确果断 · 明确说出来",
        "twin": "富士山がはっきり見える（看得很清楚）",
        "mnemonic": "一口咬定 “哈(はっ) Clear(きり)” 棱角分明清清楚楚 → はっきり",
        "ja_speak": "はっきり。はっきりいう。",
        "zh_speak": "清清楚楚，明确果断。",
    },
    "ぴったり": {
        "mode": "kana_meaning",
        "chunk_ja": "ぴったり合う",
        "target": "ぴったり",
        "kana": "ぴったり",
        "pitch": "③",
        "zh": "严丝合缝、恰到好处 · 正合适",
        "twin": "３時ぴったりに着く（三点整准时到）",
        "mnemonic": "“Pin(ぴっ) 钉死” 严丝合缝一分不差 → ぴったり",
        "ja_speak": "ぴったり。ぴったりあう。",
        "zh_speak": "严丝合缝，恰到好处。",
    },
    "ぐったり": {
        "mode": "kana_meaning",
        "chunk_ja": "ぐったり疲れる",
        "target": "ぐったり",
        "kana": "ぐったり",
        "pitch": "③",
        "zh": "筋疲力尽、瘫软无力 · 累瘫了",
        "twin": "对比：ぐっすり眠る（睡得香甜深沉，只修饰睡觉！）",
        "mnemonic": "累到瘫成泥 “Good(ぐっ) 瘫(た)了” → ぐったり（た 记“瘫”）",
        "ja_speak": "ぐったり。ぐったりつかれる。",
        "zh_speak": "筋疲力尽，累瘫了。",
    },
    "ぐっすり": {
        "mode": "kana_meaning",
        "chunk_ja": "ぐっすり眠る",
        "target": "ぐっすり",
        "kana": "ぐっすり",
        "pitch": "③",
        "zh": "香甜熟睡 · 睡得香甜",
        "twin": "对比：ぐったり（累瘫）· すっきり（醒来神清气爽）",
        "mnemonic": "“Good(ぐっ) Sleep(す)” 带 s 音只修饰香甜熟睡 → ぐっすり",
        "ja_speak": "ぐっすり。ぐっすりねむる。",
        "zh_speak": "香甜熟睡。",
    },
    "うっとり": {
        "mode": "kana_meaning",
        "chunk_ja": "音楽にうっとりする",
        "target": "うっとり",
        "kana": "うっとり",
        "pitch": "③",
        "zh": "陶醉、出神着迷 · 听音乐入迷",
        "twin": "对比：がっかり（失望泄气）",
        "mnemonic": "听美乐陶醉叹 “Ooh...(うっ) 陶(と)醉” 魂都飘了 → うっとり",
        "ja_speak": "うっとり。おんがくにうっとりする。",
        "zh_speak": "陶醉，出神着迷。",
    },
    "がっかり": {
        "mode": "kana_meaning",
        "chunk_ja": "結果にがっかりする",
        "target": "がっかり",
        "kana": "がっかり",
        "pitch": "③",
        "zh": "大失所望、泄气 · 对结果失望",
        "twin": "肩を落としてがっかり（垂头丧气）",
        "mnemonic": "输球泄气 “嘎(がっ)一下垮(か)了” 垂头丧气 → がっかり",
        "ja_speak": "がっかり。けっかにがっかりする。",
        "zh_speak": "大失所望，泄气。",
    },
    "すっきり": {
        "mode": "kana_meaning",
        "chunk_ja": "気分がすっきりする",
        "target": "すっきり",
        "kana": "すっきり",
        "pitch": "③",
        "zh": "神清气爽、利落舒畅 · 心情清爽",
        "twin": "部屋がすっきり片付く（房间收拾得干净利落）",
        "mnemonic": "“Smooth & Clear(すっ・きり)” 运动完浑身清爽通透 → すっきり",
        "ja_speak": "すっきり。きぶんがすっきりする。",
        "zh_speak": "神清气爽，通透利落。",
    },
    "そっくり": {
        "mode": "kana_meaning",
        "chunk_ja": "父親にそっくり",
        "target": "そっくり",
        "kana": "そっくり",
        "pitch": "③",
        "zh": "一模一样、酷似 · 跟父亲酷似",
        "twin": "对象用助词 に（父親にそっくり）",
        "mnemonic": "“So(そっ) Clone(く)” 一个模子刻出来一模一样 → そっくり",
        "ja_speak": "そっくり。ちちおやにそっくり。",
        "zh_speak": "一模一样，酷似。",
    },
    "がらがら": {
        "mode": "kana_meaning",
        "chunk_ja": "電車ががらがらだ",
        "target": "がらがら",
        "kana": "がらがら",
        "pitch": "⓪",
        "zh": "空荡荡没人 · 电车空荡荡",
        "twin": "反义：ぎっしり（塞得满满当当）· 満員（まんいん）",
        "mnemonic": "空车厢拉门 “嘎啦嘎啦(がらがら)” 回音特别响，因为空无一人",
        "ja_speak": "がらがら。でんしゃががらがらだ。",
        "zh_speak": "空荡荡没人。",
    },
    "ぎっしり": {
        "mode": "kana_meaning",
        "chunk_ja": "ぎっしり詰まる",
        "target": "ぎっしり",
        "kana": "ぎっしり",
        "pitch": "③",
        "zh": "塞得满满当当 · 塞得满满的",
        "twin": "反义：がらがら（空空荡荡）",
        "mnemonic": "“挤(ぎっ)死(し)里(り)” 塞得密不透风满满当当 → ぎっしり",
        "ja_speak": "ぎっしり。ぎっしりつまる。",
        "zh_speak": "塞得满满当当。",
    },
    "ばらばら": {
        "mode": "kana_meaning",
        "chunk_ja": "意見がばらばらだ",
        "target": "ばらばら",
        "kana": "ばらばら",
        "pitch": "⓪",
        "zh": "零散不齐、七零八落 · 意见不统一",
        "twin": "ばらばらに座る（分散开坐）",
        "mnemonic": "“巴拉巴拉(ばらばら)” 撒了一地七零八落，各说各话",
        "ja_speak": "ばらばら。いけんがばらばらだ。",
        "zh_speak": "零散不齐，不一致。",
    },
    "ぼろぼろ": {
        "mode": "kana_meaning",
        "chunk_ja": "靴がぼろぼろだ",
        "target": "ぼろぼろ",
        "kana": "ぼろぼろ",
        "pitch": "⓪",
        "zh": "破破烂烂；泪珠大颗滚落 · 鞋子磨破",
        "twin": "对比：ばらばら（散落不齐）",
        "mnemonic": "“Broken(ぼろ)” 磨成碎渣破破烂烂，泪珠也大颗滚落 → ぼろぼろ",
        "ja_speak": "ぼろぼろ。くつがぼろぼろだ。",
        "zh_speak": "破破烂烂。",
    },
    "からから": {
        "mode": "kana_meaning",
        "chunk_ja": "喉がからからだ",
        "target": "からから",
        "kana": "からから",
        "pitch": "⓪",
        "zh": "干透了、渴得冒烟 · 嗓子干得冒烟",
        "twin": "固定搭配：喉がからからだ",
        "mnemonic": "“Crack(から)” 干裂冒烟咔啦作响",
        "ja_speak": "からから。のどがからからだ。",
        "zh_speak": "干透了，渴得冒烟。",
    },
    "ぶらぶら": {
        "mode": "kana_meaning",
        "chunk_ja": "街をぶらぶら歩く",
        "target": "ぶらぶら",
        "kana": "ぶらぶら",
        "pitch": "①",
        "zh": "悠闲溜达闲逛 · 在街上闲逛",
        "twin": "对比：うろうろ（迷路或可疑地来回转悠，带焦虑感）",
        "mnemonic": "“Browse(ぶら)” 慢悠悠逛街闲逛溜达 → ぶらぶら",
        "ja_speak": "ぶらぶら。まちをぶらぶらあるく。",
        "zh_speak": "悠闲溜达，闲逛。",
    },
    "うろうろ": {
        "mode": "kana_meaning",
        "chunk_ja": "辺りをうろうろする",
        "target": "うろうろ",
        "kana": "うろうろ",
        "pitch": "①",
        "zh": "迷茫徘徊、团团转 · 在四周打转",
        "twin": "对比：ぶらぶら（惬意散步闲逛）",
        "mnemonic": "迷路绕圈喊 “无路(うろ)可走” 来回焦急打转 → うろうろ",
        "ja_speak": "うろうろ。あたりをうろうろする。",
        "zh_speak": "徘徊，来回打转。",
    },
    "だんだん": {
        "mode": "kana_meaning",
        "chunk_ja": "だんだん暖かくなる",
        "target": "だんだん",
        "kana": "だんだん",
        "pitch": "①",
        "zh": "渐渐地、缓步变化 · 渐渐变暖",
        "twin": "对比：どんどん（势头迅猛接连推进，如仕事がどんどん進む）",
        "mnemonic": "像台阶一步步 “段(だん)段(だん)” 缓升，温和渐变 → だんだん",
        "ja_speak": "だんだん。だんだんあたたかくなる。",
        "zh_speak": "渐渐地，一步步平缓变化。",
    },
    "どんどん": {
        "mode": "kana_meaning",
        "chunk_ja": "どんどん進む",
        "target": "どんどん",
        "kana": "どんどん",
        "pitch": "①",
        "zh": "势头猛进、接二连三 · 飞快推进",
        "twin": "对比：だんだん（缓慢渐进变化）",
        "mnemonic": "战鼓 “咚咚(どんどん)” 连敲，势头迅猛飞快推进 → どんどん",
        "ja_speak": "どんどん。どんどんすすむ。",
        "zh_speak": "接二连三，势头猛进。",
    },
    "そろそろ": {
        "mode": "kana_meaning",
        "chunk_ja": "そろそろ失礼します",
        "target": "そろそろ",
        "kana": "そろそろ",
        "pitch": "①",
        "zh": "差不多到点该…了 · 差不多该告辞了",
        "twin": "日常高频开场：そろそろ行きましょう（差不多该走了）",
        "mnemonic": "“Slow(そろ)” 慢慢收尾，差不多到点该告辞了 → そろそろ",
        "ja_speak": "そろそろ。そろそろしつれいします。",
        "zh_speak": "差不多到时间了。",
    },
    "いよいよ": {
        "mode": "kana_meaning",
        "chunk_ja": "いよいよ試験本番",
        "target": "いよいよ",
        "kana": "いよいよ",
        "pitch": "②",
        "zh": "终于到了紧要关头 · 终于到考试本番",
        "twin": "对比：やっと（久等受苦后好不容易才等到过去结果）",
        "mnemonic": "开场锣鼓喊 “Yo! Yo!(いよいよ)” 终于到了紧要高潮时刻",
        "ja_speak": "いよいよ。いよいよしけんほんばん。",
        "zh_speak": "终于到了关键时刻。",
    },
    "めったに": {
        "mode": "kana_meaning",
        "chunk_ja": "めったに外食しない",
        "target": "めったに",
        "kana": "めったに",
        "pitch": "①",
        "zh": "极少、难得（句尾必配否定） · 很少外食",
        "twin": "铁律呼应：めったに〜ない（极少…）",
        "mnemonic": "“Met(めった) hardly ever” 极少遇见，句尾必接ない",
        "ja_speak": "めったに。めったにがいしょくしない。",
        "zh_speak": "极少，难得。",
    },
    "せっかく": {
        "mode": "kana_meaning",
        "chunk_ja": "せっかく来たのに",
        "target": "せっかく",
        "kana": "せっかく",
        "pitch": "⓪",
        "zh": "好不容易、难得一番好意 · 好不容易才来却…",
        "twin": "常配 〜のに（可惜辜负了）或 〜だから（难得…就好好利用）",
        "mnemonic": "汉字本是 “折(せっ)角(かく)” 费大劲得来，好不容易别辜负 → せっかく",
        "ja_speak": "せっかく。せっかくきたのに。",
        "zh_speak": "好不容易，难得。",
    },
    "わざわざ": {
        "mode": "kana_meaning",
        "chunk_ja": "わざわざ来てくれた",
        "target": "わざわざ",
        "kana": "わざわざ",
        "pitch": "①",
        "zh": "专程、特意费心 · 专程赶来",
        "twin": "对比：せっかく（重在珍贵机会别浪费）· わざと（故意使坏）",
        "mnemonic": "感叹 “哇(わ)咱(ざ)专门跑一趟” 特别费心专程赶来 → わざわざ",
        "ja_speak": "わざわざ。わざわざきてくれた。",
        "zh_speak": "专程，特意费心跑一趟。",
    },
    "やっと": {
        "mode": "kana_meaning",
        "chunk_ja": "やっとバスが来た",
        "target": "やっと",
        "kana": "やっと",
        "pitch": "⓪",
        "zh": "久等之后好不容易终于 · 车终于来了",
        "twin": "只用于正面期盼终于实现（对比：いよいよ 未来关键时刻来临）",
        "mnemonic": "苦等半天车来了欢呼 “Yeah!(やっ) 到(と)了！” → やっと",
        "ja_speak": "やっと。やっとバスがきた。",
        "zh_speak": "久等之后，好不容易终于。",
    },
    "つい": {
        "mode": "kana_meaning",
        "chunk_ja": "つい食べてしまう",
        "target": "つい",
        "kana": "つい",
        "pitch": "①",
        "zh": "不知不觉、没忍住 · 没忍住吃了",
        "twin": "常配 〜てしまう（不小心干了后悔的事）",
        "mnemonic": "嘴馋没忍住 “嘴(つい)” 先动了，常接 〜てしまう 后悔",
        "ja_speak": "つい。ついたべてしまう。",
        "zh_speak": "不知不觉，一时没忍住。",
    },
    "ついてない": {
        "mode": "kana_meaning",
        "chunk_ja": "今日はついてない",
        "target": "ついてない",
        "kana": "ついてない",
        "pitch": "④",
        "zh": "倒霉、点背、手气差 · 今天真倒霉",
        "twin": "原形：運がついている（走运）→ ついてない（点背）",
        "mnemonic": "好运没 “附(つい)着” 在身上 → ついてない（点背倒霉）",
        "ja_speak": "ついてない。きょうはついてない。",
        "zh_speak": "倒霉，点背，运气差。",
    },
    "しゃがむ": {
        "mode": "kana_meaning",
        "chunk_ja": "その場でしゃがむ",
        "target": "しゃがむ",
        "kana": "しゃがむ",
        "pitch": "⓪",
        "zh": "蹲下 · 当场蹲下",
        "twin": "五段动词：しゃがんで（蹲着）",
        "mnemonic": "“下(しゃ)嘎(が)蹲” 膝盖嘎一声弯下去蹲低 → しゃがむ",
        "ja_speak": "しゃがむ。そのばでしゃがむ。",
        "zh_speak": "蹲下。",
    },
    "かわいがる": {
        "mode": "kana_meaning",
        "chunk_ja": "子犬をかわいがる",
        "target": "かわいがる",
        "kana": "かわいがる",
        "pitch": "④",
        "zh": "疼爱、宠爱、关照 · 宠爱小狗",
        "twin": "後輩をかわいがる（关照疼爱后辈）",
        "mnemonic": "觉得超 “Kawaii(かわい)” 忍不住去宠爱(がる) → かわいがる",
        "ja_speak": "かわいがる。こいぬをかわいがる。",
        "zh_speak": "疼爱，宠爱。",
    },
    "わけ": {
        "mode": "kana_meaning",
        "chunk_ja": "遅れたわけ",
        "target": "わけ",
        "kana": "わけ",
        "pitch": "①",
        "zh": "理由、原因；道理 · 迟到的原因",
        "twin": "漢字写「訳」：どういうわけか（不知为何）",
        "mnemonic": "“Why?(わ) key(け)” 背后的关键原因与道理 → わけ",
        "ja_speak": "わけ。おくれたわけ。",
        "zh_speak": "理由，原因。",
    },
    "やっぱり": {
        "mode": "kana_meaning",
        "chunk_ja": "やっぱり行く",
        "target": "やっぱり",
        "kana": "やっぱり",
        "pitch": "③",
        "zh": "果然；思来想去还是… · 还是去吧",
        "twin": "口语高频，正式书面体为 やはり",
        "mnemonic": "犹豫半天拍板 “Yep!(やっ) 拍(ぱ)板还是这样！” → やっぱり",
        "ja_speak": "やっぱり。やっぱりいく。",
        "zh_speak": "果然，思来想去还是决定这样。",
    },
    "ぼんやり": {
        "mode": "kana_meaning",
        "chunk_ja": "頭がぼんやりする",
        "target": "ぼんやり",
        "kana": "ぼんやり",
        "pitch": "③",
        "zh": "迷迷糊糊、发懵；发呆 · 脑子发懵",
        "twin": "反义：はっきり（清清楚楚）· 对比：うっかり（一走神犯错）",
        "mnemonic": "“Blank(ぼん)” 脑子一片空白发呆走神，模糊发懵 → ぼんやり",
        "ja_speak": "ぼんやり。あたまがぼんやりする。",
        "zh_speak": "迷迷糊糊，发懵发呆。",
    },
    "無断": {
        "mode": "kanji_read",
        "chunk_ja": "会社を無断で休む",
        "target": "無断",
        "kana": "むだん",
        "trap_hl": ["む", "だん"],
        "trap_tag": "短音+浊音",
        "zh_opaque": True,
        "pitch": "⓪",
        "zh": "擅自、不打招呼 · 不请假无故旷工",
        "twin": "固定搭配：無断で（擅自、未经允许）",
        "mnemonic": "“Move(む) Done(だん)” 一声不吭擅自把事干完，前短后浊 → むだん",
        "ja_speak": "むだん。かいしゃをむだんでやすむ。",
        "zh_speak": "擅自，不打招呼。",
    },
    # ==================== N3 EXPANSION WAVE (48 HIGH-YIELD EXAM TRAPS & KANA) ====================
    "丁寧": {
        "mode": "kanji_read",
        "chunk_ja": "丁寧に説明する",
        "target": "丁寧",
        "kana": "ていねい",
        "trap_hl": ["てい", "ねい"],
        "trap_tag": "双长音",
        "zh_opaque": True,
        "pitch": "①",
        "zh": "礼貌周到、细致认真 · 耐心细致地说明",
        "twin": "假朋友：不是中文的叮咛，指待人礼貌或做事精细",
        "mnemonic": "“Take(てい) neat(ねい)” 规整细致礼貌，前后双长音 てい・ねい",
        "ja_speak": "ていねい。ていねいにせつめいする。",
        "zh_speak": "礼貌周到，细致认真。",
    },
    "迷惑": {
        "mode": "kanji_read",
        "chunk_ja": "迷惑をかける",
        "target": "迷惑",
        "kana": "めいわく",
        "trap_hl": ["めい", "わく"],
        "trap_tag": "假朋友",
        "zh_opaque": True,
        "pitch": "①",
        "zh": "麻烦、困扰 · 添麻烦",
        "twin": "假朋友：不是困惑迷茫，高频搭配 迷惑をかける",
        "mnemonic": "日剧常听 “May(めい) work(わく)” 给人添麻烦，迷读 めい、惑读 わく",
        "ja_speak": "めいわく。めいわくをかける。",
        "zh_speak": "添麻烦，困扰。",
    },
    "遠慮": {
        "mode": "kanji_read",
        "chunk_ja": "遠慮しないで",
        "target": "遠慮",
        "kana": "えんりょ",
        "trap_hl": ["りょ"],
        "trap_tag": "短音假朋友",
        "zh_opaque": True,
        "pitch": "⓪",
        "zh": "客气、拘束；谢绝 · 别客气",
        "twin": "尾音短音 りょ 无长音；喫煙はご遠慮ください（请勿吸烟）",
        "mnemonic": "遠读 えん、慮短拍 りょ，客气收住绝不拖长 → えんりょ",
        "ja_speak": "えんりょ。えんりょしないで。",
        "zh_speak": "客气，拘束，委婉谢绝。",
    },
    "自慢": {
        "mode": "kanji_read",
        "chunk_ja": "料理が自慢だ",
        "target": "自慢",
        "kana": "じまん",
        "trap_hl": ["じ"],
        "trap_tag": "浊音假朋友",
        "zh_opaque": True,
        "pitch": "⓪",
        "zh": "引以为傲、拿手；炫耀 · 对手艺很自豪",
        "twin": "假朋友：可褒可贬，店の自慢のラーメン（本店招牌拉面）",
        "mnemonic": "“Gym Man(じまん)” 秀出拿手绝活，自豪炫耀，首音浊短 じ → じまん",
        "ja_speak": "じまん。りょうりがじまんだ。",
        "zh_speak": "引以为傲，拿手招牌。",
    },
    "油断": {
        "mode": "kanji_read",
        "chunk_ja": "油断しない",
        "target": "油断",
        "kana": "ゆだん",
        "trap_hl": ["ゆ", "だん"],
        "trap_tag": "短音假朋友",
        "zh_opaque": True,
        "pitch": "⓪",
        "zh": "大意、掉以轻心 · 不掉以轻心",
        "twin": "惯用：油断大敵（大意是最大的敌人）· ゆ 无长音",
        "mnemonic": "“You(ゆ) done(だん)?” 一大意就完了！ゆ 短音不拖长 → ゆだん",
        "ja_speak": "ゆだん。ゆだんしない。",
        "zh_speak": "大意，掉以轻心。",
    },
    "都合": {
        "mode": "kanji_read",
        "chunk_ja": "都合が悪くなる",
        "target": "都合",
        "kana": "つごう",
        "trap_hl": ["ごう"],
        "trap_tag": "浊音长音",
        "zh_opaque": True,
        "pitch": "⓪",
        "zh": "情况、日程方便与否 · 临时不方便",
        "twin": "假朋友：ご都合はいかがですか（您哪天方便？）",
        "mnemonic": "“To go(つごう)” 问日程方不方便走，ごう 浊音拉长 → つごう",
        "ja_speak": "つごう。つごうがわるくなる。",
        "zh_speak": "情况，时间方不方便。",
    },
    "工夫": {
        "mode": "kanji_read",
        "chunk_ja": "やり方を工夫する",
        "target": "工夫",
        "kana": "くふう",
        "trap_hl": ["ふう"],
        "trap_tag": "长音假朋友",
        "zh_opaque": True,
        "pitch": "⓪",
        "zh": "动脑筋、巧思改良 · 琢磨改进做法",
        "twin": "假朋友：不是武术功夫，指花心思琢磨窍门",
        "mnemonic": "“Kung Fu(くふう)” 去掉鼻音，前短 く 后长 ふう，指动脑巧思",
        "ja_speak": "くふう。やりかたをくふうする。",
        "zh_speak": "动脑筋，巧思改良。",
    },
    "納得": {
        "mode": "kanji_read",
        "chunk_ja": "説明に納得する",
        "target": "納得",
        "kana": "なっとく",
        "trap_hl": ["っ"],
        "trap_tag": "促音假朋友",
        "zh_opaque": True,
        "pitch": "⓪",
        "zh": "信服、心里接受 · 对说明心服口服",
        "twin": "中间必带促音 っ：納得がいかない（怎么想都不服气）",
        "mnemonic": "“Nod(なっ) talk(とく)” 听完解释点头心服口服，中间促音 っ",
        "ja_speak": "なっとく。せつめいになっとくする。",
        "zh_speak": "信服，心里接受。",
    },
    "世間": {
        "mode": "kanji_read",
        "chunk_ja": "世間の目",
        "target": "世間",
        "kana": "せけん",
        "trap_hl": ["せ", "けん"],
        "trap_tag": "清音",
        "zh_opaque": False,
        "pitch": "①",
        "zh": "世人、社会舆论 · 旁人眼光",
        "twin": "对比：世界 せかい（世界）· 世間 偏指周遭社会与人言",
        "mnemonic": "“せ + Second(けん)” 同世界的 せ，旁人第二视角 → せけん",
        "ja_speak": "せけん。せけんのめ。",
        "zh_speak": "",
    },
    "様子": {
        "mode": "kanji_read",
        "chunk_ja": "様子を見る",
        "target": "様子",
        "kana": "ようす",
        "trap_hl": ["よう"],
        "trap_tag": "长音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "样子、神态、动向 · 观望情况",
        "twin": "高频搭配：様子を見る（观望情况）· よう 长音",
        "mnemonic": "“Yo!(よう) see(す)” 先看看动静样子，よう 长音拉满 → ようす",
        "ja_speak": "ようす。ようすをみる。",
        "zh_speak": "",
    },
    "表情": {
        "mode": "kanji_read",
        "chunk_ja": "表情が明るくなる",
        "target": "表情",
        "kana": "ひょうじょう",
        "trap_hl": ["ひょう", "じょう"],
        "trap_tag": "双长音",
        "zh_opaque": False,
        "pitch": "③",
        "zh": "表情、神情 · 神情开朗起来",
        "twin": "前后都是长音 ひょう＋じょう，极易少写一个 う",
        "mnemonic": "“表(ひょう)”清 + “情(じょう)”浊，两个长音 う 都别漏 → ひょうじょう",
        "ja_speak": "ひょうじょう。ひょうじょうがあかるくなる。ひょうじょう。",
        "zh_speak": "",
    },
    "印象": {
        "mode": "kanji_read",
        "chunk_ja": "強い印象が残る",
        "target": "印象",
        "kana": "いんしょう",
        "trap_hl": ["しょう"],
        "trap_tag": "长音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "印象 · 留下深刻印象",
        "twin": "固定搭配：印象に残る（留下印象）· しょう 长音",
        "mnemonic": "“In(いん) Show(しょう)” 演出留在脑海里的印象，しょう 长音",
        "ja_speak": "いんしょう。つよいいんしょうがのこる。いんしょう。",
        "zh_speak": "",
    },
    "現象": {
        "mode": "kanji_read",
        "chunk_ja": "不思議な現象",
        "target": "現象",
        "kana": "げんしょう",
        "trap_hl": ["げん", "しょう"],
        "trap_tag": "浊音+长音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "现象 · 奇特现象",
        "twin": "同音词：減少 げんしょう（减少），按语境区分",
        "mnemonic": "“Gain(げん) Show(しょう)” 眼前冒出一场奇特演出，前浊后长 → げんしょう",
        "ja_speak": "げんしょう。ふしぎなげんしょう。",
        "zh_speak": "",
    },
    "絶対": {
        "mode": "kanji_read",
        "chunk_ja": "絶対に諦めない",
        "target": "絶対",
        "kana": "ぜったい",
        "trap_hl": ["っ"],
        "trap_tag": "促音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "绝对、无论如何 · 绝不放弃",
        "twin": "浊音 ぜ 接促音 っ，常配否定 絶対に〜ない",
        "mnemonic": "浊音 Z(ぜ) 重踩促音 っ，后接 たい，绝不妥协 → ぜったい",
        "ja_speak": "ぜったい。ぜったいにあきらめない。ぜったい。",
        "zh_speak": "",
    },
    "発達": {
        "mode": "kanji_read",
        "chunk_ja": "交通が発達する",
        "target": "発達",
        "kana": "はったつ",
        "trap_hl": ["っ"],
        "trap_tag": "促音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "发达、发育发展 · 交通发达",
        "twin": "对比：発展 はってん（发展繁荣）· 均为促音 っ",
        "mnemonic": "“Hot(はっ) touch(たつ)” 交通一路狂飙发达，中间促音 っ → はったつ",
        "ja_speak": "はったつ。こうつうがはったつする。はったつ。",
        "zh_speak": "",
    },
    "発見": {
        "mode": "kanji_read",
        "chunk_ja": "新星を発見する",
        "target": "発見",
        "kana": "はっけん",
        "trap_hl": ["っ"],
        "trap_tag": "促音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "发现 · 发现新星",
        "twin": "注意促音 っ（对比：発言 はつげん 发言，无促音）",
        "mnemonic": "“Hack(はっ) in(けん)” 一黑进去就发现秘密，促音 っ 顿一下",
        "ja_speak": "はっけん。しんせいをはっけんする。",
        "zh_speak": "",
    },
    "実施": {
        "mode": "kanji_read",
        "chunk_ja": "調査を実施する",
        "target": "実施",
        "kana": "じっし",
        "trap_hl": ["っ"],
        "trap_tag": "促音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "实施、开展 · 开展调查",
        "twin": "中间必带促音 っ（对比：事実 じじつ 事实）",
        "mnemonic": "“Jeep(じっ) Ship(し)” 吉普货船齐发落地执行，中间促音 っ → じっし",
        "ja_speak": "じっし。ちょうさをじっしする。",
        "zh_speak": "",
    },
    "実際": {
        "mode": "kanji_read",
        "chunk_ja": "実際に行ってみる",
        "target": "実際",
        "kana": "じっさい",
        "trap_hl": ["っ"],
        "trap_tag": "促音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "实际、实地 · 亲自去看看",
        "twin": "副词常用 実際に（实际上、亲自），带促音 っ",
        "mnemonic": "“This(じっ) side(さい)” 实地站到这边亲眼看，带促音 っ → じっさい",
        "ja_speak": "じっさい。じっさいにいってみる。じっさい。",
        "zh_speak": "",
    },
    "欠席": {
        "mode": "kanji_read",
        "chunk_ja": "会議を欠席する",
        "target": "欠席",
        "kana": "けっせき",
        "trap_hl": ["っ"],
        "trap_tag": "促音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "缺席 · 缺席会议",
        "twin": "反义：出席 しゅっせき（出席）· 都有促音 っ",
        "mnemonic": "跟 出席(しゅっせき) 成对，前字 欠 必带促音 けっ → けっせき",
        "ja_speak": "けっせき。かいぎをけっせきする。けっせき。",
        "zh_speak": "",
    },
    "結果": {
        "mode": "kanji_read",
        "chunk_ja": "試験の結果が出る",
        "target": "結果",
        "kana": "けっか",
        "trap_hl": ["っ"],
        "trap_tag": "促音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "结果 · 考试结果出来了",
        "twin": "中间必带促音 っ：その結果（结果、因此）",
        "mnemonic": "临门一脚 “Kick(けっ) 咔(か)” 踢出最终结果，促音 っ 必顿 → けっか",
        "ja_speak": "けっか。しけんのけっかがでる。けっか。",
        "zh_speak": "",
    },
    "苦労": {
        "mode": "kanji_read",
        "chunk_ja": "若い頃に苦労する",
        "target": "苦労",
        "kana": "くろう",
        "trap_hl": ["ろう"],
        "trap_tag": "长音",
        "zh_opaque": False,
        "pitch": "①",
        "zh": "辛苦、吃苦操劳 · 年轻时吃过苦",
        "twin": "尾音长音 ろう：ご苦労様（辛苦了，上级对下级用）",
        "mnemonic": "“Crew(く) Row(ろう)” 船员埋头苦划桨，尾音 ろう 拉长 → くろう",
        "ja_speak": "くろう。わかいころにくろうする。くろう。",
        "zh_speak": "",
    },
    "常識": {
        "mode": "kanji_read",
        "chunk_ja": "社会の常識を守る",
        "target": "常識",
        "kana": "じょうしき",
        "trap_hl": ["じょう"],
        "trap_tag": "长音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "常识 · 遵守社会常识",
        "twin": "首音长音 じょう，对比：知識 ちしき（知识）",
        "mnemonic": "“Joe(じょう) Seek(しき)” 连普通人 Joe 都懂的常识，じょう 浊长 → じょうしき",
        "ja_speak": "じょうしき。しゃかいのじょうしきをまもる。じょうしき。",
        "zh_speak": "",
    },
    "順番": {
        "mode": "kanji_read",
        "chunk_ja": "順番に並んで待つ",
        "target": "順番",
        "kana": "じゅんばん",
        "trap_hl": ["じゅん", "ばん"],
        "trap_tag": "双浊音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "顺序、次序 · 按顺序排队等",
        "twin": "高频搭配：順番に（按顺序）、順番が回る（轮到次序）",
        "mnemonic": "“June(じゅん) Band(ばん)” 六月乐队按次序排队登台，两字全浊 → じゅんばん",
        "ja_speak": "じゅんばん。じゅんばんにならんでまつ。じゅんばん。",
        "zh_speak": "",
    },
    "話題": {
        "mode": "kanji_read",
        "chunk_ja": "面白い話題が出る",
        "target": "話題",
        "kana": "わだい",
        "trap_hl": ["だい"],
        "trap_tag": "浊音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "话题 · 聊起有趣的话题",
        "twin": "高频搭配：話題になる（成为热门话题）",
        "mnemonic": "聊起劲爆八卦惊呼 “哇(わ) 大(だい)新闻！” → わだい，题读浊音 だい",
        "ja_speak": "わだい。おもしろいわだいがでる。わだい。",
        "zh_speak": "",
    },
    "頼る": {
        "mode": "kanji_read",
        "chunk_ja": "人の力に頼る",
        "target": "頼る",
        "kana": "たよる",
        "trap_hl": ["たよ"],
        "trap_tag": "训读",
        "zh_opaque": False,
        "pitch": "②",
        "zh": "依赖、依靠 · 依靠别人",
        "twin": "对比：頼む たのむ（拜托请求）· 頼る 配助词 に",
        "mnemonic": "“Tired(たよ)” 累到只好依靠别人撑一把 → たよる",
        "ja_speak": "たよる。ひとのちからにたよる。たよる。",
        "zh_speak": "",
    },
    "届ける": {
        "mode": "kanji_read",
        "chunk_ja": "荷物を家に届ける",
        "target": "届ける",
        "kana": "とどける",
        "trap_hl": ["とど"],
        "trap_tag": "训读他动",
        "zh_opaque": True,
        "pitch": "③",
        "zh": "送到、寄达；申报备案 · 把包裹送到家",
        "twin": "自动词：届く とどく（寄到、够得着）",
        "mnemonic": "“To door(とど)” 快递亲自送到家门口 → とどける",
        "ja_speak": "とどける。にもつをいえにとどける。",
        "zh_speak": "送到，送达。",
    },
    "断る": {
        "mode": "kanji_read",
        "chunk_ja": "誘いを断る",
        "target": "断る",
        "kana": "ことわる",
        "trap_hl": ["ことわ"],
        "trap_tag": "训读假朋友",
        "zh_opaque": True,
        "pitch": "③",
        "zh": "拒绝、推辞；预先打招呼 · 拒绝邀请",
        "twin": "假朋友：不是断绝，最常考的意思是拒绝或事先说明",
        "mnemonic": "“Cold wall(ことわ)” 把事一刀切开，礼貌拒绝 → ことわる",
        "ja_speak": "ことわる。さそいをことわる。",
        "zh_speak": "拒绝，推辞。",
    },
    "諦める": {
        "mode": "kanji_read",
        "chunk_ja": "途中で諦めない",
        "target": "諦め",
        "kana": "あきらめる",
        "trap_hl": ["あきら"],
        "trap_tag": "训读",
        "zh_opaque": True,
        "pitch": "④",
        "zh": "放弃、死心 · 不半途而废",
        "twin": "听力高频词：もう諦めた（已经死心放弃了）",
        "mnemonic": "神片名 Akira(あきら) 看透一切彻底死心，加 める → あきらめる",
        "ja_speak": "あきらめる。とちゅうであきらめない。",
        "zh_speak": "放弃，死心。",
    },
    "譲る": {
        "mode": "kanji_read",
        "chunk_ja": "席を譲る",
        "target": "譲る",
        "kana": "ゆずる",
        "trap_hl": ["ゆず"],
        "trap_tag": "训读浊音",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "让座、让给、转让 · 让座",
        "twin": "浊音 ず：席を譲る（让座）、道を譲る（让路）",
        "mnemonic": "递出一颗清香 “柚子(ゆず)” 礼貌谦让给你 → ゆずる，浊音 ず",
        "ja_speak": "ゆずる。せきをゆずる。",
        "zh_speak": "",
    },
    "省く": {
        "mode": "kanji_read",
        "chunk_ja": "手間を省く",
        "target": "省く",
        "kana": "はぶく",
        "trap_hl": ["はぶ"],
        "trap_tag": "训读浊音",
        "zh_opaque": False,
        "pitch": "②",
        "zh": "省去、省略 · 省去麻烦",
        "twin": "高频搭配：手間を省く（省事）、説明を省く（省略说明）",
        "mnemonic": "“Half-book(はぶく)” 把厚书砍掉一半省去废话，浊音 ぶ",
        "ja_speak": "はぶく。てまをはぶく。",
        "zh_speak": "",
    },
    "奪う": {
        "mode": "kanji_read",
        "chunk_ja": "自由を奪われる",
        "target": "奪われ",
        "kana": "うばう",
        "trap_hl": ["うば"],
        "trap_tag": "训读浊音",
        "zh_opaque": False,
        "pitch": "②",
        "zh": "夺走、抢夺 · 被剥夺自由",
        "twin": "常考被动形 奪われる，或 目を奪う（夺人眼球）",
        "mnemonic": "“Uber(うば)” 呼啸而过一把抢走 → うばう，浊音 ば",
        "ja_speak": "うばう。じゆうをうばわれる。うばう。",
        "zh_speak": "",
    },
    "疑う": {
        "mode": "kanji_read",
        "chunk_ja": "自分の目を疑う",
        "target": "疑う",
        "kana": "うたがう",
        "trap_hl": ["うたが"],
        "trap_tag": "训读",
        "zh_opaque": False,
        "pitch": "⓪",
        "zh": "怀疑 · 不敢相信自己的眼睛",
        "twin": "对比：疑問 ぎもん（疑问，名词）· 疑う 是动词",
        "mnemonic": "心里犯嘀咕 “唔(う)，他(た)搞(がう)鬼？” → うたがう",
        "ja_speak": "うたがう。じぶんのめをうたがう。うたがう。",
        "zh_speak": "",
    },
    "あわてる": {
        "mode": "kana_meaning",
        "chunk_ja": "すぐあわてる",
        "target": "あわてる",
        "kana": "あわてる",
        "pitch": "⓪",
        "zh": "慌张、手忙脚乱 · 容易慌张",
        "twin": "汉字写「慌てる」· 搭配：あわてて飛び出す（慌忙冲出去）",
        "mnemonic": "着火急喊 “啊！(あ) Water!(わてる)” 浇水手忙脚乱 → あわてる",
        "ja_speak": "あわてる。すぐあわてる。",
        "zh_speak": "慌张，手忙脚乱。",
    },
    "なまける": {
        "mode": "kana_meaning",
        "chunk_ja": "勉強をなまける",
        "target": "なまける",
        "kana": "なまける",
        "pitch": "③",
        "zh": "偷懒、懈怠 · 偷懒不学习",
        "twin": "汉字写「怠ける」· 搭配：練習をなまける（偷懒不练）",
        "mnemonic": "像 “生(なま)” 鱼瘫着不动，嘴里喊 “哪(な)忙(ま)啊” 摸鱼偷懒 → なまける",
        "ja_speak": "なまける。べんきょうを、なまける。",
        "zh_speak": "偷懒，懈怠。",
    },
    "ふざける": {
        "mode": "kana_meaning",
        "chunk_ja": "人前でふざける",
        "target": "ふざける",
        "kana": "ふざける",
        "pitch": "③",
        "zh": "开玩笑、胡闹、不正经 · 在人前胡闹",
        "twin": "口语发火常说 ふざけるな！（别开玩笑了！）",
        "mnemonic": "“Fool(ふ) joker(ざけ)” 装疯卖傻瞎胡闹 → ふざける",
        "ja_speak": "ふざける。ひとまえでふざける。",
        "zh_speak": "开玩笑，胡闹。",
    },
    "うなずく": {
        "mode": "kana_meaning",
        "chunk_ja": "深くうなずく",
        "target": "うなずく",
        "kana": "うなずく",
        "pitch": "③",
        "zh": "点头表示同意或理解 · 深深点头",
        "twin": "阅读高频动作词：深くうなずく（深深点头）",
        "mnemonic": "边听边低头 “嗯(う)那(な)就(ず)可(く)” 连连点头同意 → うなずく",
        "ja_speak": "うなずく。ふかくうなずく。",
        "zh_speak": "点头同意。",
    },
    "つぶやく": {
        "mode": "kana_meaning",
        "chunk_ja": "小声でつぶやく",
        "target": "つぶやく",
        "kana": "つぶやく",
        "pitch": "③",
        "zh": "小声嘀咕、自言自语 · 低声嘟囔",
        "twin": "在社交平台发短推文也叫 つぶやく",
        "mnemonic": "像一粒粒 “粒(つぶ)” 米碎碎念咕哝，发推文也叫 つぶやく",
        "ja_speak": "つぶやく。こごえでつぶやく。",
        "zh_speak": "小声嘀咕，自言自语。",
    },
    "ほっとする": {
        "mode": "kana_meaning",
        "chunk_ja": "聞いてほっとする",
        "target": "ほっとする",
        "kana": "ほっとする",
        "pitch": "③",
        "zh": "松了一口气、放下心来 · 听说后松口气",
        "twin": "反义：どきどきする（心怦怦跳紧张）",
        "mnemonic": "“Hot(ほっ) tea” 喝口热茶长呼一口气，彻底安心 → ほっとする",
        "ja_speak": "ほっとする。きいてほっとする。",
        "zh_speak": "松了一口气，放下心来。",
    },
    "いらいら": {
        "mode": "kana_meaning",
        "chunk_ja": "渋滞でいらいら",
        "target": "いらいら",
        "kana": "いらいら",
        "pitch": "①",
        "zh": "焦躁、心烦坐立不安 · 堵车心烦",
        "twin": "对比：はらはら（替人捏把汗担心）",
        "mnemonic": "“Irritated(いら)” 堵车急得像热锅蚂蚁心烦气躁 → いらいら",
        "ja_speak": "いらいら。じゅうたいでいらいら。",
        "zh_speak": "焦躁，心烦意乱。",
    },
    "どきどき": {
        "mode": "kana_meaning",
        "chunk_ja": "胸がどきどきする",
        "target": "どきどき",
        "kana": "どきどき",
        "pitch": "①",
        "zh": "心跳加速、紧张忐忑 · 心怦怦直跳",
        "twin": "对比：わくわく（满心期待兴奋）",
        "mnemonic": "心跳声 “咚激咚激(どきどき)” 怦怦直跳，上台前紧张忐忑",
        "ja_speak": "どきどき。むねがどきどきする。",
        "zh_speak": "心跳加速，紧张忐忑。",
    },
    "わくわく": {
        "mode": "kana_meaning",
        "chunk_ja": "心がわくわくする",
        "target": "わくわく",
        "kana": "わくわく",
        "pitch": "①",
        "zh": "兴奋雀跃、满怀期待 · 心里兴奋雀跃",
        "twin": "全正面情绪，常与 楽しみ 搭配",
        "mnemonic": "期待旅行欢呼 “Wow!(わ) Cool!(く)” 兴奋雀跃停不下来 → わくわく",
        "ja_speak": "わくわく。こころがわくわくする。",
        "zh_speak": "满怀期待，兴奋雀跃。",
    },
    "にこにこ": {
        "mode": "kana_meaning",
        "chunk_ja": "にこにこ笑う",
        "target": "にこにこ",
        "kana": "にこにこ",
        "pitch": "①",
        "zh": "笑眯眯、和颜悦色 · 笑眯眯",
        "twin": "对比：にやにや（偷笑、不怀好意地笑）",
        "mnemonic": "面对 Nikon(にこ) 相机笑眯眯，和颜悦色 → にこにこ",
        "ja_speak": "にこにこ。にこにこわらう。",
        "zh_speak": "笑眯眯，和颜悦色。",
    },
    "ざっと": {
        "mode": "kana_meaning",
        "chunk_ja": "ざっと目を通す",
        "target": "ざっと",
        "kana": "ざっと",
        "pitch": "①",
        "zh": "粗略地、大致浏览 · 粗略过一遍",
        "twin": "高频搭配：ざっと見る／ざっと計算する（粗算一下）",
        "mnemonic": "“Zap(ざっ) through” 唰一下粗略扫一遍，不抠细节 → ざっと",
        "ja_speak": "ざっと。ざっとめをとおす。",
        "zh_speak": "粗略地，大致浏览。",
    },
    "そっと": {
        "mode": "kana_meaning",
        "chunk_ja": "そっと閉める",
        "target": "そっと",
        "kana": "そっと",
        "pitch": "⓪",
        "zh": "悄悄地、轻轻地 · 轻轻关上",
        "twin": "对比：こっそり（背着人偷偷摸摸地）· そっと 强调动作轻柔",
        "mnemonic": "“Soft(そっ) touch” 轻手轻脚轻轻把门带上 → そっと",
        "ja_speak": "そっと。そっとしめる。",
        "zh_speak": "悄悄地，轻轻地。",
    },
    "じっと": {
        "mode": "kana_meaning",
        "chunk_ja": "じっと見つめる",
        "target": "じっと",
        "kana": "じっと",
        "pitch": "⓪",
        "zh": "目不转睛地；一动不动地 · 紧盯着看",
        "twin": "搭配：じっと我慢する（咬牙硬忍）、じっと待つ（静静等）",
        "mnemonic": "“直(じっ)盯(と)” 一动不动死盯着看或咬牙硬忍 → じっと",
        "ja_speak": "じっと。じっとみつめる。",
        "zh_speak": "一动不动，目不转睛。",
    },
    "ぐっと": {
        "mode": "kana_meaning",
        "chunk_ja": "ぐっと下がる",
        "target": "ぐっと",
        "kana": "ぐっと",
        "pitch": "⓪",
        "zh": "猛地、大大地；用力一咬牙 · 骤降",
        "twin": "常修饰大幅变化：ぐっと良くなる（一下子好很多）",
        "mnemonic": "“Guts(ぐっ)” 猛地一咬牙发力、大幅骤变 → ぐっと",
        "ja_speak": "ぐっと。ぐっとさがる。",
        "zh_speak": "猛地，大大地。",
    },
    "さっと": {
        "mode": "kana_meaning",
        "chunk_ja": "さっと片付ける",
        "target": "さっと",
        "kana": "さっと",
        "pitch": "⓪",
        "zh": "迅速利落地、麻利地 · 麻利收拾",
        "twin": "强调动作干脆不拖泥带水：さっと拭く（顺手一擦）",
        "mnemonic": "“Snap(さっ)!” 唰的一声麻利利落搞定，绝不拖泥带水 → さっと",
        "ja_speak": "さっと。さっとかたづける。",
        "zh_speak": "迅速利落地，麻利地。",
    },
    "ふと": {
        "mode": "kana_meaning",
        "chunk_ja": "ふと思い出す",
        "target": "ふと",
        "kana": "ふと",
        "pitch": "①",
        "zh": "突然、不经意间 · 突然想起",
        "twin": "高频搭配：ふと思い出す（冷不丁想起）、ふと気づく（猛然发觉）",
        "mnemonic": "像微风 “呼(ふ)” 地轻吹一下，脑海突然不经意闪过念头 → ふと",
        "ja_speak": "ふと。ふとおもいだす。",
        "zh_speak": "突然，不经意间。",
    },
}


_SHINJITAI_TO_ZH = str.maketrans({
    "書": "书", "類": "类", "張": "张", "貯": "贮", "備": "备", "減": "减", "増": "增",
    "続": "续", "終": "终", "電": "电", "駅": "驿", "買": "买", "売": "卖", "読": "读",
    "聞": "闻", "話": "话", "見": "见", "開": "开", "閉": "闭", "帰": "归", "遅": "迟",
    "選": "选", "運": "运", "動": "动", "働": "动", "頼": "赖", "払": "拂", "貸": "贷",
    "返": "返", "変": "变", "決": "决", "調": "调", "覚": "觉", "捨": "舍", "並": "并",
    "残": "残", "渡": "渡", "過": "过", "進": "进", "乗": "乘", "掃": "扫",
    "議": "议", "質": "质", "問": "问", "題": "题", "練": "练", "習": "习", "経": "经",
    "験": "验", "連": "连", "絡": "络", "説": "说", "談": "谈", "約": "约", "準": "准",
    "確": "确", "認": "认", "参": "参", "賛": "赞", "対": "对", "敗": "败", "結": "结",
    "離": "离", "業": "业", "学": "学", "予": "预", "計": "计", "画": "画", "場": "场",
    "関": "关", "係": "系", "特": "特", "別": "别", "簡": "简", "単": "单", "複": "复",
    "雑": "杂", "険": "险", "歴": "历", "済": "济", "際": "际", "来": "来", "時": "时",
    "間": "间", "気": "气", "節": "节", "温": "温", "写": "写", "真": "真",
    "楽": "乐", "薬": "药", "車": "车", "機": "机", "図": "图", "館": "馆", "術": "术",
    "郵": "邮", "銀": "银", "両": "两", "親": "亲", "姉": "姐", "達": "达", "長": "长",
    "課": "课", "医": "医", "試": "试", "宿": "宿", "強": "强", "転": "转", "駐": "驻",
    "飛": "飞", "国": "国", "会": "会", "社": "社", "発": "发", "表": "表", "現": "现",
    "実": "实", "点": "点", "線": "线", "番": "番", "号": "号", "週": "周",
    "曜": "曜", "毎": "每", "当": "当", "本": "本", "体": "体", "頭": "头", "顔": "颜",
    "声": "声", "音": "音", "色": "色", "紙": "纸", "風": "风", "雨": "雨", "雪": "雪",
    "満": "满", "順": "顺", "労": "劳", "遠": "远", "慮": "虑", "無": "无", "断": "断",
    "態": "态", "識": "识", "絶": "绝", "挙": "举", "標": "标", "療": "疗", "伝": "传",
    "統": "统", "観": "观", "証": "证", "拠": "据", "弁": "辩", "護": "护", "誌": "志",
    "競": "竞", "争": "争", "産": "产", "資": "资", "価": "价", "許": "许", "論": "论",
    "導": "导", "築": "筑", "効": "效", "環": "环", "災": "灾", "報": "报", "録": "录",
    "鉄": "铁", "辞": "辞", "齢": "龄", "戦": "战", "処": "处", "広": "广", "権": "权",
    "義": "义", "務": "务", "給": "给", "費": "费", "輸": "输", "貿": "贸", "衛": "卫",
    "規": "规", "数": "数", "総": "总", "監": "监", "優": "优", "顧": "顾", "芸": "艺",
    "響": "响", "択": "择", "責": "责", "記": "记", "憶": "忆", "興": "兴", "構": "构",
    "独": "独", "礼": "礼", "儀": "仪", "評": "评", "貴": "贵", "幹": "干", "員": "员",
    "値": "值", "映": "映", "護": "护", "譲": "让", "奪": "夺", "諦": "谛", "輝": "辉",
    "緒": "绪", "簾": "帘", "徴": "征", "納": "纳", "様": "样", "囲": "围", "組": "组",
    "慣": "惯", "壊": "坏", "隠": "隐", "騒": "骚", "鋭": "锐", "鍵": "键", "拡": "扩",
    "緩": "缓", "継": "继", "締": "缔", "編": "编", "縦": "纵", "縮": "缩", "績": "绩",
    "繊": "纤", "織": "织", "聴": "听", "職": "职", "臓": "脏", "臨": "临", "舗": "铺",
    "葉": "叶", "蔵": "藏", "衝": "冲", "装": "装", "裏": "里", "補": "补", "製": "制",
    "視": "视", "覧": "览", "訳": "译", "診": "诊", "詞": "词", "詩": "诗", "詳": "详",
    "誇": "夸", "語": "语", "誠": "诚", "誤": "误", "請": "请", "諾": "诺", "講": "讲",
    "謝": "谢", "豊": "丰", "財": "财", "貨": "货", "販": "贩", "貫": "贯", "貼": "贴",
    "賀": "贺", "購": "购", "贈": "赠", "跡": "迹", "躍": "跃", "軽": "轻", "較": "较",
    "載": "载", "輪": "轮", "辺": "边", "農": "农", "郷": "乡", "酔": "醉", "鉱": "矿",
    "銅": "铜", "銭": "钱", "鋼": "钢", "錯": "错", "鍋": "锅", "鏡": "镜", "鐘": "钟",
    "門": "门", "閲": "阅", "闘": "斗", "陥": "陷", "陰": "阴", "陸": "陆", "陽": "阳",
    "隊": "队", "階": "阶", "随": "随", "障": "障", "隣": "邻", "難": "难", "雲": "云",
    "霊": "灵", "霧": "雾", "静": "静", "韻": "韵", "項": "项", "須": "须", "預": "预",
    "頑": "顽", "領": "领", "頻": "频", "額": "额", "願": "愿", "飢": "饥", "飯": "饭",
    "飲": "饮", "飼": "饲", "飽": "饱", "飾": "饰", "養": "养", "馬": "马", "駆": "驱",
    "騎": "骑", "驚": "惊", "髪": "发", "魚": "鱼", "鮮": "鲜", "鳥": "鸟", "鳴": "鸣",
    "鶏": "鸡", "塩": "盐", "麗": "丽", "麦": "麦", "麺": "面", "黒": "黑", "黙": "默",
    "歯": "齿", "龍": "龙", "亀": "龟",
})

OPAQUE_KANJI_WORDS = {
    "内緒", "暖簾", "風邪", "支度", "案内", "心配", "我慢", "邪魔", "大事", "大変",
    "大丈夫", "大切", "得意", "苦手", "上手", "下手", "勉強", "残業", "授業", "宿題",
    "都合", "お宅", "一体", "一緒", "始発", "手紙", "娘", "お湯", "湯", "汽車", "怪我",
    "留守", "泥棒", "真面目", "素敵", "平気", "夢中", "無理", "無駄", "油断", "自慢",
    "遠慮", "退屈", "迷惑", "気の毒", "当たり前", "仕方がない", "差し支え", "仲直り",
    "やり直す", "前もって", "後にして", "払う", "任せる", "赤ん坊",
}

# Explicit reading-trap overrides for high-frequency N3 Kanji words outside VOCAB_CARDS:
# (trap_hl_substrings, short_tag, zh_opaque)
KANJI_TRAP_OVERRIDES: dict[str, tuple[list[str], str, bool]] = {
    "種類": (["しゅ"], "短音", False),
    "主張": (["しゅ"], "无促音", False),
    "海外出張": (["っ"], "促音", False),
    "海外出張中": (["っ", "ちゅう"], "促音+不浊", False),
    "私用": (["し"], "短音", False),
    "風邪": (["かぜ"], "熟字训", True),
    "半年": (["とし"], "训读", False),
    "夜中": (["よなか"], "训读", False),
    "三日間": (["っ"], "促音", False),
    "今週中": (["じゅう"], "连浊", False),
    "ダイエット中": (["ちゅう"], "不浊", False),
    "野菜嫌い": (["ぎ"], "连浊", False),
    "旅行先": (["さき"], "不浊", False),
    "人々": (["びと"], "连浊", False),
    "友達": (["だち"], "连浊", False),
    "赤ん坊": (["ぼう"], "浊音", True),
    "貯金": (["ちょ"], "短音", False),
    "準備": (["じゅ", "び"], "短音+浊音", False),
    "案内": (["あんない"], "拨音", True),
    "心配": (["ぱい"], "半浊", True),
    "先輩": (["ぱい"], "半浊", False),
    "結婚": (["っ"], "促音", False),
    "結果": (["っ"], "促音", False),
    "出発": (["っ", "ぱ"], "促音+半浊", False),
    "失敗": (["っ", "ぱ"], "促音+半浊", False),
    "一体": (["っ"], "促音", True),
    "一緒": (["っ", "しょ"], "促音+短音", True),
    "将来": (["しょう"], "长音", False),
    "途中": (["と"], "短音", False),
    "無料": (["む", "りょう"], "短+长音", False),
    "始発": (["し"], "短音", True),
    "部長": (["ぶ", "ちょう"], "短+长音", False),
    "課長": (["か", "ちょう"], "短+长音", False),
    "社長": (["しゃ", "ちょう"], "短+长音", False),
    "医者": (["い", "しゃ"], "短音", False),
    "親切": (["せつ"], "短音", False),
    "支度": (["したく"], "熟字训", True),
    "お宅": (["たく"], "短音", True),
    "都合": (["つごう"], "浊+长音", True),
    "大切": (["せつ"], "短音", True),
    "大丈夫": (["じょうぶ"], "浊+长音", True),
    "我慢": (["がまん"], "浊音", True),
    "邪魔": (["じゃま"], "短音", True),
    "得意": (["とく"], "短音", True),
    "苦手": (["にがて"], "熟字训", True),
    "上手": (["じょうず"], "熟字训", True),
    "下手": (["へた"], "熟字训", True),
    "大人": (["おとな"], "熟字训", False),
    "今朝": (["けさ"], "熟字训", False),
    "昨日": (["きのう"], "熟字训", False),
    "明日": (["あした"], "熟字训", False),
    "今日": (["きょう"], "熟字训", False),
    "人数分": (["ずう"], "长音浊音", False),
    "夕飯": (["ゆう", "はん"], "长音+清音", False),
    "大事": (["じ"], "浊音", True),
    "大変": (["へん"], "不浊", True),
    "元気": (["げん", "き"], "浊+清音", True),
    "天気": (["き"], "清音", False),
    "電車": (["でん", "しゃ"], "浊+短音", False),
    "電話": (["でん"], "浊音", False),
    "約束": (["やく", "そく"], "短音", False),
    "連絡": (["れん", "らく"], "短音", False),
    "説明": (["せつ", "めい"], "短+长音", False),
    "相談": (["そう", "だん"], "长音+浊音", False),
    "練習": (["しゅう"], "长音", False),
    "勉強": (["きょう"], "长音", True),
    "残業": (["ざん", "ぎょう"], "浊+长音", True),
    "授業": (["じゅ", "ぎょう"], "短+长音", True),
    "試験": (["し"], "短音", False),
    "宿題": (["しゅく", "だい"], "短+浊音", True),
    "辞書": (["じ", "しょ"], "浊+短音", False),
}

# Bilingual (CN+EN) pronunciation mnemonics for tracked words & high-frequency N3 reading traps outside VOCAB_CARDS:
PRONUNCIATION_MNEMONICS: dict[str, str] = {
    "辞書": "“G(じ) Show(しょ)” 两拍干脆短音绝不拉长，翻字典查词（对比 辞典 じてん）",
    "ゆっくり": "“You(ゆ) cool(っく)” 不急不躁放慢节奏 → ゆっくり",
    "高い": "仰头看高楼惊呼 “塔(た)开(かい)天了” 又高又贵 → たかい",
    "買い物": "出门买东西：买读 かい、物读 もの → かいもの",
    "しといて": "しておいて 口语吞掉え，“提前弄好(しといて)” 顺嘴省拍",
    "でしょう": "尾音长音 しょう，委婉确认 “对吧(でしょう)”",
    "について": "紧“贴着(ついて)”某个主题聊，意为“关于” → について",
    "よろしい": "比 いい 更正式的 “行(よろしい)”，餐厅店员高频敬语",
    "少し": "“Scoop(すこ)” 只挖一小勺一点点 → すこし",
    "種類": "像“树(しゅ)”的品种，しゅ 短音（对比 書類 しょるい 文件）",
    "主張": "发表“主(しゅ)张(ちょう)”顺畅出口，无促音（对比 出張 しゅっちょう）",
    "海外出張": "出差赶飞机 “Shoot!(しゅっ) 冲(ちょう)” 促音必顿",
    "海外出張中": "出張(しゅっちょう) 带促音，表正在进行用清音 ちゅう",
    "私用": "私(し) 短音绝不拉长 + 用(よう) 长音，前短后长 → しよう",
    "風邪": "吹了“风(かぜ)”着凉感冒，与“风”完全同音 → かぜ",
    "半年": "半(はん) + 训读 年(とし) → はんとし",
    "夜中": "训读 “夜(よ)中(なか)”，半夜三更 → よなか",
    "三日間": "三日(みっか) 带促音 っ，连读三整天 → みっかかん",
    "今週中": "表整个本周期间，中必连浊 じゅう → こんしゅうじゅう",
    "ダイエット中": "表“正在进行中”，中保持清音 ちゅう（不连浊）",
    "野菜嫌い": "后接 嫌い 连浊读 ぎらい → やさいぎらい",
    "旅行先": "旅(りょ) 短 + 行(こう) 长 + 先(さき) 清音不浊 → りょこうさき",
    "人々": "叠词连浊：前清 ひと + 后浊 びと → ひとびと",
    "友達": "“友(とも)” + 连浊 “达(だち)” → ともだち",
    "赤ん坊": "红扑扑小宝宝：赤(あか)ん + 浊长 坊(ぼう) → あかんぼう",
    "貯金": "“Chalk(ちょ) in” 记账存钱，ちょ 短音不拖长 → ちょきん",
    "準備": "“June(じゅん) Be(び)” 提前准备就绪，前浊短 じゅん 后浊 び → じゅんび",
    "案内": "“On(あん) Night(ない)” 夜间导览引路说明 → あんない",
    "心配": "“Shin(しん) Pie(ぱい)” 心里悬着怕烤糊，尾音半浊 ぱい → しんぱい",
    "先輩": "动漫高频 “Senpai(せんぱい)”，配半浊 ぱい",
    "結婚": "系牢婚姻绳结，结读促音 けっ + 婚 こん → けっこん",
    "出発": "“Ship(しゅっ) Pa!(ぱ)” 啪一声起航出发，促音加半浊 → しゅっぱつ",
    "失敗": "“Slip(しっ) Pa!(ぱ)” 脚底一滑啪地摔倒，促音加半浊 → しっぱい",
    "一体": "追问究竟怎么回事，一读促音 いっ + 体 たい → いったい",
    "一緒": "“Itch(いっ) Show(しょ)” 一起看演出，前促音 っ、尾音短拍 しょ → いっしょ",
    "将来": "“Show(しょう) Ride(らい)” 驶向长远将来，前长 しょう → しょうらい",
    "途中": "“Toe(と) Chew(ちゅう)” 途短音 と 绝不拖长，配清音 ちゅう → とちゅう",
    "無料": "“Move(む) Load(りょう)” 免单无负担，前短 む 后长 りょう（对比 有料 ゆうりょう）",
    "始発": "“She(し) Hat(はつ)” 戴帽赶首班车，始短清 し 不拉长 → しはつ",
    "部長": "部(ぶ)短浊 + 長(ちょう)长音 → ぶちょう",
    "課長": "課(か)短清 + 長(ちょう)长音 → かちょう",
    "社長": "社(しゃ)短清 + 長(ちょう)长音 → しゃちょう",
    "医者": "医(い)短 + 者(しゃ)短，前后均无长音 → いしゃ",
    "親切": "“Shin(しん) Set(せつ)” 切读短清音 せつ，热心周到体贴 → しんせつ",
    "支度": "出门前 “湿(し)毛巾擦脸备(たく)好” → したく（打点准备）",
    "お宅": "就是二次元熟词 “Otaku(おたく)”，本义是“府上、贵宅”",
    "大切": "“Tie(たい) Set(せつ)” 系紧心头最珍贵之物，切读短清音 せつ → たいせつ",
    "大丈夫": "大(だい) + 长浊 じょう + ぶ，“没问题”经典三拍 → だいじょうぶ",
    "我慢": "“Guard(が) Man(まん)” 咬牙守住底线慢慢忍耐 → がまん",
    "邪魔": "“Jam(じゃ) Ma(ま)” 堵在路中间碍事打扰 → じゃま",
    "得意": "“Talk(とく) easy” 拿手到张口就来 → とくい（擅长）",
    "苦手": "手一碰到就 “苦(にが)” 着脸 → にがて（不擅长、头疼）",
    "上手": "“Joe(じょう) Zoo(ず)” 驯兽手法高超拿手，前浊长 じょう → じょうず",
    "下手": "手艺拉胯叹气 “Hater(へた) 差劲” → へた（不擅长）",
    "大人": "成熟稳重 “哦(お)都(と)拿(な)得起” 特殊熟字训 → おとな",
    "今朝": "早上吃芝士小吃 “Queso(けさ)” → けさ（今天早上）",
    "昨日": "“Key(き) Note(のう)” 记下昨日笔记，前短 き 后长 のう → きのう",
    "明日": "“啊(あ)是(し)他(た)” 明天见，特殊熟字训 → あした",
    "今日": "一拍长音 “きょ+う” → きょう（今天）",
    "人数分": "数读浊长 ずう + 分读浊 ぶん → にんずうぶん",
    "夕飯": "傍晚长音 “You(ゆう)” + 清音 “饭(はん)” → ゆうはん",
    "大事": "“Dive(だい) G(じ)” 潜心守住重要大事，事必浊音 じ → だいじ",
    "大変": "“Tie(たい) Hen(へん)” 状况棘手不得了，へん 清音不浊 → たいへん",
    "元気": "元(げん) 浊音 + 気(き) 清音，像元气弹 → げんき",
    "天気": "天(てん) 清 + 気(き) 清，两字都不浊 → てんき",
    "電車": "電(でん) 浊 + 車(しゃ) 短音，绝不拖长 → でんしゃ",
    "電話": "電(でん) 浊 + 話(わ) → でんわ",
    "約束": "“Yak(やく) Sock(そく)” 两拍都短促干脆，定好约定 → やくそく",
    "連絡": "“Rent(れん) Lock(らく)” 锁定联络方式，络读清音 らく → れんらく",
    "説明": "“Set(せつ) May(めい)” 摊开讲清，前短 せつ 后长 めい → せつめい",
    "相談": "“Soul(そう) Done(だん)” 促膝长谈商量定案，前长 そう 后浊 だん → そうだん",
    "練習": "練(れん) + 習(しゅう) 长音 → れんしゅう",
    "勉強": "勉(べん) 浊 + 強(きょう) 长音 → べんきょう（学习）",
    "残業": "残(ざん) 浊 + 業(ぎょう) 浊长，加班惨兮兮 → ざんぎょう",
    "授業": "“Juice(じゅ) Go(ぎょう)” 前短浊 じゅ 后长浊 ぎょう，上课听讲 → じゅぎょう",
    "試験": "“Ship(し) Can(けん)” 试短音 し 绝不拉长，加 けん → しけん",
    "宿題": "“Shook(しゅく) Dive(だい)” 一头扎进作业堆，前短后浊 → しゅくだい",
    # Podcast Spotlight & N3/N2 Public Affairs Cultural Sound Anchors (omakase-style!)
    "国会": "“Cook(こっ) Kai(かい)” 顿一拍进议会，国 必有促音 こっ → こっかい",
    "記者": "武士 “Key(き) Shot(しゃ)” 抢拍头条，两拍都短促绝不拖长 → きしゃ",
    "習慣": "联想日本名杂志《週刊文春》同音 “Shūkan(しゅうかん)”，每周养成习惯，前长 しゅう",
    "安全": "“Un(あん)-Zen(ぜん)” 禅定安稳，全 浊音 ぜん → あんぜん",
    "官僚": "“Can(かん) Load(りょう)” 官僚体系层层压担子，僚拉长 りょう → かんりょう",
    "市場": "“She(し) Joe(じょう)” 逛市场，市 短音 し + 场 浊长 じょう → しじょう",
    "設計": "“Set(せっ) K(けい)” 蓝图定案，设 促音 せっ + 计 长音 けい → せっけい",
    "現代": "“Gain(げん) Dive(だい)” 一头扎进现代潮流，两字全浊 → げんだい",
    "構造": "“Co(こう) Zone(ぞう)” 核心架构，前后双长音 こう・ぞう（造必浊）",
    "都市": "“To(と) She(し)” 两拍极短干脆，都 短音 と 绝不拖成 とう → とし",
    "図書館": "“Toe(と) Show(しょ) Can(かん)” 图 と 书 しょ 都极短促绝不拉长 → としょかん",
    "博物館": "“Hack(はく) Boots(ぶつ) Can(かん)” 展出古董文物，物读浊音 ぶつ → はくぶつかん",
    "制度": "“Say(せい) Do(ど)” 定好规矩照着做，前长 せい 后浊 ど → せいど",
    "政府": "“Safe(せいふ)” 管国家安全，政 长音 せい + 府 短清 ふ → せいふ",
    "政治": "“Say(せい) G(じ)” 议政，政 长音 せい + 治 浊音 じ → せいじ",
    "選挙": "“Send(せん) Kyo(きょ)” 投出选票，举读极短清音 きょ 不拉长 → せんきょ",
    "政策": "“Say(せい) Sack(さく)” 出台一袋政策，政 长音 せい + 策 短音 さく",
    "改革": "“Kite(かい) Calc(かく)” 大刀阔斧改写蓝图，革读清音 かく → かいかく",
    "法律": "“Ho(ほう) Ritz(りつ)” 酒店规矩，法 长音 ほう + 律 りつ → ほうりつ",
    "裁判": "日剧《白色巨塔》法庭高频 “Sign(さい) Ban(ばん)” 宣判，判 浊音 ばん → さいばん",
    "契約": "“K(けい) Yak(やく)” 签合同，契 长音 けい + 约 短音 やく → けいやく",
    "歴史": "“Re(れ) Key(き) She(し)” 翻开历史钥匙，三拍全短清 → れきし",
    "経済": "“K(けい) Zai(ざい)” 算经济账，前长 けい + 济 浊音 ざい → けいざい",
    "社会": "联想日剧《社畜》同头 “Sha(しゃ) Kai(かい)”，社 短音 しゃ 绝不拉长",
    "企業": "“Key(き) Go(ぎょう)” 前极短 き 后浊长 ぎょう（同 授業/残業）→ きぎょう",
    "産業": "産(さん) 清 + 業(ぎょう) 浊长 → さんぎょう",
    "競争": "“Kyō(きょう) So(そう)” 赛跑争先，前后双长音 きょう・そう",
    "投資": "“Toe(とう) She(し)” 投钱，投 长音 とう + 资 短清 し → とうし",
    "利益": "“Re(り) E-Key(えき)” 收益钥匙，三拍全短清 → りえき",
    "物価": "“Book(ぶっ) Car(か)” 东西涨价，物 浊促 ぶっ + 价 清短 か → ぶっか",
    "税金": "税(ぜい) 浊长 + 金(きん) 清，日本消费税常听 → ぜいきん",
    "年金": "“Name(ねん) King(きん)” 养老金，金读清音 きん 不浊 → ねんきん",
    "保険": "“Ho(ほ) Ken(けん)” 护着安全，保 短清 ほ 绝不拉长 → ほけん",
    "研究": "“Ken(けん) Q(きゅう)” 爱提问题搞科研，究 长音 きゅう → けんきゅう",
    "実験": "“Jeep(じっ) Ken(けん)” 试车做实验，实 浊促 じっ → じっけん",
    "発明": "“Hat(はつ) May(めい)” 灵感冒泡搞发明，前短清 はつ 后长 めい → はつめい",
    "発見": "“Hack(はっ) in(けん)” 一黑进去就发现秘密，促音 っ 顿一下 → はっけん",
    "開発": "“Kai(かい) Hat(はつ)” 摘帽搞开发，发 清短 はつ → かいはつ",
    "特許": "“Tok(とっ) Kyo(きょ)” 特别许可，特 促音 とっ + 许 短清 きょ → とっきょ",
    "論文": "“Ron(ろん) Bun(ぶん)” 写文章，文 浊音 ぶん → ろんぶん",
    "教授": "《白色巨塔》“财前教授 ざいぜんきょうじゅ”，教 长 きょう + 授 短浊 じゅ",
    "博士": "联想动漫“阿笠博士 はかせ”，熟词特殊读音 はかせ 绝不读 はくし",
    "電池": "電(でん) 浊 + 池(ち) 短清 → でんち",
    "半導体": "半(はん) + 導(どう) 浊长 + 体(たい) → はんどうたい",
    "材料": "材(ざい) 浊 + 料(りょう) 长（同 料理 りょうり）→ ざいりょう",
    "資源": "“She(し) Gain(げん)” 挖资源，资 短清 し + 源 浊音 げん → しげん",
    "建築": "“Ken(けん) Cheek(ちく)” 盖房子，筑 短清 ちく → けんちく",
    "標準": "“Pure(ひょう) June(じゅん)” 标长音 ひょう 配浊短 じゅん → ひょうじゅん",
    "効率": "“Core(こう) Ritz(りつ)” 核心效率，效 长音 こう + 率 りつ → こうりつ",
    "品質": "“Hin(ひん) She-tsu(しつ)” 挑品质，品 清音 ひん + 质 しつ → ひんしつ",
    "環境": "“Can(かん) Kyō(きょう)” 环绕四周，境 长音 きょう → かんきょう",
    "気候": "“Key(き) Call(こう)” 气短清 き 配长音 こう → きこう",
    "災害": "“Sigh(さい) Guy(がい)” 叹气遇灾，害 浊音 がい → さいがい",
    "地震": "日本警报高频 “G(じ) Shin(しん)”，地 浊短 じ + 震 清 しん → じしん",
    "医療": "“E(い) Load(りょう)” 医短清 い 绝不拉长，配长音 りょう → いりょう",
    "治療": "“Cheese(ち) Load(りょう)” 治读短清 ち（区别政治 じ）配长音 りょう → ちりょう",
    "健康": "“Ken(けん) Core(こう)” 身体硬朗，康 长音 こう → けんこう",
    "伝統": "伝(でん) 浊 + 統(とう) 长音 → でんとう",
    "世代": "“Set(せ) Dice(だい)” 每代人掷出自己的骰子，世短清 せ → せだい",
    "国際": "“Cook(こく) Sigh(さい)” 国短清 こく 配 さい（对比国会 こっかい 有促音）→ こくさい",
    "国民": "“Cook(こく) Mean(みん)” 国短清 こく 配 民 みん → こくみん",
    "市民": "“Ship(し) Mean(みん)” 市短清 し 配 民 みん → しみん",
    "人口": "人(じん) 浊 + 口(こう) 长音 → じんこう",
    "外交": "“Guy(がい) Call(こう)” 出门谈判，外 浊 がい + 交 长 こう → がいこう",
    "平和": "“Hey(へい) Wa(わ)” 和气生财，平 长音 へい + 和 わ → へいわ",
    "自由": "“G(じ) You(ゆう)” 自由自在，自 浊短 じ + 由 长 ゆう → じゆう",
    "見直す": "“看(み) + 修好(なおす)” 重新审视、刮目相看，重头看清 → みなおす",
    "割り切る": "把事劈开(わり)一刀切到底(きる)，想通果断不纠结 → わりきる",
    "引き受ける": "“拉过来(ひき) + 接住(うける)” 欣然接下重任 → ひきうける",
    "ひたすら": "“Hit a(ひた) slam(すら)” 一门心思猛冲死磕到底 → ひたすら",
    "かえって": "像“返(かえ)って”反弹回来，本来想省事结果“反而”适得其反 → かえって",
    # --- Full 165 Immersion Vocab Bilingual Reading Locks (259/259 = 100% coverage) ---
    "首相": "“Shoe(しゅ) Show(しょう)” 首相登台亮相 → しゅしょう",
    "権利": "“Can(けん) Reach(り)” 有权就能做到 → けんり",
    "義務": "“Give(ぎ) Move(む)” 应尽义务别推脱 → ぎむ",
    "赤字": "赤 训读 あか + 字 浊 じ：红(あか)字记账就是亏损赤字 → あかじ",
    "補助金": "“Hold(ほ) Joe(じょ) King(きん)” 政府给钱兜底 → ほじょきん",
    "給料": "“Queue(きゅう) Load(りょう)” 排队等长长一笔工资 → きゅうりょう",
    "消費": "“Show(しょう) Fee(ひ)” 买买买付消费账单 → しょうひ",
    "生産": "“Say(せい) Sun(さん)” 工厂日日不停生产 → せいさん",
    "流通": "双长音 りゅう+つう：水流(りゅう)一路畅通(つう)无阻 → りゅうつう",
    "輸出": "“You(ゆ) Shoot(しゅつ)” 往外发射出口，千万别拉长 → ゆしゅつ",
    "輸入": "“You(ゆ) New(にゅう)” 进口新货，前短后长 → ゆにゅう",
    "貿易": "“Boat(ぼう) Exit(えき)” 货船出海做贸易 → ぼうえき",
    "金融": "“King(きん) You(ゆう)” 资金融通，融读长音 ゆう → きんゆう",
    "株価": "“Car(か) Boom(ぶ) Car(か)” 股价飙升 → かぶか",
    "コスト": "“Cost” 直接音译，尾音 卜(ト) 轻收 → コスト",
    "リスク": "“Risk” 直接音译，S+K 拆成 ス+ク → リスク",
    "データ": "“Data” 拉长第一拍 デー + 短 タ → データ",
    "システム": "“System” 四拍轻快读 シ・ス・テ・ム → システム",
    "エネルギー": "德语 “Energie”，尾音 ギー 拉长，别按英语读成エナジー → エネルギー",
    "ルール": "“Rule” 首拍拉长 ルー + 短 ル → ルール",
    "ストレス": "“Stress” 四拍读 ス・ト・レ・ス → ストレス",
    "スマホ": "“Smart Phone” 日式缩略，三拍干脆读 ス・マ・ホ → スマホ",
    "衛星": "“A(えい) Say(せい)” 天上发信号的卫星 → えいせい",
    "速度": "“Sock(そく) Do(ど)” 踩下油门加速度 → そくど",
    "規模": "“Key(き) Board(ぼ)” 格局规模有多大 → きぼ",
    "数字": "“Sue(すう) G(じ)” 报出一串长数字 → すうじ",
    "統計": "“Toe(とう) K(けい)” 汇总全部数据统计 → とうけい",
    "平均": "“Hey(へい) King(きん)” 拉平到均线 → へいきん",
    "台風": "“Typhoon(たいふう)” 本身就是台风音译，尾音 ふう 拉长 → たいふう",
    "患者": "“Can(かん) Jar(じゃ)” 住院病人，者必浊读 じゃ → かんじゃ",
    "文化": "“Boom(ぶん) Car(か)” 历史沉淀的文化 → ぶんか",
    "未来": "“Me(み) Ride(らい)” 奔向未来 → みらい",
    "時代": "“Jedi(じだい)” 《星战》绝地武士词源正是日本时代剧 → じだい",
    "高齢化": "双长音 こう+れい + か：高(こう)龄(れい)一路拉长老龄化 → こうれいか",
    "少子化": "“Show(しょう) She(し) Car(か)” 孩子越来越少 → しょうしか",
    "移民": "“E(い) Mean(みん)” 跨国迁徙的移民 → いみん",
    "戦争": "“Send(せん) Sword(そう)” 硝烟起战争来 → せんそう",
    "武器": "“Book(ぶ) Key(き)” 手握利器 → ぶき",
    "危険": "“Key(き) Can(けん)” 警报响起有危险 → きけん",
    "危機": "“Key-Key(きき)” 危机时刻连按两次警报 → きき",
    "事故": "“G(じ) Co(こ)” 突发意外事故 → じこ",
    "事件": "“G(じ) Can(けん)” 刑事大案事件 → じけん",
    "犯罪": "“Hand(はん) Sigh(ざい)” 伸手犯事成犯罪 → はんざい",
    "警察": "“K(けい) Sat(さつ)” 巡逻警察 → けいさつ",
    "証拠": "“Show(しょう) Code(こ)” 亮出铁证 → しょうこ",
    "弁護士": "“Ben(べん) Go(ご) See(し)” 辩护律师上庭 → べんごし",
    "作品": "“Sack(さく) Hint(ひん)” 匠心作品 → さくひん",
    "小説": "“Show(しょう) Set(せつ)” 铺开一部长篇小说 → しょうせつ",
    "監督": "“Can(かん) Talk(とく)” 导演总管全场发号施令 → かんとく",
    "俳優": "“Hi(はい) You(ゆう)” 镁光灯下的演员 → はいゆう",
    "舞台": "“Boo(ぶ) Tie(たい)” 登台谢幕的舞台 → ぶたい",
    "現場": "“Gain(げん) Bar(ば)” 第一现场直击，场训读 ば → げんば",
    "雑誌": "“Zap(ざっ) She(し)” 咔嚓翻开一本杂志，必停促音 → ざっし",
    "番組": "“Bang(ばん) Gummy(ぐみ)” 电视一档节目，组连浊 ぐみ → ばんぐみ",
    "放送": "“Hall(ほう) Soul(そう)” 电波广播一路拉长 → ほうそう",
    "報道": "“Hall(ほう) Door(どう)” 新闻报道追踪到底 → ほうどう",
    "会議": "“Kite(かい) Gear(ぎ)” 开会商议 → かいぎ",
    "記録": "“Key(き) Lock(ろく)” 锁进档案做记录 → きろく",
    "資料": "“She(し) Load(りょう)” 整理厚厚一沓资料，前短后长 → しりょう",
    "情報": "“Joe(じょう) Hall(ほう)” 情报消息四面传来 → じょうほう",
    "空港": "“Cool(くう) Call(こう)” 飞机起降的大机场 → くうこう",
    "交通": "“Call(こう) Two(つう)” 道路交通畅通无阻 → こうつう",
    "顧客": "“Co(こ) Catch(きゃく)” 留住每一位顾客 → こきゃく",
    "教育": "“Cure(きょう) Ink(いく)” 十年树木百年教育 → きょういく",
    "哲学": "“Test(てつ) Guy(がく)” 追问终极的哲学 → てつがく",
    "文学": "“Boom(ぶん) Guy(がく)” 书卷气息的文学 → ぶんがく",
    "芸術": "“Gaze(げい) Juice(じゅつ)” 凝视美感迸发艺术灵感 → げいじゅつ",
    "宗教": "“Shoe(しゅう) Cure(きょう)” 绵延千年的宗教 → しゅうきょう",
    "試合": "“She(し) Eye(あい)” 赛场四目相对打比赛 → しあい",
    "観客": "“Can(かん) Catch(きゃく)” 满场看球观众 → かんきゃく",
    "原因": "“Gain(げん) In(いん)” 追查内在原因 → げんいん",
    "影響": "“A(えい) Cure(きょう)” 深远绵长的影响 → えいきょう",
    "関係": "“Can(かん) K(けい)” 彼此相连的关系 → かんけい",
    "条件": "“Joe(じょう) Can(けん)” 满足这几条条件 → じょうけん",
    "変化": "“Hen(へん) Car(か)” 局势发生明显变化 → へんか",
    "解決": "“Kite(かい) Cuts(けつ)” 一刀斩乱麻解决 → かいけつ",
    "対策": "“Tie(たい) Sack(さく)” 拿出应对对策 → たいさく",
    "計画": "“K(けい) Calc(かく)” 列好计算蓝图定计划 → けいかく",
    "調査": "“Chore(ちょう) Saw(さ)” 把线索查清看透，前长后短 → ちょうさ",
    "判断": "“Hand(はん) Done(だん)” 拍板定案做判断 → はんだん",
    "選択": "“Send(せん) Tack(たく)” 做出关键选择 → せんたく",
    "議論": "“Gear(ぎ) Long(ろん)” 激烈争论讨论 → ぎろん",
    "意見": "“E(い) Can(けん)” 亮出个人意见 → いけん",
    "批判": "“He(ひ) Hand(はん)” 指出毛病来批判 → ひはん",
    "責任": "“Sec(せき) Nin(にん)” 扛在肩上的责任 → せきにん",
    "経験": "“K(けい) Can(けん)” 积累长久经验 → けいけん",
    "記憶": "“Key(き) Oak(おく)” 刻在树轮里的记忆 → きおく",
    "秘密": "“He(ひ) Meets(みつ)” 悄悄藏起的秘密 → ひみつ",
    "価値": "“Car(か) Cheese(ち)” 真正值钱的价值 → かち",
    "立場": "立 たち + 场 浊 ば：站(たち)在哪个位置(ば)就是立场 → たちば",
    "興味": "“Cure(きょう) Me(み)” 提得起兴趣 → きょうみ",
    "努力": "“Do(ど) Look(りょく)” 咬牙使劲努力 → どりょく",
    "成功": "“Say(せい) Call(こう)” 一路走通迎成功 → せいこう",
    "目標": "“Mock(もく) Pure(ひょう)” 盯准靶心目标 → もくひょう",
    "目的": "“Mock(もく) Tech(てき)” 奔着明确目的去 → もくてき",
    "方法": "双长音 ほう+ほう：两个长 ほう 连读，总有门道好方法 → ほうほう",
    "方向": "“Hall(ほう) Call(こう)” 看准前进大方向 → ほうこう",
    "現実": "“Gain(げん) Jeans(じつ)” 脚踩冰冷现实 → げんじつ",
    "理想": "“Re(り) Soul(そう)” 心中远大理想 → りそう",
    "矛盾": "“Moo(む) June(じゅん)” 自相冲突的矛盾 → むじゅん",
    "限界": "“Gain(げん) Kite(かい)” 逼到极限边界 → げんかい",
    "本質": "“Home(ほん) Seat(しつ)” 看穿底层本质 → ほんしつ",
    "背景": "“Hi(はい) K(けい)” 藏在背后的大背景 → はいけい",
    "信用": "“Shine(しん) Yo(よう)” 擦亮招牌攒一辈子的信用，よう 长音 → しんよう",
    "勇気": "“You(ゆう) Key(き)” 鼓起长长的勇气 → ゆうき",
    "後悔": "“Call(こう) Kite(かい)” 事后拍大腿后悔 → こうかい",
    "誤解": "“Go(ご) Kite(かい)” 听岔了闹误会 → ごかい",
    "不安": "“Foot(ふ) On(あん)” 脚下踩虚悬空，心里七上八下不安 → ふあん",
    "独立": "“Doc(どく) Ritz(りつ)” 自立门户去独立 → どくりつ",
    "平等": "“Bio(びょう) Door(どう)” 门前人人平等，平浊 びょう → びょうどう",
    "正義": "“Say(せい) Gear(ぎ)” 挺身守住正义 → せいぎ",
    "秩序": "“Chits(ちつ) Joe(じょ)” 筹码按格排齐的秩序，前短后浊 → ちつじょ",
    "予約": "“Yo(よ) Yak(やく)” 提前占好预约位 → よやく",
    "礼儀": "“Ray(れい) Gear(ぎ)” 鞠躬待客的礼仪 → れいぎ",
    "態度": "“Tie(たい) Do(ど)” 摆出来的态度 → たいど",
    "気持ち": "气 き + 持 もち：心里捧着(もち)的那份心情 → きもち",
    "余裕": "“Yo(よ) You(ゆう)” 游刃有余的从容，前短后长 → よゆう",
    "期待": "“Key(き) Tie(たい)” 满怀希望的期待 → きたい",
    "感謝": "“Can(かん) Shah(しゃ)” 真心实意道谢 → かんしゃ",
    "不満": "“Full(ふ) Man(まん)” 满肚子牢骚塞不下，ふ 短音 → ふまん",
    "状況": "“Joe(じょう) Cure(きょう)” 眼下整体局势状况 → じょうきょう",
    "事情": "事 浊短 じ + 情 长 じょう：前短 じ 后长 じょう，背后另有隐情 → じじょう",
    "想像": "“Soul(そう) Zone(ぞう)” 脑海展开长长想象，像必浊 ぞう → そうぞう",
    "評価": "“Pure(ひょう) Car(か)” 亮出打分评价，前长后短 → ひょうか",
    "確認": "“Calc(かく) in(にん)” 算清核对一遍再确认 → かくにん",
    "貴重": "“Key(き) Chore(ちょう)” 稀罕珍贵，前短后长 → きちょう",
    "世界": "“Set(せ) Kite(かい)” 放眼整个世界 → せかい",
    "会社": "“Kite(かい) Shah(しゃ)” 上班打卡的公司 → かいしゃ",
    "時間": "“G(じ) Can(かん)” 滴答流逝的时间 → じかん",
    "ニュース": "“News” 首拍拗长 ニュー + 短 ス → ニュース",
    "テレビ": "“Television” 缩略，三拍干脆读 テ・レ・ビ → テレビ",
    "新聞": "“Scene(しん) Boom(ぶん)” 晨间炸出最新现场新闻的报纸 → しんぶん",
    "新幹線": "新 しん + 干 かん + 线 せん：三组 ん 韵一路飞驰新干线 → しんかんせん",
    "スーパー": "“Supermarket” 缩略，两拍全拉长 スー・パー → スーパー",
    "コンビニ": "“Convenience Store” 缩略，四拍读 コ・ン・ビ・ニ → コンビニ",
    "工場": "“Call(こう) Joe(じょう)” 机器轰鸣的大工厂 → こうじょう",
    "社員": "“Shah(しゃ) In(いん)” 公司正式员工 → しゃいん",
    "値段": "“Net(ね) Done(だん)” 标牌上的价格，记住 ね 训读 → ねだん",
    "技術": "“Gear(ぎ) Juice(じゅつ)” 双浊音过硬技术 → ぎじゅつ",
    "科学": "“Car(か) Guy(がく)” 严谨实验科学 → かがく",
    "銀行": "“Gin(ぎん) Call(こう)” 存钱取钱的银行 → ぎんこう",
    "病院": "“Bio(びょう) In(いん)” 病字必拉长 びょう，区别美容院 → びょういん",
    "家族": "“Car(か) Zone(ぞく)” 围坐一桌的家人 → かぞく",
    "おにぎり": "“握(にぎ)り” 加上礼貌 お，双手捏出来的饭团 → おにぎり",
    "弁当": "“Ben(べん) Toe(とう)” 午休打开的便当 → べんとう",
    "コーヒー": "荷兰语 “Koffie”，两拍全拉长 コー・ヒー → コーヒー",
    "音楽": "“On(おん) Guy(がく)” 耳边响起音乐 → おんがく",
    "旅行": "“Rio(りょ) Call(こう)” 背起行囊去旅行，前短后长 → りょこう",
    "映画": "“A(えい) Guy(が)” 银幕大片电影 → えいが",
    "ホテル": "“Hotel” 三拍轻读 ホ・テ・ル → ホテル",
    "宇宙": "“Ooh(う) Chew(ちゅう)” 浩瀚宇宙，前短后长 → うちゅう",
    "漫画": "“Man(まん) Guy(が)” 翻页停不下的漫画 → まんが",
    "薬": "“Cool(く) Three(すり)” 饭后喝下三粒药 → くすり",
    "おでん": "“田乐” 简称 お+でん，冬夜热腾腾的关东煮 → おでん",
    "ラーメン": "“拉面(ラー・メン)” 首拍拉长音 → ラーメン",
    "パン": "葡语 “Pão” 音译，一拍干脆读 パン → パン",
    "車": "“Crew(くる) Ma(ま)” 车轮滚滚向前 → くるま",
    "飛行機": "飞 短 ひ + 行 长 こう + 机 短 き：短-长-短 节拍起飞 → ひこうき",
    "地下鉄": "地 ち + 下 か + 铁 てつ：地下铁道三拍清脆读 → ちかてつ",
    "学生": "“Guy(がく) Say(せい)” 校园里的学生 → がくせい",
    "店員": "“Ten(てん) In(いん)” 柜台微笑的店员 → てんいん",
    "料理": "“Load(りょう) Re(り)” 端上一盘精致料理，前长后短 → りょうり",
    "生活": "“Say(せい) Cuts(かつ)” 日复一日的柴米生活 → せいかつ",
    "ラジオ": "“Radio(ラジオ)” 三拍顺口读 → ラジオ",
    "バス": "“Bus(バス)” 两拍干脆读 → バス",
    # Tier 1f N2 Adult Immersion Core (26 words)
    "根拠": "“Cone(こん) Cure(きょ)” 拿稳圆锥底座一样的铁证依据 → こんきょ",
    "前提": "“Zen(ぜん) Tay(てい)” 谈事之前先摆稳的禅意前提，后长 てい → ぜんてい",
    "方針": "“Hoe(ほう) Shin(しん)” 指明方向的舵盘指南针，前长 ほう → ほうしん",
    "傾向": "“Kay(けい) Call(こう)” 顺势倾斜的趋势走向，双长音 → けいこう",
    "課題": "“Car(か) Day(だい)” 摆在案头等攻克的课题，注意后浊 だい → かだい",
    "成果": "“Say(せい) Car(か)” 跑出漂亮成绩单的成果，前长后短 → せいか",
    "役割": "“Yak(やく) Worry(わり)” 各司其职挑起担子的角色与作用 → やくわり",
    "観点": "“Can(かん) Ten(てん)” 站在高处打量全局的视角观点 → かんてん",
    "把握": "“Ha(は) Arc(あく)” 一把圈住全局脉络牢牢掌握 → はあく",
    "検討": "“Ken(けん) Toe(とう)” 逐条推敲反复商讨，后长 とう → けんとう",
    "維持": "“E(い) G(じ)” 像节拍器稳住节奏持续维持，双短音 → いじ",
    "確保": "“Card(かく) Hold(ほ)” 提前把名额资源稳稳扣在手里确保 → かくほ",
    "普及": "“Who(ふ) Cue(きゅう)” 传遍大街小巷广泛普及，前短后长 → ふきゅう",
    "軽減": "“Kay(けい) Gain(げん)” 卸下重担轻松减轻，前长后浊 → けいげん",
    "削減": "“Sack(さく) Gain(げん)” 挥刀砍掉冗余开支的削减，后浊 げん → さくげん",
    "実現": "“Gits(じつ) Gain(げん)” 把蓝图落地成真的实现，双浊音 → じつげん",
    "慎重": "“Scene(しん) Chow(ちょう)” 步步看清局势再落脚的慎重，后长 ちょう → しんちょう",
    "徹底": "“Ted(てっ) Tay(てい)” 促音加长音一路干到底的彻底 → てってい",
    "妥協": "“Dark(だ) Kyoe(きょう)” 各退一步达成折中的妥协，前浊后长 → だきょう",
    "犠牲": "“Gear(ぎ) Say(せい)” 为大局舍小我的牺牲，前浊后长 → ぎせい",
    "貢献": "“Call(こう) Ken(けん)” 默默添砖加瓦做贡献，前长 こう → こうけん",
    "転換": "“Ten(てん) Can(かん)” 调转航向开启新局面的转型 → てんかん",
    "仕組み": "“She(し) Crew(く) Me(み)” 环环相扣运转起来的底层机制 → しくみ",
    "割合": "“Worry(わり) Eye(あい)” 一眼切分清楚份额的比例 → わりあい",
    "水準": "“Sway(すい) June(じゅん)” 用标尺量齐的高低水准，后浊 じゅん → すいじゅん",
    "制約": "“Say(せい) Yak(やく)” 划下边界条条框框的制约限制，前长后短 → せいやく",
    "行く": "“E(い) Go(く)” 抬脚出发去往目的地 → いく",
    "閉める": "“She(し) mare(める)” 随手把门窗紧紧合严关上 → しめる",
    "する": "“Sue(す) do(る)” 挽起袖子动手去做 → する",
}


_N2_CURATED_MN_CACHE: dict[str, str] | None = None


def _get_n2_curated_mnemonic(word: str) -> str:
    global _N2_CURATED_MN_CACHE
    if _N2_CURATED_MN_CACHE is None:
        cache: dict[str, str] = {}
        try:
            from n2_prep.n2_vocab_architecture import (
                N2_CURATED_MNEMONICS as _N2_CM,
                N2_FALSE_FRIENDS_AND_TRAPS as _N2_FF,
                N3_CARRYOVER_READING_WORDS as _N3_CO,
            )
            for k, v in (_N2_CM or {}).items():
                if k and v:
                    cache[str(k).strip()] = str(v).strip()
            for row in (_N2_FF or []):
                if row and row[0] and row[4] and row[0] not in cache:
                    cache[str(row[0]).strip()] = str(row[4]).strip()
            for row in (_N3_CO or []):
                if row and row[0] and row[4] and row[0] not in cache:
                    cache[str(row[0]).strip()] = str(row[4]).strip()
        except Exception:
            pass
        _N2_CURATED_MN_CACHE = cache
    return _N2_CURATED_MN_CACHE.get(str(word or "").strip(), "")


def get_pronunciation_mnemonic(word: str, head: str = "") -> str:
    """Resolve curated bilingual (CN+EN) pronunciation mnemonic by surface or dictionary headword."""
    for cand in (str(word or "").strip(), str(head or "").strip()):
        if not cand:
            continue
        vc = VOCAB_CARDS.get(cand)
        if vc and vc.get("mnemonic"):
            return str(vc["mnemonic"]).strip()
        if cand in PRONUNCIATION_MNEMONICS:
            return PRONUNCIATION_MNEMONICS[cand]
        n2_mn = _get_n2_curated_mnemonic(cand)
        if n2_mn:
            return n2_mn
    return ""


# Hand-tuned speech lines for mnemonics whose visual notation needs extra natural phrasing when spoken aloud.
SPOKEN_MNEMONIC_OVERRIDES: dict[str, str] = {
    "書類": "短拍 Show 一下文件就收，绝不拉长，没有长音。",
    "出張": "出差赶飞机，Shoot 冲，顿半拍起飞，中间有促音。",
    "内緒": "Nice, shh，嘘！短促收尾保密，尾音绝不拉长。",
    "貯める": "他没花，工资一分没花全攒下来。",
    "沈む": "沉入水底，Shh, zoom，悄声往深处坠，注意浊音ず。",
    "輝く": "首清次浊，卡嘎耀酷，像闪光灯咔嘎闪耀。",
    "任せる": "日料喊 Omakase 主厨全权包办，去掉お就是まかせる。",
    "代表": "大读だい，表读清音ひょう不浊化，挺身代表发言。",
    "続く": "前清つ，后浊づ，连步紧跟不停歇，第二拍必连浊。",
    "仲直り": "仲是关系，直是修好，吵闹完重新修好。",
    "次々に": "两个次原样连读，中间绝不额外连浊。",
    "疑問": "Geek man? 极客老兄满脸问号追问，首音浊短ぎ。",
    "指示": "前清し，后浊じ，两拍干脆短音，发号施令绝不拖长。",
    "予算": "短促喊一声 Yo 算账，开头よ绝不拖长。",
    "通勤": "通勤路长，首拍つう拖长不读短，后接きん。",
    "発表": "公布喜讯超 Happy，促音加半浊音ぴょ一起爆破。",
    "有料": "You Load，你来扛单掏钱付费，两拍都拖长音。",
    "封筒": "Food Tote，纸袋封口装信封，前后两个长音拉满。",
    "終電": "末班车咻地拉长音开走，开头しゅう必拖长。",
    "一日中": "Juice，浸满一整天，表整段期间必浊读じゅう。",
    "前もって": "提前手里拿着准备好，中间带促音。",
    "すっきり": "Smooth and Clear，运动完浑身清爽通透。",
    "つい": "嘴馋没忍住，嘴先动了，常接てしまう表示后悔。",
    "ついてない": "好运没附着在身上，点背倒霉。",
    "無断": "Move Done，一声不吭擅自把事干完，前短后浊。",
    "丁寧": "Take neat，规整细致礼貌，前后双长音。",
    "迷惑": "日剧常听 May work，给人添麻烦，迷读めい，惑读わく。",
    "遠慮": "远读えん，虑短拍りょ，客气收住绝不拖长。",
    "自慢": "Gym Man，秀出拿手绝活，自豪炫耀，首音浊短じ。",
    "油断": "You done? 一大意就完了，开头ゆ短音不拖长。",
    "都合": "To go，问日程方不方便走，ごう浊音拉长。",
    "工夫": "Kung Fu，去掉鼻音前短后长，指动脑巧思。",
    "納得": "Nod talk，听完解释点头心服口服，中间有促音。",
    "世間": "同世界的せ，配清音けん。",
    "様子": "Yo, see，先看看动静样子，开头よう长音拉满。",
    "表情": "表清情浊，两个长音都别漏。",
    "現象": "Gain Show，眼前冒出一场奇特演出，前浊后长。",
    "絶対": "浊音ぜ重踩促音，再接たい。",
    "発見": "Hack in，一黑进去就发现秘密，中间促音顿一下。",
    "実施": "Jeep Ship，吉普货船齐发落地执行，中间必顿促音。",
    "欠席": "跟出席成对，前字都带促音。",
    "結果": "临门一脚 Kick 咔，踢出最终结果，促音必顿。",
    "苦労": "Crew Row，船员埋头苦划桨，尾音ろう拉长。",
    "常識": "Joe Seek，连普通人 Joe 都懂的常识，开头じょう浊长。",
    "順番": "June Band，六月乐队按次序排队登台，两字全浊。",
    "話題": "聊起劲爆八卦惊呼哇大新闻，题读浊音だい。",
    "断る": "Cold wall，把事一刀切开，礼貌拒绝。",
    "諦める": "片名 Akira 看透一切彻底死心，再加める。",
    "疑う": "心里犯嘀咕，唔，他搞鬼？",
    "なまける": "嘴里喊哪忙啊，摸鱼偷懒。",
    "つぶやく": "像一粒粒米碎碎念咕哝，发推文也叫つぶやく。",
    "ふと": "像微风呼地轻吹一下，脑海突然闪过念头。",
    "辞書": "G Show，两拍干脆短音绝不拉长，翻字典查词。",
    "しといて": "しておいて口语吞掉え，提前弄好顺嘴省拍。",
    "買い物": "出门买东西，买读かい，物读もの。",
    "について": "紧贴着某个主题聊，意思是关于。",
    "よろしい": "比いい更正式的行，餐厅店员高频敬语。",
    "象徴": "Show Torch，高举火炬象征精神，前后两个长音拉满。",
}


_IMMERSION_VOCAB_CACHE: dict[str, dict] | None = None


def _lookup_immersion_vocab(word: str) -> dict:
    """Lazy lookup against immersion_vocab_engine.IMMERSION_VOCAB_BANK & N2_FULL_LEXICON."""
    global _IMMERSION_VOCAB_CACHE
    if _IMMERSION_VOCAB_CACHE is None:
        cache: dict[str, dict] = {}
        try:
            import immersion_vocab_engine as _ive
            for row in getattr(_ive, "IMMERSION_VOCAB_BANK", []) or []:
                kj = str(row.get("kanji") or "").strip()
                kn = str(row.get("kana") or "").strip()
                zh_list = row.get("zh") or []
                zh_str = str(row.get("carrier") or (zh_list[0] if zh_list else "")).strip()
                meta = {"kana": kn, "zh": zh_str, "kanji": kj}
                if kj and kj not in cache:
                    cache[kj] = meta
                if kn and kn not in cache:
                    cache[kn] = meta
        except Exception:
            pass
        try:
            from n2_prep.n2_full_lexicon import N2_FULL_LEXICON as _N2_LEX
            for w_k, entry in (_N2_LEX or {}).items():
                if w_k and w_k not in cache and isinstance(entry, dict):
                    cache[w_k] = {
                        "kana": str(entry.get("kana") or "").strip(),
                        "zh": str(entry.get("zh") or "").strip(),
                        "kanji": w_k,
                    }
        except Exception:
            pass
        _IMMERSION_VOCAB_CACHE = cache
    return _IMMERSION_VOCAB_CACHE.get(str(word or "").strip(), {})


def _auto_pronunciation_mnemonic(word: str, kana: str, trap_hl: list[str], trap_tag: str, zh: str = "") -> str:
    """Crisp, factual reading note for any unseen dynamic word (ZERO robotic kana-beat filler)."""
    w = str(word or "").strip()
    k = str(kana or w).strip()
    hl = "・".join(h for h in (trap_hl or []) if h)
    tag = str(trap_tag or "").strip()
    short_zh = re.sub(r"[（(][^）)]*[）)]", "", str(zh or "").split(" · ")[0]).strip(" ，。—")[:12]

    if HAS_KANJI_RE.search(w) and k and k != w:
        if tag in ("促音+半浊", "促音") and hl:
            return f"中间「{hl}」促音停半拍，读 {k}"
        if "长音" in tag and hl:
            return f"「{hl}」拉长音，读 {k}"
        if ("连浊" in tag or "浊音" in tag or "半浊" in tag) and hl:
            return f"注意{tag}「{hl}」，读 {k}"
        if "训读" in tag and hl:
            return f"训读作 {k}，意思是「{short_zh}」" if short_zh else f"训读作 {k}"
        if tag == "短音" and hl:
            return f"开头「{hl}」短音收住，不拉长"
        return f"读作 {k}，意思是「{short_zh}」" if short_zh else f"读作 {k}"

    if short_zh:
        return f"「{k}」记住意思是「{short_zh}」"
    return f"听熟原声「{k}」，结合语境直接记"


_META_PREFIX_COLON_RE = re.compile(r"^[^：“”]{1,34}：\s*(?:像)?英文\s*")
_META_PREFIX_HEAD_RE = re.compile(r"^(?:谐音中文|谐音|像英文|英文|像中文|中文|记音[：:])\s*")
_META_INLINE_EN_RE = re.compile(r"(?:像)?英文\s*(?=[“\"A-Za-z])")


def _strip_mnemonic_meta_prefix(s: str) -> str:
    """Remove redundant language/method labels (英文/中文/谐音/记音) so sound anchors speak for themselves."""
    out = str(s or "").strip()
    if not out:
        return ""
    out = _META_PREFIX_COLON_RE.sub("", out)
    out = _META_PREFIX_HEAD_RE.sub("", out)
    out = _META_INLINE_EN_RE.sub("", out)
    out = re.sub(r"[，,]\s*音近中文", "", out)
    return out.strip()


def clean_mnemonic_for_speech(mnemonic: str, word: str = "") -> str:
    """Convert visual pronunciation mnemonic into crisp, natural bilingual speech (zero prefix or symbol clutter)."""
    w = str(word or "").strip()
    if w and w in SPOKEN_MNEMONIC_OVERRIDES:
        return _strip_mnemonic_meta_prefix(SPOKEN_MNEMONIC_OVERRIDES[w])
    s = _strip_mnemonic_meta_prefix(str(mnemonic or "").strip())
    if not s:
        return ""
    s = s.split("；")[0].strip()
    s = re.sub(r"[（(](?:对比|反义|発表|同音|像英文|指)[^）)]*[）)]", "", s)
    s = re.sub(r"\s*→\s*[\u3040-\u30ffー・]+(?:[（(][^）)]*[）)])?", "", s)
    # Give a natural spoken breath right after a leading quoted sound anchor: “In(いん) Show(しょう)” 演出... -> In Show，演出...
    s = re.sub(r'^“([^”]{1,42})”\s*(?=[^，。！？、：,\.\!\?\s])', r'\1，', s)
    s = re.sub(r"[（(][^）)]*[）)]", "", s)
    s = s.replace("“", " ").replace("”", " ").replace('"', " ")
    s = s.replace("&", " and ").replace("+", "加").replace("＋", "加")
    s = s.replace("=", "，就是").replace("＝", "，就是")
    s = s.replace("→", "，").replace("・", " ").replace("〜", "").replace("~", "").replace("—", "，")
    s = s.replace("...", " ").replace("…", " ")
    s = re.sub(r"促音\s*っ", "促音", s)
    s = re.sub(r"长音\s*う", "长音", s)
    s = re.sub(r"半浊\s*([ぱぴぷぺぽ])", r"半浊音\1", s)
    s = re.sub(r"浊音\s*([がぎぐげござじずぜぞだぢづでどばびぶべぼ])", r"浊音\1", s)
    # Collapse spaces between adjacent Chinese/Japanese characters so Mandarin flows in one breath
    s = re.sub(r"([\u4e00-\u9fff\u3040-\u30ff])\s+([\u4e00-\u9fff\u3040-\u30ff])", r"\1\2", s)
    s = re.sub(r"([\u4e00-\u9fff\u3040-\u30ff])\s+([\u4e00-\u9fff\u3040-\u30ff])", r"\1\2", s)
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s*([，。！？、：])\s*", r"\1", s)
    s = re.sub(r"([！？!?])\s*[，,]+", r"\1 ", s)
    s = re.sub(r"[，,]{2,}", "，", s)
    s = s.strip(" ，。、：:")
    if s and s[-1] not in "。！？":
        s += "。"
    return s


def distill_card_zh(zh: str, chunk_ja: str = "", target: str = "") -> str:
    """Distill card meaning to a single concise zero-duplication line for the Zen flashcard face."""
    s = str(zh or "").strip()
    if not s:
        return ""
    if " · " in s:
        a, b = [x.strip() for x in s.split(" · ", 1)]
        if chunk_ja and chunk_ja != target and len(b) >= 2:
            return b.replace("—", "，")
        return a.replace("—", "，")
    return s.replace("—", "，")


_TAIL_TRAP_ECHO_RE = re.compile(
    r"[，,]\s*(?:"
    r"(?:注意|开头|尾音|首音|中间|前后)?(?:必|也|绝)?(?:双)?"
    r"(?:[\u3040-\u30ffー・]{1,8}\s*)?"
    r"(?:必拖长|不拖长|绝不拉长|拉满|长音拉满|长音|短音|短拍|促音\s*っ?(?:\s*必顿)?|带促音\s*っ?|中间促音\s*っ?|连浊|浊音\s*[\u3040-\u30ffー・]*|浊读\s*[\u3040-\u30ffー・]*|浊长\s*[\u3040-\u30ffー・]*|浊短\s*[\u3040-\u30ffー・]*|半浊\s*[\u3040-\u30ffー・]*|不浊化|清音不浊化|双长音(?:拉满)?)"
    r"(?:\s*[\u3040-\u30ffー・]{1,10})?"
    r"(?:[（(][^）)]{1,10}[）)])?"
    r"[^，。]{0,4}"
    r")$"
)


def _distill_raw_mnemonic(mnemonic: str, has_trap_tag: bool = False) -> str:
    s = _strip_mnemonic_meta_prefix(str(mnemonic or "").strip())
    if not s:
        return ""
    # Keep the primary mnemonic clause before semicolon contrast (full contrast stays in ledger)
    s = s.split("；")[0].strip()
    # Strip redundant trailing '→ kana' echo since headline/kana already displays the word
    s = re.sub(r"\s*→\s*[\u3040-\u30ffー・]+(?:[（(][^）)]*[）)])?(?=$|[，,；;])", "", s)
    s = re.sub(r"[（(](?:反义|对比|同音|発表)[^）)]*[）)]$", "", s)
    if has_trap_tag:
        cand = _TAIL_TRAP_ECHO_RE.sub("", s).strip(" ，。；")
        if len(cand) >= 10:
            s = cand
    s = re.sub(r"[，,]\s*([，,；;])", r"\1", s)
    s = re.sub(r"\s*[，,：:]\s*$", "", s)
    s = re.sub(r"\s+([“”])", r"\1", s)
    s = re.sub(r"([“”])\s+", r"\1", s)
    s = s.replace("—", "，")
    return s.strip(" ，。；")


def has_kanji_cue_pollution(target_word: str, cue: str) -> bool:
    """Detect whether a two-tier floating CJK cue could visually pollute or mimic a Kanji target word.

    Examples blocked:
    - 自慢 vs 自(じ)满(まん): shared kanji '自' + swaps '慢'->'满' (looks like wrong kanji typo!)
    - 指示 vs 师(し)指(じ): shared kanji '指' assigned wrong kana 'じ'
    - 順番 vs 顺(じゅん)班(ばん): 2-char Chinese pseudo-compound directly below 2-kanji Japanese word
    - 実施 vs 实(じっ)施(し): simplified-Chinese duplicate under Japanese Shinjitai word
    """
    tw = str(target_word or "").strip()
    c = str(cue or "").strip()
    if not tw or not c:
        return False
    tgt_cjk = HAS_KANJI_RE.findall(tw)
    if not tgt_cjk:
        return False
    cue_cjk = HAS_KANJI_RE.findall(c)
    if not cue_cjk:
        return False
    tgt_zh = set(HAS_KANJI_RE.findall(tw.translate(_SHINJITAI_TO_ZH)))
    cue_zh = {ch.translate(_SHINJITAI_TO_ZH) for ch in cue_cjk}
    if (set(cue_cjk) & set(tgt_cjk)) or (cue_zh & tgt_zh):
        return True
    has_en = bool(re.search(r"[A-Za-z]", c))
    has_plus = ("+" in c) or ("＋" in c)
    if len(tgt_cjk) >= 2 and len(cue_cjk) == len(tgt_cjk) and not has_en and not has_plus:
        return True
    return False


def split_card_mnemonic(mnemonic: str, has_trap_tag: bool = False, target_word: str = "") -> tuple[str, str]:
    """Split a distilled mnemonic into (sound_cue, mental_scene) for Jobs x Zen two-tier display.

    Returns ("", full_line) when the mnemonic is a single-flow narrative/rule tip, a partial A+B fragment,
    or a CJK cue that could visually collide with a Kanji target word.
    """
    s = _distill_raw_mnemonic(mnemonic, has_trap_tag=has_trap_tag)
    if not s:
        return ("", "")
    m = re.match(r'^“([^”]{1,42})”\s*[，,：:]?\s*(.+)$', s)
    if m:
        cue = m.group(1).strip()
        scene = m.group(2).strip(" ，。；")
        has_kana_map = bool(re.search(r"\([\u3040-\u30ffー・]+\)", cue))
        bad_scene_head = (
            scene.startswith((
                "+", "＋", "的", "路", "清音", "浊音", "清 +", "浊 +", "是", "配",
                "短音", "短清", "短浊", "短 +", "长音", "长浊", "长 +", "极短",
                "必浊", "同 ", "直变", "直接", "带促音", "两字", "两拍",
                "前短", "前清", "前浊", "后浊", "金读", "络读", "切读", "举 ", "加长",
            ))
            or "+" in scene[:10]
            or "＋" in scene[:10]
        )
        kanji_polluted = bool(target_word and has_kanji_cue_pollution(target_word, cue))
        if has_kana_map and not bad_scene_head and not kanji_polluted and len(scene) >= 3:
            return (cue, scene)
    return ("", s)


def distill_card_mnemonic(mnemonic: str, has_trap_tag: bool = False, target_word: str = "") -> str:
    """Distill visual pronunciation mnemonic to a crisp, quote-free line without redundant language labels."""
    cue, scene = split_card_mnemonic(mnemonic, has_trap_tag=has_trap_tag, target_word=target_word)
    if cue and scene:
        return f"{cue} · {scene}"
    return scene


VOICE_COACH_LINES = {
    "ok_1": "对，读得很准。",
    "ok_2": "漂亮，一拍不差。",
    "ok_3": "没错，就是这个音。",
    "sokuon_miss": "差一点，中间漏了个促音停顿。你要这样想：",
    "sokuon_extra": "这里没有促音，拍子要连着读。你要这样想：",
    "length_short": "长音读短了，尾音要拉满两拍。你要这样想：",
    "length_long": "短音拖长了，收紧别拖拍。你要这样想：",
    "voicing": "清浊音差了一拍，注意听清浊。你要这样想：",
    "near": "很接近了，再核对一下细节。你要这样想：",
    "miss": "没完全识别稳，来核对一下读音和口诀：",
    "asr_retry": "没听清，再说一遍。",
    "override_ok": "收到，按读对记过。",
    "blank": "没事，我带你记一遍。你要这样想：",
    "shadow_ask": "来，照着再跟读一遍。",
    "shadow_ok": "对了，这遍稳了，过几个词我再抽考你。",
    "shadow_close": "记在心里就行，过几个词我再考你。",
    "repeat": "好，再听一遍。",
    "auto_pause": "好像暂时不方便说话，我先暂停，随时点一下继续。",
    "batch_done": "这组词全部对考过关了，辛苦。",
    "audio_reveal": "时间到，听标准读音和口诀：",
    # v85: Hands-Free Listening Quiz cues
    "listen_ok_1": "答对了，就是第 1 项。",
    "listen_ok_2": "答对了，就是第 2 项。",
    "listen_ok_3": "答对了，就是第 3 项。",
    "listen_wrong_1": "差一点，这题应该选第 1 项。",
    "listen_wrong_2": "差一点，这题应该选第 2 项。",
    "listen_wrong_3": "差一点，这题应该选第 3 项。",
    "listen_unsure_1": "没关系，这题选第 1 项，听一下原因。",
    "listen_unsure_2": "没关系，这题选第 2 项，听一下原因。",
    "listen_unsure_3": "没关系，这题选第 3 项，听一下原因。",
    "listen_slow": "好，放慢一点再听一遍。",
    "listen_unclear": "没听清你选第几项，直接说一、二、或者三。",
    "listen_done": "今天的听力题已经全部过关了，干得漂亮。",
    # v85: Hands-Free Verb Conjugation & Keigo cues
    "conj_ranuki": "差一点，你省掉了中间的ら，考试一定要把ら补全。",
    "conj_iku_te": "注意，行く是五段里唯一的例外，不走いて，要促音变。",
    "conj_pass_caus": "被动和使役有点混了，注意听清词尾区别。",
    "conj_keigo_dir": "尊他还是谦让方向反了，尊敬抬高对方，谦让放低自己。",
    "conj_done": "这组动词变形全部练完了，嘴巴反应比刚才顺多了。",
    # v85: Post-Podcast Voice Wrap-Up & Spoken Sentence Builder cues
    "rv_intro": "节目听完了，咱们花三分钟，不用看屏幕，口头把今天最核心的词句收个尾。",
    "rv_spk_intro": "下面来两个口头造短句。我给你中文意思，你直接用日语说一句。",
    "rv_spk_ok": "说得很自然，句型用准了。来听一遍东京日常的地道说法。",
    "rv_spk_near": "意思对了，差一点就能更地道。先听一遍母语示范，再跟着顺一遍。",
    "rv_spk_miss": "没关系，先听一遍母语例句，然后跟着说一遍就顺了。",
    "rv_done": "今天的随身听和语音收尾全部圆满了，放松休息吧。",
    "rv_grammar_ask": "刚才节目里聊到的这个句型，先听一遍原句，跟着顺口读一遍。",
}

_VOICE_ASK_GLOSS_OVERRIDE = {
    "ゆっくり": "慢慢地、悠闲地",
    "しといて": "提前做好",
    "でしょう": "大概吧、推测确认",
    "について": "关于某个话题",
    "よろしい": "可以、礼貌说法",
    "少し": "一点点、稍微",
    "高い": "贵的、高的",
    "買い物": "买东西、购物",
}


def build_vocab_ask_spoken(vc: dict) -> str:
    """Build a crisp, natural, zero-spoiler Mandarin eyes-free question for Hands-Free Voice Coach."""
    word = str(vc.get("word") or vc.get("target") or "").strip()
    mode = str(vc.get("mode") or "kana_meaning").strip()
    raw_zh = str(vc.get("zh") or "").strip()

    if word in _VOICE_ASK_GLOSS_OVERRIDE:
        return f"{_VOICE_ASK_GLOSS_OVERRIDE[word]}，日语怎么说？"

    # Clean meaning core and optional short collocation hint
    parts = [p.strip() for p in re.split(r"\s*·\s*", raw_zh) if p.strip()]
    core_raw = parts[0] if parts else ""
    colloc_raw = parts[1] if len(parts) >= 2 else ""

    def _clean_zh_seg(txt: str) -> str:
        s = re.sub(r"[（(][^）)]*[）)]", "", str(txt or ""))
        s = re.sub(r"[…\.]+", "", s)
        s = re.sub(r"[。！？；;—–\-~〜↔＝=]+", "，", s)
        s = re.sub(r"[/／]", "", s)
        s = re.sub(r"[\u3040-\u30ff]+", "", s)
        s = re.sub(r"\s+", "", s)
        s = re.sub(r"[，、]{2,}", "，", s).strip(" ，、")
        return s

    core = _clean_zh_seg(core_raw)
    colloc = _clean_zh_seg(colloc_raw)

    # Cap core to 1-2 short natural glosses so every prompt takes ~2 seconds
    core_bits = [b.strip() for b in re.split(r"[、，]", core) if len(b.strip()) >= 2 or len(core) <= 3]
    if len(core_bits) > 2:
        core = "、".join(core_bits[:2])
    elif core_bits:
        core = "、".join(core_bits)
    if len(core) > 12 and core_bits:
        core = core_bits[0][:12]

    if not core:
        core = _VOICE_ASK_GLOSS_OVERRIDE.get(word, "这个词")

    if mode == "kanji_read":
        has_kana_tail = bool(re.search(r"[\u3040-\u30ff]", word))
        simp_word = word.translate(_SHINJITAI_TO_ZH)
        if not has_kana_tail and len(simp_word) >= 2:
            # Pure Kanji compound (e.g. 書類, 出張, 印象, 予算, 内緒, 遠慮)
            if simp_word in core or core in simp_word:
                if colloc and len(colloc) <= 8 and colloc != core and simp_word not in colloc:
                    return f"{simp_word}，{colloc}，日语怎么读？"
                return f"{simp_word}，日语怎么读？"
            return f"{core}，汉字写{simp_word}，日语怎么读？"
        # Kanji + okurigana verb / adjective / phrase (e.g. 貯める, 備える, 慰める, 仲直り, 前もって)
        if colloc and len(colloc) <= 9 and colloc not in core and core not in colloc:
            return f"{core}，比如{colloc}，日语怎么说？"
        return f"{core}，日语怎么说？"

    # Pure kana mimetic / adverb / verb (e.g. うっかり, ぐったり, ばったり, こっそり, そっと)
    if colloc and len(colloc) <= 9 and colloc not in core and core not in colloc:
        return f"{core}，比如{colloc}，日语怎么说？"
    return f"{core}，日语怎么说？"


def build_vocab_audio_spec(vc: dict) -> dict:
    """Build ordered 3-beat spoken components: Mnemonic FIRST -> Target Word SECOND -> Full Phrase LAST."""
    word = str(vc.get("word") or vc.get("target") or "").strip()
    kana = str(vc.get("kana") or word).strip()

    ja_raw = str(vc.get("ja_speak") or "").strip()
    ja_segs = [seg.strip() for seg in re.split(r"[。！？]+", ja_raw) if seg.strip()]
    word_ja = (ja_segs[0] if ja_segs else kana).strip(" 。") + "。"
    chunk_ja = ""
    if len(ja_segs) >= 2:
        cand = ja_segs[1].strip(" 。")
        if cand and cand != word_ja.strip(" 。"):
            chunk_ja = cand + "。"
    if not chunk_ja:
        raw_chunk = str(vc.get("chunk_ja") or "").strip(" 。")
        if raw_chunk and raw_chunk != word and raw_chunk != word_ja.strip(" 。"):
            chunk_ja = raw_chunk + "。"

    hook_spoken = clean_mnemonic_for_speech(str(vc.get("mnemonic") or ""), word=word)
    if not hook_spoken:
        auto_mn = _auto_pronunciation_mnemonic(
            word, kana, list(vc.get("trap_hl") or []), str(vc.get("trap_tag") or ""), str(vc.get("zh") or "")
        )
        hook_spoken = clean_mnemonic_for_speech(auto_mn, word=word) or f"听熟原声 {kana or word}。"

    # Direct spoken mnemonic without double-meaning chatter: Mnemonic -> Word -> Full Phrase
    reveal_spoken = hook_spoken
    ask_spoken = build_vocab_ask_spoken(vc)

    return {
        "word_ja": word_ja,
        "chunk_ja": chunk_ja,
        "hook_spoken": hook_spoken,
        "reveal_spoken": reveal_spoken,
        "ask_spoken": ask_spoken,
    }


_KANA_GLIDES = set("ゃゅょャュョァィゥェォぁぃぅぇぉ")
_HANDAKU_CHARS = set("ぱぴぷぺぽパピプペポ")
_DAKU_CHARS = set("がぎぐげござじずぜぞだぢづでどばびぶべぼガギグゲゴザジズゼゾダヂヅデドバビブベボ")
_OU_LONG_HEADS = set("おこそとのほもよろごぞどぼぽゃゅょ")
_EI_LONG_HEADS = set("えけせてねへめれげぜでべぺ")


def _kata_to_hira(s: str) -> str:
    return "".join(chr(ord(c) - 0x60) if "\u30a1" <= c <= "\u30f6" else c for c in s)


def _split_kana_moras(k: str) -> list[str]:
    moras: list[str] = []
    i = 0
    while i < len(k):
        ch = k[i]
        if i + 1 < len(k) and k[i + 1] in _KANA_GLIDES:
            moras.append(k[i : i + 2])
            i += 2
        else:
            moras.append(ch)
            i += 1
    return moras


def _infer_zh_opaque(word: str, zh: str, head: str = "") -> bool:
    for cand in (word, head):
        if cand and cand in OPAQUE_KANJI_WORDS:
            return True
    for op in OPAQUE_KANJI_WORDS:
        if len(op) >= 2 and op in word:
            return True
    if not zh:
        return False
    kanji_chars = HAS_KANJI_RE.findall(word)
    if not kanji_chars:
        return True
    norm_zh = zh.translate(_SHINJITAI_TO_ZH)
    for kc in kanji_chars:
        sc = kc.translate(_SHINJITAI_TO_ZH)
        if kc in zh or sc in zh or sc in norm_zh:
            return False
    return True


def analyze_kanji_reading_trap(word: str, kana: str, zh: str = "", head: str = "") -> tuple[list[str], str, bool]:
    """Returns (trap_hl_list, trap_tag, zh_opaque) for any Kanji word or conjugated chunk."""
    word = str(word or "").strip()
    kana = str(kana or "").strip()
    if not word or not kana or not HAS_KANJI_RE.search(word) or kana == word:
        return ([], "", True)

    if word in VOCAB_CARDS and VOCAB_CARDS[word].get("mode") == "kanji_read":
        vc = VOCAB_CARDS[word]
        return (
            list(vc.get("trap_hl") or []),
            str(vc.get("trap_tag") or ""),
            bool(vc.get("zh_opaque", False)),
        )

    if word in KANJI_TRAP_OVERRIDES:
        hl, tag, opq = KANJI_TRAP_OVERRIDES[word]
        return (list(hl), tag, opq)

    if head and head != word:
        if head in VOCAB_CARDS and VOCAB_CARDS[head].get("mode") == "kanji_read":
            vc = VOCAB_CARDS[head]
            cand_hl = [h for h in (vc.get("trap_hl") or []) if h and h in kana]
            if cand_hl:
                return (cand_hl, str(vc.get("trap_tag") or ""), bool(vc.get("zh_opaque", False)))
        if head in KANJI_TRAP_OVERRIDES:
            cand_hl, tag, opq = KANJI_TRAP_OVERRIDES[head]
            valid_hl = [h for h in cand_hl if h and h in kana]
            if valid_hl:
                return (valid_hl, tag, opq)

    zh_opaque = _infer_zh_opaque(word, zh, head)

    # Isolate the Kanji-bearing stem by stripping identical prefix/suffix kana
    w_hira = _kata_to_hira(word)
    k_hira = _kata_to_hira(kana)
    pre = 0
    while pre < len(w_hira) and pre < len(k_hira) and not HAS_KANJI_RE.match(word[pre]) and w_hira[pre] == k_hira[pre]:
        pre += 1
    w_rem = word[pre:]
    k_rem = kana[pre:]
    w_rem_h = w_hira[pre:]
    k_rem_h = k_hira[pre:]

    suf = 0
    while (
        suf < len(w_rem)
        and suf < len(k_rem)
        and not HAS_KANJI_RE.match(w_rem[len(w_rem) - 1 - suf])
        and w_rem_h[len(w_rem_h) - 1 - suf] == k_rem_h[len(k_rem_h) - 1 - suf]
    ):
        suf += 1

    kanji_core = w_rem[: len(w_rem) - suf] if suf else w_rem
    stem_kana = k_rem[: len(k_rem) - suf] if suf else k_rem
    if not stem_kana:
        stem_kana = kana

    moras = _split_kana_moras(stem_kana)
    has_sokuon = ("っ" in stem_kana) or ("ッ" in stem_kana)
    handaku_moras = [m for m in moras if m[0] in _HANDAKU_CHARS]
    daku_moras = [(idx, m) for idx, m in enumerate(moras) if m[0] in _DAKU_CHARS]

    if has_sokuon and handaku_moras:
        soku = "っ" if "っ" in stem_kana else "ッ"
        return ([soku, handaku_moras[0]], "促音+半浊", zh_opaque)
    if has_sokuon:
        soku = "っ" if "っ" in stem_kana else "ッ"
        return ([soku], "促音", zh_opaque)
    if handaku_moras:
        return ([handaku_moras[0]], "半浊", zh_opaque)

    # Kun-yomi verb / i-adj / okurigana stem (e.g. 休ませて -> やす, 入らないで -> はい, 降りそう -> ふ)
    has_okurigana = suf > 0 and not word.endswith(("する", "します", "した", "して", "しない", "できる", "中"))
    kanji_only_len = len(HAS_KANJI_RE.findall(kanji_core))
    if has_okurigana and kanji_only_len == 1 and len(stem_kana) <= 4:
        tag = "训读浊音" if daku_moras else "训读"
        return ([stem_kana], tag, zh_opaque)

    # Check long vowel unit inside stem_kana (e.g. ちょう, しょう, こう, ゆう, つう, せい, けい)
    for idx in range(len(moras) - 1):
        cur_m, nxt_m = moras[idx], moras[idx + 1]
        tail_ch = _kata_to_hira(cur_m[-1])
        nxt_h = _kata_to_hira(nxt_m)
        if nxt_m == "ー" or (nxt_h == "う" and (tail_ch in _OU_LONG_HEADS or tail_ch in "うくすつぬふむゆるぐずづぶぷ")) or (nxt_h == "い" and tail_ch in _EI_LONG_HEADS):
            span = cur_m + nxt_m
            if cur_m[0] in _DAKU_CHARS and idx > 0:
                return ([span], "连浊+长音", zh_opaque)
            return ([span], "长音", zh_opaque)

    # Rendaku / mid-word voicing
    mid_daku = [m for idx, m in daku_moras if idx > 0]
    if mid_daku:
        return ([mid_daku[0]], "连浊", zh_opaque)
    if daku_moras:
        return ([daku_moras[0][1]], "浊音", zh_opaque)

    # Short vowel mora (Chinese speakers often wrongly lengthen 1-2 mora on-yomi like しょ / しゅ / きょ / と)
    first_m = moras[0] if moras else stem_kana[:1]
    return ([first_m], "短音", zh_opaque)


def build_dynamic_vocab_card(word: str, info: dict | None = None, fallback_note: str = "") -> dict:
    """Builds a clean Dual-Mode card for any word in VOCAB_CARDS, immersion bank, or tapped from SENTENCE_LEXICON."""
    if word in VOCAB_CARDS:
        c = dict(VOCAB_CARDS[word])
        c["word"] = word
        if not c.get("mnemonic"):
            c["mnemonic"] = get_pronunciation_mnemonic(word)
        if c.get("mode") == "kanji_read" and "trap_hl" not in c:
            hl, tag, opq = analyze_kanji_reading_trap(word, c.get("kana", ""), c.get("zh", ""))
            c["trap_hl"] = hl
            c["trap_tag"] = tag
            c["zh_opaque"] = opq
        if not c.get("mnemonic"):
            c["mnemonic"] = _auto_pronunciation_mnemonic(word, c.get("kana", word), c.get("trap_hl") or [], c.get("trap_tag") or "", c.get("zh") or "")
        return c

    info = info or {}
    imm_meta = _lookup_immersion_vocab(word)
    kana = str(info.get("kana") or imm_meta.get("kana") or word).strip()
    if kana == word and HAS_KANJI_RE.search(word):
        try:
            import pykakasi as _pk
            _kks = _pk.kakasi()
            _auto_k = "".join(str(x.get("hira") or "") for x in _kks.convert(word)).strip()
            if _auto_k and _auto_k != word:
                kana = _auto_k
        except Exception:
            pass
    pitch = str(info.get("pitch") or "").strip()
    zh = str(info.get("zh") or imm_meta.get("zh") or "").strip()
    tip = str(info.get("tip") or fallback_note or "").strip()
    head = str(info.get("head") or word).strip()

    is_kanji = bool(HAS_KANJI_RE.search(word)) and (kana != word)
    mode = "kanji_read" if is_kanji else "kana_meaning"

    # Extract a clean Japanese micro-chunk from tip if available (capped <=10 chars for Zen card hygiene)
    chunk_ja = word[:10]
    twin = tip
    if tip:
        first_seg = tip.split("／")[0].split("↔")[0].strip()
        m_ja = re.match(r"^([\u3040-\u30ff\u4e00-\u9fffー０-９0-9A-Za-z]{3,10})(?:[（(]([^）)]+)[）)])?$", first_seg)
        if m_ja and word[:2] in m_ja.group(1):
            chunk_ja = m_ja.group(1)
            if m_ja.group(2) and m_ja.group(2) not in zh:
                zh = f"{zh} · {m_ja.group(2)}" if zh else m_ja.group(2)
            twin = "" if first_seg == tip else tip

    if head and head != word and head not in twin:
        twin = f"原形 {head}" + (f" · {twin}" if twin else "")

    trap_hl, trap_tag, zh_opaque = ([], "", True)
    if is_kanji:
        trap_hl, trap_tag, zh_opaque = analyze_kanji_reading_trap(word, kana, zh or fallback_note, head)

    mnemonic = get_pronunciation_mnemonic(word, head) or _auto_pronunciation_mnemonic(
        word, kana, trap_hl, trap_tag, zh or fallback_note
    )
    mnemonic = mnemonic.replace("—", "，")

    clean_zh_voice = re.sub(r"[（()）·/／↔≠＝〜~—]", "，", zh).strip(" ，。")
    zh_speak = (f"{clean_zh_voice}。" if clean_zh_voice else "") if (not is_kanji or zh_opaque) else ""

    return {
        "word": word,
        "mode": mode,
        "chunk_ja": chunk_ja,
        "target": word,
        "kana": kana,
        "trap_hl": trap_hl,
        "trap_tag": trap_tag,
        "zh_opaque": zh_opaque,
        "pitch": pitch,
        "zh": zh or fallback_note,
        "twin": twin.replace("—", "，"),
        "mnemonic": mnemonic,
        "ja_speak": f"{kana}。",
        "zh_speak": zh_speak,
    }
