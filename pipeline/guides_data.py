"""原創數據分析攻略：全部數字由本站已收錄優惠資料庫即時計算。

呢個模組唔引入 build_pages（避免循環匯入），由 build_pages 傳入格式化 helper。
所有價格均為收錄當時嘅公開資料，內文一律註明「以商戶官方公佈為準」。
"""

from __future__ import annotations

from collections import Counter
import statistics

GUIDES_DATA_SLUGS = {
    "hk-deal-window-audit",
    "hk-bogo-headcount-math",
    "hk-dining-price-bands",
}


def render(slug: str, deals: list[dict], meta: dict, h: dict) -> tuple[str, str]:
    builders = {
        "hk-deal-window-audit": guide_deal_window,
        "hk-bogo-headcount-math": guide_bogo_headcount,
        "hk-dining-price-bands": guide_dining_price_bands,
    }
    return builders[slug](deals, meta, h)


def _live(deals: list[dict]) -> list[dict]:
    return [d for d in deals if d.get("status") != "expired"]


def _pct(n: int, total: int) -> str:
    return f"{round(n * 100 / total)}%" if total else "0%"


def _deal_row(d: dict, h: dict, label: str = "") -> str:
    esc, hk_num, ends_text = h["esc"], h["hk_num"], h["ends_text"]
    ph = h["per_head"](d)
    price = hk_num(ph) if ph else "見詳情"
    return (
        f'<tr><td><a href="/deals/{esc(d["id"])}/">{esc(str(d.get("title") or d["id"])[:46])}</a></td>'
        f"<td>{esc(label or price)}</td><td>{esc(ends_text(d))}</td></tr>"
    )


def guide_deal_window(deals: list[dict], meta: dict, h: dict) -> tuple[str, str]:
    """用本站全庫計出快閃優惠嘅開賣／截止／使用期規律。"""
    esc = h["esc"]
    n = len(deals)
    live = _live(deals)
    ending = [d for d in deals if d.get("status") == "ending"]
    active = [d for d in deals if d.get("status") == "active"]
    months = Counter(
        str(d.get("endsAt") or "")[:7]
        for d in deals
        if str(d.get("endsAt") or "")[:7]
    )
    spans = []
    for d in deals:
        pub = h["published_date"](d)
        end = h["parse_dt"](d.get("endsAt"))
        if pub and end:
            from datetime import datetime, timedelta, timezone

            p = datetime.strptime(pub, "%Y-%m-%d").replace(
                tzinfo=timezone(timedelta(hours=8))
            )
            if end >= p:
                spans.append((end - p).days)
    median_span = round(statistics.median(spans)) if spans else None
    usage_mentions = sum(
        1 for d in deals
        if any(k in " ".join(str(x) for x in (d.get("highlights") or []))
               for k in ("使用", "適用", "用餐日期", "入住"))
    )
    month_rows = "".join(
        f"<tr><td>{esc(m)}</td><td>{c}</td><td>{_pct(c, n)}</td></tr>"
        for m, c in sorted(months.items())[-8:]
    ) or "<tr><td colspan='3'>暫無期限資料。</td></tr>"
    live_rows = "".join(
        _deal_row(d, h) for d in sorted(live, key=lambda x: str(x.get("endsAt") or ""))[:6]
    ) or "<tr><td colspan='3'>現時未有進行中個案。</td></tr>"

    span_sentence = (
        f"有 {len(spans)} 筆同時查得到上架日同截止日，由上架到預訂截止嘅中位數係 <b>{median_span} 日</b>。"
        if median_span is not None else
        "部分舊個案冇保留上架日，因此唔計入工期中位數。"
    )
    body = (
        f"<p>呢一頁唔係講邊間抵，係講<b>時間</b>。本站至今收錄 {n} 筆香港出發機票與餐飲優惠，"
        f"當中 {len(live)} 筆仍在進行中（{len(ending)} 筆 3 日內結束、{len(active)} 筆尚有一段時間），"
        f"其餘 {n - len(live)} 筆已結束並轉為紀錄頁。把呢啲截止日排出來，會見到一個好實際嘅規律："
        "大部分「抵」都唔係長期存在，而係一個得幾日嘅閘口。</p>"
        "<h2>一、截止日集中喺邊個月</h2>"
        "<p>下面按預訂／優惠截止日分月統計。節日前後同月初月末特別密，"
        "因為平台多數揀呢啲時間開新一輪快閃。</p>"
        "<table><thead><tr><th>截止月份</th><th>筆數</th><th>佔全庫</th></tr></thead>"
        f"<tbody>{month_rows}</tbody></table>"
        "<h2>二、由上架到截止，得幾多日</h2>"
        f"<p>{span_sentence}呢個數字唔代表使用期短，只係代表<b>落單窗口</b>短："
        "唔少方案係「幾日內開搶、預訂至月底，但使用期可以延到一兩個月後」。"
        "錯過開搶日，就算使用期仲有成個月都買唔到。</p>"
        "<h2>三、預訂期唔係使用期</h2>"
        f"<p>全庫有 {usage_mentions} 筆喺條款同時列明使用／適用日期（佔 {_pct(usage_mentions, n)}）。"
        "睇優惠最常犯嘅錯，係見到「有效期至 X 月 X 日」就當自己隨時可以去食——"
        "其實有啲係「X 月前要買、但指定日子先至用得」，亦有啲係「買到但只限平日午市」。"
        "落單前要分開兩行睇：<b>幾時前要買</b>、<b>幾時可以去用</b>。</p>"
        "<h2>四、三個唔使盲撳嘅習慣</h2>"
        "<ul>"
        "<li><b>先睇「預訂至」，再睇「使用至」</b>：兩者差幾日可能就決定你要唔要今日決定。</li>"
        "<li><b>開搶日設鬧鐘，唔好等收工先睇</b>：限量名額通常喺開賣頭幾個鐘走一大截，"
        "而「售完即止」唔會出第二個公告。</li>"
        "<li><b>已結束頁唔好刪書籤</b>：本站保留失效頁並標明到期日，用嚟對照同一間餐廳隔幾耐再放平，"
        "比每次由頭搜尋更快。</li>"
        "</ul>"
        "<h2>現時最接近截止嘅個案</h2>"
        "<table><thead><tr><th>優惠</th><th>折算價</th><th>期限</th></tr></thead>"
        f"<tbody>{live_rows}</tbody></table>"
        '<div class="callout"><strong>一句講完</strong>'
        "平與唔平係第二件事，首先要確認自己仲趕得切落單、同埋趕得切去用。"
        "以上數字只反映本站收錄紀錄，所有價格、名額與期限以商戶官方公佈為準。</div>"
    )
    return body, ""


def guide_bogo_headcount(deals: list[dict], meta: dict, h: dict) -> tuple[str, str]:
    """拆解買一送一／買二送一／第二位加價喺唔同人數下嘅人均分界。"""
    esc, hk_num = h["esc"], h["hk_num"]
    blob = lambda d: " ".join([str(d.get("title") or ""), str(d.get("priceLabel") or "")])
    bogo = [d for d in deals if "買一送一" in blob(d) or "買1送1" in blob(d)]
    b2g1 = [d for d in deals if "買二送一" in blob(d) or "買2送1" in blob(d)]
    b2g2 = [d for d in deals if "買二送二" in blob(d) or "買2送2" in blob(d)]
    live_bogo = sorted(_live(bogo), key=lambda d: h["per_head"](d) or 1e9)
    rows = "".join(
        _deal_row(d, h, hk_num(h["per_head"](d)) if h["per_head"](d) else "見詳情")
        for d in live_bogo[:8]
    ) or "<tr><td colspan='3'>現時未有進行中嘅買一送一個案。</td></tr>"

    body = (
        f"<p>「買一送一」四個字好易令人以為自動最抵，但實際人均，取決於<b>你幾多個人去</b>、"
        f"同埋係咪真係「兩位同價」。本站 {len(deals)} 筆收錄入面，"
        f"寫明買一送一嘅有 {len(bogo)} 筆、買二送一 {len(b2g1)} 筆、買二送二 {len(b2g2)} 筆；"
        "三種寫法聽落好似差不多，落單時嘅人數要求卻完全唔同。</p>"
        "<h2>一、先計清「人均起」係點計出嚟</h2>"
        "<p>假設每位原價係 P，兩位同價買一送一即係 2 人俾 2P，人均 P／2；"
        "買二送一係 3 人俾 2P，人均 2P／3（約 6.7 折）；"
        "買二送二係 4 人俾 2P，人均 P／2，但最少要 4 位先構得成。"
        "所以見到「人均 HK$X 起」，一定要回頭確認呢個 X 係咪<b>湊夠最少人數先計到</b>。</p>"
        "<h2>二、三人同行最容易中伏</h2>"
        "<p>兩位買一送一，第 3 位好多時要原價，結果 3 人總額忽然跳一大級；"
        "反而「買二送一」啱啱好收 3 位。四人以上就留意有無「買二送二」，"
        "或者有無其他分段收費。約飯之前先定人數，再揀方案，唔好倒轉。</p>"
        "<h2>三、「第二位 +HK$X」唔等於買一送一</h2>"
        "<p>另一種常見寫法係第一位原價、第二位加一個細數。呢個計法嘅人均係"
        "「第一位標價 + 加價」÷ 2，一定要同真買一送一嘅人均擺埋一齊比，"
        "唔好因為見到「第二位 +$12／+$194」就當半價。加埋服務費點計、"
        "係按原價定係按優惠價收，亦會令實付再差一截。</p>"
        "<h2>四、現時收錄嘅買一送一個案</h2>"
        "<p>以下折算價由本站依各頁標示嘅總價與人數計算，按人均由低至高排，"
        "點標題可睇原始條款與來源。</p>"
        "<table><thead><tr><th>優惠</th><th>折算人均</th><th>預訂期限</th></tr></thead>"
        f"<tbody>{rows}</tbody></table>"
        '<div class="callout"><strong>一句講完</strong>'
        "先定人數、再計人均、最後對服務費；三者順序掉轉，就容易「以為抵但埋單貴」。"
        "以上折算只按本站收錄嘅公開標價計算，所有價格、名額與條款以商戶官方公佈為準。</div>"
    )
    return body, ""


def guide_dining_price_bands(deals: list[dict], meta: dict, h: dict) -> tuple[str, str]:
    """用全庫餐飲個案計出價位分佈，解釋中位數點解唔等於抵。"""
    esc, hk_num = h["esc"], h["hk_num"]
    dining = [d for d in deals if d.get("category") == "dining"]
    vals = sorted(v for d in dining if (v := h["per_head"](d)) is not None and v > 0)
    n = len(vals)
    bands = [
        ("低於 HK$200", lambda v: v < 200),
        ("HK$200–299", lambda v: 200 <= v < 300),
        ("HK$300–399", lambda v: 300 <= v < 400),
        ("HK$400–549", lambda v: 400 <= v < 550),
        ("HK$550 或以上", lambda v: v >= 550),
    ]
    band_rows = "".join(
        f"<tr><td>{esc(name)}</td><td>{sum(1 for v in vals if fn(v))}</td>"
        f"<td>{_pct(sum(1 for v in vals if fn(v)), n)}</td></tr>"
        for name, fn in bands
    )
    q1 = round(statistics.quantiles(vals, n=4)[0]) if n >= 4 else None
    med = round(statistics.median(vals)) if n else None
    q3 = round(statistics.quantiles(vals, n=4)[2]) if n >= 4 else None
    live_dining = sorted(_live(dining), key=lambda d: h["per_head"](d) or 1e9)
    cheap_rows = "".join(
        _deal_row(d, h, hk_num(h["per_head"](d)) if h["per_head"](d) else "見詳情")
        for d in live_dining[:5]
    ) or "<tr><td colspan='3'>現時未有進行中餐飲個案。</td></tr>"

    body = (
        f"<p>「幾多錢一位先算抵？」冇一個適用於所有人嘅答案，但可以先睇實際分佈。"
        f"本站收錄咗 {len(dining)} 筆餐飲優惠，其中 {n} 筆可以計出每位折算價："
        f"最低 {hk_num(min(vals)) if vals else '—'}、"
        f"四分位數 {hk_num(q1) if q1 else '—'}、"
        f"中位數 <b>{hk_num(med) if med else '—'}</b>、"
        f"上四分位數 {hk_num(q3) if q3 else '—'}、"
        f"最高 {hk_num(max(vals)) if vals else '—'}。"
        "呢啲數字全部由本站資料庫即時計出，唔係估算。</p>"
        "<h2>一、價位分佈</h2>"
        "<table><thead><tr><th>折算每位</th><th>筆數</th><th>佔比</th></tr></thead>"
        f"<tbody>{band_rows}</tbody></table>"
        "<h2>二、點解中位數唔代表「抵」</h2>"
        "<p>同一間酒店自助餐，平日午市、週末午市、晚市同節日晚餐嘅菜式同定價可以差好遠；"
        "「已包加一」同「另收加一＋茶芥」亦會令兩個看似一樣嘅人均，埋單差十位數。 "
        "此外，海鮮主題、限時放題同普通自助餐本身唔係同一件商品。"
        "用中位數做參考坐標可以，但唔好直接當成「低過呢個數就抵」。</p>"
        "<h2>三、三步計出自己嘅實付上限</h2>"
        "<ul>"
        "<li><b>第一步：確認計價單位</b>——係每位、每位起、定係 2 位／4 位套餐總價，"
        "並換算成自己嘅人數。</li>"
        "<li><b>第二步：加上必然支出</b>——條款寫明另收嘅服務費、茶芥、節日附加費逐項加落去；"
        "寫明「已包加一」就唔好再計多次。</li>"
        "<li><b>第三步：扣走唔適用嘅日子</b>——如果只去得週末或假期，"
        "平日限定的低價對你嚟講就唔成立，要用條款入面嗰個週末價去比。</li>"
        "</ul>"
        "<h2>四、現時折算價最低嘅進行中個案</h2>"
        "<table><thead><tr><th>優惠</th><th>折算每位</th><th>期限</th></tr></thead>"
        f"<tbody>{cheap_rows}</tbody></table>"
        '<div class="callout"><strong>一句講完</strong>'
        "用分佈搵出合理坐標，再用自己嘅人數、日子同收費條款計實付，先至判斷係咪真抵。"
        "以上價格為各筆資料收錄當時嘅公開標價，價格、名額與條款以商戶官方公佈為準。</div>"
    )
    return body, ""
