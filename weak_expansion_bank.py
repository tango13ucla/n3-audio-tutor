#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Modular Expansion Bank for Uncovered Weak Points (weak_expansion_bank.py).
Covers 30 active Red/Orange/Yellow N3 points across Grammar, Henkei, Listening, and Vocab/Kanji Readings
that previously lacked dedicated quiz cards, plus fresh cross-day variants.
"""
from __future__ import annotations

NEW_POINT_META = {
    "N3-G22": {"family": "emotion_compel", "weight": 2.9},
    "N3-G23": {"family": "contrast_expect", "weight": 2.9},
    "N3-G24": {"family": "suitability", "weight": 2.7},
    "N3-G25": {"family": "condition_suppose", "weight": 2.7},
    "N3-G26": {"family": "surprise_quote", "weight": 2.8},
    "N3-G27": {"family": "simile_marude", "weight": 2.7},
    "N3-G28": {"family": "cause_means", "weight": 2.5},
    "N3-G29": {"family": "juju_keigo", "weight": 2.6},
    "N3-H11": {"family": "keigo_direction", "weight": 3.0},
    "N3-H12": {"family": "potential_pair", "weight": 2.9},
    "N3-H13": {"family": "keigo_direction", "weight": 2.6},
    "N3-H14": {"family": "keigo_direction", "weight": 2.5},
    "N3-H15": {"family": "ji_ta_pair", "weight": 2.6},
    "N3-H16": {"family": "keigo_direction", "weight": 2.6},
    "N3-L07": {"family": "listen_contract", "weight": 3.0},
    "N3-L08": {"family": "listen_contract", "weight": 2.9},
    "N3-L09": {"family": "listen_contract", "weight": 2.9},
    "N3-L10": {"family": "listen_decision", "weight": 2.8},
    "N3-L11": {"family": "listen_contract", "weight": 2.8},
    "N3-L12": {"family": "listen_contract", "weight": 2.7},
    "N3-V12": {"family": "idiom_luck", "weight": 2.8},
    "N3-V13": {"family": "kana_adverb", "weight": 2.8},
    "N3-V14": {"family": "kana_adverb", "weight": 2.8},
    "N3-V15": {"family": "kana_adverb", "weight": 2.8},
    "N3-V16": {"family": "kana_adverb", "weight": 2.8},
    "N3-V17": {"family": "kanji_reading", "weight": 2.8},
    "N3-V18": {"family": "kanji_reading", "weight": 2.7},
    "N3-V19": {"family": "kanji_reading", "weight": 2.7},
    "N3-V20": {"family": "kanji_reading", "weight": 2.7},
    "N3-V21": {"family": "kanji_reading", "weight": 2.7},
}

NEW_PRIMARY_CARDS = [
    # ==================== GRAMMAR (8) ====================
    {
        "id": "N3-G22",
        "subject": "文法",
        "point_key": "〜てたまらない",
        "point_display": "〜てたまらない／しかたがない",
        "family": "emotion_compel",
        "weight": 2.9,
        "prompt": "一人暮らしを始めてから、実家の犬に会いたくて（　　）。",
        "choices": ["たまらない", "かまわない"],
        "answer": "たまらない",
        "full_ja": "一人暮らしを始めてから、実家の犬に会いたくてたまらない。",
        "teach_left": {"ja": "会いたくてたまらない／しかたがない", "sub": "想见得不得了、情绪强烈难耐"},
        "teach_right": {"ja": "〜てもかまわない", "sub": "表示没关系、无所谓"},
        "core_rule": "て形＋たまらない／しかたがない ＝ 程度强烈得受不了；てもかまわない ＝ 没关系。",
        "option_notes": {
            "たまらない": "接「会いたくて」后，表达想见得受不了（与「てしかたがない」同义）。",
            "かまわない": "意为「没关系」，语法与句意均不通。",
        },
    },
    {
        "id": "N3-G23",
        "subject": "文法",
        "point_key": "〜わりに",
        "point_display": "〜わりに",
        "family": "contrast_expect",
        "weight": 2.9,
        "prompt": "このアパートは駅から遠い（　　）、家賃がかなり高い。",
        "choices": ["わりに", "たびに"],
        "answer": "わりに",
        "full_ja": "このアパートは駅から遠いわりに、家賃がかなり高い。",
        "teach_left": {"ja": "遠いわりに家賃が高い", "sub": "与前项程度不成比例（明明远却很贵）"},
        "teach_right": {"ja": "〜たびに", "sub": "每当做某事的时候"},
        "core_rule": "前项程度与后项结果不成比例（相对于…却…）＝ 〜わりに。",
        "option_notes": {
            "わりに": "按离车站远来说房租本该便宜，实际却很贵，比例反差用「わりに」。",
            "たびに": "表示「每当…就…」，不能接形容词「遠い」。",
        },
    },
    {
        "id": "N3-G24",
        "subject": "文法",
        "point_key": "〜向き",
        "point_display": "〜向き",
        "family": "suitability",
        "weight": 2.7,
        "prompt": "このスキー場は坂がゆるやかで、初心者（　　）だ。",
        "choices": ["向き", "がち"],
        "answer": "向き",
        "full_ja": "このスキー場は坂がゆるやかで、初心者向きだ。",
        "teach_left": {"ja": "初心者向きだ", "sub": "客观特征正好适合初学者"},
        "teach_right": {"ja": "初心者向けに作る", "sub": "专门针对初学者设计制作"},
        "core_rule": "名词＋向きだ ＝ 客观条件适合某类人；〜がち ＝ 动不动容易发生消极事。",
        "option_notes": {
            "向き": "坡度平缓，客观条件很适合初学者。",
            "がち": "接动词ます干或「病気」，表容易发生消极状况。",
        },
    },
    {
        "id": "N3-G25",
        "subject": "文法",
        "point_key": "〜とすると",
        "point_display": "〜とすると",
        "family": "condition_suppose",
        "weight": 2.7,
        "prompt": "今からタクシーで行く（　　）、会場に三時には着くだろう。",
        "choices": ["とすると", "につれて"],
        "answer": "とすると",
        "full_ja": "今からタクシーで行くとすると、会場に三時には着くだろう。",
        "teach_left": {"ja": "行くとすると", "sub": "假定前项成立并据此推算结果"},
        "teach_right": {"ja": "〜につれて", "sub": "随着一方变化另一方同步渐变"},
        "core_rule": "简体＋とすると ＝ 假设…的话（后接推算结论）。",
        "option_notes": {
            "とすると": "假定现在打车去，据此推算三点能到。",
            "につれて": "表示伴随渐变，不表假定推算。",
        },
    },
    {
        "id": "N3-G26",
        "subject": "文法",
        "point_key": "〜なんて",
        "point_display": "〜なんて",
        "family": "surprise_quote",
        "weight": 2.8,
        "prompt": "あの真面目な田中さんが無断で休む（　　）、信じられない。",
        "choices": ["なんて", "しだい"],
        "answer": "なんて",
        "full_ja": "あの真面目な田中さんが無断で休むなんて、信じられない。",
        "teach_left": {"ja": "無断で休むなんて", "sub": "居然无故旷工（惊讶意外）"},
        "teach_right": {"ja": "決まりしだい", "sub": "一确定就立刻…"},
        "core_rule": "简体句＋なんて、信じられない ＝ 居然…真是难以置信。",
        "option_notes": {
            "なんて": "对出乎意料的事表示强烈惊讶与感叹。",
            "しだい": "接ます干表「一旦…就立刻…」，语境不通。",
        },
    },
    {
        "id": "N3-G27",
        "subject": "文法",
        "point_key": "まるで〜のように",
        "point_display": "まるで〜のように",
        "family": "simile_marude",
        "weight": 2.7,
        "prompt": "まだ四月なのに、今日はまるで真夏（　　）暑い。",
        "choices": ["のように", "のために"],
        "answer": "のように",
        "full_ja": "まだ四月なのに、今日はまるで真夏のように暑い。",
        "teach_left": {"ja": "まるで真夏のように暑い", "sub": "简直就像盛夏一样热"},
        "teach_right": {"ja": "〜のために", "sub": "为了…／因为…"},
        "core_rule": "看见前文「まるで（简直）」必呼应后文比喻「〜のように／〜みたいだ」。",
        "option_notes": {
            "のように": "与「まるで」首尾呼应构成比喻「简直像盛夏一样」。",
            "のために": "表目的或原因，无法与「まるで」呼应。",
        },
    },
    {
        "id": "N3-G28",
        "subject": "文法",
        "point_key": "〜による／によって",
        "point_display": "〜による／によって",
        "family": "cause_means",
        "weight": 2.5,
        "prompt": "昨日の大雨（　　）、新幹線のダイヤが大幅に乱れた。",
        "choices": ["によって", "にとって"],
        "answer": "によって",
        "full_ja": "昨日の大雨によって、新幹線のダイヤが大幅に乱れた。",
        "teach_left": {"ja": "大雨によって乱れた", "sub": "由于暴雨导致时刻表大乱"},
        "teach_right": {"ja": "私にとって大切だ", "sub": "站在某人立场评价"},
        "core_rule": "名词＋によって ＝ 由于某客观原因／通过某手段；にとって ＝ 对某人而言。",
        "option_notes": {
            "によって": "表示客观起因「由于昨日大雨」。",
            "にとって": "表示评价立场「对…而言」，后不接客观事故。",
        },
    },
    {
        "id": "N3-G29",
        "subject": "文法",
        "point_key": "授受敬语升级",
        "point_display": "〜てくださる／いただく",
        "family": "juju_keigo",
        "weight": 2.6,
        "prompt": "お忙しいところ、先生が推薦状を書いて（　　）。",
        "choices": ["くださった", "いただいた"],
        "answer": "くださった",
        "full_ja": "お忙しいところ、先生が推薦状を書いてくださった。",
        "teach_left": {"ja": "先生が書いてくださった", "sub": "长辈作主语（が）主动帮我"},
        "teach_right": {"ja": "先生に書いていただいた", "sub": "我作主语请长辈（に）帮我"},
        "core_rule": "长辈＋が＝てくださる（てくれる敬语）；长辈＋に＝ていただく（てもらう谦让）。",
        "option_notes": {
            "くださった": "主语是「先生が」，老师主动为我写推荐信。",
            "いただいた": "主语必须是我，且搭配「先生に書いていただいた」。",
        },
    },
    # ==================== HENKEI & KEIGO (6) ====================
    {
        "id": "N3-H11",
        "subject": "活用",
        "point_key": "K-041",
        "point_display": "自谦「参ります」vs 尊敬误用",
        "family": "keigo_direction",
        "weight": 3.0,
        "prompt": "（取引先に電話で）明日の午後二時に、御社へ（　　）。",
        "choices": ["参ります", "いらっしゃいます"],
        "answer": "参ります",
        "full_ja": "明日の午後二時に、御社へ参ります。",
        "teach_left": {"ja": "私が参ります／伺います", "sub": "自己的去来用谦让语压低自己"},
        "teach_right": {"ja": "社長がいらっしゃいます", "sub": "尊敬语只能用于对方或长辈"},
        "core_rule": "说自己去拜访客户，必用谦让语「参ります／伺います」，严禁对自己用「いらっしゃいます」。",
        "option_notes": {
            "参ります": "「行く」的谦让语，用于自己前往对方公司。",
            "いらっしゃいます": "尊敬语，绝不能用于自己的动作。",
        },
    },
    {
        "id": "N3-H12",
        "subject": "活用",
        "point_key": "V-031",
        "point_display": "一段可能形「起きられる」",
        "family": "potential_pair",
        "weight": 2.9,
        "prompt": "明日は始発に乗るので、朝五時にちゃんと（　　）か心配だ。",
        "choices": ["起きられる", "起こせる"],
        "answer": "起きられる",
        "full_ja": "明日は始発に乗るので、朝五時にちゃんと起きられるか心配だ。",
        "teach_left": {"ja": "自分で起きられる", "sub": "起きる（自己起床）→ 能起得来"},
        "teach_right": {"ja": "誰かを起こせる", "sub": "起こす（叫醒别人）→ 能叫醒"},
        "core_rule": "自己能起床＝一段自动词「起きる」加られる→起きられる；叫醒别人才用起こせる。",
        "option_notes": {
            "起きられる": "一段动词「起きる」的正式可能形（自己能起得来）。",
            "起こせる": "他动词「起こす」的可能形，变成「能不能把别人叫醒」。",
        },
    },
    {
        "id": "N3-H13",
        "subject": "活用",
        "point_key": "K-013",
        "point_display": "見る → 拝見する（谦让）",
        "family": "keigo_direction",
        "weight": 2.6,
        "prompt": "先ほど送っていただいた企画書、さっそく（　　）ました。",
        "choices": ["拝見し", "ご覧になり"],
        "answer": "拝見し",
        "full_ja": "先ほど送っていただいた企画書、さっそく拝見しました。",
        "teach_left": {"ja": "私が拝見しました", "sub": "我拜读/观看了您发来的资料"},
        "teach_right": {"ja": "先生がご覧になりました", "sub": "长辈/客户观看了"},
        "core_rule": "我看客户的资料用谦让语「拝見する」；请客户看才用尊敬语「ご覧になる」。",
        "option_notes": {
            "拝見し": "「見る」的谦让语，主语是我自己。",
            "ご覧になり": "「見る」的尊敬语，不能用于自己看资料。",
        },
    },
    {
        "id": "N3-H14",
        "subject": "活用",
        "point_key": "K-001",
        "point_display": "いる → いらっしゃる（尊敬）",
        "family": "keigo_direction",
        "weight": 2.5,
        "prompt": "すみません、営業部の鈴木部長は今席に（　　）か。",
        "choices": ["いらっしゃいます", "おります"],
        "answer": "いらっしゃいます",
        "full_ja": "すみません、営業部の鈴木部長は今席にいらっしゃいますか。",
        "teach_left": {"ja": "部長はいらっしゃいますか", "sub": "询问对方长辈在不在用尊敬语"},
        "teach_right": {"ja": "私は席におります", "sub": "说自己或己方人员在用谦让语"},
        "core_rule": "询问对方或长辈在不在座位上用「いらっしゃいますか」；说自己在才用「おります」。",
        "option_notes": {
            "いらっしゃいます": "「いる」的尊敬语，礼貌询问部长是否在座。",
            "おります": "丁宁/谦让语，对本部门外询问长辈动向时应尊称对方。",
        },
    },
    {
        "id": "N3-H15",
        "subject": "活用",
        "point_key": "T-001",
        "point_display": "開く ↔ 開ける（自他配对）",
        "family": "ji_ta_pair",
        "weight": 2.6,
        "prompt": "デパートの入り口の自動ドアがすっと（　　）。",
        "choices": ["開いた", "開けた"],
        "answer": "開いた",
        "full_ja": "デパートの入り口の自動ドアがすっと開いた。",
        "teach_left": {"ja": "ドアが開いた（あいた）", "sub": "助词用 が · 门自己开了"},
        "teach_right": {"ja": "ドアを開けた（あけた）", "sub": "助词用 を · 人伸手把门打开"},
        "core_rule": "看前面助词：自動ドアが → 自动词「開いた」；ドアを → 他动词「開けた」。",
        "option_notes": {
            "開いた": "前面是主语助词「が」，自动门自行打开用自动词「開く」。",
            "開けた": "他动词，需搭配宾语助词「ドアを開けた」。",
        },
    },
    {
        "id": "N3-H16",
        "subject": "活用",
        "point_key": "K-012",
        "point_display": "食べる／もらう → いただく",
        "family": "keigo_direction",
        "weight": 2.6,
        "prompt": "課長のお土産のお菓子、私も一つ（　　）よろしいでしょうか。",
        "choices": ["いただいても", "召し上がっても"],
        "answer": "いただいても",
        "full_ja": "課長のお土産のお菓子、私も一ついただいてもよろしいでしょうか。",
        "teach_left": {"ja": "私がいただく", "sub": "我吃/我收下（谦让语）"},
        "teach_right": {"ja": "課長が召し上がる", "sub": "课长吃（尊敬语）"},
        "core_rule": "主语是「私も（我也能吃一个吗）」，自己的吃喝必用谦让语「いただく」。",
        "option_notes": {
            "いただいても": "「食べる」的谦让语，礼貌请求自己吃一个。",
            "召し上がっても": "尊敬语，绝对不能用在「私も」后面。",
        },
    },
    # ==================== LISTENING (6) ====================
    {
        "id": "N3-L07",
        "subject": "聴解",
        "point_key": "N3L-048",
        "point_display": "聴解「〜とかないと」提前办妥",
        "family": "listen_contract",
        "weight": 3.0,
        "prompt": "",
        "choices": [
            "そうだね、今のうちに買っておこう。",
            "じゃあ、ガソリンは入れなくていいね。",
            "昨日はドライブ楽しかったね。",
        ],
        "answer": "そうだね、今のうちに買っておこう。",
        "full_ja": "女：明日の朝は早いから、今日のうちにお弁当と飲み物、買っとかないとね。",
        "teach_left": {"ja": "買っとかないと", "sub": "買っておかないと · 不提前买好不行"},
        "teach_right": {"ja": "買わなくていい", "sub": "听反成了不用买"},
        "core_rule": "〜とかないと ＝ 〜ておかないといけない（必须提前把某事做好）。",
        "option_notes": {
            "そうだね、今のうちに買っておこう。": "「是啊，趁现在提前买好吧。」精准接住口语缩音 買っとかないと。",
            "じゃあ、ガソリンは入れなくていいね。": "「那不用加油了呢。」既跑题又把必须提前做听反成了不用做。",
            "昨日はドライブ楽しかったね。": "「昨天兜风真开心呢。」时态与内容均无关。",
        },
    },
    {
        "id": "N3-L08",
        "subject": "聴解",
        "point_key": "N3L-010",
        "point_display": "聴解「〜ちゃった」遗憾做完",
        "family": "listen_contract",
        "weight": 2.9,
        "prompt": "",
        "choices": [
            "えっ、急いで駅に電話して聞いてみよう。",
            "じゃあ、これから電車に乗るんだね。",
            "新しいかばん、買えてよかったね。",
        ],
        "answer": "えっ、急いで駅に電話して聞いてみよう。",
        "full_ja": "男：あ、大変！網棚の上にかばん置いたまま、電車降りちゃった！",
        "teach_left": {"ja": "降りちゃった", "sub": "降りてしまった · 糟糕下车了"},
        "teach_right": {"ja": "置いたまま", "sub": "包还落在行李架上原封未动"},
        "core_rule": "〜ちゃった ＝ 〜てしまった（糟了、一不小心已经做出某事）。",
        "option_notes": {
            "えっ、急いで駅に電話して聞いてみよう。": "「啊？赶紧给车站打电话问问吧。」听懂他把包忘车上已经下车了。",
            "じゃあ、これから電車に乗るんだね。": "「那你接下来要坐电车呀。」时态听反，已经下车了。",
            "新しいかばん、買えてよかったね。": "「买到新包真好呀。」把丢包听成了买包。",
        },
    },
    {
        "id": "N3-L09",
        "subject": "聴解",
        "point_key": "N3L-016",
        "point_display": "聴解「〜なくちゃ」必须得做",
        "family": "listen_contract",
        "weight": 2.9,
        "prompt": "",
        "choices": [
            "じゃあ、今日はもう帰らなくていいよ。",
            "まだ少し時間あるよ、手伝おうか？",
            "レポート、昨日もう出したんでしょ？",
        ],
        "answer": "まだ少し時間あるよ、手伝おうか？",
        "full_ja": "女：どうしよう、五時までにこの報告書、まとめなくちゃ。",
        "teach_left": {"ja": "まとめなくちゃ", "sub": "まとめなくてはならない · 得赶快整理完"},
        "teach_right": {"ja": "まとめなくていい", "sub": "反向陷阱：不用整理"},
        "core_rule": "句尾「〜なくちゃ／〜なきゃ」＝ 必须得赶紧做（省略了ならない）。",
        "option_notes": {
            "じゃあ、今日はもう帰らなくていいよ。": "「那今天不用回去了哦。」不合逻辑。",
            "まだ少し時間あるよ、手伝おうか？": "「还有点时间，要我帮忙吗？」听懂她赶五点死线着急。",
            "レポート、昨日もう出したんでしょ？": "「报告昨天不是交了吗？」与正在赶报告矛盾。",
        },
    },
    {
        "id": "N3-L10",
        "subject": "聴解",
        "point_key": "N3L-085",
        "point_display": "聴解「〜ことにした」拍板决定",
        "family": "listen_decision",
        "weight": 2.8,
        "prompt": "",
        "choices": [
            "黒い靴を買う",
            "白い靴を買う",
            "今日は何も買わない",
        ],
        "answer": "今日は何も買わない",
        "full_ja": "女：黒いのと白いの、どっちもいいけど、やっぱり今日はやめておくことにした。\n男：そっか、高い買い物だし、ゆっくり考えたほうがいいね。",
        "teach_left": {"ja": "やめておくことにした", "sub": "最后拍板决定今天先作罢不买"},
        "teach_right": {"ja": "どっちもいいけど", "sub": "前半句铺垫，转折后才是真结论"},
        "core_rule": "听力抓「やっぱり〜ことにした」：やめておくことにした ＝ 决定放弃先不买。",
        "option_notes": {
            "黒い靴を買う": "前半句只说黑色白色都不错，但「けど」后已放弃。",
            "白い靴を買う": "同上，属于转折前的干扰项。",
            "今日は何も買わない": "女生明确说「今日はやめておくことにした」（决定今天先不买）。",
        },
    },
    {
        "id": "N3-L11",
        "subject": "聴解",
        "point_key": "N3L-003",
        "point_display": "聴解「〜てない」还没做",
        "family": "listen_contract",
        "weight": 2.8,
        "prompt": "",
        "choices": [
            "あ、まだ決めてないんです。おすすめはありますか。",
            "はい、もうお腹いっぱいです。",
            "いいえ、昨日は来ませんでした。",
        ],
        "answer": "あ、まだ決めてないんです。おすすめはありますか。",
        "full_ja": "男：お客様、ご注文はお決まりでしょうか。",
        "teach_left": {"ja": "まだ決めてないんです", "sub": "決めていない · 还没决定好点什么"},
        "teach_right": {"ja": "い脱落缩音", "sub": "口语常把 ていない 缩成 てない"},
        "core_rule": "店员问点好单了吗（お決まりでしょうか）→ まだ決めてない（还没定好）最自然。",
        "option_notes": {
            "あ、まだ決めてないんです。おすすめはありますか。": "「啊，还没定好呢，有什么推荐吗？」自然得体。",
            "はい、もうお腹いっぱいです。": "「好的，已经吃饱了。」刚点单就说吃饱不合逻辑。",
            "いいえ、昨日は来ませんでした。": "「不，昨天没来。」答非所问。",
        },
    },
    {
        "id": "N3-L12",
        "subject": "聴解",
        "point_key": "N3L-018",
        "point_display": "聴解「〜てく」带走/喝完再去",
        "family": "listen_contract",
        "weight": 2.7,
        "prompt": "",
        "choices": [
            "じゃあ、すぐお湯を沸かすね。",
            "気をつけて帰ってね。",
            "コーヒーは買わなくていいよ。",
        ],
        "answer": "じゃあ、すぐお湯を沸かすね。",
        "full_ja": "男：まだ少し時間あるから、コーヒーでも飲んでかない？",
        "teach_left": {"ja": "飲んでかない？", "sub": "飲んでいかない？ · 要不要喝杯咖啡再走"},
        "teach_right": {"ja": "〜ていく → 〜てく", "sub": "口语吃掉 い 音的热情挽留"},
        "core_rule": "「コーヒー飲んでかない？」＝ 喝杯咖啡再走吧（ていかない的口语缩音）。",
        "option_notes": {
            "じゃあ、すぐお湯を沸かすね。": "「好呀，那我马上烧水泡咖啡。」（或顺势接下喝一杯的提议）。",
            "気をつけて帰ってね。": "「路上小心回去哦。」对方是在邀你喝完再走，不是在道别。",
            "コーヒーは買わなくていいよ。": "「不用买咖啡哦。」答非所问。",
        },
    },
    # ==================== VOCAB & KANJI READING TRAPS (10) ====================
    {
        "id": "N3-V12",
        "subject": "語彙",
        "point_key": "ついてない",
        "point_display": "ついてない（倒霉）",
        "family": "idiom_luck",
        "weight": 2.8,
        "prompt": "財布を落とすし、急な雨にも降られるし、今日は本当に（　　）。",
        "choices": ["ついてない", "かまわない"],
        "answer": "ついてない",
        "full_ja": "財布を落とすし、急な雨にも降られるし、今日は本当についてない。",
        "teach_left": {"ja": "今日はついてない", "sub": "运背、点背、真倒霉"},
        "teach_right": {"ja": "運がついている", "sub": "走运、手气好"},
        "core_rule": "连遇倒霉事叹气「真点背、真倒霉」＝ ついてない（源自「運がつく」的否定）。",
        "option_notes": {
            "ついてない": "惯用语，意为「运气不好、真倒霉」。",
            "かまわない": "意为「没关系、不在乎」，不符合连连倒霉的叹息。",
        },
    },
    {
        "id": "N3-V13",
        "subject": "語彙",
        "point_key": "うっとり",
        "point_display": "うっとり（陶醉入迷）",
        "family": "kana_adverb",
        "weight": 2.8,
        "prompt": "あまりに美しいピアノの音色に、会場のみんなが（　　）聞き入った。",
        "choices": ["うっとり", "ぐったり"],
        "answer": "うっとり",
        "full_ja": "あまりに美しいピアノの音色に、会場のみんながうっとり聞き入った。",
        "teach_left": {"ja": "音色にうっとりする", "sub": "被美景音乐迷住、如痴如醉"},
        "teach_right": {"ja": "疲れてぐったりする", "sub": "累得瘫软无力、筋疲力尽"},
        "core_rule": "听音乐看夜景看呆陶醉＝うっとり；加班高烧累瘫＝ぐったり。",
        "option_notes": {
            "うっとり": "形容被美好事物吸引得陶醉出神。",
            "ぐったり": "形容精疲力竭瘫软无力。",
        },
    },
    {
        "id": "N3-V14",
        "subject": "語彙",
        "point_key": "からから",
        "point_display": "からから（干渴）",
        "family": "kana_adverb",
        "weight": 2.8,
        "prompt": "暑い中を二時間も歩いたので、のどが（　　）に乾いた。",
        "choices": ["からから", "がらがら"],
        "answer": "からから",
        "full_ja": "暑い中を二時間も歩いたので、のどがからからに乾いた。",
        "teach_left": {"ja": "のどがからからだ", "sub": "清音 · 嗓子干得冒烟、水分干透"},
        "teach_right": {"ja": "電車ががらがらだ", "sub": "浊音 · 车厢店里空荡荡没人"},
        "core_rule": "清音「からから」＝ 嗓子干透渴极了；浊音「がらがら」＝ 车厢空荡或嗓子沙哑。",
        "option_notes": {
            "からから": "形容水分彻底干涸、口干舌燥（のどがからから）。",
            "がらがら": "形容空间空荡无人，接「のど」会变成感冒嗓子哑了，不配「乾いた」。",
        },
    },
    {
        "id": "N3-V15",
        "subject": "語彙",
        "point_key": "ぶらぶら",
        "point_display": "ぶらぶら（闲逛溜达）",
        "family": "kana_adverb",
        "weight": 2.8,
        "prompt": "日曜日は特に予定もなかったので、古い商店街を（　　）散歩した。",
        "choices": ["ぶらぶら", "うろうろ"],
        "answer": "ぶらぶら",
        "full_ja": "日曜日は特に予定もなかったので、古い商店街をぶらぶら散歩した。",
        "teach_left": {"ja": "町をぶらぶら歩く", "sub": "悠闲自在地溜达、闲逛"},
        "teach_right": {"ja": "出口を探してうろうろする", "sub": "迷路焦急乱转、形迹可疑徘徊"},
        "core_rule": "周末悠闲散步逛街＝ぶらぶら；迷路找不着北或可疑徘徊＝うろうろ。",
        "option_notes": {
            "ぶらぶら": "不赶时间、轻松悠闲地漫步闲逛。",
            "うろうろ": "不知所措地原地打转或可疑徘徊，不配悠闲散步。",
        },
    },
    {
        "id": "N3-V16",
        "subject": "語彙",
        "point_key": "がっかり",
        "point_display": "がっかり（失望泄气）",
        "family": "kana_adverb",
        "weight": 2.8,
        "prompt": "楽しみにしていた試合が雨で中止になり、子どもたちは（　　）していた。",
        "choices": ["がっかり", "すっきり"],
        "answer": "がっかり",
        "full_ja": "楽しみにしていた試合が雨で中止になり、子どもたちはがっかりしていた。",
        "teach_left": {"ja": "中止でがっかりする", "sub": "大失所望、像泄了气的皮球"},
        "teach_right": {"ja": "気分がすっきりする", "sub": "神清气爽、痛快舒畅"},
        "core_rule": "期待落空肩膀垮下来失望＝がっかり；洗完澡睡饱神清气爽＝すっきり。",
        "option_notes": {
            "がっかり": "表示期待落空后的沮丧与失望。",
            "すっきり": "表示心情或头脑清爽畅快，语义相反。",
        },
    },
    {
        "id": "N3-V17",
        "subject": "語彙",
        "point_key": "慰める",
        "point_display": "慰める（なぐさめる）",
        "family": "kanji_reading",
        "weight": 2.8,
        "prompt": "試合に負けて泣いている後輩を優しく「慰めた」。「慰めた」の読み方は？",
        "choices": ["なぐさめた", "あきらめた"],
        "answer": "なぐさめた",
        "full_ja": "試合に負けて泣いている後輩を優しく慰めた。",
        "teach_left": {"ja": "慰める（なぐさめる）", "sub": "训读 · 温言安慰沮丧的人"},
        "teach_right": {"ja": "諦める（あきらめる）", "sub": "死心、放弃"},
        "core_rule": "「慰める」训读为「なぐさめる」（安慰）；「あきらめる」是放弃（諦める）。",
        "option_notes": {
            "なぐさめた": "「慰める」的正确训读。",
            "あきらめた": "「諦める（放弃）」的读音，易混四拍一段动词。",
        },
    },
    {
        "id": "N3-V18",
        "subject": "語彙",
        "point_key": "組む",
        "point_display": "組む（くむ）",
        "family": "kanji_reading",
        "weight": 2.7,
        "prompt": "無理のないように、来月のスケジュールを「組んだ」。「組んだ」の読み方は？",
        "choices": ["くんだ", "ぐんだ"],
        "answer": "くんだ",
        "full_ja": "無理のないように、来月のスケジュールを組んだ。",
        "teach_left": {"ja": "予定を組む（くむ）", "sub": "词首清音 く · 编排日程/交叉"},
        "teach_right": {"ja": "✕ ぐむ", "sub": "只有接在复合词后才可能连浊（番組 ばんぐみ）"},
        "core_rule": "单独动词「組む」词首永远是清音「くむ → くんだ」；放在词尾「番組」才连浊成「ばんぐみ」。",
        "option_notes": {
            "くんだ": "「組む（くむ）」的た形，词首清音不浊化。",
            "ぐんだ": "受「番組（ばんぐみ）」连浊影响产生的词首误读。",
        },
    },
    {
        "id": "N3-V19",
        "subject": "語彙",
        "point_key": "疑問",
        "point_display": "疑問（ぎもん）",
        "family": "kanji_reading",
        "weight": 2.7,
        "prompt": "その説明を聞いて、一つ「疑問」が浮かんだ。「疑問」の読み方は？",
        "choices": ["ぎもん", "きもん"],
        "answer": "ぎもん",
        "full_ja": "その説明を聞いて、一つ疑問が浮かんだ。",
        "teach_left": {"ja": "疑問（ぎ・もん）", "sub": "疑 读浊音 ぎ · 疑问"},
        "teach_right": {"ja": "基本（き・ほん）", "sub": "基/気 才读清音 き"},
        "core_rule": "汉字「疑」在音读里必带浊点「ぎ」：疑問（ぎもん）、容疑者（ようぎしゃ）。",
        "option_notes": {
            "ぎもん": "「疑問」标准音读，首字带浊音 ぎ。",
            "きもん": "漏掉首字浊点的常见误读（鬼門 才念 きもん）。",
        },
    },
    {
        "id": "N3-V20",
        "subject": "語彙",
        "point_key": "指示",
        "point_display": "指示（しじ）",
        "family": "kanji_reading",
        "weight": 2.7,
        "prompt": "災害のときは、係員の「指示」に従ってください。「指示」の読み方は？",
        "choices": ["しじ", "じし"],
        "answer": "しじ",
        "full_ja": "災害のときは、係員の指示に従ってください。",
        "teach_left": {"ja": "指示（し・じ）", "sub": "先清音 し、后浊音 じ"},
        "teach_right": {"ja": "✕ じし", "sub": "把清浊顺序颠倒了"},
        "core_rule": "指（し，同：指輪・指定）是清音，示（じ）是浊音，合起来「しじ」。",
        "option_notes": {
            "しじ": "「指示」标准音读（①型）：指（し）＋示（じ）。",
            "じし": "前后清浊颠倒的典型误读。",
        },
    },
    {
        "id": "N3-V21",
        "subject": "語彙",
        "point_key": "加える",
        "point_display": "加える（くわえる）",
        "family": "kanji_reading",
        "weight": 2.7,
        "prompt": "スープに塩を少し「加えて」味を調えた。「加えて」の読み方は？",
        "choices": ["くわえて", "かえて"],
        "answer": "くわえて",
        "full_ja": "スープに塩を少し加えて味を調えた。",
        "teach_left": {"ja": "加える（くわえる）", "sub": "训读三拍 く・わ・える · 添加"},
        "teach_right": {"ja": "変える（かえる）", "sub": "改变、更换"},
        "core_rule": "「加える」训读为「くわえる」（往里添加）；「かえる」是「変える／換える」。",
        "option_notes": {
            "くわえて": "「加える（くわえる）」的正确训读。",
            "かえて": "把音读「か（参加）」误套进训读动词。",
        },
    },
]

NEW_VARIANT_CARDS = [
    {
        "id": "VAR-G22",
        "variant_of": "N3-G22",
        "subject": "文法",
        "point_key": "〜てたまらない",
        "prompt": "昨日の夜から奥歯が痛くて（　　）。",
        "choices": ["しかたがない", "かまわない"],
        "answer": "しかたがない",
        "full_ja": "昨日の夜から奥歯が痛くてしかたがない。",
        "core_rule": "「痛くてしかたがない」＝「痛くてたまらない」（疼得受不了、毫无办法）。",
        "option_notes": {
            "しかたがない": "接在形容词て形「痛くて」后，表示疼得受不了。",
            "かまわない": "意为「无所谓、没关系」，与牙疼难忍矛盾。",
        },
    },
    {
        "id": "VAR-G23",
        "variant_of": "N3-G23",
        "subject": "文法",
        "point_key": "〜わりに",
        "prompt": "彼はたくさん食べる（　　）、ぜんぜん太らない。",
        "choices": ["わりに", "につれて"],
        "answer": "わりに",
        "full_ja": "彼はたくさん食べるわりに、ぜんぜん太らない。",
        "core_rule": "吃得多按理会胖，实际却一点不胖，比例反差用「わりに」。",
        "option_notes": {
            "わりに": "食量大与身材瘦不成比例，用「わりに」。",
            "につれて": "表示正比渐变（越吃越胖），与「ぜんぜん太らない」矛盾。",
        },
    },
    {
        "id": "VAR-H11",
        "variant_of": "N3-H11",
        "subject": "活用",
        "point_key": "K-041",
        "prompt": "（自己紹介で）はじめまして、今月入社した林と（　　）。",
        "choices": ["申します", "おっしゃいます"],
        "answer": "申します",
        "full_ja": "はじめまして、今月入社した林と申します。",
        "core_rule": "自我介绍「我叫…」必用谦让语「〜と申します」；「おっしゃいます」是尊敬语（您说）。",
        "option_notes": {
            "申します": "「言う」的谦让语，用于报上自己的名字。",
            "おっしゃいます": "尊敬语，绝对不能用于自己。",
        },
    },
    {
        "id": "VAR-H12",
        "variant_of": "N3-H12",
        "subject": "活用",
        "point_key": "V-031",
        "prompt": "この着物は一人でも簡単に（　　）よ。",
        "choices": ["着られます", "着れます"],
        "answer": "着られます",
        "full_ja": "この着物は一人でも簡単に着られますよ。",
        "core_rule": "N3卷面语法题考正式形：一段动词「着る」可能形必须保留「ら」→ 着られます（着れます是口语ら抜き）。",
        "option_notes": {
            "着られます": "一段动词「着る」的标准正式可能形。",
            "着れます": "口语省略了「ら」的ら抜き言葉，考试笔试判错。",
        },
    },
    {
        "id": "VAR-V14",
        "variant_of": "N3-V14",
        "subject": "語彙",
        "point_key": "からから",
        "prompt": "サウナから出た後で、のどが（　　）だったのですぐ水を飲んだ。",
        "choices": ["からから", "ぎっしり"],
        "answer": "からから",
        "full_ja": "サウナから出た後で、のどがからからだったのですぐ水を飲んだ。",
        "core_rule": "蒸完桑拿喉咙干透＝のどがからから；ぎっしり是塞得满满当当。",
        "option_notes": {
            "からから": "口干舌燥、水分干透。",
            "ぎっしり": "日程或箱子塞得满满当当。",
        },
    },
    {
        "id": "VAR-V16",
        "variant_of": "N3-V16",
        "subject": "語彙",
        "point_key": "がっかり",
        "prompt": "熱いシャワーを浴びたら、頭も体も（　　）した。",
        "choices": ["すっきり", "がっかり"],
        "answer": "すっきり",
        "full_ja": "熱いシャワーを浴びたら、頭も体もすっきりした。",
        "core_rule": "冲完热水澡浑身神清气爽＝すっきり；期待落空失望才是がっかり。",
        "option_notes": {
            "すっきり": "浑身清爽畅快。",
            "がっかり": "沮丧泄气，语义相反。",
        },
    },
]

NEW_EXTRA_WORDS = {
    "実家": {"kana": "じっか", "pitch": "⓪", "head": "実家", "pos": "名詞", "zh": "老家、父母家", "tip": "実家に帰る（促音 っか）"},
    "家賃": {"kana": "やちん", "pitch": "①", "head": "家賃", "pos": "名詞", "zh": "房租", "tip": "家賃が高い"},
    "ゆるやか": {"kana": "ゆるやか", "pitch": "②", "head": "緩やかだ", "pos": "な形容詞", "zh": "平缓的、和缓的", "tip": "坂がゆるやかだ"},
    "初心者": {"kana": "しょしんしゃ", "pitch": "②", "head": "初心者", "pos": "名詞", "zh": "初学者、新手", "tip": "初心者向きだ"},
    "無断": {"kana": "むだん", "pitch": "⓪", "head": "無断", "pos": "名詞", "zh": "擅自、不请假", "tip": "無断で休む（无故旷工）"},
    "真夏": {"kana": "まなつ", "pitch": "⓪", "head": "真夏", "pos": "名詞", "zh": "盛夏、大夏天", "tip": "まるで真夏のように暑い"},
    "ダイヤ": {"kana": "ダイヤ", "pitch": "①", "head": "ダイヤ", "pos": "名詞", "zh": "列车运行时刻表", "tip": "新幹線のダイヤが乱れる"},
    "推薦状": {"kana": "すいせんじょう", "pitch": "⓪", "head": "推薦状", "pos": "名詞", "zh": "推荐信", "tip": "先生が推薦状を書いてくださった"},
    "御社": {"kana": "おんしゃ", "pitch": "①", "head": "御社", "pos": "名詞", "zh": "贵公司（口头敬称）", "tip": "口头说 御社（おんしゃ），书面写 貴社"},
    "始発": {"kana": "しはつ", "pitch": "⓪", "head": "始発", "pos": "名詞", "zh": "首班电车", "tip": "始発に乗る ↔ 終電"},
    "企画書": {"kana": "きかくしょ", "pitch": "⓪", "head": "企画書", "pos": "名詞", "zh": "策划书、方案书", "tip": "企画書を拝見しました"},
    "自動ドア": {"kana": "じどうドア", "pitch": "④", "head": "自動ドア", "pos": "名詞", "zh": "自动门", "tip": "自動ドアが開いた"},
    "網棚": {"kana": "あみだな", "pitch": "⓪", "head": "網棚", "pos": "名詞", "zh": "（电车座位上方）行李架", "tip": "網棚にかばんを置く"},
    "報告書": {"kana": "ほうこくしょ", "pitch": "⓪", "head": "報告書", "pos": "名詞", "zh": "报告书、汇报材料", "tip": "報告書をまとめる"},
    "音色": {"kana": "ねいろ", "pitch": "⓪", "head": "音色", "pos": "名詞", "zh": "音色、琴声", "tip": "训读 ねいろ！ピアノの音色"},
    "聞き入った": {"kana": "ききいった", "pitch": "④", "head": "聞き入る", "pos": "五段・自動詞", "zh": "听入迷了、凝神倾听", "tip": "うっとり聞き入る"},
    "商店街": {"kana": "しょうてんがい", "pitch": "③", "head": "商店街", "pos": "名詞", "zh": "商业街、老街商铺", "tip": "商店街をぶらぶら散歩する"},
    "係員": {"kana": "かかりいん", "pitch": "③", "head": "係員", "pos": "名詞", "zh": "工作人员、值班员", "tip": "係員の指示に従う"},
    "従う": {"kana": "したがう", "pitch": "⓪", "head": "従う", "pos": "五段・自動詞", "zh": "服从、遵从", "tip": "指示に従う（助词用 に）"},
    "調えた": {"kana": "ととのえた", "pitch": "④", "head": "調える", "pos": "一段・他動詞", "zh": "调好（味道）、整理好", "tip": "味を調える"},
    "奥歯": {"kana": "おくば", "pitch": "①", "head": "奥歯", "pos": "名詞", "zh": "后槽牙、臼齿", "tip": "奥歯が痛くてしかたがない"},
}

from weak_expansion_wave2 import (
    WAVE2_EXTRA_WORDS,
    WAVE2_POINT_META,
    WAVE2_PRIMARY_CARDS,
    WAVE2_VARIANT_CARDS,
)

NEW_POINT_META.update(WAVE2_POINT_META)
NEW_PRIMARY_CARDS.extend(WAVE2_PRIMARY_CARDS)
NEW_VARIANT_CARDS.extend(WAVE2_VARIANT_CARDS)
NEW_EXTRA_WORDS.update(WAVE2_EXTRA_WORDS)

from weak_expansion_wave3 import (
    WAVE3_EXTRA_WORDS,
    WAVE3_VARIANT_CARDS,
)

NEW_VARIANT_CARDS.extend(WAVE3_VARIANT_CARDS)
NEW_EXTRA_WORDS.update(WAVE3_EXTRA_WORDS)

from weak_expansion_wave4 import (
    WAVE4_EXTRA_WORDS,
    WAVE4_VARIANT_CARDS,
)

NEW_VARIANT_CARDS.extend(WAVE4_VARIANT_CARDS)
NEW_EXTRA_WORDS.update(WAVE4_EXTRA_WORDS)

try:
    from weak_expansion_wave5 import (
        WAVE5_EXTRA_WORDS,
        WAVE5_VARIANT_CARDS,
    )
    NEW_VARIANT_CARDS.extend(WAVE5_VARIANT_CARDS)
    NEW_EXTRA_WORDS.update(WAVE5_EXTRA_WORDS)
except ImportError:
    pass

try:
    from weak_expansion_wave6 import (
        WAVE6_EXTRA_WORDS,
        WAVE6_POINT_META,
        WAVE6_PRIMARY_CARDS,
        WAVE6_VARIANT_CARDS,
    )
    NEW_POINT_META.update(WAVE6_POINT_META)
    NEW_PRIMARY_CARDS.extend(WAVE6_PRIMARY_CARDS)
    NEW_VARIANT_CARDS.extend(WAVE6_VARIANT_CARDS)
    NEW_EXTRA_WORDS.update(WAVE6_EXTRA_WORDS)
except ImportError:
    pass

try:
    from weak_expansion_wave7 import (
        WAVE7_EXTRA_WORDS,
        WAVE7_POINT_META,
        WAVE7_PRIMARY_CARDS,
        WAVE7_VARIANT_CARDS,
    )
    NEW_POINT_META.update(WAVE7_POINT_META)
    NEW_PRIMARY_CARDS.extend(WAVE7_PRIMARY_CARDS)
    NEW_VARIANT_CARDS.extend(WAVE7_VARIANT_CARDS)
    NEW_EXTRA_WORDS.update(WAVE7_EXTRA_WORDS)
except ImportError:
    pass

try:
    from weak_expansion_wave8 import (
        WAVE8_EXTRA_WORDS,
        WAVE8_POINT_META,
        WAVE8_PRIMARY_CARDS,
        WAVE8_VARIANT_CARDS,
    )
    NEW_POINT_META.update(WAVE8_POINT_META)
    NEW_PRIMARY_CARDS.extend(WAVE8_PRIMARY_CARDS)
    NEW_VARIANT_CARDS.extend(WAVE8_VARIANT_CARDS)
    NEW_EXTRA_WORDS.update(WAVE8_EXTRA_WORDS)
except ImportError:
    pass

try:
    from weak_expansion_wave9 import WAVE9_EXTRA_WORDS, WAVE9_VARIANT_CARDS
    NEW_VARIANT_CARDS.extend(WAVE9_VARIANT_CARDS)
    NEW_EXTRA_WORDS.update(WAVE9_EXTRA_WORDS)
except ImportError:
    pass

try:
    from weak_expansion_wave10 import (
        WAVE10_EXTRA_WORDS,
        WAVE10_POINT_META,
        WAVE10_PRIMARY_CARDS,
        WAVE10_VARIANT_CARDS,
    )
    NEW_POINT_META.update(WAVE10_POINT_META)
    NEW_PRIMARY_CARDS.extend(WAVE10_PRIMARY_CARDS)
    NEW_VARIANT_CARDS.extend(WAVE10_VARIANT_CARDS)
    NEW_EXTRA_WORDS.update(WAVE10_EXTRA_WORDS)
except ImportError:
    pass

try:
    from weak_expansion_wave12 import WAVE12_EXTRA_WORDS, WAVE12_VARIANT_CARDS
    NEW_VARIANT_CARDS.extend(WAVE12_VARIANT_CARDS)
    NEW_EXTRA_WORDS.update(WAVE12_EXTRA_WORDS)
except ImportError:
    pass

try:
    from weak_expansion_wave13 import (
        WAVE13_EXTRA_WORDS,
        WAVE13_PRIMARY_CARDS,
        WAVE13_VARIANT_CARDS,
    )
    NEW_PRIMARY_CARDS.extend(WAVE13_PRIMARY_CARDS)
    NEW_VARIANT_CARDS.extend(WAVE13_VARIANT_CARDS)
    NEW_EXTRA_WORDS.update(WAVE13_EXTRA_WORDS)
except ImportError:
    pass

try:
    from weak_expansion_wave14 import (
        WAVE14_EXTRA_WORDS,
        WAVE14_POINT_META,
        WAVE14_PRIMARY_CARDS,
        WAVE14_VARIANT_CARDS,
    )
    NEW_POINT_META.update(WAVE14_POINT_META)
    NEW_PRIMARY_CARDS.extend(WAVE14_PRIMARY_CARDS)
    NEW_VARIANT_CARDS.extend(WAVE14_VARIANT_CARDS)
    NEW_EXTRA_WORDS.update(WAVE14_EXTRA_WORDS)
except ImportError:
    pass

try:
    from weak_expansion_wave15 import (
        WAVE15_EXTRA_WORDS,
        WAVE15_VARIANT_CARDS,
    )
    NEW_VARIANT_CARDS.extend(WAVE15_VARIANT_CARDS)
    NEW_EXTRA_WORDS.update(WAVE15_EXTRA_WORDS)
except ImportError:
    pass




