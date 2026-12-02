#!/usr/bin/env python3
"""
Kyoto Gentle Everyday Bedtime Story Builder (逐句引路 · 三夜渐退 · 纯云端零配额)
================================================================================
Why this exists (2026-11-30 22:56 PT redesign):
  Earlier bedtime stories bundled 4 scenes of Chinese (40s) followed by 2+ minutes
  of unbroken literary fairy-tale Japanese (はずれ / お釜 / 湯気 / きつね色 / 生地).
  With eyes closed at 11 PM (zero kanji), no learner can map a sentence back to a
  Chinese paragraph from 90 seconds ago or decode obscure wago by ear.

New design:
  1. 100% everyday N5 / basic N4 spoken Japanese (zero literary/fairy-tale wago).
     Short concrete sentences (10-22 chars) about warm daily moments.
  2. One-beat-at-a-time micro-guide (逐句引路):
       - Night 1 (第1晚 逐句引路): 2s soft Chinese cue -> 0.85s -> slow clear JA -> 1.2s -> smooth JA echo
       - Night 2 (第2晚 轻点一下): 2s soft Chinese cue -> 0.85s -> calm clear JA once
       - Night 3 (第3晚 纯日文):   pure calm Japanese, zero Chinese (already known word-for-word!)
     Act 4 (drifting off to sleep) is ALWAYS pure Japanese, so Chinese stays ~10-12% total.
  3. Silk-EQ neural narration (zh-CN-XiaoxiaoNeural + ja-JP-NanamiNeural) mastered
     through sleep_soundscape.py (Kyoto felt piano + soft rain / night breeze / hearth).
     Runs in ~35 seconds directly inside n3-audio-tutor with zero API quota or relay issues.
"""

from __future__ import annotations

import argparse
import asyncio
import datetime
import hashlib
import json
import os
import subprocess
import tempfile
import wave
from typing import Any
from zoneinfo import ZoneInfo

import sleep_soundscape as ss

PT_TZ = ZoneInfo("America/Los_Angeles")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SLEEP_DIR = os.path.join(BASE_DIR, "audio", "sleep")

CYCLE_ANCHOR = datetime.date(2026, 11, 30)
NIGHT_PLANS = {
    1: {"mode": "beat_twice", "label_zh": "第1晚 逐句引路", "about_zh": "每句先轻声中文点一下，再听两遍日语"},
    2: {"mode": "beat_once", "label_zh": "第2晚 轻点一下", "about_zh": "每句先轻声中文点一下，再听一遍日语"},
    3: {"mode": "pure", "label_zh": "第3晚 纯日文", "about_zh": "前两晚已听熟，今晚安心只听日语"},
}

ZH_VOICE = "zh-CN-XiaoxiaoNeural"
JA_VOICE = "ja-JP-NanamiNeural"


def cycle_info(target_date: str) -> dict[str, Any]:
    d = datetime.date.fromisoformat(target_date[:10])
    idx = (d - CYCLE_ANCHOR).days
    if idx < 0:
        return {"night": 1, "story_no": 0, "story_date": d.isoformat(), **NIGHT_PLANS[1]}
    night = idx % 3 + 1
    story_date = d - datetime.timedelta(days=night - 1)
    return {"night": night, "story_no": idx // 3, "story_date": story_date.isoformat(), **NIGHT_PLANS[night]}


# ---------------------------------------------------------------------------
# Curated Library of 10 Everyday N5 / Easy-N4 Bedtime Stories (30 Full Nights)
# Every beat = (act_num, cue_zh, [short_ja_sent_1, short_ja_sent_2, ...])
# Strict rules:
#   - cue_zh: 8-16 Chinese chars, plain spoken Mandarin, zero em-dashes
#   - Japanese: everyday concrete N5/N4 words only, zero literary fairy-tale wago
#   - Act 4 (last 4 beats): always pure lullaby Japanese
# ---------------------------------------------------------------------------
EVERYDAY_STORIES: list[dict[str, Any]] = [
    {
        "slug": "rainy_warm_room",
        "title_ja": "雨の 夜の あたたかい 部屋",
        "title_zh": "雨夜温暖的房间",
        "subtitle_zh": "回家泡杯热茶，听着小雨安心休息",
        "ambience": "soft_rain",
        "acts": [
            {"act": 1, "name_ja": "おうちに かえる", "name_zh": "回到温暖的家"},
            {"act": 2, "name_ja": "あたたかい お茶", "name_zh": "泡一杯热茶"},
            {"act": 3, "name_ja": "窓の 外の 雨", "name_zh": "听窗外的小雨"},
            {"act": 4, "name_ja": "ゆっくり おやすみ", "name_zh": "安心入睡"},
        ],
        "beats": [
            (1, "晚上好，今天一天辛苦了。", ["こんばんは。", "今日も一日、おつかれさまでした。"]),
            (1, "外面正下着安静的小雨。", ["外は、静かな雨が降っています。", "もう夜です。"]),
            (1, "你回到家，打开了门。", ["うちに帰りました。", "ドアを開けます。", "ただいま。"]),
            (1, "打开灯，房间里又暖又安静。", ["電気をつけます。", "部屋は、あたたかくて静かです。"]),
            (1, "放下包，脱掉外套。", ["かばんを置きます。", "コートを脱ぎます。", "やっと休めますね。"]),
            (2, "换上舒服的衣服，洗个手。", ["楽な服に着替えます。", "手を洗います。", "気持ちがいいです。"]),
            (2, "去厨房，烧一点热水。", ["キッチンに行きます。", "お湯をわかします。", "ゆっくり待ちます。"]),
            (2, "拿出最喜欢的杯子，泡杯热茶。", ["好きなカップを出します。", "あたたかいお茶を入れます。"]),
            (2, "屋里飘来很香的味道。", ["部屋に、いい匂いがします。", "とてもやさしい匂いです。"]),
            (2, "走到沙发旁，轻轻坐下。", ["ソファーの所へ行きます。", "ゆっくり座ります。"]),
            (2, "双手捧着杯子，手心暖暖的。", ["両手でカップを持ちます。", "手が、とてもあたたかいです。"]),
            (2, "慢慢喝一口热茶，很好喝。", ["お茶を一口飲みます。", "あたたかくて、おいしいです。"]),
            (2, "喝完热茶，身体也暖起来了。", ["体の中も、あたたかくなりました。", "ほっとしますね。"]),
            (2, "把杯子轻轻放在桌上。", ["カップを、テーブルに置きます。", "少し休みましょう。"]),
            (2, "靠在软软的靠垫上，很舒服。", ["やわらかいクッションに、もたれます。", "とても楽ですね。"]),
            (2, "听一听屋里安静的声音。", ["部屋の静かな音を、聞いてみます。", "時計の音だけ、聞こえます。"]),
            (2, "没有电话，也没有消息，很清静。", ["電話も、メールも、来ません。", "今は、自分だけの時間です。"]),
            (3, "看看窗外，雨还在轻轻地下。", ["窓の外を見ます。", "雨は、まだ静かに降っています。"]),
            (3, "远处的路灯亮着暖暖的光。", ["遠くのあかりが、やさしく光っています。", "とてもきれいですね。"]),
            (3, "路上的车已经很少了。", ["道の車は、もう少ないです。", "町も、静かに休んでいます。"]),
            (3, "安静地听着雨声，心里很踏实。", ["雨の音を聞きます。", "とても静かで、安心します。"]),
            (3, "今天的事，已经全部结束了。", ["今日の仕事は、もう終わりました。", "何もしなくていいですよ。"]),
            (3, "明天的事，明天再想就好。", ["明日のことは、明日考えましょう。", "今は、休む時間です。"]),
            (3, "关掉大灯，只留一盏小暖灯。", ["大きい電気を消します。", "小さい電気だけ、つけておきます。"]),
            (4, "躺进柔软温暖的被窝里。", ["ベッドに入ります。", "お布団は、とてもやわらかいです。"]),
            (4, "轻轻吸气，再慢慢吐气。", ["ゆっくり息を吸います。", "そして、ゆっくり吐きます。"]),
            (4, "眼睛慢慢合上，身体放松下来。", ["静かに目を閉じます。", "体の力をぬきます。"]),
            (4, "什么都不用想了，晚安。", ["もう、大丈夫ですよ。", "いい夢を見てくださいね。", "おやすみなさい。"]),
        ],
    },
    {
        "slug": "quiet_park_walk",
        "title_ja": "静かな 夜の 散歩",
        "title_zh": "安静的夜晚散步",
        "subtitle_zh": "晚风轻吹，在公园慢慢走一圈",
        "ambience": "night_breeze",
        "acts": [
            {"act": 1, "name_ja": "よるの 道", "name_zh": "安静的夜路"},
            {"act": 2, "name_ja": "小さな 公園", "name_zh": "小小的公园"},
            {"act": 3, "name_ja": "おうちに もどる", "name_zh": "慢慢走回家"},
            {"act": 4, "name_ja": "ゆっくり おやすみ", "name_zh": "安心入睡"},
        ],
        "beats": [
            (1, "晚上好，今天也辛苦了。", ["こんばんは。", "今日も一日、おつかれさまでした。"]),
            (1, "晚饭吃完了，出去慢慢走一走。", ["晩ごはんを食べました。", "少しだけ、外を歩きましょう。"]),
            (1, "穿上暖和的外套，走出家门。", ["あたたかいコートを着ます。", "家の外に出ます。"]),
            (1, "夜晚的空气很凉爽，很舒服。", ["夜の空気は、すずしくて気持ちがいいです。"]),
            (1, "街上人很少，非常安静。", ["道には、あまり人がいません。", "とても静かです。"]),
            (2, "慢慢走到家附近的小公园。", ["家の近くの、小さな公園に着きました。"]),
            (2, "抬头看天空，月亮很亮。", ["空を見上げます。", "丸い月が、きれいに見えます。"]),
            (2, "月亮旁边，有几颗小星星。", ["月のとなりに、小さい星も光っています。"]),
            (2, "微风轻轻吹过树叶。", ["やさしい風が吹きます。", "木の音が聞こえます。"]),
            (2, "在木头长椅上坐一会儿。", ["ベンチに座ります。", "少し休みましょう。"]),
            (2, "不用看手机，也不用着急。", ["スマホは見ません。", "急ぐことは、何もありません。"]),
            (2, "深深吸一口清新的晚风。", ["きれいな空気を、ゆっくり吸います。", "頭がすっきりします。"]),
            (2, "坐够了，起身往家的方向走。", ["そろそろ帰りましょう。", "ゆっくり立ち上がります。"]),
            (3, "回家的路上，灯光很温柔。", ["帰り道は、あかりがきれいです。", "心が落ち着きます。"]),
            (3, "回到家里，房间暖暖的。", ["うちに着きました。", "部屋の中は、あたたかいです。"]),
            (3, "喝一杯温水，放松一下。", ["あたたかいお水を、少し飲みます。", "ほっとしますね。"]),
            (3, "今天走得很舒服，该休息了。", ["いい散歩でしたね。", "もう、寝る時間です。"]),
            (3, "关掉房间里的灯，周围安静下来。", ["電気を消します。", "部屋が静かになりました。"]),
            (4, "躺到床上，盖好被子。", ["ベッドに横になります。", "あたたかい毛布をかけます。"]),
            (4, "脚和手都慢慢暖和起来。", ["手も足も、あたたかくなります。", "とても気持ちがいいです。"]),
            (4, "慢慢呼吸，把心放空。", ["ゆっくり息をします。", "もう何も考えなくていいですよ。"]),
            (4, "祝你今晚睡个好觉，晚安。", ["今日も、よくがんばりましたね。", "ゆっくり休んでください。", "おやすみなさい。"]),
        ],
    },
    {
        "slug": "little_night_cafe",
        "title_ja": "夜の 小さな カフェ",
        "title_zh": "夜里的小咖啡馆",
        "subtitle_zh": "暖黄灯光下，喝一杯热牛奶",
        "ambience": "hearth_tea",
        "acts": [
            {"act": 1, "name_ja": "あたたかい お店", "name_zh": "走进小店"},
            {"act": 2, "name_ja": "ホットミルク", "name_zh": "一杯热牛奶"},
            {"act": 3, "name_ja": "静かな 時間", "name_zh": "安静的片刻"},
            {"act": 4, "name_ja": "ゆっくり おやすみ", "name_zh": "安心入睡"},
        ],
        "beats": [
            (1, "晚上好，今晚来一个小咖啡馆坐坐。", ["こんばんは。", "今夜は、静かなカフェに行きましょう。"]),
            (1, "街角有一间很小的咖啡馆。", ["道の角に、小さなカフェがあります。", "夜も開いています。"]),
            (1, "窗户透出暖暖的灯光。", ["窓から、あたたかい光が見えます。", "入ってみましょう。"]),
            (1, "轻轻推开门，店里很暖和。", ["ドアを開けます。", "お店の中は、とてもあたたかいです。"]),
            (1, "店员笑着说欢迎光临。", ["お店の人が、やさしく笑います。", "いらっしゃいませ。"]),
            (2, "挑一个靠窗的安静座位坐下。", ["窓の近くの席に座ります。", "とても静かな席です。"]),
            (2, "点了一杯甜甜的热牛奶。", ["あたたかいミルクをお願いします。", "少しだけ、甘くしてもらいます。"]),
            (2, "店里放着很轻很慢的钢琴曲。", ["お店では、静かなピアノの音楽が流れています。"]),
            (2, "没过多久，热牛奶端上来了。", ["すぐに、あたたかいミルクが来ました。", "ありがとう、と言います。"]),
            (2, "白色的杯子，摸起来暖呼呼的。", ["白いカップを持ちます。", "手がとてもあたたかいです。"]),
            (2, "小口慢慢地喝，香甜又舒服。", ["少しずつ飲みます。", "甘くて、とてもおいしいです。"]),
            (2, "翻开桌上一本安静的画册。", ["テーブルの上の、きれいな本を開きます。", "写真をゆっくり見ます。"]),
            (2, "不用读字，随便看看就很放松。", ["難しいことは考えません。", "ただ、ゆっくり見ます。"]),
            (3, "窗外很安静，路灯亮着。", ["窓の外は静かです。", "きれいな夜の町が見えます。"]),
            (3, "热牛奶喝完了，浑身都暖了。", ["ミルクを全部飲みました。", "体がぽかぽかします。"]),
            (3, "道了声谢谢，走出小店。", ["ごちそうさま、と言います。", "静かにお店を出ます。"]),
            (3, "慢慢走回家，准备睡觉了。", ["ゆっくりうちに帰ります。", "もう眠くなってきましたね。"]),
            (3, "躺到自己的床上，真舒服。", ["自分のベッドに入ります。", "やっぱり、うちが一番ですね。"]),
            (4, "关上灯，闭上眼睛。", ["電気を消して、目を閉じます。", "部屋は、とても静かです。"]),
            (4, "耳边只剩下安静的呼吸声。", ["ゆっくり息を吸います。", "そして、ゆっくり吐きます。"]),
            (4, "肩背和手脚都彻底放松。", ["肩の力をぬきます。", "体が軽くなります。"]),
            (4, "今晚好好睡一觉吧，晚安。", ["もう、大丈夫ですよ。", "おやすみなさい。", "また明日。"]),
        ],
    },
    {
        "slug": "rainy_night_train",
        "title_ja": "雨の 夜の 静かな 電車",
        "title_zh": "雨夜的小电车",
        "subtitle_zh": "靠窗坐着，听雨声慢慢到站",
        "ambience": "soft_rain",
        "acts": [
            {"act": 1, "name_ja": "夜の 駅", "name_zh": "安静的车站"},
            {"act": 2, "name_ja": "窓の そと", "name_zh": "窗外的灯光"},
            {"act": 3, "name_ja": "おうちへ", "name_zh": "到站回家"},
            {"act": 4, "name_ja": "ゆっくり おやすみ", "name_zh": "安心入睡"},
        ],
        "beats": [
            (1, "晚上好，今天工作辛苦了。", ["こんばんは。", "今日も一日、おつかれさまでした。"]),
            (1, "雨夜里，来到安静的小车站。", ["雨の夜です。", "静かな駅に来ました。"]),
            (1, "一列温暖的电车慢慢进站了。", ["電車が、ゆっくり来ました。", "中に入りましょう。"]),
            (1, "车厢里人很少，座位都是空的。", ["電車の中は、人が少ないです。", "席がたくさん空いています。"]),
            (1, "选一个靠窗的位置坐下。", ["窓の近くの席に座ります。", "とても静かです。"]),
            (2, "电车轻轻开动了，声音很稳。", ["電車が、ゆっくり動き出します。", "やさしい音が聞こえます。"]),
            (2, "车窗上挂着小小的雨滴。", ["窓ガラスに、雨がついています。", "とてもきれいです。"]),
            (2, "窗外闪过一盏盏温暖的灯。", ["外には、町のあかりが見えます。", "オレンジ色の光です。"]),
            (2, "电车里很暖和，一点也不冷。", ["電車の中は、あたたかいです。", "少し眠くなりますね。"]),
            (2, "靠着椅背，什么都不用想。", ["ゆっくり座っています。", "今日はもう、考えなくていいですよ。"]),
            (2, "一站又一站，电车稳稳地开着。", ["電車は、静かに走ります。", "とても安心する音です。"]),
            (2, "远处的雨声轻轻陪着你。", ["外の雨の音も、やさしく聞こえます。"]),
            (2, "快到家附近那一站了。", ["もうすぐ、うちの駅に着きます。", "ゆっくり立ち上がります。"]),
            (3, "下了电车，撑起雨伞。", ["電車を降ります。", "傘をさします。"]),
            (3, "从车站走回家只要几分钟。", ["駅からうちまで、すぐ近くです。", "ゆっくり歩きます。"]),
            (3, "回到家，收起雨伞，进屋。", ["うちに着きました。", "傘を置きます。", "部屋に入ります。"]),
            (3, "洗完脸，换上软软的睡衣。", ["顔を洗います。", "やわらかいパジャマを着ます。"]),
            (3, "房间里暖暖的，可以睡觉了。", ["部屋は静かであたたかいです。", "ベッドに入りましょう。"]),
            (4, "盖好被子，听着窗外的小雨。", ["お布団に入ります。", "外で静かな雨が降っています。"]),
            (4, "深吸一口气，再慢慢呼出来。", ["ゆっくり息を吸って。", "ゆっくり吐き出します。"]),
            (4, "全身越来越轻，越来越暖。", ["体が、とてもあたたかいです。", "目が、静かに閉じます。"]),
            (4, "安心睡吧，晚安。", ["もう、大丈夫ですよ。", "いい夢を見てください。", "おやすみなさい。"]),
        ],
    },
    {
        "slug": "seaside_quiet_night",
        "title_ja": "海の 近くの 静かな 夜",
        "title_zh": "海边安静的夜晚",
        "subtitle_zh": "听着轻轻的海浪声慢慢入睡",
        "ambience": "night_breeze",
        "acts": [
            {"act": 1, "name_ja": "海の 部屋", "name_zh": "海边的小屋"},
            {"act": 2, "name_ja": "波の 音", "name_zh": "温柔的海浪"},
            {"act": 3, "name_ja": "おやすみの 準備", "name_zh": "准备睡觉"},
            {"act": 4, "name_ja": "ゆっくり おやすみ", "name_zh": "安心入睡"},
        ],
        "beats": [
            (1, "晚上好，今晚我们在海边休息。", ["こんばんは。", "今夜は、海の近くの静かな部屋にいます。"]),
            (1, "这是一个干净又安静的小房间。", ["きれいで、静かな部屋です。", "木のいい匂いがします。"]),
            (1, "走到窗边，轻轻推开一点窗户。", ["窓の所へ行きます。", "少しだけ、窓を開けます。"]),
            (1, "大海就在不远的前方。", ["すぐ前に、広い海があります。", "暗い海が、とても静かです。"]),
            (1, "柔和的海风吹进房间。", ["やさしい風が、部屋に入ります。", "気持ちがいいですね。"]),
            (2, "可以听见轻轻的海浪声。", ["静かな波の音が聞こえます。", "行ったり来たりする音です。"]),
            (2, "一样的节奏，一遍又一遍。", ["同じ音が、ゆっくり続きます。", "心が落ち着きます。"]),
            (2, "天空中挂着明亮的月亮。", ["空には、明るい月が出ています。"]),
            (2, "月光照在海面上，亮晶晶的。", ["月の光が、海の上で光っています。", "とてもきれいです。"]),
            (2, "你在椅子上坐下，慢慢看着海。", ["椅子に座ります。", "静かな海を、ゆっくり見ます。"]),
            (2, "泡一杯热茶，拿在手里。", ["あたたかいお茶を入れました。", "両手でカップを持ちます。"]),
            (2, "喝一口热茶，听一会儿海浪。", ["お茶を一口飲みます。", "波の音を聞きながら、休みます。"]),
            (2, "这里没有噪音，也没有忙碌。", ["ここには、うるさい音はありません。", "急ぐこともありません。"]),
            (3, "把窗户留一条小缝，拉好窗帘。", ["カーテンを閉めます。", "波の音は、まだやさしく聞こえます。"]),
            (3, "走回床边，床单干净又柔软。", ["ベッドの所へ行きます。", "シーツは白くて、きれいです。"]),
            (3, "关掉房间的灯，准备休息。", ["電気を消します。", "もう眠る時間ですね。"]),
            (3, "躺下去，身体完全放松。", ["ベッドに横になります。", "とても楽ですね。"]),
            (3, "海浪声像摇篮一样陪伴着你。", ["波の音が、ゆっくり聞こえます。", "とても安心します。"]),
            (4, "轻轻合上眼睛，慢慢呼吸。", ["目を閉じます。", "ゆっくり息を吸って、ゆっくり吐きます。"]),
            (4, "被子暖暖的，心里很平静。", ["お布団の中は、あたたかいです。", "心がとても静かです。"]),
            (4, "什么都不用管，安心睡吧。", ["もう、何も考えなくていいですよ。", "ゆっくり休んでください。"]),
            (4, "晚安，祝你好梦。", ["いい夢を見てくださいね。", "おやすみなさい。"]),
        ],
    },
    {
        "slug": "warm_soup_evening",
        "title_ja": "寒い 夜の あたたかい スープ",
        "title_zh": "寒夜里的一碗热汤",
        "subtitle_zh": "喝完暖暖的汤，舒舒服服睡觉",
        "ambience": "hearth_tea",
        "acts": [
            {"act": 1, "name_ja": "寒い 夜", "name_zh": "凉凉的夜晚"},
            {"act": 2, "name_ja": "あたたかい スープ", "name_zh": "煮一碗热汤"},
            {"act": 3, "name_ja": "ぽかぽかの 体", "name_zh": "全身暖起来"},
            {"act": 4, "name_ja": "ゆっくり おやすみ", "name_zh": "安心入睡"},
        ],
        "beats": [
            (1, "晚上好，今晚外面有点凉。", ["こんばんは。", "今夜は、外が少し寒いですね。"]),
            (1, "不过回到家里，屋里很暖和。", ["でも、うちの中はとてもあたたかいです。"]),
            (1, "今天一天，你也认真度过了。", ["今日も一日、よくがんばりましたね。"]),
            (1, "现在去厨房，做一点热汤吧。", ["キッチンに行って、あたたかいスープを作りましょう。"]),
            (1, "把锅放到炉子上，加上水。", ["お鍋に水を入れます。", "ゆっくりあたためます。"]),
            (2, "切一点胡萝卜和土豆放进去。", ["にんじんとじゃがいもを切ります。", "お鍋に入れます。"]),
            (2, "再加一点甜玉米，颜色真好看。", ["とうもろこしも入れます。", "きれいな色ですね。"]),
            (2, "慢慢煮着，屋里都是香味。", ["ゆっくり煮ます。", "部屋に、おいしい匂いが広がります。"]),
            (2, "稍微加一点盐，尝一下味道。", ["少しだけ塩を入れます。", "味を見ます。", "ちょうどいいです。"]),
            (2, "热汤做好了，盛进大碗里。", ["スープができました。", "白いお皿に入れます。"]),
            (2, "端到餐桌上，慢慢坐下来。", ["テーブルに運びます。", "椅子に座ります。"]),
            (2, "吹一吹，喝一小口热汤。", ["ふうっと冷まします。", "一口飲みます。", "とてもおいしいです。"]),
            (2, "暖暖的汤让全身都舒服起来。", ["体が中から、あたたかくなります。", "とても幸せな気持ちです。"]),
            (3, "慢慢喝完汤，收拾好碗。", ["スープを全部飲みました。", "お皿をきれいに洗います。"]),
            (3, "回到房间，听着安静的音乐。", ["部屋に戻ります。", "静かな音楽が流れています。"]),
            (3, "肚子暖暖的，眼皮也有点沉了。", ["お腹があたたかくて、少し眠くなってきました。"]),
            (3, "换上暖和的睡衣，关掉灯。", ["あたたかいパジャマを着ます。", "部屋の電気を消します。"]),
            (3, "钻进温暖的被窝里。", ["お布団に入ります。", "とてもあたたかいです。"]),
            (4, "脚尖和手指都暖暖的。", ["手も足も、あたたかいです。", "体がとても楽です。"]),
            (4, "轻轻吸气，慢慢呼气。", ["ゆっくり息を吸います。", "そして、ゆっくり吐きます。"]),
            (4, "闭上眼睛，什么都不用想。", ["目を閉じます。", "もう何も考えなくていいですよ。"]),
            (4, "安心睡个好觉，晚安。", ["ゆっくり休んでくださいね。", "おやすみなさい。"]),
        ],
    },
    {
        "slug": "calm_sunday_night",
        "title_ja": "日曜日の 静かな 夜",
        "title_zh": "安静的周日夜晚",
        "subtitle_zh": "慢慢收尾，安心迎接新的一周",
        "ambience": "soft_rain",
        "acts": [
            {"act": 1, "name_ja": "静かな 日曜日", "name_zh": "安静的周日"},
            {"act": 2, "name_ja": "お部屋の 時間", "name_zh": "房间里的时光"},
            {"act": 3, "name_ja": "明日の 準備", "name_zh": "放松迎明天"},
            {"act": 4, "name_ja": "ゆっくり おやすみ", "name_zh": "安心入睡"},
        ],
        "beats": [
            (1, "晚上好，今天是安静的一天。", ["こんばんは。", "今日は、静かな一日でしたね。"]),
            (1, "天已经黑了，房间里很平静。", ["もう暗くなりました。", "部屋はとても静かです。"]),
            (1, "晚上不用急着做任何事。", ["夜は、何も急がなくていいですよ。"]),
            (1, "整理一下桌子，让房间更舒服。", ["机の上を、少しだけきれいにします。"]),
            (1, "给窗边的小植物浇一点水。", ["窓の近くの花に、お水をあげます。", "きれいだね、と言います。"]),
            (2, "泡一杯温热的花茶。", ["あたたかいお茶を入れます。", "とてもいい匂いがします。"]),
            (2, "坐在软软的椅子上休息。", ["やわらかい椅子に座ります。", "ゆっくり休みましょう。"]),
            (2, "想起今天开心的小事。", ["今日あった、よかったことを思い出します。"]),
            (2, "哪怕是很小的事，也很温暖。", ["小さいことでも、うれしいですね。"]),
            (2, "手里的热茶一点一点喝完。", ["あたたかいお茶を、少しずつ飲みます。"]),
            (2, "窗外很安静，城市也睡着了。", ["窓の外は静かです。", "町も、もう休んでいます。"]),
            (2, "打开一点轻柔的音乐听一会儿。", ["静かな音楽を、少しだけ聞きます。"]),
            (2, "心里慢慢变得很平静。", ["心が、とても静かになります。", "気持ちがいいですね。"]),
            (3, "把明天的衣服先放好。", ["明日着る服を、そっと置いておきます。"]),
            (3, "不用担心明天，一切都会顺利。", ["明日のことは、心配しなくて大丈夫ですよ。"]),
            (3, "今天好好睡一觉，明天就有精神。", ["今夜よく寝れば、明日も元気になります。"]),
            (3, "关掉房间的灯，爬上床。", ["電気を消します。", "ベッドに入ります。"]),
            (3, "枕头软软的，刚好托住头。", ["枕は、やわらかくて気持ちがいいです。"]),
            (4, "拉好被子，盖到肩膀。", ["毛布を肩までかけます。", "とてもあたたかいです。"]),
            (4, "轻轻吸气，再慢慢呼气。", ["ゆっくり息を吸って。", "ゆっくり吐きます。"]),
            (4, "闭上双眼，身体越来越放松。", ["目を閉じます。", "体の力が、すっとぬけます。"]),
            (4, "好好休息，晚安。", ["今日も、ありがとうございました。", "おやすみなさい。"]),
        ],
    },
    {
        "slug": "mountain_wood_inn",
        "title_ja": "山の 小さな ホテル",
        "title_zh": "山里的小旅馆",
        "subtitle_zh": "木香与热汤，在安静山夜里好眠",
        "ambience": "night_breeze",
        "acts": [
            {"act": 1, "name_ja": "山の 夜", "name_zh": "山里的夜晚"},
            {"act": 2, "name_ja": "あたたかい お風呂", "name_zh": "泡个热水澡"},
            {"act": 3, "name_ja": "木の 部屋", "name_zh": "回到木头房间"},
            {"act": 4, "name_ja": "ゆっくり おやすみ", "name_zh": "安心入睡"},
        ],
        "beats": [
            (1, "晚上好，今晚住在山里的小旅馆。", ["こんばんは。", "今夜は、山の中の小さなホテルに泊まります。"]),
            (1, "这间旅馆都是木头做的，很温暖。", ["木でできた、あたたかいホテルです。"]),
            (1, "房间里闻得到淡淡的木头香。", ["部屋の中は、木のいい匂いがします。"]),
            (1, "窗外有很多大树，安静极了。", ["窓の外には、大きい木がたくさんあります。", "とても静かです。"]),
            (1, "今晚就好好在这里放松吧。", ["今夜は、ここでゆっくり休みましょう。"]),
            (2, "拿着干净的毛巾，去泡热水澡。", ["きれいなタオルを持って、お風呂に行きます。"]),
            (2, "热水的温度刚刚好，非常舒服。", ["お湯は、ちょうどいいあたたかさです。"]),
            (2, "慢慢坐进热水里，长舒一口气。", ["ゆっくりお湯に入ります。", "はあ、気持ちがいいですね。"]),
            (2, "一天的疲惫慢慢融化了。", ["今日のつかれが、少しずつ消えていきます。"]),
            (2, "洗完出来，全身都暖洋洋的。", ["お風呂から出ます。", "体がとてもあたたかいです。"]),
            (2, "换上干净柔软的睡衣。", ["きれいなパジャマに着替えます。", "とても楽です。"]),
            (2, "喝一杯凉凉的山泉水，真好喝。", ["冷たいお水を、一口飲みます。", "おいしいですね。"]),
            (2, "慢慢走回安静的房间。", ["静かな部屋に戻ります。", "心も軽くなります。"]),
            (3, "从窗户看出去，满天都是星星。", ["窓から外を見ます。", "空に星がたくさん見えます。"]),
            (3, "山里的夜空比城里更明亮。", ["山の空は、とてもきれいですね。"]),
            (3, "轻轻拉上窗帘，屋里更安心了。", ["カーテンを閉めます。", "部屋の中が、とても静かです。"]),
            (3, "关掉灯光，躺进厚厚的被窝。", ["電気を消します。", "あたたかいお布団に入ります。"]),
            (3, "听着远处轻轻的晚风。", ["遠くで、やさしい風の音が聞こえます。"]),
            (4, "慢慢闭上眼睛，呼吸平稳下来。", ["静かに目を閉じます。", "ゆっくり息をします。"]),
            (4, "身体暖暖的，一点也不累了。", ["体があたたかくて、気持ちがいいです。"]),
            (4, "什么都不用想，安心睡吧。", ["もう、何も考えなくて大丈夫ですよ。"]),
            (4, "晚安，祝你在山里睡个好觉。", ["いい夢を見てくださいね。", "おやすみなさい。"]),
        ],
    },
    {
        "slug": "winter_warm_bath",
        "title_ja": "冬の 夜の あたたかい お風呂",
        "title_zh": "冬夜的热水澡",
        "subtitle_zh": "洗去一身疲惫，暖暖和和入睡",
        "ambience": "hearth_tea",
        "acts": [
            {"act": 1, "name_ja": "さむい 帰り道", "name_zh": "冬夜回家"},
            {"act": 2, "name_ja": "ゆっくり お風呂", "name_zh": "洗个热水澡"},
            {"act": 3, "name_ja": "あたたかい 部屋", "name_zh": "暖暖的房间"},
            {"act": 4, "name_ja": "ゆっくり おやすみ", "name_zh": "安心入睡"},
        ],
        "beats": [
            (1, "晚上好，冬天的夜晚真凉啊。", ["こんばんは。", "冬の夜は、少し寒いですね。"]),
            (1, "你回到家，关上房门。", ["うちに帰りました。", "ドアを閉めます。", "あたたかくて安心します。"]),
            (1, "今天也在外面忙碌了一整天。", ["今日も外で、一日がんばりましたね。"]),
            (1, "先放一缸热热的洗澡水。", ["お風呂に、あたたかいお湯を入れます。"]),
            (1, "等水放好的时候，换下衣服。", ["お湯を待ちながら、服を脱ぎます。"]),
            (2, "走进浴室，里面又暖和又舒服。", ["お風呂に入ります。", "中がとてもあたたかいです。"]),
            (2, "热水的温度刚好，全身都舒展开了。", ["あたたかいお湯に入ります。", "とても気持ちがいいです。"]),
            (2, "冰凉的手和脚很快就暖了。", ["冷たかった手も足も、すぐにあたたかくなります。"]),
            (2, "闭上眼睛，安安静静泡几分钟。", ["目を閉じて、少し休みます。", "とても静かです。"]),
            (2, "洗完澡，用软毛巾擦干身体。", ["お風呂から出ます。", "やわらかいタオルで体をふきます。"]),
            (2, "穿上厚厚软软的睡衣和袜子。", ["あたたかいパジャマを着ます。", "靴下もはきます。"]),
            (2, "倒一杯温热的水，慢慢喝。", ["あたたかいお水を飲みます。", "ほっとしますね。"]),
            (2, "坐在温暖的房间里，真舒服。", ["あたたかい部屋で、ゆっくり座ります。"]),
            (3, "看一眼时钟，已经到睡觉时间了。", ["時計を見ます。", "もう寝る時間ですね。"]),
            (3, "今天一切都很顺利，辛苦了。", ["今日も、いい一日でした。", "おつかれさま。"]),
            (3, "关掉大灯，走到床边。", ["大きい電気を消します。", "ベッドの所へ行きます。"]),
            (3, "拉开暖和的被子，躺了进去。", ["お布団に入ります。", "とてもやわらかいです。"]),
            (3, "全身暖呼呼的，很快就会睡着。", ["体があたたかいので、すぐ眠れそうですね。"]),
            (4, "轻轻吸气，慢慢吐气。", ["ゆっくり息を吸います。", "そして、ゆっくり吐きます。"]),
            (4, "肩膀放松，眼睛轻轻合上。", ["肩の力をぬきます。", "目を閉じます。"]),
            (4, "不用想任何事，好好休息。", ["もう、大丈夫ですよ。", "ゆっくり休んでください。"]),
            (4, "晚安，祝你做个暖暖的好梦。", ["いい夢を見てくださいね。", "おやすみなさい。"]),
        ],
    },
    {
        "slug": "little_bookshop_night",
        "title_ja": "小さな 本屋さんの 夜",
        "title_zh": "小书店的夜晚",
        "subtitle_zh": "翻几页画册，安静地结束今天",
        "ambience": "soft_rain",
        "acts": [
            {"act": 1, "name_ja": "駅の 近くの 本屋さん", "name_zh": "车站旁的小书店"},
            {"act": 2, "name_ja": "きれいな 本", "name_zh": "翻看温柔的书"},
            {"act": 3, "name_ja": "おうちへ 帰る", "name_zh": "带书回家"},
            {"act": 4, "name_ja": "ゆっくり おやすみ", "name_zh": "安心入睡"},
        ],
        "beats": [
            (1, "晚上好，回家的路上顺便逛个书店。", ["こんばんは。", "帰り道に、小さな本屋さんに寄ります。"]),
            (1, "车站附近有一间安静的小书店。", ["駅の近くに、静かな本屋さんがあります。"]),
            (1, "店里亮着暖黄的灯，人不多。", ["お店の中は、あたたかい光です。", "人があまりいません。"]),
            (1, "一走进去，整个人就安静下来了。", ["お店に入ると、心が静かになります。"]),
            (1, "慢慢走在书架之间，随便看看。", ["本の前を、ゆっくり歩きます。"]),
            (2, "看到很多讲旅行和风景的书。", ["旅行の本や、きれいな写真の本があります。"]),
            (2, "拿起一本有很多大海照片的书。", ["海の写真の本を、手に取ります。"]),
            (2, "轻轻翻开，每一页都很安静很美。", ["ページを開きます。", "どの写真も、とてもきれいです。"]),
            (2, "旁边还有可爱的小猫画册。", ["となりには、かわいい猫の本もあります。"]),
            (2, "看着睡着的小猫，忍不住笑了。", ["寝ている猫の写真を見て、少し笑います。"]),
            (2, "决定买下这本安静的风景画册。", ["この写真の本を買うことにします。"]),
            (2, "店员轻轻帮你把书包好。", ["お店の人が、きれいに包んでくれます。", "ありがとうございます。"]),
            (2, "拿着新书，心情特别愉快。", ["新しい本を持って、うれしい気持ちになります。"]),
            (3, "慢慢走回家，夜晚很安静。", ["ゆっくりうちに帰ります。", "静かな夜ですね。"]),
            (3, "把书放在床边的小桌上。", ["本をベッドのとなりに置きます。", "また明日、ゆっくり見ましょう。"]),
            (3, "洗漱完毕，换上舒服的睡衣。", ["顔を洗って、パジャマに着替えます。"]),
            (3, "关掉房间里的灯，躺上床。", ["電気を消します。", "ベッドに横になります。"]),
            (3, "被子很轻很暖，真安心。", ["お布団は軽くて、あたたかいです。"]),
            (4, "闭上眼睛，听着安静的夜晚。", ["目を閉じます。", "静かな夜ですね。"]),
            (4, "慢慢呼吸，把今天轻轻放下。", ["ゆっくり息を吸って、ゆっくり吐きます。"]),
            (4, "身体越来越轻，慢慢进入梦乡。", ["体が楽になります。", "もうすぐ眠れますよ。"]),
            (4, "辛苦了，晚安。", ["今日も、おつかれさまでした。", "おやすみなさい。"]),
        ],
    },
]


async def _synth_mp3(text: str, voice: str, rate: str, pitch: str, out_mp3: str) -> None:
    import edge_tts
    for attempt in range(4):
        try:
            await edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch).save(out_mp3)
            if os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 400:
                return
        except Exception:
            if attempt == 3:
                raise
            await asyncio.sleep(1.5 * (attempt + 1))


def _load_silk_pcm(mp3_path: str, sr: int = 24000, target_rms: float = 0.088) -> Any:
    """Decode neural MP3 through warm bedtime silk EQ so voices sound soft, never sharp."""
    import numpy as np
    af = (
        "highpass=f=85,"
        "equalizer=f=220:t=q:w=1.0:g=2.6,"
        "equalizer=f=2900:t=q:w=1.2:g=-4.2,"
        "equalizer=f=5000:t=q:w=0.9:g=-3.8,"
        "lowpass=f=6400"
    )
    raw = subprocess.check_output(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", mp3_path, "-af", af, "-f", "s16le", "-ac", "1", "-ar", str(sr), "-"]
    )
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    nz = np.where(np.abs(arr) > 0.003)[0]
    if nz.size:
        s0 = max(0, int(nz[0]) - int(0.06 * sr))
        s1 = min(arr.size, int(nz[-1]) + int(0.16 * sr))
        arr = arr[s0:s1]
    rms = max(0.008, float(np.sqrt(np.mean(arr * arr))))
    arr = arr * (target_rms / rms)
    fn = min(int(0.025 * sr), arr.size // 4)
    if fn > 0:
        arr[:fn] *= np.linspace(0.0, 1.0, fn, dtype=np.float32)
        arr[-fn:] *= np.linspace(1.0, 0.0, fn, dtype=np.float32)
    return arr


def plan_sleep_timeline(
    blocks: list[dict[str, Any]],
    mode: str,
    intro_lead_s: float = 11.0,
    base_outro_s: float = 90.0,
    target_min_sec: float = 965.0,
    max_extra_gap: float = 4.8,
) -> tuple[list[dict[str, Any]], float, float]:
    """
    Pure-Python deterministic bedtime timeline planner.
    Guarantees every story x night (Nights 1, 2, and pure-Japanese Night 3, including 22-beat stories)
    naturally lands >= target_min_sec (>= 16.0 min, safely above the 900s CI sanctuary floor):
      1. Computes natural duration after Pass 1 + Pass 2 drift.
      2. If even max_extra_gap cannot reach target_min_sec, inserts an ultra-soft 0.78x whisper-drift
         replay of Acts 1-3 right before Act 4 (reusing existing voice audio, zero extra TTS).
      3. Gently tunes calm piano breathing pauses (<= max_extra_gap).
      4. Smoothly extends the Kyoto felt-piano & rain outro tail if still below target_min_sec.
    Returns (laid_out_blocks, total_sec, outro_tail_sec).
    """
    work = [dict(b) for b in blocks]

    def _layout(seq: list[dict[str, Any]], extra_gap: float = 0.0) -> float:
        t_ = intro_lead_s
        for bi_, blk_ in enumerate(seq):
            d_ = float(blk_["dur_sec"])
            blk_["start_sec"] = round(t_, 2)
            blk_["end_sec"] = round(t_ + d_, 2)
            if bi_ == len(seq) - 1:
                t_ += d_
            else:
                g_ = float(blk_["gap_after"]) + (extra_gap if blk_["kind"] != "zh" else 0.0)
                t_ += d_ + g_
        return t_

    outro_tail_s = float(base_outro_s)
    cur_t = _layout(work, 0.0)
    non_zh = max(1, sum(1 for b_ in work[:-1] if b_["kind"] != "zh"))
    max_with_gap = cur_t + non_zh * max_extra_gap + outro_tail_s

    # If a shorter 22-beat story or pure-Japanese Night 3 falls short even with gentle breathing gaps,
    # add an ultra-soft 0.78x pure-Japanese whisper drift of Acts 1-3 right before Act 4 lullaby.
    if max_with_gap < target_min_sec:
        act4_pos = next((i for i, b in enumerate(work) if int(b["act"]) >= 4), len(work))
        whisper_blocks: list[dict[str, Any]] = []
        for b in work[:act4_pos]:
            if b["kind"] == "ja":
                wb = {
                    "kind": "ja_repeat",
                    "idx": b["idx"],
                    "act": b["act"],
                    "text_ja": b["text_ja"],
                    "hint_zh": b["hint_zh"],
                    "dur_sec": b["dur_sec"],
                    "gap_after": 4.4 if mode == "pure" else 3.8,
                }
                if "arr" in b and b["arr"] is not None:
                    wb["arr"] = (b["arr"] * 0.78).astype(b["arr"].dtype)
                whisper_blocks.append(wb)
        if whisper_blocks:
            work = work[:act4_pos] + whisper_blocks + work[act4_pos:]
            cur_t = _layout(work, 0.0)

    if cur_t + outro_tail_s < target_min_sec:
        non_zh = max(1, sum(1 for b_ in work[:-1] if b_["kind"] != "zh"))
        extra = min(max_extra_gap, max(0.0, (target_min_sec + 15.0 - (cur_t + outro_tail_s)) / float(non_zh)))
        cur_t = _layout(work, extra)

    if cur_t + outro_tail_s < target_min_sec:
        outro_tail_s = round(max(outro_tail_s, target_min_sec + 10.0 - cur_t), 1)

    total_sec = round(cur_t + outro_tail_s, 2)
    return work, total_sec, outro_tail_s


def validate_sleep_episode(ep_meta: dict[str, Any], mp3_path: str) -> list[str]:
    """Self-validates a mastered bedtime story against Gate 33 invariants before committing to manifest."""
    errs: list[str] = []
    if not os.path.exists(mp3_path) or os.path.getsize(mp3_path) <= 2_000_000:
        errs.append(f"MP3 missing or too small: {mp3_path}")
    dur = float(ep_meta.get("duration_sec") or 0.0)
    if dur < 900.0:
        errs.append(f"duration_sec {dur:.1f}s < 900.0s")
    for field in ("title_zh", "subtitle_zh"):
        if "—" in str(ep_meta.get(field) or ""):
            errs.append(f"em-dash found in {field}")
    for sc in (ep_meta.get("timeline") or []):
        if "—" in str(sc.get("hint_zh") or ""):
            errs.append("em-dash found in timeline hint_zh")
            break
    return errs


async def build_story_episode(target_date: str, version_suffix: str = "") -> dict[str, Any]:
    import numpy as np
    cyc = cycle_info(target_date)
    story = EVERYDAY_STORIES[int(cyc["story_no"]) % len(EVERYDAY_STORIES)]
    mode = cyc["mode"]
    sr = 24000

    intro_lead_s = 11.0
    outro_tail_s = 90.0

    blocks: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix="sleep_beat_") as tmp:
        for idx, (act, cue_zh, ja_sents) in enumerate(story["beats"]):
            full_ja = "".join(ja_sents)
            is_lullaby = act >= 4

            # 1) Tiny 2-second Chinese whisper cue right before each Act 1-3 beat (Nights 1 & 2)
            if not is_lullaby and mode in ("beat_twice", "beat_once"):
                zf = os.path.join(tmp, f"zh_{idx:02d}.mp3")
                await _synth_mp3(cue_zh, ZH_VOICE, "-14%", "-3Hz", zf)
                zarr = _load_silk_pcm(zf, sr=sr, target_rms=0.072)
                blocks.append({
                    "kind": "zh",
                    "idx": idx,
                    "act": act,
                    "text_ja": "",
                    "hint_zh": cue_zh,
                    "arr": zarr,
                    "dur_sec": zarr.size / float(sr),
                    "gap_after": 0.95,
                })

            # 2) Slow, crystal-clear Japanese pass (sentence-by-sentence gentle breath)
            if is_lullaby:
                ja_rate = "-18%"
                sent_gap = 0.85
                rms_1 = 0.078
            elif mode == "beat_twice":
                ja_rate = "-16%"
                sent_gap = 0.55
                rms_1 = 0.092
            else:
                ja_rate = "-13%"
                sent_gap = 0.55
                rms_1 = 0.090

            sent_arrs: list[np.ndarray] = []
            for sj, sent in enumerate(ja_sents):
                jf = os.path.join(tmp, f"ja1_{idx:02d}_{sj}.mp3")
                await _synth_mp3(sent, JA_VOICE, ja_rate, "-4Hz", jf)
                sent_arrs.append(_load_silk_pcm(jf, sr=sr, target_rms=rms_1))
                if sj < len(ja_sents) - 1:
                    sent_arrs.append(np.zeros(int(round(sent_gap * sr)), dtype=np.float32))
            ja1_arr = np.concatenate(sent_arrs)

            repeat_now = (not is_lullaby) and (mode == "beat_twice")
            gap_after_1 = 1.45 if repeat_now else (6.5 if is_lullaby else (5.2 if mode == "pure" else 4.5))
            blocks.append({
                "kind": "ja",
                "idx": idx,
                "act": act,
                "text_ja": full_ja,
                "hint_zh": cue_zh,
                "arr": ja1_arr,
                "dur_sec": ja1_arr.size / float(sr),
                "gap_after": gap_after_1,
            })

            # 3) Night 1 only: immediate gentle smooth echo of the same Japanese beat
            if repeat_now:
                jf2 = os.path.join(tmp, f"ja2_{idx:02d}.mp3")
                await _synth_mp3(" ".join(ja_sents), JA_VOICE, "-10%", "-4Hz", jf2)
                ja2_arr = _load_silk_pcm(jf2, sr=sr, target_rms=0.084)
                blocks.append({
                    "kind": "ja_repeat",
                    "idx": idx,
                    "act": act,
                    "text_ja": full_ja,
                    "hint_zh": cue_zh,
                    "arr": ja2_arr,
                    "dur_sec": ja2_arr.size / float(sr),
                    "gap_after": 4.2,
                })

        # Pure-Japanese sleepy drift pass (Acts 1-3 replayed softly with zero Chinese right before Act 4!)
        # After hearing each beat mapped 1-to-1, hearing the whole warm story once more in pure soft
        # Japanese gives effortless pure-Japanese comprehension while naturally hitting ~16-18 minutes.
        drift_bridge_zh = "接下来，闭上眼睛，安静地把刚才的故事用纯日语再听一遍，慢慢睡吧。"
        if mode in ("beat_twice", "beat_once"):
            bf = os.path.join(tmp, "zh_drift_bridge.mp3")
            await _synth_mp3(drift_bridge_zh, ZH_VOICE, "-16%", "-3Hz", bf)
            barr = _load_silk_pcm(bf, sr=sr, target_rms=0.068)
            # Insert bridge + pure Japanese drift right before Act 4 lullaby
            act4_pos = next((i for i, b in enumerate(blocks) if b["act"] >= 4), len(blocks))
            drift_blocks: list[dict[str, Any]] = [{
                "kind": "zh",
                "idx": 900,
                "act": 3,
                "text_ja": "",
                "hint_zh": drift_bridge_zh,
                "arr": barr,
                "dur_sec": barr.size / float(sr),
                "gap_after": 2.4,
            }]
            for b in blocks[:act4_pos]:
                if b["kind"] == "ja":
                    # Gentle softer pure-Japanese drift echo of each everyday beat
                    drift_blocks.append({
                        "kind": "ja_repeat",
                        "idx": b["idx"],
                        "act": b["act"],
                        "text_ja": b["text_ja"],
                        "hint_zh": b["hint_zh"],
                        "arr": (b["arr"] * 0.88).astype(np.float32),
                        "dur_sec": b["dur_sec"],
                        "gap_after": 3.4,
                    })
            blocks = blocks[:act4_pos] + drift_blocks + blocks[act4_pos:]
        else:
            # Night 3 (pure Japanese): replay Acts 1-3 once more even softer to carry calmly into sleep
            act4_pos = next((i for i, b in enumerate(blocks) if b["act"] >= 4), len(blocks))
            drift_blocks = []
            for b in blocks[:act4_pos]:
                if b["kind"] == "ja":
                    drift_blocks.append({
                        "kind": "ja_repeat",
                        "idx": b["idx"],
                        "act": b["act"],
                        "text_ja": b["text_ja"],
                        "hint_zh": b["hint_zh"],
                        "arr": (b["arr"] * 0.88).astype(np.float32),
                        "dur_sec": b["dur_sec"],
                        "gap_after": 4.2,
                    })
            blocks = blocks[:act4_pos] + drift_blocks + blocks[act4_pos:]

        # Deterministic timeline planner: guarantees >= 16.0 min across ALL stories & ALL 3 nights
        blocks, total_sec, outro_tail_s = plan_sleep_timeline(
            blocks,
            mode=mode,
            intro_lead_s=intro_lead_s,
            base_outro_s=outro_tail_s,
            target_min_sec=965.0,
        )

        stem = np.zeros(int(round(total_sec * sr)), dtype=np.float32)
        timeline: list[dict[str, Any]] = []
        for blk in blocks:
            s0 = int(round(blk["start_sec"] * sr))
            a = blk["arr"]
            s1 = min(stem.size, s0 + a.size)
            stem[s0:s1] = a[: s1 - s0]
            ent: dict[str, Any] = {
                "idx": blk["idx"],
                "act": blk["act"],
                "start_sec": blk["start_sec"],
                "end_sec": blk["end_sec"],
                "text_ja": blk["text_ja"],
                "hint_zh": blk["hint_zh"],
            }
            if blk["kind"] != "ja":
                ent["kind"] = blk["kind"]
            timeline.append(ent)

        stem_wav = os.path.join(tmp, f"stem_{target_date}.wav")
        with wave.open(stem_wav, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes((np.clip(stem, -0.98, 0.98) * 32767.0).astype(np.int16).tobytes())

        os.makedirs(SLEEP_DIR, exist_ok=True)
        fname = f"sleep_{target_date}{version_suffix}.mp3"
        out_mp3 = os.path.join(SLEEP_DIR, fname)

        # Transactional snapshot so a failed or short sleep build NEVER corrupts audio/sleep/manifest.json
        prev_manifest_bytes = open(ss.MANIFEST_PATH, "rb").read() if os.path.exists(ss.MANIFEST_PATH) else None
        prev_mp3_existed = os.path.exists(out_mp3)

        zh_sec = sum(b["end_sec"] - b["start_sec"] for b in blocks if b["kind"] == "zh")
        meta = {
            "date": target_date,
            "slug": story["slug"],
            "story_id": f"{story['slug']}_{cyc['story_date']}",
            "night": cyc["night"],
            "night_mode": mode,
            "night_label": cyc["label_zh"],
            "night_about": cyc["about_zh"],
            "title_ja": story["title_ja"],
            "title_zh": story["title_zh"],
            "subtitle_zh": story["subtitle_zh"],
            "ambience": story["ambience"],
            "outro_tail_sec": round(outro_tail_s, 1),
            "voice": "Nanami+Xiaoxiao(silk)",
            "voice_engine": "edge-silk/Nanami+Xiaoxiao",
            "acts": story["acts"],
            "timeline": timeline,
            "zh_share_pct": round(100.0 * zh_sec / max(1.0, total_sec), 1),
        }
        try:
            ep_meta = ss.master_bedtime_episode(stem_wav, meta, out_mp3, bitrate="80k")
            val_errs = validate_sleep_episode(ep_meta, out_mp3)
            if val_errs:
                raise RuntimeError(f"Bedtime episode failed self-validation: {'; '.join(val_errs)}")
            ss.save_episode_to_manifest(ep_meta)
        except Exception:
            if prev_manifest_bytes is not None:
                open(ss.MANIFEST_PATH, "wb").write(prev_manifest_bytes)
            if not prev_mp3_existed and os.path.exists(out_mp3):
                try:
                    os.remove(out_mp3)
                except OSError:
                    pass
            raise

        print(
            f"[sleep-builder] Built {target_date} ({cyc['label_zh']}): {story['title_ja']} "
            f"| {ep_meta['duration_sec']/60:.1f} min | outro={outro_tail_s:.0f}s | ZH={meta['zh_share_pct']}% | {fname}",
            flush=True,
        )
        return ep_meta


def main() -> int:
    parser = argparse.ArgumentParser(description="Kyoto Everyday Beat-by-Beat Bedtime Story Builder")
    parser.add_argument("--date", default="", help="Target YYYY-MM-DD (default today PT)")
    parser.add_argument("--ensure-today", action="store_true", help="Build today's bedtime story if not yet built with beat-by-beat engine")
    parser.add_argument("--force", action="store_true", help="Force rebuild even if today's episode exists")
    parser.add_argument("--suffix", default="", help="Optional filename suffix (e.g. _v2 for cache busting)")
    parser.add_argument("--soft-fail", action="store_true", help="Roll back & exit 0 on error so optional bedtime story never blocks core N3 study release")
    args = parser.parse_args()

    target_date = (args.date or "").strip()[:10] or datetime.datetime.now(PT_TZ).date().isoformat()
    if args.ensure_today and not args.force:
        mf = ss.load_manifest()
        existing = next((e for e in (mf.get("episodes") or []) if str(e.get("date") or "")[:10] == target_date), None)
        if (
            existing
            and str(existing.get("voice_engine") or "").startswith("edge-silk/")
            and float(existing.get("duration_sec") or 0.0) >= 900.0
        ):
            print(f"[sleep-builder] {target_date} already built ({existing.get('title_ja')}, {existing.get('duration_sec')}s); skipping.", flush=True)
            return 0

    try:
        coro = build_story_episode(target_date, version_suffix=args.suffix)
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            asyncio.run(coro)
        else:
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
                pool.submit(asyncio.run, coro).result()
    except Exception as e:
        print(f"[sleep-builder] WARNING: bedtime story build failed ({e}); previous sleep archive preserved.", flush=True)
        if args.soft_fail:
            return 0
        raise
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
