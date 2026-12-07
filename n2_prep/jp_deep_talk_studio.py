#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
JLPT N2 Native-Speed All-Japanese Deep Talk Studio ("纯日深聊").

Built directly from post-N3 listening diagnosis (2026-12-06):
  - 100% pure Japanese native-speed adult dialogue (zero Mandarin interruptions!)
  - Two Tokyo native voices (Keita + Nanami) in subtle stereo round-table panning
  - High-density non-tourist topics (Japanese retail/economy, regional rail, AI & workplace)
    naturally weaving active N2 grammar and high-trap Kanji reading words into authentic speech.
  - Per-turn exact timestamps so the Kawase Hasui player stays blind-ear by default,
    with a single tap on the quiet veil revealing the exact live Japanese sentence + tap-to-lookup!
  - Content quality & density are the ONLY hard constraints (durations are soft).

100% Zero-PII public study module. Zero em dashes.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import os
import subprocess
import tempfile
from typing import Any

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT_DIR, "audio", "jpdeep")
MANIFEST_PATH = os.path.join(OUT_DIR, "jpdeep_manifest.json")

VOICES = {
    "K": ("ja-JP-KeitaNeural", "+0%", "-2Hz"),
    "N": ("ja-JP-NanamiNeural", "+1%", "+1Hz"),
}


JP_DEEP_EPISODES: list[dict[str, Any]] = [
    {
        "id": "jpdeep_ep01",
        "day": 1,
        "date": "2026-12-06",
        "title_ja": "日本のスーパーとコンビニ：変革の岐路",
        "title_zh": "日本超市与便利店的转型十字路口",
        "subtitle_zh": "全日语正常语速对谈 · 商业史与日常消费观察",
        "cover_img": "./img/ch_0.jpg",
        "focus_words": ["不採算", "撤退", "傾向", "懸念", "維持", "徹底", "普及", "見直す", "割り切る"],
        "focus_grammar": ["〜ざるを得ない", "〜わけにはいかない"],
        "acts": [
            {"act": 1, "name_ja": "総合スーパーの苦戦", "name_zh": "综合超市的困局"},
            {"act": 2, "name_ja": "コンビニと人手不足", "name_zh": "便利店与人手之墙"},
            {"act": 3, "name_ja": "価格の先の生き残り", "name_zh": "价格战之外的活路"},
        ],
        "turns": [
            # Act 1
            (1, "N", "こんばんは。今夜は、私たちの暮らしに一番身近な日本のスーパーとコンビニが、今どんな岐路に立っているのか、じっくり話してみたいと思います。", "晚上好。今晚想深入聊聊离我们生活最近的日本超市和便利店，如今正站在怎样的十字路口。"),
            (1, "K", "よろしくお願いします。最近ニュースを見ていると、昔から駅前にあった大型の総合スーパーが閉店するという話題が本当に増えましたよね。", "请多关照。最近看新闻，过去一直守在车站前的老牌大型综合超市关店的消息真的越来越多了。"),
            (1, "N", "ええ。衣料品から日用品、食品まで何でもそろう総合スーパーは、高度成長期から平成の前半まで日本の街の象徴でした。", "是的。从服装日用品到食品一应俱全的综合超市，从高速增长期到平成前半一直是日本街头的象征。"),
            (1, "K", "ところが今は、服はユニクロのような専門店で買い、日用品はドラッグストアやネット通販で買うという傾向が完全に定着しました。", "但如今买衣服去优衣库这类专门店，买日用品去药妆店或网购的趋势已经彻底定型。"),
            (1, "N", "しかも食料品売り場だけは毎日お客さんが来ても、二階や三階の衣料品フロアはガラガラという店舗が少なくないんですよね。", "而且不少门店只有食品区每天有客流，二三楼的服装卖场却空空荡荡。"),
            (1, "K", "そうなると建物全体の維持費や光熱費が重くのしかかります。大手であっても赤字が続く不採算店舗は、思い切って閉めざるを得ない状況になっているんです。", "那样整栋楼的维护和水电成本就压得喘不过气。哪怕是大企业，对持续亏损的不赚钱门店也不得不果断关闭。"),
            (1, "N", "特に地方の駅前だと、そのスーパーが撤退した瞬間、近くのお年寄りが日々の買い物に困るという問題も起きていますよね。", "尤其在地方车站前，那家超市一撤退，附近老人立刻面临日常买菜难题。"),
            (1, "K", "まさにそこが難しいところです。企業の採算だけで割り切るわけにはいかない、かといって赤字を放置すれば会社全体が傾いてしまう。", "痛点就在这里。不能纯粹只按商业盈亏一刀切，可放任亏损不管整个公司又会撑不住。"),
            (1, "N", "経営陣としては、これまでの成功体験を根本から見直す時期に来ていると言えそうですね。", "对经营层来说，确实到了必须从根本重新审视过往成功经验的时刻。"),
            (1, "K", "ええ。面白いのは、国内で苦戦している同じ会社が、海外では別のやり方で大成功していたりすることです。現地の食卓に合わせて売り場を徹底的に作り変えた店ほど、長く愛されています。", "是的。有意思的是，在国内苦战的同一家公司，在海外换了打法反而大获成功。越是贴合当地餐桌彻底改造卖场的店，越能长久被喜爱。"),
            # Act 2
            (2, "N", "一方で、街角のコンビニはどうでしょう。日本のコンビニは世界でも類を見ないほど進化していますよね。", "另一边，街角的便利店怎么样呢？日本便利店进化到了举世罕见的程度。"),
            (2, "K", "そうですね。おいしいコーヒーから季節ごとのスイーツ、公共料金の支払いまで、生活インフラそのものです。ただ、その完璧さを維持する裏側では、深刻な人手不足への懸念がずっとくすぶっています。", "没错。从现磨咖啡、季节甜点到代缴水电费，简直就是生活基础设施。但维持这份完美的背后，严重人手不足的担忧一直挥之不去。"),
            (2, "N", "以前と比べると、深夜に時短営業を選んだり、セルフレジを導入したりする店舗も一気に普及しましたよね。", "比起从前，选择深夜缩短营业时间或引入自助收银的门店也迅速普及开了。"),
            (2, "K", "はい。以前は二十四時間いつでも開いているのが当たり前だと思われていましたが、人口減少のスピードを考えると、同じ仕組みをずっと続けるわけにはいかないんです。", "是的。以前大家理所当然觉得就该二十四小时营业，但按如今人口减少的速度，绝不可能一直沿用旧机制。"),
            (2, "N", "それに物価の上昇も大きいですよね。お弁当やおにぎりの値段が少しずつ上がって、以前ほど気軽に毎日買えなくなったという声もよく聞きます。", "加上物价上涨影响也很大。便当和饭团价格一点点涨上去，常听人说没法像以前那样天天随手买了。"),
            (2, "K", "コンビニ側も、ただ値上げするだけではお客さんがドラッグストアの安い食品に流れてしまいます。だからこそ、多少高くてもこれだけは食べたいと思わせる独自商品の開発に必死なんです。", "便利店也明白，光涨价客流就会跑去药妆店买便宜食品。正因如此，他们拼命研发哪怕贵一点也让人非吃不可的独家商品。"),
            (2, "N", "確かに、専門店のシェフと組んだカレーや、焼きたてパンを店内で並べる工夫など、年々レベルが上がっていますね。", "确实，跟名店厨师联名的咖喱、在店里现烤上架的面包等等，水准一年比一年高。"),
            (2, "K", "しかも最近は、物流のドライバー不足も重なっています。一日に三回届けていた配送を二回に減らすなど、目に見えない裏側の仕組みまで総点検せざるを得ない段階に入っています。", "而且最近还叠加了物流司机短缺。比如把一天三次配送减到两次，已经到了连看不见的后台机制都不得不全面检修的阶段。"),
            # Act 3
            (3, "N", "ここまで聞いてくると、単に安さを競うだけの時代はもう終わりつつあるようですね。", "听到这里，单纯靠低价血拼的时代似乎真的正在落幕。"),
            (3, "K", "そう思います。ネット通販に品ぞろえで勝つのは難しいし、ディスカウントストアに安さだけで勝つのも簡単ではありません。", "我也是这么想的。比品类拼不过网购，单比低价也赢不了折扣店。"),
            (3, "N", "では、これからの実店舗にはどんな強みが求められるんでしょう。", "那么今后的实体店需要具备怎样的强项呢？"),
            (3, "K", "一つは「選びやすさ」と「信頼」ですね。何万点もの商品から自分で探すのは意外と疲れます。この店が選んだものなら間違いない、と思わせる編集力が価値になります。", "第一是好选和信任感。从几万件商品里自己挑其实挺累的，让人觉得这家店挑的东西准没错的选品编辑力会很有价值。"),
            (3, "N", "なるほど。もう一つは何でしょう。", "原来如此。那第二点呢？"),
            (3, "K", "「近所の居場所」としての役割です。買い物のついでに少し立ち話ができたり、季節の食材を見て旬を感じられたりする体験は、スマホの画面だけではなかなか代わりがききません。", "作为街坊日常去处的角色。买菜顺便聊两句、看当季食材感受时令变化的体验，单靠手机屏幕很难替代。"),
            (3, "N", "確かに。効率だけを追い求めると味気なくなりますし、かといって採算を無視して理想ばかり語るわけにはいかない。そのバランスをどう取るかが腕の見せどころですね。", "确实。只追效率会变得索然无味，可也不能无视盈亏空谈理想。怎么拿捏这个平衡正是见真章的地方。"),
            (3, "K", "ええ。次にスーパーやコンビニへ立ち寄ったとき、棚の並べ方や新商品の値札を少し眺めてみると、日本経済のリアルな今が見えてきて面白いですよ。", "嗯。下次走进超市或便利店时，稍微留意一下货架摆法和新品价签，就能看到日本经济最真实的当下，其实挺有意思的。"),
            (3, "N", "今夜も興味深い視点をありがとうございました。また次回お会いしましょう。", "今晚也谢谢你带来很有意思的视角，我们下期再见。"),
            (3, "K", "ありがとうございました。", "谢谢。"),
        ],
    },
    {
        "id": "jpdeep_ep02",
        "day": 2,
        "date": "2026-12-07",
        "title_ja": "地方鉄道はなぜ値上げせずに生き残れたのか",
        "title_zh": "日本地方铁道如何不靠涨价绝地求生",
        "subtitle_zh": "全日语正常语速对谈 · 地方经济与交通经营",
        "cover_img": "./img/ch_1.jpg",
        "focus_words": ["維持", "見送る", "撤退", "模索", "工夫", "世間", "愛着", "立て直す"],
        "focus_grammar": ["〜に伴って", "〜をめぐって"],
        "acts": [
            {"act": 1, "name_ja": "赤字路線の現実", "name_zh": "亏损线路的现实"},
            {"act": 2, "name_ja": "運賃を上げない選択", "name_zh": "不涨价的逆向选择"},
            {"act": 3, "name_ja": "観光と暮らしの両立", "name_zh": "观光与民生的平衡"},
        ],
        "turns": [
            (1, "N", "こんばんは。今回は、全国の地方鉄道が人口減少とどう向き合っているのか、実際の経営の工夫をたどってみます。", "晚上好。这期聊聊日本各地的地方铁道如何直面人口减少，梳理他们真实的经营巧思。"),
            (1, "K", "少子高齢化に伴って、地方の鉄道路線の多くが厳しい赤字を抱えています。バスへ転換するか鉄道を残すかをめぐって、各地で激しい議論が続いていますよね。", "伴随着少子老龄化，许多地方铁道深陷亏损。围绕改开公交还是保留铁道，各地争论非常激烈。"),
            (1, "N", "一度廃線になると、二度と線路は戻ってきませんから、地元の反発も強いですよね。", "一旦废线铁轨就再也回不来了，所以当地反对声也很强烈。"),
            (1, "K", "ええ。でも車両の更新や線路の保守には莫大な費用がかかります。公的な支援なしでは維持できない路線がほとんどなのが現実です。", "是的。但换新车和维护铁轨开销巨大，没有公共补贴几乎没法维持，这就是现实。"),
            (2, "N", "そんな中、あえて運賃の値上げを見送って黒字へ立て直した会社があると聞きました。", "在这样的环境下，听说有公司偏偏暂缓涨票价，反而扭亏为盈了。"),
            (2, "K", "はい。沿線の利用者は通学する高校生と病院へ通うお年寄りが中心なんです。運賃を上げれば家族が車で送るようになり、かえってお客さんを失うという判断でした。", "是的。沿线乘客主要是上学的高中生和去医院的老人。他们判断一涨价家人就会开车接送，反而把客源逼走。"),
            (2, "N", "目先の増収より、日常の足として愛着を持ち続けてもらう方を優先したんですね。", "比起眼前多收一点钱，他们把保持居民日常代步的感情粘性放在了第一位。"),
            (2, "K", "その代わり、週末に地元の食材を使った食堂車を走らせたり、無人駅を改装してカフェや特産品の直売所にしたりして、外から訪れる人にしっかりお金を使ってもらう仕組みを模索しました。", "作为替代，他们摸索出周末开当地食材餐车、把无人小站改成咖啡馆和特产直销店的办法，让外地游客实实在在消费。"),
            (3, "N", "つまり、地元の生活運賃は安く守りながら、観光で収益を補う二階建ての構造ですね。", "也就是说，一边守住本地低廉的民生票价，一边靠观光补足收益的双层结构。"),
            (3, "K", "その通りです。ただ、派手な企画を一度打つだけでは続きません。沿線の農家や商店街と地道に手を組み、地域の物語を丁寧に伝え続けた路線ほど、結果的に強いブランドを築いています。", "正是如此。但只搞一次热闹活动是长久不了的。越是踏实联动沿线农户和商店街、用心讲好本地故事的线路，越能打磨出真正有生命力的品牌。"),
            (3, "N", "鉄道を守ることは、その街の風景と暮らしを守ることそのものなんですね。ありがとうございました。", "守护一条铁道，本质上就是在守护那座小城的风景与生活本身。非常感谢。"),
            (3, "K", "ありがとうございました。", "谢谢。"),
        ],
    },
    {
        "id": "jpdeep_ep03",
        "day": 3,
        "date": "2026-12-08",
        "title_ja": "日本の職場とAI：本音と建前はどう変わるか",
        "title_zh": "日本职场与 AI：真心话和场面话会怎么变",
        "subtitle_zh": "全日语正常语速对谈 · 科技冲击与组织文化",
        "cover_img": "./img/ch_2.jpg",
        "focus_words": ["本音", "建前", "検討", "把握", "普及", "妥協", "受け入れる", "見直す"],
        "focus_grammar": ["〜つつある", "〜一方で"],
        "acts": [
            {"act": 1, "name_ja": "会議と根回しの文化", "name_zh": "会议与提前打招呼的文化"},
            {"act": 2, "name_ja": "AIが変える意思決定", "name_zh": "AI 正在改变决策方式"},
            {"act": 3, "name_ja": "残るもの・変わるもの", "name_zh": "留下的与改变的"},
        ],
        "turns": [
            (1, "N", "こんばんは。今日は、生成AIの急速な普及が、日本の伝統的な職場文化をどう変えつつあるのか考えてみます。", "晚上好。今天聊聊生成式 AI 的迅速普及正在如何改变日本传统的职场文化。"),
            (1, "K", "日本の職場といえば、長い会議や資料作り、そして「前向きに検討します」に代表される遠回しな表現がよく語られますよね。", "说起日本职场，大家常提到漫长的会议、做不完的资料，还有以「积极研究一下」为代表的委婉说法。"),
            (1, "N", "いわゆる本音と建前の使い分けですね。場の空気を壊さないための知恵でもある一方で、決断が遅れる原因にもなってきました。", "也就是所谓真心话和场面话的切换。既是不破坏现场气氛的智慧，另一方面也常导致决策拖延。"),
            (2, "K", "ところが今、AIが会議の要点を瞬時に整理し、数字の根拠や反対意見まで遠慮なく並べてくれるようになりました。", "但现在 AI 能瞬间整理会议重点，连数据依据和反面意见都毫不客气地摆出来。"),
            (2, "N", "人間が直接言うと角が立つ指摘でも、AIの分析結果として画面に出れば、案外すんなり受け入れられるという現象が起きているそうですね。", "据说就算是人直接说会显得刺耳的指正，作为 AI 分析结果摆在屏幕上，大家反倒意外地容易接受。"),
            (2, "K", "そうなんです。会議の最初にAIの試算を共有することで、全員が状況を正確に把握した状態から議論を始められる。結果的に、無駄な探り合いが減って本音が出やすくなったという声もあります。", "没错。开会一开始就共享 AI 测算，所有人都在准确摸清现状的前提下讨论，反而减少了无谓试探，大家更容易说真心话。"),
            (3, "N", "ただ、最終的な責任を取るのはやはり人間ですから、全部をAI任せにして妥協するわけにはいきませんよね。", "不过最终拍板担责的终究还是人，所以也不可能全丢给 AI 了事。"),
            (3, "K", "ええ。資料を整える作業をAIに譲り、その分、人と人が顔を見て信頼を築く時間に振り向けられる組織ほど、これからの時代にしなやかに強くなっていくと思います。", "是的。越是能把整理文档交给 AI、把省下的时间拿来面对面建立人与人信任的团队，在接下来的时代越会更有韧性。"),
            (3, "N", "道具が変わっても、仕事の本質は人との信頼ですね。今夜もありがとうございました。", "哪怕工具变了，工作的本质依然是人与人的信任。今晚也感谢收听。"),
            (3, "K", "ありがとうございました。", "谢谢。"),
        ],
    },
]


async def _synth_turn(voice: str, rate: str, pitch: str, text: str, out_mp3: str) -> None:
    import edge_tts

    comm = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch)
    await comm.save(out_mp3)


def _probe_duration(path: str) -> float:
    out = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            path,
        ],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    return float(out or 0.0)


async def build_episode(ep: dict[str, Any], force: bool = False) -> dict[str, Any]:
    os.makedirs(OUT_DIR, exist_ok=True)
    ep_id = ep["id"]
    out_mp3 = os.path.join(OUT_DIR, f"{ep_id}.mp3")
    sig_src = json.dumps({"v": 1, "turns": ep["turns"]}, ensure_ascii=False)
    sig = hashlib.sha256(sig_src.encode("utf-8")).hexdigest()[:12]

    existing = {}
    if os.path.exists(MANIFEST_PATH):
        try:
            existing = json.load(open(MANIFEST_PATH, encoding="utf-8"))
        except Exception:
            existing = {}

    prev_ep = existing.get(ep_id)
    if (not force) and prev_ep and prev_ep.get("sig") == sig and os.path.exists(out_mp3):
        return prev_ep

    with tempfile.TemporaryDirectory(prefix=f"{ep_id}_") as td:
        wav_parts: list[str] = []
        timeline: list[dict[str, Any]] = []
        cur_sec = 0.0

        # Synthesize turns concurrently in small batches for speed & rate-limit politeness
        sem = asyncio.Semaphore(4)
        raw_mp3s: list[str] = []

        async def _worker(idx: int, spk: str, ja_txt: str) -> str:
            v, rate, pitch = VOICES.get(spk, VOICES["K"])
            p = os.path.join(td, f"t_{idx:03d}.mp3")
            async with sem:
                for attempt in range(3):
                    try:
                        await _synth_turn(v, rate, pitch, ja_txt, p)
                        break
                    except Exception:
                        if attempt == 2:
                            raise
                        await asyncio.sleep(0.8 * (attempt + 1))
            return p

        tasks = [
            _worker(i, spk, ja_txt)
            for i, (_act, spk, ja_txt, _zh_txt) in enumerate(ep["turns"])
        ]
        raw_mp3s = await asyncio.gather(*tasks)

        prev_act = 1
        for i, ((act_num, spk, ja_txt, zh_txt), raw_p) in enumerate(zip(ep["turns"], raw_mp3s)):
            if i > 0:
                gap = 0.72 if act_num != prev_act else 0.24
                sil_p = os.path.join(td, f"sil_{i:03d}.wav")
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-v", "error",
                        "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                        "-t", f"{gap:.3f}", sil_p,
                    ],
                    check=True,
                )
                wav_parts.append(sil_p)
                cur_sec += gap

            # Subtle studio stereo pan (K slightly left -14%, N slightly right +14%)
            pan = "stereo|c0=0.80*c0|c1=0.62*c0" if spk == "K" else "stereo|c0=0.62*c0|c1=0.80*c0"
            turn_wav = os.path.join(td, f"t_{i:03d}.wav")
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-i", raw_p,
                    "-af", f"highpass=f=75,aresample=48000,pan={pan},alimiter=limit=0.92",
                    "-ar", "48000", "-ac", "2", turn_wav,
                ],
                check=True,
            )
            dur = _probe_duration(turn_wav)
            timeline.append({
                "act": act_num,
                "spk": spk,
                "start_sec": round(cur_sec, 2),
                "end_sec": round(cur_sec + dur, 2),
                "text_ja": ja_txt,
                "hint_zh": zh_txt,
            })
            wav_parts.append(turn_wav)
            cur_sec += dur
            prev_act = act_num

        list_txt = os.path.join(td, "concat.txt")
        with open(list_txt, "w", encoding="utf-8") as f:
            for wp in wav_parts:
                f.write(f"file '{wp}'\n")

        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-f", "concat", "-safe", "0", "-i", list_txt,
                "-af", "loudnorm=I=-16:TP=-1.5:LRA=9",
                "-c:a", "libmp3lame", "-b:a", "128k", "-ar", "48000", "-ac", "2",
                out_mp3,
            ],
            check=True,
        )

    final_dur = round(_probe_duration(out_mp3), 1)
    rec = {
        "id": ep_id,
        "day": ep["day"],
        "date": ep["date"],
        "sig": sig,
        "title_ja": ep["title_ja"],
        "title_zh": ep["title_zh"],
        "subtitle_zh": ep["subtitle_zh"],
        "cover_img": ep["cover_img"],
        "focus_words": ep["focus_words"],
        "focus_grammar": ep["focus_grammar"],
        "acts": ep["acts"],
        "duration_sec": final_dur,
        "audio_url": f"./audio/jpdeep/{ep_id}.mp3",
        "timeline": timeline,
    }
    existing[ep_id] = rec
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(existing, f, ensure_ascii=False, indent=2)
    print(f"[jpdeep] Built {ep_id}: {final_dur:.1f}s ({len(timeline)} native turns) -> {out_mp3}")
    return rec


async def build_all_jp_deep_episodes(max_eps: int = 3, force: bool = False) -> list[dict[str, Any]]:
    results = []
    for ep in JP_DEEP_EPISODES[:max_eps]:
        results.append(await build_episode(ep, force=force))
    return results


def load_jp_deep_episodes() -> list[dict[str, Any]]:
    if not os.path.exists(MANIFEST_PATH):
        return []
    try:
        data = json.load(open(MANIFEST_PATH, encoding="utf-8"))
        eps = [v for v in data.values() if isinstance(v, dict) and v.get("id")]
        eps.sort(key=lambda x: int(x.get("day") or 99))
        return eps
    except Exception:
        return []


if __name__ == "__main__":
    asyncio.run(build_all_jp_deep_episodes(max_eps=3, force=False))
