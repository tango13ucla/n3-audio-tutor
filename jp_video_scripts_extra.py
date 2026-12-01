#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Extended Curated Documentary Photography Topics & NHK-Grade All-Japanese Video Scripts
for Vol.12–Vol.22 plus Vol.24 & Vol.25 (`jp_video_scripts_extra.py`).

Exports:
- `EXTRA_CURATED_VISUAL_TOPICS`: Wikimedia/Japanese-Wikipedia photography queries for all 12
  scenes of `uchi24_*` and `uchi25_*`, matching `CURATED_VISUAL_TOPICS` in `radio_visual_studio.py`.
- `EXTRA_CURATED_JP_VIDEO_SCRIPTS`: 13 bespoke 15-line all-Japanese documentary scripts
  (Vol.12–Vol.22 + Vol.24 + Vol.25), matching `CURATED_JP_VIDEO_SCRIPTS` in `radio_visual_studio.py`.
"""
from __future__ import annotations

from typing import Any

EXTRA_CURATED_VISUAL_TOPICS: dict[str, dict[str, list[str]]] = {
    # ---- Vol.24 (Mingei, Ukiyo-e & Renaissance/Impressionism, Katsura & Taut, Treg Immunity) ----
    "uchi24_s1_news_fallback": {
        "ja_wiki": ["日本民藝館", "柳宗悦", "益子焼"],
        "wm_queries": [
            "Japanese Folk Crafts Museum pottery",
            "Japan Folk Crafts Museum Tokyo",
            "Mashiko traditional pottery Japan",
        ],
    },
    "uchi24_s2a_renaissance_ukiyoe_part1": {
        "ja_wiki": ["富嶽三十六景", "葛飾北斎", "浮世絵"],
        "wm_queries": [
            "Katsushika Hokusai Great Wave ukiyo-e",
            "Thirty-Six Views of Mount Fuji Hokusai",
            "Renaissance perspective painting Florence",
        ],
    },
    "uchi24_s2b_impressionism_echo_part2": {
        "ja_wiki": ["クロード・モネ", "歌川広重", "ジャポニスム"],
        "wm_queries": [
            "Claude Monet Giverny Japanese bridge",
            "Utagawa Hiroshige woodblock print",
            "Monet water lilies Giverny pond",
        ],
    },
    "uchi24_s3a_katsura_taut_part1": {
        "ja_wiki": ["桂離宮", "ブルーノ・タウト"],
        "wm_queries": [
            "Katsura Imperial Villa Kyoto architecture",
            "Katsura Rikyu Shoin Kyoto",
            "Bruno Taut architecture",
        ],
    },
    "uchi24_s3b_taut_modernism_part2": {
        "ja_wiki": ["桂離宮", "日光東照宮"],
        "wm_queries": [
            "Katsura Imperial Villa wooden architecture garden",
            "Nikko Toshogu Shrine Yomeimon",
            "Katsura Imperial Villa Kyoto garden",
        ],
    },
    "uchi24_s4_world_immune_treg": {
        "ja_wiki": ["免疫系", "大阪大学", "制御性T細胞"],
        "wm_queries": [
            "Immunology laboratory microscope science",
            "Osaka University campus research",
            "Biomedical laboratory cell microscopy",
        ],
    },
    # ---- Vol.25 (Saitama Flood Temple, Nemawashi/Ringi/Keigo, Hidden Champions, Microbiome) ----
    "uchi25_s1_news_fallback": {
        "ja_wiki": ["首都圏外郭放水路", "治水", "利根川"],
        "wm_queries": [
            "Metropolitan Area Outer Underground Discharge Channel Saitama",
            "G-Cans Saitama underground temple",
            "Kasukabe Saitama flood control channel",
        ],
    },
    "uchi25_s2a_nemawashi_ringi_part1": {
        "ja_wiki": ["丸の内", "東京証券取引所", "日本銀行"],
        "wm_queries": [
            "Marunouchi Tokyo financial district",
            "Bank of Japan headquarters Tokyo",
            "Tokyo Marunouchi skyline evening",
        ],
    },
    "uchi25_s2b_keigo_workplace_part2": {
        "ja_wiki": ["東京証券取引所", "霞が関", "東京駅"],
        "wm_queries": [
            "Tokyo Stock Exchange Kabutocho",
            "Kasumigaseki Tokyo government buildings",
            "Tokyo Station Marunouchi plaza",
        ],
    },
    "uchi25_s3a_hidden_champions_part1": {
        "ja_wiki": ["東大阪市", "町工場", "精密機械"],
        "wm_queries": [
            "Precision machining factory Japan",
            "Higashiosaka industrial workshop",
            "CNC precision metal milling Japan",
        ],
    },
    "uchi25_s3b_craft_finance_part2": {
        "ja_wiki": ["ものづくり", "職人", "燕市"],
        "wm_queries": [
            "Precision metalworking workshop",
            "Japanese craftsman metalworking",
            "Tsubame Sanjo metalwork Japan",
        ],
    },
    "uchi25_s4_world_microbiome": {
        "ja_wiki": ["腸内細菌", "発酵食品", "味噌"],
        "wm_queries": [
            "Japanese fermented food miso natto science",
            "Traditional Japanese miso fermentation barrel",
            "Microbiology bacteria laboratory microscope",
        ],
    },
    # ---- Vol.26 (Shunryu Suzuki / Kobun Otogawa / Kawase Hasui & Saiho-ji / Issey Miyake & Tsubame-Sanjo / 20W Brain) ----
    "uchi26_s1_news_fallback": {
        "ja_wiki": ["鈴木俊隆", "禅", "曹洞宗"],
        "wm_queries": [
            "San Francisco Zen Center meditation hall",
            "Japanese Zen temple garden stone quiet",
            "Sokoji San Francisco Japantown",
        ],
    },
    "uchi26_s2a_otogawa_zen_part1": {
        "ja_wiki": ["永平寺", "坐禅", "曹洞宗"],
        "wm_queries": [
            "Eihei-ji temple Fukui Japan",
            "Japanese zen monastery wooden corridor",
            "Zazen meditation zen hall Japan",
        ],
    },
    "uchi26_s2b_otogawa_next_part2": {
        "ja_wiki": ["永平寺", "ヨセミテ国立公園", "禅画"],
        "wm_queries": [
            "Yosemite Valley winter snow California",
            "Enso zen ink calligraphy circle",
            "Eihei-ji temple cedar forest",
        ],
    },
    "uchi26_s3a_hasui_kyoto_part1": {
        "ja_wiki": ["川瀬巴水", "西芳寺", "新版画"],
        "wm_queries": [
            "Kawase Hasui Zojoji snow shin-hanga woodblock",
            "Saiho-ji moss temple Kyoto garden",
            "Traditional Japanese ryokan wooden room Kyoto",
        ],
    },
    "uchi26_s3b_miyake_craft_part2": {
        "ja_wiki": ["三宅一生", "燕市", "金属加工"],
        "wm_queries": [
            "Tsubame Sanjo metalwork polishing Japan",
            "Issey Miyake minimalist fashion design",
            "Japanese craftsman mirror polishing stainless steel",
        ],
    },
    "uchi26_s4_world_attention_neuro": {
        "ja_wiki": ["ニューロモルフィック", "核磁気共鳴画像法", "前頭前野"],
        "wm_queries": [
            "confocal fluorescence brain neuron",
            "DTI Brain Tractographic",
            "Ryoan-ji zen garden Kyoto",
        ],
    },
    # ---- Vol.27 (Bay Area Japanese Roots / Sen no Rikyu / SF Taiko / Ruth Asawa & Noguchi / Concert Hall Acoustics & Timber) ----
    "uchi27_s1_news_fallback": {
        "ja_wiki": ["ジャパニーズ・ティー・ガーデン", "ジャパンタウン", "日本庭園"],
        "wm_queries": [
            "Japanese Tea Garden San Francisco",
            "San Francisco Japantown Peace Pagoda",
            "Hakone Gardens Saratoga",
        ],
    },
    "uchi27_s2a_rikyu_tea_part1": {
        "ja_wiki": ["千利休", "待庵", "侘び茶"],
        "wm_queries": [
            "Sen no Rikyu tea ceremony Kyoto",
            "Japanese tea room tatami traditional",
            "Urasenke tea ceremony ro kama",
        ],
    },
    "uchi27_s2b_rikyu_hideyoshi_part2": {
        "ja_wiki": ["千利休", "茶道", "裏千家"],
        "wm_queries": [
            "Urasenke tea ceremony Kyoto",
            "Japanese tea house garden stone",
            "Matcha tea bowl chawan",
        ],
    },
    "uchi27_s3a_taiko_sf_part1": {
        "ja_wiki": ["和太鼓", "太鼓", "サンフランシスコ"],
        "wm_queries": [
            "Wadaiko taiko drum performance Japan",
            "Japanese taiko drummers festival",
            "San Francisco Japantown",
        ],
    },
    "uchi27_s3b_asawa_noguchi_part2": {
        "ja_wiki": ["イサム・ノグチ", "岐阜提灯", "和紙"],
        "wm_queries": [
            "Japanese paper lantern washi Gifu",
            "De Young Museum San Francisco",
            "Traditional Japanese craft Kyoto",
        ],
    },
    "uchi27_s4_world_acoustics_timber": {
        "ja_wiki": ["豊田泰久", "サントリーホール", "木組み"],
        "wm_queries": [
            "Walt Disney Concert Hall auditorium",
            "Katsura Villa Kyoto wooden architecture",
            "Japanese temple wooden joinery",
        ],
    },
    # ---- Vol.28 (1860 Kanrin Maru / Gary Snyder & Cold Mountain / Sausalito Watts & Tassajara / Blue Bottle & Kissaten / Forest Bathing) ----
    "uchi28_s1_news_fallback": {
        "ja_wiki": ["咸臨丸", "福沢諭吉", "勝海舟"],
        "wm_queries": [
            "Kanrin Maru San Francisco 1860",
            "Fukuzawa Yukichi San Francisco",
            "San Francisco Bay Golden Gate",
        ],
    },
    "uchi28_s2a_snyder_northbeach_part1": {
        "ja_wiki": ["ゲーリー・スナイダー", "大徳寺", "ビート・ジェネレーション"],
        "wm_queries": [
            "City Lights Bookstore San Francisco",
            "Daitoku-ji temple Kyoto",
            "San Francisco North Beach",
        ],
    },
    "uchi28_s2b_hanshan_yosemite_part2": {
        "ja_wiki": ["寒山", "ヨセミテ国立公園", "禅"],
        "wm_queries": [
            "Yosemite Valley Half Dome",
            "California redwood forest Marin",
            "Japanese zen garden Kyoto",
        ],
    },
    "uchi28_s3a_watts_tassajara_part1": {
        "ja_wiki": ["アラン・ワッツ", "鈴木俊隆", "禅"],
        "wm_queries": [
            "Sausalito houseboats San Francisco Bay",
            "San Francisco Zen Center",
            "Artisan sourdough bread",
        ],
    },
    "uchi28_s3b_bluebottle_kissaten_part2": {
        "ja_wiki": ["ブルーボトルコーヒー", "喫茶店", "清澄白河"],
        "wm_queries": [
            "San Francisco Ferry Building",
            "Blue Bottle Coffee pour over",
            "Tokyo kissaten coffee shop",
        ],
    },
    "uchi28_s4_world_forest_bathing": {
        "ja_wiki": ["森林浴", "屋久島", "フィトンチッド"],
        "wm_queries": [
            "Yakushima cedar forest Japan",
            "San Francisco Presidio Golden Gate",
            "Japanese cypress forest",
        ],
    },
    # ---- Vol.29 (First Bay Tradition Redwood / Kurosawa & Lucas / Levi's to Kojima Denim / Kanaye Nagasawa Sonoma / Craft Time Capsule) ----
    "uchi29_s1_news_fallback": {
        "ja_wiki": ["バーナード・メイベック", "ジュリア・モーガン", "木造建築"],
        "wm_queries": [
            "Palace of Fine Arts San Francisco",
            "Berkeley California redwood architecture",
            "Japanese wooden shrine architecture",
        ],
    },
    "uchi29_s2a_kurosawa_lucas_part1": {
        "ja_wiki": ["黒澤明", "隠し砦の三悪人", "スター・ウォーズ"],
        "wm_queries": [
            "Akira Kurosawa Seven Samurai",
            "Yoda Fountain Presidio San Francisco",
            "Japanese samurai armor kabuto",
        ],
    },
    "uchi29_s2b_kagemusha_rescue_part2": {
        "ja_wiki": ["影武者", "黒澤明", "カンヌ国際映画祭"],
        "wm_queries": [
            "Akira Kurosawa director Japan",
            "San Francisco North Beach Sentinel Building",
            "Japanese sengoku samurai castle",
        ],
    },
    "uchi29_s3a_levis_kojima_part1": {
        "ja_wiki": ["児島", "ジーンズ", "藍染"],
        "wm_queries": [
            "Kojima Jeans Street Kurashiki",
            "Selvedge denim shuttle loom",
            "Japanese indigo dyeing aizome",
        ],
    },
    "uchi29_s3b_nagasawa_sonoma_part2": {
        "ja_wiki": ["長澤鼎", "懐石", "旬"],
        "wm_queries": [
            "Sonoma Valley vineyard California",
            "Kaiseki Kyoto cuisine",
            "Napa Valley California grapes",
        ],
    },
    "uchi29_s4_world_craft_capsule": {
        "ja_wiki": ["レコード", "フィルムカメラ", "職人"],
        "wm_queries": [
            "Vintage film camera Japan",
            "Vinyl record store",
            "Traditional Japanese craftsmanship",
        ],
    },
    # ---- Vol.30 (Contemporary SF/Bay Area Japanese Insider Guide: Sokoji & SFZC / Chado Shachu / Tanahashi & Hida Tool / Nippon Kobo & AI Salon / Soko Hardware & Mikoshi / Keiko & Third Place) ----
    "uchi30_s1_news_fallback": {
        "ja_wiki": ["坐禅", "曹洞宗", "永平寺"],
        "wm_queries": [
            "San Francisco Zen Center Buddha Hall",
            "Green Gulch Farm Zen Center Marin",
            "Japantown San Francisco Peace Plaza",
        ],
    },
    "uchi30_s2a_chado_shachu_part1": {
        "ja_wiki": ["茶道", "裏千家", "表千家"],
        "wm_queries": [
            "Japanese tea ceremony matcha",
            "Chashitsu tatami tearoom",
            "Ro and Kama Japanese tea",
        ],
    },
    "uchi30_s2b_shodo_daiku_part2": {
        "ja_wiki": ["書道", "鉋", "能楽"],
        "wm_queries": [
            "Japanese calligraphy shodo brush",
            "Japanese woodworking kumiko joinery",
            "Japanese Noh theatre kyudo",
        ],
    },
    "uchi30_s3a_contemporary_circles_part1": {
        "ja_wiki": ["実験工房", "アジア美術館", "室内楽"],
        "wm_queries": [
            "Asian Art Museum San Francisco",
            "Japantown San Francisco",
            "Japanese classical concert chamber",
        ],
    },
    "uchi30_s3b_craft_mikoshi_part2": {
        "ja_wiki": ["神輿", "日本酒", "ジャズ喫茶"],
        "wm_queries": [
            "San Francisco Cherry Blossom Festival Japantown",
            "Japanese sake barrels komodaru",
            "Vinyl turntable jazz kissa",
        ],
    },
    "uchi30_s4_world_keiko_thirdplace": {
        "ja_wiki": ["稽古", "身体性認知", "サード・プレイス"],
        "wm_queries": [
            "Human brain neurons neuroscience",
            "Japanese tea room craft community",
            "Zen meditation garden Kyoto",
        ],
    },
}


EXTRA_CURATED_JP_VIDEO_SCRIPTS: dict[str, dict[str, Any]] = {
    # ---- Vol.12: 就职冰河期 + 青函海底隧道 24 年 + 稻盛和夫日航重生 + 核谈与月球车 ----
    "uchi12_s2a_seikan_part1": {
        "title_ja": "青函トンネル二十四年の執念と、日航再生の軌跡",
        "title_zh": "青函海底隧道二十四年执念与日航重生之路",
        "lines": [
            {
                "ch": 0,
                "v": "M",
                "ja": "バブル崩壊の直後に社会へ出た氷河期世代は、今も暮らしの危機と向き合っています。",
                "zh": "泡沫破灭后步入社会的冰河期世代，至今仍在直面生计危机。",
            },
            {
                "ch": 0,
                "v": "F",
                "ja": "たった数年遅く生まれただけで、安定した仕事に就けるわけがなかったのですね。",
                "zh": "仅仅晚出生几年，就很难得到一份稳定工作。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "時代を遡ると、1954年の激しい台風による洞爺丸事故が、青函トンネル計画を動かしました。",
                "zh": "回望历史，1954年强台风引发的洞爷丸海难推动了青函隧道计划。",
            },
            {
                "ch": 1,
                "v": "F",
                "ja": "津軽海峡の複雑な地質構造を徹底的に研究したうえで、二十四年の工事が始まったのです。",
                "zh": "在彻底研究津轻海峡复杂地质结构之后，长达二十四年的工程才得以动工。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "湧き水と戦う過酷な現場で、設計を何度も見直しながら、人々はしっかり掘り進めました。",
                "zh": "在与涌水搏斗的险恶一线，工程人员反复修正设计，稳稳向前掘进。",
            },
            {
                "ch": 2,
                "v": "F",
                "ja": "三十四人の尊い犠牲という深い苦労を経て、1988年にやっと本州と北海道が結ばれました。",
                "zh": "历经三十四位工人的牺牲与重重艰辛，本州与北海道终于在1988年连为一体。",
            },
            {
                "ch": 2,
                "v": "M",
                "ja": "開通と同時に連絡船が引退した光景は、今も国民の記憶にはっきり残っています。",
                "zh": "通车同时青函渡轮谢幕的画面，至今依然清晰留在日本国民记忆里。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "もう一つの再生劇が、莫大な赤字と破産の危機に陥った日本航空の立て直しです。",
                "zh": "另一场重生奇迹，是深陷巨额亏损与破产危机的日本航空逆转重整。",
            },
            {
                "ch": 3,
                "v": "M",
                "ja": "七十八歳の稲盛和夫さんは無給で就任し、予算と利益の数字を現場へはっきり示しました。",
                "zh": "七十八岁的稻盛和夫零薪水接任，把预算与利润数字清清楚楚交给一线。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "官僚のような縦割り意識を壊し、現場の社員に責任を任せる工夫が効いたのですね。",
                "zh": "打破官僚般的部门壁垒，把责任下放给一线员工的改革奏效了。",
            },
            {
                "ch": 4,
                "v": "M",
                "ja": "その結果、社員の意識がだんだん変わり、市場の信頼と利益を取り戻しました。",
                "zh": "结果员工意识渐渐改变，日航重新赢回了市场信任与盈利。",
            },
            {
                "ch": 4,
                "v": "F",
                "ja": "翼に再び描かれた鶴丸は、諦めずに立て直す力の象徴として強い印象を残しました。",
                "zh": "重新绘上尾翼的红鹤标志，作为绝境重生的象征留下了深刻印象。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "今、世界では大国が核のルールを巡って揺れる一方で、月面車の研究では協力が進みます。",
                "zh": "如今国际上大国围绕核规则博弈不断，但在月球车研究上合作仍在推进。",
            },
            {
                "ch": 5,
                "v": "F",
                "ja": "国際社会と手を組む中でも、実際に頼れるのは自らの技術を磨く力だけですね。",
                "zh": "就算与国际伙伴携手合作，真正靠得住的终究还是打磨自身技术的实力。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "厳しい危機を越えてきた象徴的な歩みこそ、次の時代を照らす確かな灯りになります。",
                "zh": "穿越严酷危机留下的标志性足迹，正成为照亮下一个时代的微光。",
            },
        ],
    },
    # ---- Vol.13: 日银加息 + 1989 平成元年与 3% 消费税 + 丰田看板安灯 + 核聚变 ----
    "uchi13_s2a_heisei_1989_part1": {
        "title_ja": "平成元年の記憶と、トヨタ看板方式の真髄",
        "title_zh": "1989平成元年的硬币潮与丰田看板品质魂",
        "lines": [
            {
                "ch": 0,
                "v": "M",
                "ja": "十七年続いた超低金利が終わり、日本の金融市場は新しい局面へ入りました。",
                "zh": "持续十七年的超低利率落幕，日本金融市场步入全新阶段。",
            },
            {
                "ch": 0,
                "v": "F",
                "ja": "預金の利益が少しずつ増える一方で、住宅ローンの予算を気にする若者も増えていますね。",
                "zh": "存款利息一点点回升的同时，操心房贷预算的年轻人也多了起来。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "金利と物価の記憶をたどると、1989年、小渕恵三官房長官が「平成」の額を掲げました。",
                "zh": "追溯利率与物价记忆，1989年官房长官小渊惠三高举起了「平成」墨宝。",
            },
            {
                "ch": 1,
                "v": "F",
                "ja": "昭和の幕が下りた直後に三パーセントの消費税が始まり、一円玉がどんどん増えたそうです。",
                "zh": "昭和刚一谢幕，百分之三消费税随即落地，一圆硬币一下子涌进街头巷尾。",
            },
            {
                "ch": 2,
                "v": "M",
                "ja": "当時の市場は土地の値段が下がるわけがないと信じ、日経平均は最高値を記録しました。",
                "zh": "当年市场坚信地价绝不会下跌，日经平均指数冲上了历史巅峰。",
            },
            {
                "ch": 2,
                "v": "F",
                "ja": "しかしバブル崩壊という大きな危機を経て、三十四年後にやっと高値を更新したのですね。",
                "zh": "可历经泡沫破灭的巨大危机，整整三十四年后股市才终于刷新前高。",
            },
            {
                "ch": 2,
                "v": "M",
                "ja": "景気は永遠に続くわけではないという常識を、社会全体がしっかり学び直しました。",
                "zh": "景气并非永无止境这一常识，整个日本社会都扎扎实实重修了一课。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "そんな日本製造業の代表が、1956年に大野耐一さんが生んだトヨタの看板方式です。",
                "zh": "而日本制造业的代表，正是1956年大野耐一创立的丰田看板方式。",
            },
            {
                "ch": 3,
                "v": "M",
                "ja": "大きな倉庫を省くかわりに、アメリカのスーパーの仕組みを研究して生産構造を設計しました。",
                "zh": "他没有修建庞大仓库，而是研究美国超市补货机制，重新设计了生产结构。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "必要な部品だけをぴったり届ける工夫で、無駄な在庫が自然に減る仕組みへ変えたのですね。",
                "zh": "靠按需精准送达零件的巧思，把产线改造成多余库存自然减少的系统。",
            },
            {
                "ch": 4,
                "v": "M",
                "ja": "さらにトヨタは、不良品に気づけば誰でもラインを止められるルールを徹底しました。",
                "zh": "丰田还彻底落实了一项规则：谁发现次品，谁就能立刻叫停整条产线。",
            },
            {
                "ch": 4,
                "v": "F",
                "ja": "目の前の利益より品質を優先し、原因がはっきり納得できるまで問い続ける姿勢が印象的です。",
                "zh": "把品质置于眼前利润之上，追问到彻底弄清根源的态度令人印象深刻。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "今、世界の電力需要がだんだん膨らむ中で、人工太陽と呼ばれる核融合の研究が加速しています。",
                "zh": "如今随着全球电力需求渐渐膨胀，被称为人造太阳的核聚变研究正在提速。",
            },
            {
                "ch": 5,
                "v": "F",
                "ja": "欧米と競い合う最前線で、日本の精密なコイル設計こそが技術力の象徴になっていますね。",
                "zh": "在与欧美竞速的前沿阵地，日本的精密线圈设计正成为技术实力的象征。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "派手な熱狂に頼らず、現場の設計と工夫を積み重ねる力こそが次の市場を動かします。",
                "zh": "不靠浮华狂热，靠一线设计与巧思日积月累的力量，才能撬动下一个市场。",
            },
        ],
    },
    # ---- Vol.14: 熊害山村 + 1995 阪神大地震与志愿元年 + 回转寿司 + 后量子密码 ----
    "uchi14_s2a_hanshin_1995_part1": {
        "title_ja": "阪神大震災からの再生と、回転寿司のひらめき",
        "title_zh": "1995阪神大地震后的重生与回转寿司灵感",
        "lines": [
            {
                "ch": 0,
                "v": "M",
                "ja": "近年、東北や北海道の市街地で、昔はめったに見なかった熊の出没が話題になっています。",
                "zh": "近年来，过去难得一见的野熊频频闯进东北和北海道市区，成为热议话题。",
            },
            {
                "ch": 0,
                "v": "F",
                "ja": "山村の人口が減るにつれて、森と暮らしを分けていた境界線がだんだん曖昧になったのですね。",
                "zh": "随着山村人口减少，分隔森林与人类生活的边界线渐渐模糊了。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "町の安全という常識が根底から揺らいだ象徴的な朝が、1995年一月の阪神淡路大震災でした。",
                "zh": "彻底动摇城市安全常识的标志性清晨，是1995年1月的阪神淡路大地震。",
            },
            {
                "ch": 1,
                "v": "F",
                "ja": "午前五時四十六分、高速道路が倒れ、神戸の街がぼろぼろになった光景は強い印象を残しました。",
                "zh": "清晨五点四十六分高架侧翻、神户城区满目疮痍的画面留下了强烈冲击。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "想定外の危機に直面してはじめて、日本の都市は耐震構造と設計を徹底的に見直したのです。",
                "zh": "直到直面超乎预想的危机，日本城市才彻底重审了抗震结构与建筑设计。",
            },
            {
                "ch": 2,
                "v": "F",
                "ja": "同時に全国から百三十七万人の若者が駆けつけ、助け合う心の象徴であるボランティア元年が生まれました。",
                "zh": "与此同时全国一百三十七万年轻人奔赴灾区，诞生了象征守望相助的志愿元年。",
            },
            {
                "ch": 2,
                "v": "M",
                "ja": "行政の指示を待つだけではなく、市民同士がしっかり手を組む社会へと変わったのですね。",
                "zh": "人们不再只等行政指令，社会转向了市民彼此紧密携手的新形态。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "視点を関西の食へ移すと、1958年に東大阪の白石義明さんが回転寿司を発明しました。",
                "zh": "把镜头转向关西饮食，1958年东大阪的白石义明发明了回转寿司。",
            },
            {
                "ch": 3,
                "v": "M",
                "ja": "ビール工場のベルトから着想し、皿が落ちないぴったりの速度を十年かけて研究したそうです。",
                "zh": "他从啤酒厂传送带获得灵感，耗时十年研究出转弯时碟子不滑落的黄金速度。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "普通の労働者も限られた予算で寿司を囲む楽しさを広めたいという工夫が素敵ですね。",
                "zh": "想让普通劳动者用有限预算也能围坐吃寿司，这份巧思真动人。",
            },
            {
                "ch": 4,
                "v": "M",
                "ja": "当初は世間の批判も浴びましたが、1970年の大阪万博で百万皿を売り、一気に市場を開きました。",
                "zh": "起初虽饱受世俗批评，但在1970年大阪万博狂卖百万盘后一举打开市场。",
            },
            {
                "ch": 4,
                "v": "F",
                "ja": "誰もが気軽に味わえる新しいルールを作り、回転寿司は日本食の代表になったのですね。",
                "zh": "它定下人人都能轻松享用的新规矩，成了日本料理走向世界的代表。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "現代では量子コンピュータの研究がどんどん進み、銀行の暗号を守る新たな危機も迫っています。",
                "zh": "如今量子计算研究突飞猛进，保护银行加密体系的新危机也在逼近。",
            },
            {
                "ch": 5,
                "v": "F",
                "ja": "実用化される前に国際ルールへ合わせて暗号設計を書き換えるのは、決して油断できない課題です。",
                "zh": "在量子机实用化前按国际规则改写加密设计，是丝毫不能大意的课题。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "街の構造も食の市場も金融の安全も、危機をはっきり見つめる所から進化が始まります。",
                "zh": "无论城市结构、餐饮市场还是金融安全，进化都始于清醒直面危机。",
            },
        ],
    },
    # ---- Vol.15: 东京一极集中 + 1958 本田超级幼兽 + 无印良品减法美学 + 减重药反思 ----
    "uchi15_s2a_super_cub_1958_part1": {
        "title_ja": "本田スーパーカブの原点と、無印良品の引き算",
        "title_zh": "1958本田超级幼兽与无印良品的减法哲学",
        "lines": [
            {
                "ch": 0,
                "v": "M",
                "ja": "東京都が独自の子育て支援に多額の予算を投じたところ、周辺の県から反発が起きました。",
                "zh": "东京都向本地育儿补贴投入巨额预算，引来周边各县的强烈抗议。",
            },
            {
                "ch": 0,
                "v": "F",
                "ja": "東京へ人が集まりすぎる一方で、地方の人口が減る構造はだんだん深刻になっていますね。",
                "zh": "人口过度涌向东京而地方持续萎缩的结构，正变得越来越严峻。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "戦後の東京の街を走り抜けた象徴が、1958年に本田宗一郎さんが生んだスーパーカブです。",
                "zh": "穿梭战后东京街头的时代象征，是1958年本田宗一郎打造的 Super Cub。",
            },
            {
                "ch": 1,
                "v": "F",
                "ja": "そば屋の出前でも片手でしっかり運転できるよう、徹底的に現場を研究して設計したそうですね。",
                "zh": "听说为了让荞麦面外卖员单手也能稳稳驾驶，他深入一线彻底研究并反复设计。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "泥よけカバーや低い車体の工夫は、日本の狭い路地にぴったり合う実用美の結晶でした。",
                "zh": "挡泥板与低踏板的巧思，正是严丝合缝贴合日本窄巷的实用美学结晶。",
            },
            {
                "ch": 2,
                "v": "F",
                "ja": "郵便配達から東南アジアの市場まで広がり、累計一億台という圧倒的な結果を生みました。",
                "zh": "从日本邮递员一路驰骋到东南亚市场，创下累计破一亿台的惊人成绩。",
            },
            {
                "ch": 2,
                "v": "M",
                "ja": "派手な自慢ではなく、毎日の暮らしを支える頑丈さこそが世界の人々に強い印象を与えたのです。",
                "zh": "不是浮夸炫耀，撑起日常生计的皮实耐用，才给全世界留下了深刻印象。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "同じく暮らしの本質を見つめ直したのが、1980年に誕生した無印良品の挑戦ですね。",
                "zh": "同样回归生活本质的，还有1980年诞生的无印良品的逆势挑战。",
            },
            {
                "ch": 3,
                "v": "M",
                "ja": "ブランドばかり追う世間の常識に逆らい、無駄な包装を省くことで利益と価格のバランスを守りました。",
                "zh": "逆着追捧名牌的世俗常识，靠省去冗余包装守住了价格与利润的平衡。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "割れた椎茸や未漂白の紙も、理由をはっきり伝えれば客が納得するわけですね。",
                "zh": "哪怕是碎香菇和未漂白纸巾，只要把理由讲明白，顾客自然心服口服。",
            },
            {
                "ch": 4,
                "v": "M",
                "ja": "こうして「印のない良さ」は、世界市場で日本の美意識を代表する確かな象徴になりました。",
                "zh": "就这样，「没有商标的好物」在全球市场成了代表日本审美的鲜明象征。",
            },
            {
                "ch": 4,
                "v": "F",
                "ja": "足し算ではなく引き算の設計が、現代のシンプルな暮らしにすっきり響くのですね。",
                "zh": "不做加法做减法的设计，与当代追求清爽简单的生活格外契合。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "最後に欧米で減量薬の市場がどんどん膨らむ中、肥満率の低い日本からは冷静な声も上がります。",
                "zh": "最后看欧美迅速膨胀的减重药市场，肥胖率偏低的日本也传出冷静反思。",
            },
            {
                "ch": 5,
                "v": "F",
                "ja": "医療のルールを守らず美容目的で薬に頼る危機は、決して軽く見てはいけない話題です。",
                "zh": "绕开医疗规则、出于美容目的依赖药物的隐患，绝不是可以轻视的话题。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "バイクも日用品も健康も、余計なものを省いて本質をしっかり守る知恵が時代を越えていきます。",
                "zh": "无论摩托、日用品还是健康，删繁就简守住本质的智慧才能跨越时代。",
            },
        ],
    },
    # ---- Vol.16: 京都住宿税 + 1980 东陶卫洗丽 + 优衣库摇粒绒发热内衣 + mRNA癌症疫苗 ----
    "uchi16_s2a_toto_washlet_1980_part1": {
        "title_ja": "ふるさと納税の攻防と、現場から生まれた日本のものづくり",
        "title_zh": "故乡税暗战与一线死磕出的日本制造传奇",
        "lines": [
            {
                "ch": 0,
                "v": "M",
                "ja": "地方を応援する仕組みとして始まったふるさと納税ですが、返礼品をめぐる激しい競争が起きました。",
                "zh": "初衷是支援地方的故乡税制度，却演变成了围绕返礼品的激烈竞争。",
            },
            {
                "ch": 0,
                "v": "F",
                "ja": "都市部の自治体にとって大きな減収になるため、国もルールを見直す動きを強めていますね。",
                "zh": "由于都市区自治体税收大幅流失，中央政府也不得不收紧规则。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "現場の執念で世界を驚かせた日本の象徴といえば、1980年に誕生したＴＯＴＯのウォシュレットです。",
                "zh": "靠一线执着惊艳世界的日本象征，便是1980年诞生的 TOTO Washlet。",
            },
            {
                "ch": 1,
                "v": "F",
                "ja": "輸入品の欠点を直すため、三百人の社員を実測してぴったりの角度を研究したとは驚きです。",
                "zh": "为解决进口货的缺陷，工程师实测三百名员工来研究精准喷水角度，实在令人惊叹。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "水温と安全構造を徹底的に設計したうえで、誰が使ってもすっきり快適な一台に仕上げました。",
                "zh": "在彻底设计好水温与安全结构之后，才造出人人用着都清爽舒适的产品。",
            },
            {
                "ch": 2,
                "v": "F",
                "ja": "発売当初は世間が恥ずかしがって売れず、予算も限られる苦しい時期が続いたそうですね。",
                "zh": "听说刚上市时大众觉得难为情，销量惨淡且预算吃紧，熬过一段苦日子。",
            },
            {
                "ch": 2,
                "v": "M",
                "ja": "そこで戸川純さんの大胆な広告が常識を破り、だんだん全国の家庭へ一気に広がっていきました。",
                "zh": "随后户川纯大胆直白的广告打破禁忌常识，Washlet 渐渐飞入千家万户。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "もう一つ、1998年に日本の衣料市場を塗り替えたのが、ユニクロの原宿出店とフリースです。",
                "zh": "另一段传奇，是1998年 Uniqlo 杀进原宿，靠 Fleece 改写了日本服装市场。",
            },
            {
                "ch": 3,
                "v": "M",
                "ja": "千九百円という手頃な価格で暖かい服を届け、わずか二年で二千六百万着もどんどん売れました。",
                "zh": "以一千九百日元亲民价格送上温暖，短短两年就卖出了两千六百万件。",
            },
            {
                "ch": 4,
                "v": "F",
                "ja": "しかし電車でそっくりな服ばかりになるブームの反動で、業績は一時大きな危機に陥りました。",
                "zh": "可满电车撞衫的热潮退去后，公司业绩一度跌入剧烈危机。",
            },
            {
                "ch": 4,
                "v": "M",
                "ja": "柳井正さんは「一勝九敗」と現実をはっきり見つめ、素材の東レと組む道を選んだのです。",
                "zh": "柳井正坦承「一胜九败」并清醒直面现实，选择了与材料巨头东丽联手。",
            },
            {
                "ch": 4,
                "v": "F",
                "ja": "諦めることなく共同研究を重ねた結果、機能性インナーは日本を代表する存在になりましたね。",
                "zh": "坚持不懈联合研发的成果，让 Heattech 成了代表日本的科技服饰。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "一方、医療の世界では欧米でがん向けｍＲＮＡワクチンの研究と臨床が加速しています。",
                "zh": "另一边在医学领域，欧美针对癌症的mRNA疫苗研究与临床正全速推进。",
            },
            {
                "ch": 5,
                "v": "F",
                "ja": "基礎力がありながら開発で遅れた日本にとって、制度の壁を越えてしっかり巻き返すことが急務です。",
                "zh": "对拥有扎实基础研究却在落地慢半拍的日本而言，打破制度壁垒迎头赶上已是当务之急。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "暮らしの設備も服も最先端医療も、現場の苦労と粘り強い設計が未来の市場を切り開きます。",
                "zh": "无论居家器物、衣料还是尖端医疗，一线甘苦与执着设计才能开拓未来市场。",
            },
        ],
    },
    # ---- Vol.17: 新版日元拒收 + 1987 国铁民营化拆分 + 吉野家牛丼停卖复活 + 全固态电池 ----
    "uchi17_s2a_jnr_part1": {
        "title_ja": "国鉄分割民営化の決断と、吉野家が守った約束",
        "title_zh": "1987日本国铁民营化拆分与吉野家的味觉坚守",
        "lines": [
            {
                "ch": 0,
                "v": "M",
                "ja": "二十年ぶりに渋沢栄一の新札が登場しましたが、券売機の更新予算に悩む小さな店もあります。",
                "zh": "阔别二十年，印着涩泽荣一的新版日元亮相，可不少小店正为换券卖机的预算发愁。",
            },
            {
                "ch": 0,
                "v": "F",
                "ja": "キャッシュレスがどんどん広がる一方で、現金文化の根強い日本の様子がはっきり見えますね。",
                "zh": "无现金支付飞速普及的同时，日本深厚的现金底色依然清晰可见。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "巨大な仕組みを変えた歴史の代表例が、1987年の日本国有鉄道の分割民営化でした。",
                "zh": "重塑庞大体制的历史代表，正是1987年日本国有铁道的分割民营化。",
            },
            {
                "ch": 1,
                "v": "F",
                "ja": "三十七兆円の赤字とストライキが続き、官僚的な体質への不信が深刻な危機を招いたのですね。",
                "zh": "三十七兆日元巨债叠加频繁罢工，官僚化作风失去民心，酿成深刻危机。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "時刻通りの運行さえ揺らいだ結果、国鉄の構造を根本から作り直すルールが決められました。",
                "zh": "连准点发车都难以保障，最终促使政府定下彻底重造国铁结构的规则。",
            },
            {
                "ch": 2,
                "v": "F",
                "ja": "七つのＪＲへ分かれると、駅のサービスはだんだん洗練され、駅ナカ商業も大きな利益を生みました。",
                "zh": "拆成七家JR公司后，车站服务渐渐焕然一新，站内商业也带来丰厚利润。",
            },
            {
                "ch": 2,
                "v": "M",
                "ja": "ただし全てが順調なわけではなく、人口が減る北海道などの地方路線は厳しい課題を抱えています。",
                "zh": "不过并非处处顺遂，人口外流的北海道等地方线路仍背负沉重难题。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "企業の信頼という点では、狂牛病の危機に見舞われた吉野家の決断も強い印象を残しました。",
                "zh": "谈到企业信誉，遭遇疯牛病断货危机的吉野家同样留下了深刻印象。",
            },
            {
                "ch": 3,
                "v": "M",
                "ja": "米国産牛肉が止まった際、他社が豪州産へ切り替えても、吉野家は伝統の味を譲ることを拒みました。",
                "zh": "美国牛肉断供后，即便同行全换澳洲牛肉，吉野家也拒绝在传统风味上让步。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "目先の利益より客との約束を優先し、看板の牛丼を二年半も止める覚悟は簡単ではありません。",
                "zh": "宁可把招牌牛丼停卖两年半也不牺牲品质，这份舍眼前利润守承诺的决断绝非易事。",
            },
            {
                "ch": 4,
                "v": "M",
                "ja": "2006年の復活の日、やっと届いた一杯に行列ができた光景は、信頼の象徴になりました。",
                "zh": "2006年复活当天，人们为久违的一碗牛丼排起长队，成了品牌信任的象征。",
            },
            {
                "ch": 4,
                "v": "F",
                "ja": "一度失ってはじめて、変わらぬ味をしっかり守り続ける重みが世間へ伝わったのですね。",
                "zh": "失去过一次，世人才真正体会到坚守不变风味的分量。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "現在の自動車市場では、電気自動車の激しい価格競争の中で全固体電池の研究が進んでいます。",
                "zh": "当下汽车市场里，电动车价格战白热化，全固态电池研发正全速推进。",
            },
            {
                "ch": 5,
                "v": "F",
                "ja": "特許の数だけで勝てるわけではないからこそ、材料設計と量産技術の勝負が待っていますね。",
                "zh": "单靠专利数量未必能赢，接下来拼的是材料设计与量产落地的真功夫。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "鉄道も食も次世代の電池も、苦しい危機の時に貫いた信念こそが次の市場を動かします。",
                "zh": "无论铁道、餐饮还是下一代电池，低谷危机时守住的信念终将决定下一个市场。",
            },
        ],
    },
    # ---- Vol.18: 北陆赤字铁道 + 1970 淀号劫机惊魂 + 金泽加贺百万石与铃木大拙 + 欧洲防务自主 ----
    "uchi18_s2a_yodogo_part1": {
        "title_ja": "よど号事件の勇気と、加賀百万石・金沢の静かな品格",
        "title_zh": "1970淀号孤身换人质与北陆金泽加贺百万石风骨",
        "lines": [
            {
                "ch": 0,
                "v": "M",
                "ja": "北陸新幹線が開通した一方、沿線の並行在来線では赤字と過疎の重い課題が続いています。",
                "zh": "北陆新干线通车的同时，沿线剥离出的地方老铁道仍背负着赤字与过疏难题。",
            },
            {
                "ch": 0,
                "v": "F",
                "ja": "採算だけでは測れない地域の命綱だからこそ、自治体も簡単に路線を手放せないのですね。",
                "zh": "正因为它是无法单用账面盈利衡量的地方命脉，自治体才不敢轻易裁撤。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "戦後日本の危機管理を一変させた事件が、1970年の「よど号」ハイジャックでした。",
                "zh": "彻底改写战后日本危机管理的事件，是1970年震惊全国的淀号劫机案。",
            },
            {
                "ch": 1,
                "v": "F",
                "ja": "当時は国内線の保安検査も緩く、富士山の上空で刀を抜かれるとは誰も思わなかったそうです。",
                "zh": "当年国内航班安检极松，谁也没料到竟有人会在富士山上空拔出武士刀。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "ソウルの空港を平壌に見せかける作戦も、窓から見えた米軍機によって失敗に終わりました。",
                "zh": "把汉城机场伪装成平壤的奇计，也因舷窗外露馅的美军飞机功亏一篑。",
            },
            {
                "ch": 2,
                "v": "F",
                "ja": "緊迫する中、三十六歳の山村新治郎次官は政府の代表として、自ら人質になる決断を下しました。",
                "zh": "千钧一发之际，三十六岁的次官山村新治郎作为政府代表，毅然决定亲自去当人质。",
            },
            {
                "ch": 2,
                "v": "M",
                "ja": "書類上の指示ではなく、九十九人の乗客のかわりに機内へ入った勇気は強い印象を残しました。",
                "zh": "不是坐在纸面文件后发指令，而是孤身走入机舱换下九十九名乘客，这份胆魄令人动容。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "北陸の古都・金沢には、加賀百万石の前田家が幕府の警戒をかわした三百年の知恵が息づいています。",
                "zh": "在北陆古城金泽，至今流淌着加贺百万石前田家化解幕府猜忌的三百年智慧。",
            },
            {
                "ch": 3,
                "v": "M",
                "ja": "軍事ではなく金箔や能楽、秘密の水路である辰巳用水へ資金を注ぎ、独自の文化を築いたのです。",
                "zh": "他们不造军备，而把巨额财政投进金箔、能剧与秘密水利辰巳用水，铸就了独特文化。",
            },
            {
                "ch": 4,
                "v": "F",
                "ja": "戦災を免れた武家屋敷の街並みに加え、鈴木大拙の禅思想は海を越えて西洋のデザインにも響きました。",
                "zh": "除了躲过战火的武家街巷，金泽走出的铃木大拙的禅学更跨海影响了西方现代设计。",
            },
            {
                "ch": 4,
                "v": "M",
                "ja": "伝統を守りながらも円形の二十一世紀美術館を迎え入れたからこそ、東京を真似ない品格が生まれました。",
                "zh": "正因为守住传统又大胆请进圆形二十一世纪美术馆，才长出不抄东京的独有格调。",
            },
            {
                "ch": 4,
                "v": "F",
                "ja": "雪吊りや土壁の風景も、暮らしの必然から生まれた静かな美しさとして今も愛されていますね。",
                "zh": "雪吊与土墙的风物，是从真实生活里自然长出的克制之美，至今令人难忘。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "視線を現代の欧州へ向けると、国際情勢の危機を受けてドイツが防衛予算の構造を転換しました。",
                "zh": "把目光投向当代欧洲，面对国际局势危机，德国彻底转向了防务预算结构。",
            },
            {
                "ch": 5,
                "v": "F",
                "ja": "安全保障の常識がどんどん書き換わる今、日本も現実をはっきり研究する時期に来ていますね。",
                "zh": "当安全常识不断改写，日本也到了清醒研究现实处境的时刻。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "危機の中で自分の軸をしっかり守る決断こそ、時代を越えて街と国の象徴になります。",
                "zh": "危难关头守住筋骨与担当的决断，终会跨越岁月成为一座城与国家的精神象征。",
            },
        ],
    },
    # ---- Vol.19: 新NISA投资潮 + 坂本九《昂首向前走》 + 筑地鱼市八十三年 + 印度科技 ----
    "uchi19_s2a_sukiyaki_part1": {
        "title_ja": "『上を向いて歩こう』の奇跡と、築地市場八十三年の魂",
        "title_zh": "坂本九《昂首向前走》传奇与筑地鱼市八十三年",
        "lines": [
            {
                "ch": 0,
                "v": "M",
                "ja": "長年、銀行に貯めるだけだった日本の家計も、新ＮＩＳＡを機に市場へ目を向け始めました。",
                "zh": "长年只习惯把钱存进银行的日本家庭，正借新NISA开始把目光投向投资市场。",
            },
            {
                "ch": 0,
                "v": "F",
                "ja": "物価が上がる中で将来の予算をしっかり考える人が増え、投資の常識がだんだん変わっていますね。",
                "zh": "物价走高促使更多人认真规划未来预算，全民理财常识正在渐渐松动。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "不安な時代の心をそっと慰める音楽の代表が、1961年に生まれた『上を向いて歩こう』です。",
                "zh": "在迷茫年代轻轻抚慰人心的音乐代表，正是1961年诞生的《上を向いて歩こう》。",
            },
            {
                "ch": 1,
                "v": "F",
                "ja": "涙がこぼれないように口笛を吹く歌詞は、戦後日本のささやかな希望の象徴になりました。",
                "zh": "怕眼泪滑落而吹起口哨的词句，成了战后日本朴素希望的象征。",
            },
            {
                "ch": 2,
                "v": "M",
                "ja": "英語の歌詞が一切ない歌が米国で売れるわけがないと思われましたが、結果は全米一位でした。",
                "zh": "人们原本断定没有一句英语的歌绝不可能在美国走红，结果却奇迹登顶全美第一。",
            },
            {
                "ch": 2,
                "v": "F",
                "ja": "海外で「スキヤキ」という別名がついても、坂本九さんの明るい響きは鮮烈な印象を残しましたね。",
                "zh": "即便海外给它起了「寿喜烧」的别称，坂本九明朗的歌声仍留下鲜明印记。",
            },
            {
                "ch": 3,
                "v": "M",
                "ja": "東京の朝の風景を八十三年間支え続けたのが、プロが集う築地市場の活気ある構造でした。",
                "zh": "支撑东京清晨长达八十三年的，则是汇聚无数行家的筑地鱼市运作格局。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "深夜から早朝にかけて四百種もの魚が並び、狭い通路をターレがぴったり駆け抜けたそうです。",
                "zh": "深夜到清晨四百多种海产云集，小巧的搬运车在窄巷里丝滑穿梭。",
            },
            {
                "ch": 3,
                "v": "M",
                "ja": "辞書には載らない独特の競りのルールと手振りが、世界中の料理人を魅了していました。",
                "zh": "字典里查不到的独特拍卖规矩与手势，令全世界大厨着迷不已。",
            },
            {
                "ch": 4,
                "v": "F",
                "ja": "移転を巡っては土壌の安全研究や官僚との議論が続き、長い苦労の末にやっと結論が出ました。",
                "zh": "围绕搬迁的土壤安全研究与行政拉锯历经曲折，最终才尘埃落定。",
            },
            {
                "ch": 4,
                "v": "M",
                "ja": "最後の夜、二千台のターレが橋を渡って豊洲へ向かう様子は、時代の節目の象徴でした。",
                "zh": "最后一夜，两千辆搬运车连夜跨桥驶向丰洲的景象，成了时代更迭的象征。",
            },
            {
                "ch": 4,
                "v": "F",
                "ja": "街の形が変わっても、築地で磨かれた目利きの工夫は今も次の市場へ受け継がれていますね。",
                "zh": "纵使街景更替，筑地磨炼出的鉴鱼本领与巧思依然延续在新的市场里。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "世界に目を移すと、宇宙開発から半導体設計まで、インドの産業がどんどん存在感を高めています。",
                "zh": "放眼全球，从航天探月到芯片设计，印度产业正迅速提升存在感。",
            },
            {
                "ch": 5,
                "v": "F",
                "ja": "日本企業も長期の利益と成長を見据え、現地のパートナーとしっかり組む戦略へ動いています。",
                "zh": "日本企业也着眼长远回报与成长，积极与当地伙伴稳步携手布局。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "歌も魚市場も国際投資も、変化の波をはっきり見つめて一歩前へ進む人が未来を開きます。",
                "zh": "无论歌声、鱼市还是跨国投资，看清浪潮并迈出一步的人终将打开未来。",
            },
        ],
    },
    # ---- Vol.20: 冰棒涨十日元道歉 + 1908 池田菊苗发现旨味 + 圣诞肯德基 + 海底光缆 ----
    "uchi20_s2a_umami_part1": {
        "title_ja": "第五の味「うま味」の発見と、日本の食文化の工夫",
        "title_zh": "1908发现第五味旨味与日本食文化的巧思",
        "lines": [
            {
                "ch": 0,
                "v": "M",
                "ja": "わずか十円の値上げに社員全員が深く頭を下げたＣＭは、日本のデフレ記憶の象徴です。",
                "zh": "仅仅涨价十日元便全员深鞠躬致歉的广告，成了日本通缩岁月的鲜明象征。",
            },
            {
                "ch": 0,
                "v": "F",
                "ja": "原料高で予算が厳しい中、正直な表情で謝った結果、かえって世間から大きな応援が集まりましたね。",
                "zh": "原料大涨、预算吃紧之下诚恳致歉，反而赢得全社会铺天盖地的声援。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "世界の食の常識を塗り替えた大発見が、1908年に池田菊苗教授が見つけた第五の味「うま味」です。",
                "zh": "改写世界饮食常识的重大发现，是1908年池田菊苗教授找到的第五味「旨味」。",
            },
            {
                "ch": 1,
                "v": "F",
                "ja": "湯豆腐の昆布だしに隠れた成分を研究し、四つの基本味だけではないとはっきり証明したのです。",
                "zh": "他钻研昆布豆腐汤里的奥秘，清清楚楚证明人类味觉不止酸甜苦咸四种。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "せっかく抽出した成分は溶けにくく、食卓へ届く設計に辿り着くまで長い苦労がありました。",
                "zh": "好不容易提取出的成分却难溶于水，为了走向餐桌，研发历经漫长艰辛。",
            },
            {
                "ch": 2,
                "v": "F",
                "ja": "発売当初は根拠のない噂に苦しみましたが、地道な説明で家庭の市場へだんだん浸透しました。",
                "zh": "味之素刚上市时饱受无端谣言困扰，靠扎实科普才渐渐走进千家万户。",
            },
            {
                "ch": 2,
                "v": "M",
                "ja": "やがて舌の受容体が科学的に発見され、「ＵＭＡＭＩ」は世界の辞書にも載る言葉になりました。",
                "zh": "后来科学界发现舌头上的专属受体，UMAMI正式载入了世界各国词典。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "一方、徳島の小さな化学工場で世界の常識を破ったのが、中村修二さんの青色発光ダイオードです。",
                "zh": "另一边，在德岛小化工社里打破世界常识的，是中村修二研发的蓝光 LED。",
            },
            {
                "ch": 3,
                "v": "M",
                "ja": "大企業が見捨てた窒化ガリウムに挑み、手作りの炉でついにまぶしい青い光を灯したのです。",
                "zh": "他迎难而上挑战大厂放弃的氮化镓，用亲手焊制的反应炉终于点亮耀眼蓝光。",
            },
            {
                "ch": 4,
                "v": "F",
                "ja": "しかし当初の報奨金はわずか二万円にとどまり、後に二百億円を争う歴史的な特許裁判へ発展しました。",
                "zh": "但最初的发明奖金仅有两万日元，最终演变成震动全日本的二百亿日元专利大战。",
            },
            {
                "ch": 4,
                "v": "M",
                "ja": "この裁判をきっかけに日本の特許法が改正され、現場の技術者への正当な評価が見直されました。",
                "zh": "这场官司推动日本重写专利法，重新审视了对一线技术发明者的正当回报。",
            },
            {
                "ch": 4,
                "v": "F",
                "ja": "才能を守る仕組みを整えることこそ、次の革新を生む土台になるのですね。",
                "zh": "把保护天才与实干者的制度立稳，才是催生下一次革新的真正根基。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "最後に現代の国際通信ですが、データの九割以上を支える海底ケーブルの構造は意外に脆いのです。",
                "zh": "最后看现代国际通信，承载全球九成以上跨洋数据的海底光缆结构其实颇为脆弱。",
            },
            {
                "ch": 5,
                "v": "F",
                "ja": "災害や事故による断線の危機に備え、日本は北海道や九州へ拠点をどんどん分散させています。",
                "zh": "为防范灾害与断缆危机，日本正加快把登陆节点分散到北海道和九州。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "味覚の研究も青色ダイオードも海底のルール作りも、目に見えない土台をしっかり守る力が世界を繋ぎます。",
                "zh": "无论味觉研究、蓝光发明还是海底通信规则，守住隐形根基的力量才能连接世界。",
            },
        ],
    },
    # ---- Vol.21: 广播体操盖章卡 + 甲子园黑土 + 铃木一朗与大谷翔平 + 北极航线 ----
    "uchi21_s2a_koshien_part1": {
        "title_ja": "甲子園の黒土と、世界を驚かせた二人の野球人",
        "title_zh": "甲子园黑土的热血青春与一朗大谷传奇",
        "lines": [
            {
                "ch": 0,
                "v": "M",
                "ja": "1928年から続くラジオ体操は、夏休みの朝にカードへ判を押す懐かしい記憶の象徴です。",
                "zh": "自1928年延续至今的广播体操，是暑假清晨在卡片上盖章的温暖集体记忆。",
            },
            {
                "ch": 0,
                "v": "F",
                "ja": "あの音楽が流れると、大人になっても体がすっきり動きたくなるから不思議ですね。",
                "zh": "熟悉旋律一响起，就算长大成人身体也会不由自主舒展起来，真是奇妙。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "同じ日本の夏を熱く彩るのが、全国四千校が頂点を目指す甲子園の高校野球です。",
                "zh": "同样点燃日本盛夏的，是全国四千所高中拼搏顶点的甲子园棒球赛。",
            },
            {
                "ch": 1,
                "v": "F",
                "ja": "一度負ければ終わりの厳しい構造だからこそ、敗れた選手が黒土を集める姿に強い印象を受けます。",
                "zh": "正因为输一场便告别夏天的残酷赛制，败阵少年捧起黑土的画面才格外戳心。",
            },
            {
                "ch": 2,
                "v": "M",
                "ja": "かつては連投を美談とする常識がありましたが、若い選手の肩を守る危機意識も高まりました。",
                "zh": "过去连投拼命曾被奉为美谈，但保护年轻球员肩膀的危机意识也日益觉醒。",
            },
            {
                "ch": 2,
                "v": "F",
                "ja": "今では投球数や休養日のルールがはっきり整えられ、安全を優先する時代へだんだん変わっています。",
                "zh": "如今投球数与休赛日规则清晰落地，甲子园正渐渐迈向以健康为先的时代。",
            },
            {
                "ch": 3,
                "v": "M",
                "ja": "野球界を代表するイチローさんは、小学生の作文に書いた夢を圧倒的な努力で叶えました。",
                "zh": "代表日本棒球的铃木一朗，用近乎偏执的努力实现了小学作文里的梦想。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "毎日めったに練習を休まず、道具を丁寧に磨く徹底した工夫が、世界記録の結果を生んだのですね。",
                "zh": "全年几乎从不缺练、赛前亲手仔细擦拭球具的自律，最终换来震古烁今的纪录。",
            },
            {
                "ch": 4,
                "v": "M",
                "ja": "その系譜を継ぐ大谷翔平さんは、二刀流は無理という市場と世間の常識を鮮やかに覆しました。",
                "zh": "接过火炬的大谷翔平，彻底打破了投打不能兼得的市场偏见与世俗常识。",
            },
            {
                "ch": 4,
                "v": "F",
                "ja": "高校時代に設計した八十一マスの目標表と、ゴミをそっと拾う姿勢がぴったりの象徴ですね。",
                "zh": "高一亲手设计的八十一格目标表与球场弯腰捡纸屑的习惯，正是他的最佳注脚。",
            },
            {
                "ch": 4,
                "v": "M",
                "ja": "小さな習慣をしっかり積み重ねたからこそ、歴史的な成績をどんどん塗り替えているのです。",
                "zh": "正是靠日复一日把微小习惯做扎实，他才不断刷新着历史级数据。",
            },
            {
                "ch": 5,
                "v": "F",
                "ja": "一方、海運の世界では北極の氷が減るにつれて、欧州を結ぶ新しい航路の研究が注目されています。",
                "zh": "另一边在航运界，随着北极海冰减少，贯通欧亚的新航线研究备受瞩目。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "スエズ運河の危機で迂回が増える中、距離が短く利益が出そうでも、氷海の危険は消えません。",
                "zh": "尽管苏伊士危机令绕行剧增，捷径看似有利可图，冰海航行的风险依然高悬。",
            },
            {
                "ch": 5,
                "v": "F",
                "ja": "予算や時間だけでなく、救助体制や環境ルールまで見極める冷静な判断が欠かせないわけですね。",
                "zh": "不能只算预算和航程，还必须审慎评估救援体系与环保规则。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "球場の黒土も北極の海図も、情熱と冷静な設計の両輪があってこそ未来へ進んでいけます。",
                "zh": "无论球场黑土还是北极海图，唯有热情与冷静设计并驾齐驱，才能驶向未来。",
            },
        ],
    },
    # ---- Vol.22: 选择性夫妇别姓 + 伊势神宫式年迁宫 + 千年金刚组 + 直岛艺术再生 + 人形机器人 ----
    "uchi22_s2a_ise_sengu_part1": {
        "title_ja": "伊勢神宮の式年遷宮と、アートで蘇った直島",
        "title_zh": "伊势神宫式年迁宫与直岛艺术重生",
        "lines": [
            {
                "ch": 0,
                "v": "M",
                "ja": "明治時代の民法に由来する夫婦同姓の義務は、現代の働き方の中で長い議論を呼んでいます。",
                "zh": "源自明治民法的夫妇同姓义务，在当代职场与社会中引发了长达数十年的争论。",
            },
            {
                "ch": 0,
                "v": "F",
                "ja": "選択的夫婦別姓を望む声が増えても、家族の絆が消えるわけではないという指摘が広がっていますね。",
                "zh": "越来越多声音指出，允许自由选择保留原姓并不会消解家庭羁绊。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "時間を越えて技を繋ぐ代表例が、千三百年続く伊勢神宮の二十年ごとの式年遷宮です。",
                "zh": "跨越岁月传承技艺的代表，便是延续一千三百年、每二十年重修一次的伊势神宫式年迁宫。",
            },
            {
                "ch": 1,
                "v": "F",
                "ja": "鉄の釘を使わず木を組む高度な構造を、実際に建て直すことで次の世代へしっかり伝えてきました。",
                "zh": "不用一根铁钉的精巧木构，全靠亲手拆建的实操稳稳传给下一代匠人。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "二百年先の建築のために今からヒノキを植える設計は、長期の視点とは何かをはっきり教えてくれます。",
                "zh": "为两百年后的神殿此刻种下桧木林的长远筹划，清楚诠释了何谓百年大计。",
            },
            {
                "ch": 2,
                "v": "F",
                "ja": "一方、千四百年続いた世界最古の宮大工・金剛組は、戦火を越えながらもバブル期に危機を迎えました。",
                "zh": "另一边，延续一千四百年的古建世家金刚组扛过无数战火，却在泡沫年代遭遇危机。",
            },
            {
                "ch": 2,
                "v": "M",
                "ja": "本業を離れて不動産へ無理な予算を投じた結果、独立経営を手放す苦い教訓を残したのです。",
                "zh": "偏离本业、把超额预算盲目砸进地产，最终痛失独立经营权，留下深刻教训。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "伝統と革新の美しい実例として、瀬戸内海の直島がアートの島へ生まれ変わった物語も印象的です。",
                "zh": "说到传统与革新相融的佳话，濑户内海直岛蜕变为艺术之岛的故事令人难忘。",
            },
            {
                "ch": 3,
                "v": "M",
                "ja": "過疎で人が減るばかりだった島に、安藤忠雄さんの建築と現代美術がぴったりの息吹を与えました。",
                "zh": "原本人口不断流失的衰败小岛，因安藤忠雄的建筑与现代艺术重获恰如其分的生机。",
            },
            {
                "ch": 4,
                "v": "F",
                "ja": "電気を使わず自然光だけでモネの絵を見る地中美術館は、自然と暮らしを敬う工夫の結晶ですね。",
                "zh": "不开电灯、只借自然天光欣赏莫奈睡莲的地中美术馆，是敬畏自然与生活的巧思结晶。",
            },
            {
                "ch": 4,
                "v": "M",
                "ja": "島の高齢者が案内役として輝く姿は、利益だけを追わない地方創生のルールを示しています。",
                "zh": "岛上老奶奶们自信担任向导的身影，立下了不止唯利是图的地方创生标杆。",
            },
            {
                "ch": 5,
                "v": "F",
                "ja": "最後に最先端の産業ですが、今や欧米や中国の人型ロボットが自動車工場の市場へ入っています。",
                "zh": "最后看前沿制造，如今中美欧的人形机器人已纷纷走进汽车工厂产线。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "精密部品で世界をリードしてきた日本も、ソフトやＡＩの研究で遅れ気味だった現実を直視しています。",
                "zh": "在精密零件称雄多年的日本，也开始正视自己在软件与AI研发上的暂时落后。",
            },
            {
                "ch": 5,
                "v": "F",
                "ja": "過去の栄光に頼るのをやめ、世界の知恵と柔軟に手を組むことで、だんだん反撃の道が開けますね。",
                "zh": "放下对昔日荣光的依赖，灵活携手全球智慧，反攻之路正渐渐显现。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "千年の木組みも次世代ロボットも、守り抜く芯と変える勇気の両方があってこそ生き残ります。",
                "zh": "无论千年木构还是新一代机器人，唯有兼备守本之心与革新之勇，才能穿越周期。",
            },
        ],
    },
    # ---- Vol.24: 柳宗悦民艺 + 文艺复兴透视法撞浮世绘与印象派 + 陶特桂离宫 + 免疫刹车细胞 ----
    "uchi24_s2a_renaissance_ukiyoe_part1": {
        "title_ja": "浮世絵と印象派の響き合い、そして桂離宮の発見",
        "title_zh": "浮世绘与印象派的跨洋回响，以及陶特眼中的桂离宫",
        "lines": [
            {
                "ch": 0,
                "v": "M",
                "ja": "柳宗悦が開いた日本民藝館には、無名の職人が作った日用の器が静かに並んでいます。",
                "zh": "柳宗悦创办的日本民艺馆里，静静陈列着无名匠人烧制的日用器物。",
            },
            {
                "ch": 0,
                "v": "F",
                "ja": "高価な美術品より、毎日の暮らしでしっかり使い込まれる道具に美しさを見つけたのですね。",
                "zh": "比起昂贵艺术品，他从日常反复摩挲使用的器皿里发现了朴素之美。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "東西の美意識が劇的に交差した象徴が、西洋の遠近法と日本の浮世絵の出会いでした。",
                "zh": "东西方审美激烈交汇的象征，正是西洋焦点透视法与日本浮世绘的相遇。",
            },
            {
                "ch": 1,
                "v": "F",
                "ja": "ルネサンスの立体構造を学んだ葛飾北斎は、大胆な構図で『富嶽三十六景』を描き出しました。",
                "zh": "吸收文艺复兴立体空间结构的葛饰北斋，用大胆构图绘出了《富岳三十六景》。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "常識のルールを鮮やかに破った北斎の線は、やがて海を越えて欧州の画壇に衝撃を与えます。",
                "zh": "利落打破常规法则的北斋线条，后来飘洋过海震撼了整个欧洲画坛。",
            },
            {
                "ch": 2,
                "v": "F",
                "ja": "十九世紀のパリで、クロード・モネは歌川広重らの浮世絵から強烈な印象を受けましたね。",
                "zh": "十九世纪的巴黎，Monet 从歌川广重等浮世绘名作中获得强烈触动。",
            },
            {
                "ch": 2,
                "v": "M",
                "ja": "自宅の庭に日本風の橋まで設計したモネの絵は、光と影を自由に捉える印象派を切り開きました。",
                "zh": "莫奈甚至在自家花园设计了日式拱桥，开创出自由捕捉光影流转的印象派。",
            },
            {
                "ch": 2,
                "v": "F",
                "ja": "芸術の市場も文化も、異なる視点が出会うことでどんどん新しく生まれ変わるわけですね。",
                "zh": "艺术市场与文化正是因为不同视角的碰撞，才不断焕发出全新生机。",
            },
            {
                "ch": 3,
                "v": "M",
                "ja": "同じような再発見は建築の世界でも起き、1933年にドイツの建築家ブルーノ・タウトが来日します。",
                "zh": "同样的审美再发现也发生在建筑界，1933年德国建筑大师 Bruno Taut 来到日本。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "京都の桂離宮を訪れたタウトは、余計な飾りを省く簡素な構造に心を奪われたそうです。",
                "zh": "走进京都桂离宫后，Taut 立刻被删去一切繁饰的简素木构深深折服。",
            },
            {
                "ch": 4,
                "v": "M",
                "ja": "華麗な日光東照宮と対比しながら、桂離宮こそ世界に誇る現代設計の代表だとはっきり語りました。",
                "zh": "他拿桂离宫与雕梁画栋的日光东照宫对照，直言桂离宫才是享誉世界的现代设计典范。",
            },
            {
                "ch": 4,
                "v": "F",
                "ja": "限られた予算や素材でも、比例と自然への敬意がぴったりの空間を生むと、日本人もだんだん気づいたのですね。",
                "zh": "哪怕预算与材料克制，恰当比例与自然敬意也能造出绝佳空间，日本人也渐渐重识这份珍宝。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "最後に科学の最前線ですが、大阪大学の坂口志文さんは免疫の暴走を止める細胞を発見しました。",
                "zh": "最后看科学前沿，大阪大学的坂口志文发现了能够叫停免疫失控的「刹车细胞」。",
            },
            {
                "ch": 5,
                "v": "F",
                "ja": "攻撃するだけでなくブレーキをかける仕組みの研究が、自己免疫の危機から命を守る鍵になっています。",
                "zh": "免疫不止会进攻还懂得及时踩刹车，这项研究正成为抵御自身免疫危机的关键。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "民芸の器も桂離宮の線も免疫の均衡も、足しすぎず調和を保つ美しさこそ普遍の象徴です。",
                "zh": "无论民艺器皿、桂离宫线条还是免疫平衡，不过度堆砌、守住和谐的美才是永恒象征。",
            },
        ],
    },
    # ---- Vol.25: 埼玉地下神殿 + 主银行交叉持股与东证改革 + 德日隐形冠军东大阪町工厂 + 肠道菌群肠脑轴 ----
    "uchi25_s2a_nemawashi_ringi_part1": {
        "title_ja": "地下神殿と戦後資本網、そして東大阪の町工場",
        "title_zh": "埼玉地下神殿、战后主银行暗网与东大阪隐形冠军",
        "lines": [
            {
                "ch": 0,
                "v": "M",
                "ja": "埼玉県春日部市の地下に広がる首都圏外郭放水路は、巨大な治水の象徴として知られます。",
                "zh": "深藏埼玉县春日部市地底的首都圈外郭放水路，是闻名世界的巨大治水象征。",
            },
            {
                "ch": 0,
                "v": "F",
                "ja": "激しい台風や豪雨の危機から東京圏を守るため、地下神殿のような空間を設計したのですね。",
                "zh": "为了在强台风与暴雨危机中守护东京圈，工程师们设计出了宛如地下神殿的宏大空间。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "戦後の日本経済を七十年支えてきた裏の仕組みが、メインバンク制と株式の持ち合いでした。",
                "zh": "在幕后支撑战后日本经济七十年的隐形机制，正是主银行制与交叉持股。",
            },
            {
                "ch": 1,
                "v": "F",
                "ja": "銀行と企業グループが株を持ち合うことで、長期投資を守った一方、危機の決断も遅れがちでした。",
                "zh": "银行与财团成员互持股权既保护了长期投资，也让危机来临时迟迟难以断腕。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "しかし近年、東京証券取引所が資本効率の改善を強く求め、古い持ち合いの壁が動き出しました。",
                "zh": "但近年来东京证券交易所强硬施压提升资本效率，七十年的交叉持股高墙终于开始松动。",
            },
            {
                "ch": 2,
                "v": "F",
                "ja": "官僚の天下りや春闘の慣習も含め、日本企業は今、世界市場の厳しい目と向き合っています。",
                "zh": "连同官僚空降与春斗惯例在内，日本企业正直面全球资本市场的严苛审视。",
            },
            {
                "ch": 2,
                "v": "M",
                "ja": "形式だけの改革ではなく、実態をはっきり変える姿勢が市場の信頼を呼んでいるわけですね。",
                "zh": "绝非走过场的表面功夫，实打实撬动治理结构的决心正重新赢得市场信赖。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "日本経済の底力を支えるもう一つの代表が、東大阪市などに集まる精密な町工場です。",
                "zh": "撑起日本经济底气的另一股代表力量，是云集东大阪等地的精密町工厂。",
            },
            {
                "ch": 3,
                "v": "M",
                "ja": "ドイツと並び世界市場で高いシェアを誇る隠れた名門は、微細な金属構造をぴったりの精度で削ります。",
                "zh": "与德国齐名、称雄细分市场的隐形冠军们，能把微米级金属结构加工得严丝合缝。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "大企業では作れない部品を職人が丁寧に仕上げ、世界中の産業から深く頼られているのですね。",
                "zh": "连大企业都造不出的关键零件由匠人精细打磨，赢得全球产业链的深度信赖。",
            },
            {
                "ch": 4,
                "v": "M",
                "ja": "短期の利益だけを追わず、限られた予算でも技術へ投資し続ける姿勢が強い印象を残します。",
                "zh": "不追逐短期暴利，预算有限也坚持把钱投向核心工艺的长期主义令人印象深刻。",
            },
            {
                "ch": 4,
                "v": "F",
                "ja": "地道な苦労を重ねて信頼を積み上げる経営は、不安定な市場でもだんだん真価を発揮します。",
                "zh": "靠脚踏实地的耕耘攒下信誉的经营方式，在动荡市场里会渐渐显出真正价值。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "最後に最新の生命科学では、腸内細菌が脳や心にも影響を与える「腸脳相関」の研究が話題です。",
                "zh": "最后看前沿生命科学，肠道菌群左右大脑与情绪的「肠脑轴」研究正成为焦点。",
            },
            {
                "ch": 5,
                "v": "F",
                "ja": "味噌や納豆などの発酵食品が腸の環境を整える仕組みも、科学的にどんどん解明されてきました。",
                "zh": "味噌与纳豆等传统发酵食品如何调理肠道微生态，也正被现代科学一步步解开。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "地下の治水も職場の知恵も腸内の小さな生態系も、見えない基盤を整える力が暮らしを支えます。",
                "zh": "无论地底防洪、职场默契还是肠道微生态，把看不见的根基理顺的力量，才托起了日常安稳。",
            },
        ],
    },
    # ---- Vol.26: 铃木俊隆与乙川弘文 + 川濑巴水与京都苔寺 + 三宅一生与燕三条 + 二十瓦人脑与神经形态芯片 ----
    "uchi26_s2a_otogawa_zen_part1": {
        "title_ja": "ジョブズを導いた日本の師匠たちと、引き算の美学",
        "title_zh": "影响乔布斯的日本大师与跨越太平洋的减法美学",
        "lines": [
            {
                "ch": 0,
                "v": "M",
                "ja": "一九五九年、曹洞宗の僧侶である鈴木俊隆さんは五十五歳でサンフランシスコへ渡りました。",
                "zh": "1959年，五十五岁的曹洞宗僧人铃木俊隆远渡重洋来到旧金山。",
            },
            {
                "ch": 0,
                "v": "F",
                "ja": "毎朝の坐禅から生まれた『禅マインド・ビギナーズ・マインド』は、シリコンバレーの若い世代に強い印象を残したのですね。",
                "zh": "从每日清晨坐禅诞生的《禅者的初心》，给硅谷年轻一代留下了极深印象。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "その後、永平寺で修行を積んだ乙川弘文さんが来米し、若き日のジョブズの近くで静かな禅堂を開きました。",
                "zh": "此后在永平寺苦修的乙川弘文赴美，在年轻乔布斯家附近建起一座静谧禅堂。",
            },
            {
                "ch": 1,
                "v": "F",
                "ja": "出家を望んだ十九歳のジョブズに対し、師匠は俗世のものづくりこそ修行だとしっかり諭したそうです。",
                "zh": "面对十九岁执意出家的乔布斯，禅师清晰点拨他：在俗世造出好东西本身就是修行。",
            },
            {
                "ch": 2,
                "v": "M",
                "ja": "後に新会社の精神顧問となり、ヨセミテでの結婚式も導いた姿は、珍しい師弟の象徴として記憶されています。",
                "zh": "后来担任新公司精神顾问并在 Yosemite 证婚，这段罕见师徒情成为时代象征与记忆。",
            },
            {
                "ch": 2,
                "v": "F",
                "ja": "余計な飾りを削り落とす感覚が、だんだん彼の製品設計の核になっていったわけですね。",
                "zh": "削去多余装饰的直觉，就这样渐渐长成了他产品设计最深处的内核。",
            },
            {
                "ch": 3,
                "v": "M",
                "ja": "視覚の面で彼を魅了したのが、新版画を代表する川瀬巴水の雪夜と京都・西芳寺の静かな庭でした。",
                "zh": "在视觉审美上彻底打动他的，是新版画代表大师川濑巴水的雪夜与京都西芳寺苔庭。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "妥協した家具を置かず、八年も空の部屋で暮らした逸話は、美意識の厳しいルールをはっきり物語りますね。",
                "zh": "宁可八年不买将就的家具也守着空屋，这桩轶事清清楚楚道出他严苛的审美准则。",
            },
            {
                "ch": 4,
                "v": "M",
                "ja": "さらにソニーの盛田昭夫さんとの縁から、三宅一生さんに自分だけの黒のセーターを百着作ってもらいました。",
                "zh": "借着拜访索尼盛田昭夫的机缘，他又请三宅一生专为自己定制了一百件黑色高领衫。",
            },
            {
                "ch": 4,
                "v": "F",
                "ja": "初代携帯音楽プレーヤーの裏面も、新潟・燕三条の町工場の職人が鏡のようにすっきり磨ききったのですね。",
                "zh": "连初代 Walkman 的不锈钢背壳，也是新潟燕三条町工厂匠人亲手抛光得如镜面般通透。",
            },
            {
                "ch": 4,
                "v": "M",
                "ja": "日本の手仕事とシリコンバレーの設計が出会い、世界市場の常識を書き換えたのです。",
                "zh": "日本百年手艺与硅谷设计相遇，联手改写了全球科技市场的审美常识。",
            },
            {
                "ch": 5,
                "v": "F",
                "ja": "最後に現代の科学へ目を向けると、人工知能の電力が急増する一方、人間の脳はわずか二十ワットで動いています。",
                "zh": "最后把目光投向当代科学：AI 耗电狂飙之际，人脑却仅靠二十瓦功率运转。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "必要な時だけ働く脳の構造に学ぶ次世代チップの研究が、日本と世界の研究機関で進んでいます。",
                "zh": "向人脑「仅在必要时工作」的省电结构偷师的新一代类脑芯片，正成为全球研究焦点。",
            },
            {
                "ch": 5,
                "v": "F",
                "ja": "通知の刺激が減るほど集中力が戻るという脳科学の知見も、禅の引き算とぴたり重なりますね。",
                "zh": "弹窗刺激越少、专注力越容易回来的脑科学发现，也与禅意减法不谋而合。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "古い禅堂の静けさも最新半導体の構造も、余計なものを減らす勇気こそが本質を守る象徴です。",
                "zh": "无论古朴禅堂的清静还是前沿芯片结构，敢于减去多余杂音的勇气，正是守护本质的象征。",
            },
        ],
    },
    # ---- Vol.27: 百年湾区日本根脉 + 茶圣千利休待庵 + 北美太鼓之父 + 露丝·浅泽与野口勇 + 音乐厅声学与木构 ----
    "uchi27_s2a_rikyu_tea_part1": {
        "title_ja": "太平洋を越えた日本文化と、千利休の引き算",
        "title_zh": "跨越太平洋的日本文化：百年湾区、千利休茶道、太鼓与声学木构",
        "lines": [
            {
                "ch": 0,
                "v": "M",
                "ja": "一八九四年、造園家の萩原真さんはサンフランシスコの公園に日本茶園を築き、半世紀もしっかり守り続けました。",
                "zh": "1894年，园艺师萩原真在旧金山金门公园建起日本茶园，并整整扎实守护了半个世纪。",
            },
            {
                "ch": 0,
                "v": "F",
                "ja": "戦時中の厳しい記憶にもかかわらず、日本茶園をはじめ百年の歴史が今も息づいているのですね。",
                "zh": "尽管历经战时严酷记忆，以日本茶园为代表的百年历史至今仍在湾区鲜活呼吸。",
            },
            {
                "ch": 0,
                "v": "M",
                "ja": "シリコンバレーのサラトガにも一九一八年築の箱根園があり、日本文化は決して遠い異国ではないわけです。",
                "zh": "连硅谷 Saratoga 山谷也藏着1918年建成的箱根园，日本文化在这里绝非遥远异国。",
            },
            {
                "ch": 1,
                "v": "F",
                "ja": "その精神の源流をたどると、十六世紀にわび茶を代表した千利休の姿がはっきり浮かび上がります。",
                "zh": "顺着这份精神源流回溯，十六世纪代表侘茶巅峰的千利休便清晰浮现眼前。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "豪華な茶会に対して、利休はわずか二畳の待庵に低い躙口を設け、武士にも刀を外させたそうです。",
                "zh": "面对奢华斗茶之风，千利休在区区两叠草庵待庵设下低矮躙口，令武士也必须卸刀弯腰。",
            },
            {
                "ch": 1,
                "v": "F",
                "ja": "わび茶は貧しさを誇るわけではなく、余計な飾りをすっきり削ぎ落とした静けさを求めたのですね。",
                "zh": "侘茶绝非炫耀贫穷，而是利落削去多余装饰后，在方寸间寻找深沉静谧。",
            },
            {
                "ch": 2,
                "v": "M",
                "ja": "一輪の朝顔で豊臣秀吉を驚かせた逸話は、いくら権力を握っても美意識は縛れないと物語ります。",
                "zh": "剪尽满园只留一朵牵牛花的逸事，道出再大权势也束缚不住独立的审美观。",
            },
            {
                "ch": 2,
                "v": "F",
                "ja": "炉を囲む一期一会の茶道は今もサンフランシスコの裏千家や渓谷の茶室として静かに受け継がれています。",
                "zh": "围炉共饮的一期一会茶道，至今仍在旧金山里千家与 Marin 山谷茶室中静静延续。",
            },
            {
                "ch": 3,
                "v": "M",
                "ja": "一方、一九六八年のサンフランシスコ桜祭りで、田中誠一さんは借りた大太鼓で街に響きを渡らせました。",
                "zh": "另一边，1968年旧金山樱花节上，田中诚一借来一面旧鼓，让和太鼓声响彻街头。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "武道の基礎を積んだうえでジャズともぴったり交わり、北米に二百五十以上の太鼓団体が広がったのですね。",
                "zh": "打牢武道基本功后又与爵士严丝合缝地交融，硬是在北美燃起两百五十余支太鼓乐团。",
            },
            {
                "ch": 4,
                "v": "M",
                "ja": "造形の世界では、日系彫刻家のルース・アサワさんが針金を編み、まるで雲のように軽い彫刻を生み出しました。",
                "zh": "在造型艺术界，日裔雕塑家 Ruth Asawa 用手工编织铁丝，造出宛若流云般轻盈的作品。",
            },
            {
                "ch": 4,
                "v": "F",
                "ja": "イサム・ノグチさんも岐阜の和紙提灯を光の彫刻へと変え、世界の現代建築を柔らかく照らしました。",
                "zh": "野口勇也将岐阜传统和纸提灯化作光之雕塑，温柔点亮了全世界的现代建筑。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "現代の科学では、豊田泰久さんが模型の研究を重ね、世界の音楽ホールに最高の響きを宿しました。",
                "zh": "放眼当代工程科学，丰田泰久靠实体模型反复研究，为全球顶级音乐厅赋予绝妙余韵。",
            },
            {
                "ch": 5,
                "v": "F",
                "ja": "釘を使わず木を組む日本の木組みは地震の力を逃がしやすい構造として、脱炭素の高層建築でも注目されます。",
                "zh": "不用铁钉以木咬合的日本木构榫卯极易化解地震冲击，正作为抗震结构备受全球低碳高楼瞩目。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "古い茶室の静けさも最先端の音響と木造技術も、海を越えて響き合う日本文化の奥深さの象徴です。",
                "zh": "从古朴茶室到尖端声学与木构高楼，跨海共鸣的正是日本文化深厚底蕴的鲜活象征。",
            },
        ],
    },
    # ---- Vol.28: 1860 咸临丸与福泽谕吉 + 北滩书店与加里·斯奈德 + 索萨利托与塔萨哈拉 + 渡轮大厦蓝瓶咖啡 + 森林浴免疫科学 ----
    "uchi28_s2a_snyder_northbeach_part1": {
        "title_ja": "咸臨丸からブルーボトルまで、サンフランシスコ湾の日本脈",
        "title_zh": "从1860咸临丸到渡轮大厦手冲：旧金山湾与日本跨越百年的隐秘脉络",
        "lines": [
            {
                "ch": 0,
                "v": "M",
                "ja": "一八六〇年、幕府軍艦の咸臨丸が太平洋を越えてサンフランシスコ湾に入った歴史は、はっきり記録に残っています。",
                "zh": "1860年，幕府军舰咸临丸横渡太平洋驶入旧金山湾的历史，至今清晰留在史册之中。",
            },
            {
                "ch": 0,
                "v": "F",
                "ja": "当時二十五歳だった福沢諭吉は西洋の技術どころか、平等な社会の構造に強い衝撃を受けたわけですね。",
                "zh": "当年二十五岁的福泽谕吉何止惊叹于西洋技术，更被平等社会结构深深震撼。",
            },
            {
                "ch": 0,
                "v": "M",
                "ja": "彼は旧金山の書店で辞典を買い、日本の近代を築く記憶をしっかり持ち帰って未来を変えていきました。",
                "zh": "他在旧金山书店买回英语词典，把这段启蒙记忆牢牢带回本土，从此改写日本近代走向。",
            },
            {
                "ch": 1,
                "v": "F",
                "ja": "その百年後、ノースビーチの書店を拠点にした詩人スナイダーは、京都の大徳寺で禅を十年間学びました。",
                "zh": "一百年后，活跃于旧金山 North Beach 书店的诗人 Snyder 远赴京都大德寺，潜心修禅整整十年。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "都会の暮らしは急ぎがちですが、寺で修行するあいだに体得した静けさが西海岸の文化を代表したのです。",
                "zh": "都市生活总容易急躁盲目，而他在古寺修行期间体悟的静谧，竟成了西海岸文化的精神代表。",
            },
            {
                "ch": 1,
                "v": "F",
                "ja": "唐代の寒山詩を英語へ訳した結果、東洋の山水精神とカリフォルニアの自然がぴったり重なりました。",
                "zh": "他将唐代寒山诗译成英文，最终让东方山水诗意与加州红木山野严丝合缝地融为一体。",
            },
            {
                "ch": 2,
                "v": "M",
                "ja": "スナイダーは名声を少しも追わず、ヨセミテの険しい岩山を歩きながら自然の声を詩に刻みました。",
                "zh": "Snyder 丝毫不追逐虚名，只是一步步走过 Yosemite 险峻花岗岩山脊，把自然之声刻入诗行。",
            },
            {
                "ch": 2,
                "v": "F",
                "ja": "遠くへ逃げるのではなく、まず足元の風や木を自分の目で知ることこそ、禅の経験の出発点なのですね。",
                "zh": "不必逃向远方乌托邦，先用双眼认出脚下的风与树，这正是禅修体验真正的起点。",
            },
            {
                "ch": 3,
                "v": "M",
                "ja": "金門橋の北では、アラン・ワッツが海の上の船屋から禅を語り、多くの技術者に深い影響を与えました。",
                "zh": "金门大桥北岸的 Sausalito，Alan Watts 在水上船屋讲禅，深深影响了整代硅谷先驱。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "タサハラ禅寺で焼かれた素朴なパンは、座禅のあとで食卓を囲む喜びとして全米へ広がりました。",
                "zh": "Tassajara 深山禅寺烤出的全麦手工面包，更把坐禅后围坐共食的喜悦传遍了全美餐桌。",
            },
            {
                "ch": 4,
                "v": "M",
                "ja": "さらにフェリービルディングの小さな屋台から始まったブルーボトルも、東京の古い喫茶店に学んだのです。",
                "zh": "而从旧金山 Ferry Building 小推车起家的 Blue Bottle，其灵魂竟也脱胎自东京老派喫茶店。",
            },
            {
                "ch": 4,
                "v": "F",
                "ja": "一杯ごとに丁寧に淹れる姿勢を守り抜き、やがて東京の清澄白河へ店を開いてすっきり恩返しを果たしました。",
                "zh": "创始人守住每一杯郑重手冲的礼敬，十年后终在东京清澄白河利落开店，完成跨洋回礼。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "現代医学の研究では、日本発の森林浴がストレスを下げて免疫を高めることもはっきり証明されています。",
                "zh": "当代免疫医学研究也清晰证实，源自日本的森林浴确能降低压力激素并激活免疫细胞。",
            },
            {
                "ch": 5,
                "v": "F",
                "ja": "疲れ気味の都会人ほど、数日おきに森や海辺の公園を組む暮らしへ戻れば心が軽くなるのですね。",
                "zh": "越是略显疲惫的都市上班族，只要每隔几日把林荫与海风编进生活，内心就会重归轻盈。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "湾岸の街角に息づく百六十年の記憶こそ、海を越えて響き合う日本とカリフォルニアの深い象徴です。",
                "zh": "流淌在旧金山湾街角的一百六十年记忆，正是跨太平洋共鸣的日美文化深厚象征。",
            },
        ],
    },
    # ---- Vol.29: 湾区第一建筑传统红木屋 + 卢卡斯/科波拉救黑泽明影武者 + 旧金山李维斯与冈山儿岛赤耳 + 葡萄大王长泽鼎 + 时代时间胶囊 ----
    "uchi29_s2a_kurosawa_lucas_part1": {
        "title_ja": "黒澤明、児島デニム、そしてカリフォルニアの日本美学",
        "title_zh": "红木屋、黑泽明、冈山赤耳与索诺玛葡萄大王：雕刻湾区品位的日本暗线",
        "lines": [
            {
                "ch": 0,
                "v": "M",
                "ja": "バークレーやサンフランシスコの坂道には、紅木の素肌をそのまま生かした百年前の木造住宅が残っています。",
                "zh": "Berkeley 与旧金山的山坡树影里，至今留存着一百多年前保留红木本色的典雅老木屋。",
            },
            {
                "ch": 0,
                "v": "F",
                "ja": "派手に塗りつぶすのではなく自然へ溶け込む構造は、日本の伝統建築から深い影響を受けたわけですね。",
                "zh": "不靠浓漆炫耀而令建筑融进山林的结构巧思，正是深受日本传统木构启发的结果。",
            },
            {
                "ch": 0,
                "v": "M",
                "ja": "散歩のついでに古い軒先を見上げれば、忘れかけの美しい歴史が今も街角にしっかり息づいています。",
                "zh": "周末散步顺道抬头望一眼旧木挑檐，那段险些被遗忘的优雅历史仍在街角扎实呼吸。",
            },
            {
                "ch": 1,
                "v": "F",
                "ja": "映画の世界でも、湾岸の監督ジョージ・ルーカスは黒澤明監督の時代劇をはっきり手本にしました。",
                "zh": "在电影世界里，湾区大导演 George Lucas 也明明白白以黑泽明的战国时代剧为创作蓝本。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "名作『隠し砦の三悪人』の物語や武士の兜が、世界を代表する銀河の叙事詩へぴったり生まれ変わったのです。",
                "zh": "名作《战国英豪》的双活宝叙事与武士铁兜，严丝合缝地化作了享誉全球的银河史诗。",
            },
            {
                "ch": 1,
                "v": "F",
                "ja": "当時は黒澤作品を知りもしないくせに古いと軽んじる声もありましたが、ルーカスは本質を見抜いていました。",
                "zh": "当年虽有圈内人不甚了解却妄称老派，但 Lucas 一眼看透了大师镜头里的永恒力量。",
            },
            {
                "ch": 2,
                "v": "M",
                "ja": "七十歳の黒澤監督が資金難で反対だらけに直面した時、ルーカスとコッポラが海を越えて支援へ動きました。",
                "zh": "当七十岁黑泽明因筹资受阻、四周满是反对声时，旧金山双雄 Lucas 与 Coppola 跨海出手相助。",
            },
            {
                "ch": 2,
                "v": "F",
                "ja": "二人の尽力で完成した『影武者』はカンヌ最高賞に輝き、映画史に残る美しい恩返しの記録となりました。",
                "zh": "靠两人拍案担保完成的《影武者》勇夺戛纳金棕榈，写下影史最动人的跨洋报恩记录。",
            },
            {
                "ch": 3,
                "v": "M",
                "ja": "衣食の記憶をたどると、サンフランシスコ発のジーンズを救ったのは岡山県児島の小さな工場でした。",
                "zh": "顺着衣食记忆再探，亲手救活旧金山百年牛仔裤灵魂的，竟是日本冈山儿岛的小织布厂。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "米国で消えた古い織機と藍染の技を丁寧に組み、はけばはくほど味が出る赤耳デニムを守り抜いたのですね。",
                "zh": "匠人们将美国淘汰的老式梭织机与古法蓝染精巧结合，守住了越穿越醇厚的赤耳丹宁。",
            },
            {
                "ch": 4,
                "v": "M",
                "ja": "さらに北湾のソノマでは、十三歳で日本を出た薩摩藩の青年長澤鼎が荒野を豊かな葡萄畑へと開きました。",
                "zh": "再往旧金山北湾 Sonoma 驶去，十三岁离乡的萨摩少年长泽鼎曾将荒坡开拓成丰饶葡萄园。",
            },
            {
                "ch": 4,
                "v": "F",
                "ja": "土地の旬を尊ぶカリフォルニア料理と日本の懐石が食卓を囲むように響き合うのも、不思議な縁を感じます。",
                "zh": "崇尚风土时令的加州料理与日本怀石如围坐餐桌般遥相唱和，令人惊叹太平洋两岸的深缘。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "何でも一瞬で作れる人工知能の時代だからこそ、手触りや時間を宿すアナログの経験が恋しくてたまりません。",
                "zh": "正因身处 AI 一瞬生成万物的时代，人们愈发无比眷恋饱含手感与岁月的模拟体验。",
            },
            {
                "ch": 5,
                "v": "F",
                "ja": "レコードやフィルム、織機を残した日本は、現代の世界にとってかけがえのない文化の研究室であり象徴です。",
                "zh": "悉心留住黑胶、胶片与老织布机的日本，已成当代世界无可替代的手艺研究室与精神象征。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "春から秋にかけて自分の足で街を歩き、すっきり目を凝らして確かめるに限る。日常の風景は必ず変わります。",
                "zh": "从春至秋迈开双脚亲身行走街巷，定睛细看脚下这片土地，熟悉日常定会焕发崭新光彩。",
            },
        ],
    },
    # ---- Vol.30: 当代旧金山与湾区日本文化实战地图（桑港寺与禅农场 + 茶道社中 + 棚桥一晃禅书与飞驒木工 + Nippon Kobo与AI沙龙 + 百年老店与扛酒樽神轿 + 稽古与第三空间）----
    "uchi30_s2a_chado_shachu_part1": {
        "title_ja": "桑港寺、茶道社中、そして現代ベイエリアに息づく日本文化",
        "title_zh": "桑港寺、茶道社中与当代湾区：推开旧金山日本文化门内世界的实战地图",
        "lines": [
            {
                "ch": 0,
                "v": "M",
                "ja": "サンフランシスコの日本町では、有名な本屋だけでなく、長い歴史を刻む小さな道場にも生きた伝統がしっかり息づいています。",
                "zh": "在旧金山日本城，不止有知名书店，沉淀深厚历史的小道场里同样扎实跳动着鲜活传统。",
            },
            {
                "ch": 0,
                "v": "F",
                "ja": "桑港寺の門を叩けば初心者ばかりか地元の常連も共に座り、前もって礼儀を調べておくと安心して輪に溶け込めます。",
                "zh": "按响桑港寺的门铃，不仅有新人，还有本地常客一同静坐；提前了解基本礼仪便能安心融入。",
            },
            {
                "ch": 0,
                "v": "M",
                "ja": "北湾マリン郡の禅農場では日曜の坐禅と作務の農作業が開かれ、食卓を囲むうちに人との縁がだんだん深まります。",
                "zh": "北湾 Marin 山谷的禅修农场每周日开放坐禅与共同农作，围坐共食之间人与人的缘分渐渐深厚。",
            },
            {
                "ch": 1,
                "v": "F",
                "ja": "茶道の世界では、ノースビーチの裏千家と日本町の表千家観松庵が今も毎週本格的な社中のお稽古を続けています。",
                "zh": "在茶道世界里，北滩的里千家与日本城的表千家观松庵至今每周仍在坚持正统的社中日常习茶。",
            },
            {
                "ch": 1,
                "v": "M",
                "ja": "京都の掛け軸が掛かる茶室ではルールを外れて適当に振る舞うわけにはいかず、正座で足がしびれるくらい湯の音に集中します。",
                "zh": "挂着京都禅轴的茶室不容逾越礼法半点敷衍，人们专注倾听松风沸水，竟至跪坐脚麻亦浑然不觉。",
            },
            {
                "ch": 1,
                "v": "F",
                "ja": "秋の茶会までに基本の所作を身につけようと通ううち、道具の名前も生きた日本語のまま記憶へしっかり刻まれます。",
                "zh": "定下在秋日茶会前掌握基本所作的小目标，日复一日习练，器物与礼语便扎实刻进鲜活记忆。",
            },
            {
                "ch": 2,
                "v": "M",
                "ja": "東湾では九十三歳の禅書家、棚橋一晃氏が今も一筆の円相を教え、墨を磨る静けさの中で強い印象を残します。",
                "zh": "在东湾，九十三岁禅书大师棚桥一晃至今亲授一笔圆相，研墨屏息间的定力令人印象深刻。",
            },
            {
                "ch": 2,
                "v": "F",
                "ja": "バークレーの飛騨道具店では鉋や木組みの工夫を学ぶ講座が開かれ、道具が美しいうえに職人の教えも丁寧で心がすっきり整います。",
                "zh": "Berkeley 的飞驒木工店常设刨木与榫卯巧思课程，工具精致加上匠人倾囊相授，令人心神澄明舒畅。",
            },
            {
                "ch": 2,
                "v": "M",
                "ja": "さらに市内には能楽と狂言の劇場や小笠原流の弓道場も並び、日本を代表する古典芸道が日常のすぐ隣に生きています。",
                "zh": "市区里还藏着能乐狂言剧场与小笠原流弓道馆，代表日本精髓的古典艺道就近在日常生活身旁。",
            },
            {
                "ch": 3,
                "v": "F",
                "ja": "現代の芸術圏では藤井春香氏と堤大介氏らが関わる日本工房が室内楽と清酒を結び、アジア美術館でも交流がどんどん広がります。",
                "zh": "当代艺术圈里，藤井春香与堤大介参与的 Nippon Kobo 跨界室内乐与清酒，亚洲艺术馆亦交流日盛。",
            },
            {
                "ch": 3,
                "v": "M",
                "ja": "シリコンバレーでは日本語の人工知能勉強会も活発で、日程が決まりしだい現場へ足を運べば新しい出会いが待っています。",
                "zh": "硅谷还活跃着全日语 AI 研习会，一旦日程公布便动身赴约，现场定会收获意想不到的新缘分。",
            },
            {
                "ch": 4,
                "v": "F",
                "ja": "百年続く金物店や浅吉の暖簾をくぐり、古箪笥の倉庫や研ぎ教室の包丁店を巡ると、まるで小さな美術館を歩くようです。",
                "zh": "掀开百年五金老铺与浅吉的门帘，漫步古董箪笥库房与磨刀工坊，宛如走进可亲手触摸的私人美术馆。",
            },
            {
                "ch": 4,
                "v": "M",
                "ja": "そして毎年四月の桜祭りでは、最初は少し失敗してもかまわないからと樽神輿を担ぎ、すっかり街の仲間へ変わります。",
                "zh": "而每年四月樱花节，放下包袱扛起沉甸甸的酒樽神轿，便在号子与汗水里彻底化作街坊自己人。",
            },
            {
                "ch": 5,
                "v": "F",
                "ja": "現代の脳科学の研究でも日本の稽古と型が注目され、人とのつながりが減る孤独の危機に対する豊かな社会構造として再評価されています。",
                "zh": "当代脑科学研究亦重新审视日本的稽古与型，将其视作化解现代联结减少与孤独危机的珍贵社会结构。",
            },
            {
                "ch": 5,
                "v": "M",
                "ja": "特別な才能は別にいりません。週に一度だけ常連として扉を開ければ、異国の街にも確かな第三の居場所が生まれます。",
                "zh": "这一切并不需要特别的天赋；每周一次推门成为常客，异乡之城便会为你长出安稳的第三空间。",
            },
        ],
    },
}
