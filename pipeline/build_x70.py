#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""產生繁體中文原創專欄「X70 菲林實驗室」（/x70/）。

資料源自 kleung45.github.io/x70-film-lab（同一作者嘅英文原站），
翻譯並本地化為繁體中文，保留全部 13 款配方、41 張標定照模型、
校準表、誠實限制同資料來源聲明。使用 build_pages.layout() 共用
全站導覽、頁尾、GA4/GTM、AdSense 與同意横幅。
"""

from __future__ import annotations

import json
from datetime import datetime
from html import escape as esc
from pathlib import Path

import build_pages as bp

PROJECT = bp.PROJECT
OUTPUT = PROJECT / "x70" / "index.html"
DATA_FILE = PROJECT / "pipeline" / "x70_data.json"

SITE_ORIGIN = "https://kleung45.github.io/x70-film-lab/"
CALIB_DATE = "2026-11-19"

BRAND_ZH = {
    "Kodak": "Kodak 柯達",
    "Fujifilm": "Fujifilm 富士",
    "Hasselblad": "Hasselblad 哈蘇",
    "RawTherapee": "RawTherapee 社區",
}

SRC_ZH = {
    "meas": "量測級目標",
    "deriv": "衍生近似",
    "eye": "憑眼社區目標",
}

FILMS = [
    {"name": "Portra 160", "brand": "Kodak", "sim": "Classic Chrome", "hl": "+2", "sh": "−1", "col": "+2", "wb": "Daylight", "rb": "R+1 B+6", "de": 5.5, "img": "preview-kodak.webp", "weak": "bluish_green 10.3 · yellow 9.9 · blue_flower 8.9", "src": "meas"},
    {"name": "Portra 400", "brand": "Kodak", "sim": "Classic Chrome", "hl": "+2", "sh": "−1", "col": "+2", "wb": "Daylight", "rb": "R+1 B+6", "de": 5.5, "img": "preview-kodak.webp", "weak": "bluish_green 10.6 · blue_flower 8.4 · dark_skin 8.0", "src": "meas"},
    {"name": "Portra 800", "brand": "Kodak", "sim": "Astia", "hl": "0", "sh": "−1", "col": "0", "wb": "Auto", "rb": "R+1 B+4", "de": 4.5, "img": "preview-kodak.webp", "weak": "bluish_green 10.6 · yellow 8.1 · neutral_3.5 5.6", "src": "meas"},
    {"name": "Ektar 100", "brand": "Kodak", "sim": "Velvia", "hl": "+1", "sh": "0", "col": "−2", "wb": "Auto", "rb": "R+2 B+6", "de": 6.6, "img": "preview-kodak.webp", "weak": "yellow 14.4 · bluish_green 11.1 · orange_yellow 10.1", "src": "meas"},
    {"name": "Pro 400H V2", "brand": "Fujifilm", "sim": "Astia", "hl": "0", "sh": "0", "col": "0", "wb": "Auto", "rb": "R+1 B+4", "de": 5.1, "img": "preview-fuji.webp", "weak": "bluish_green 12.8 · neutral_3.5 9.4 · purple 8.5", "src": "meas"},
    {"name": "Superia 200", "brand": "Fujifilm", "sim": "Velvia", "hl": "−2", "sh": "0", "col": "−2", "wb": "Daylight", "rb": "R+3 B+7", "de": 5.5, "img": "preview-fuji.webp", "weak": "bluish_green 12.2 · purple 10.9 · foliage 9.0", "src": "meas"},
    {"name": "Superia X-TRA 400", "brand": "Fujifilm", "sim": "Velvia", "hl": "0", "sh": "0", "col": "−1", "wb": "Auto", "rb": "R+1 B+6", "de": 5.8, "img": "preview-fuji.webp", "weak": "bluish_green 12.3 · purple 11.8 · foliage 9.0", "src": "meas"},
    {"name": "Superia 1600", "brand": "Fujifilm", "sim": "Astia", "hl": "0", "sh": "−2", "col": "+1", "wb": "Daylight", "rb": "R0 B+7", "de": 6.8, "img": "preview-fuji.webp", "weak": "bluish_green 13.2 · orange 13.1 · orange_yellow 12.1", "src": "meas"},
    {"name": "HB HNCS", "brand": "Hasselblad", "sim": "Astia", "hl": "0", "sh": "−1", "col": "+2", "wb": "Daylight", "rb": "R+2 B+7", "de": 4.6, "img": "preview-hb.webp", "weak": "bluish_green 10.6 · yellow_green 7.8 · foliage 7.6", "src": "meas"},
    {"name": "HB LowSat", "brand": "Hasselblad", "sim": "Astia", "hl": "0", "sh": "−1", "col": "+2", "wb": "Daylight", "rb": "R+1 B+7", "de": 4.3, "img": "preview-hb.webp", "weak": "bluish_green 9.4 · yellow_green 6.6 · foliage 6.3", "src": "deriv"},
    {"name": "HB HiCon", "brand": "Hasselblad", "sim": "Velvia", "hl": "+2", "sh": "−2", "col": "0", "wb": "Daylight", "rb": "R0 B+7", "de": 5.6, "img": "preview-hb.webp", "weak": "bluish_green 10.8 · neutral_5 8.5 · moderate_red 8.2", "src": "deriv"},
    {"name": "Pro 800Z", "brand": "RawTherapee", "sim": "Velvia", "hl": "0", "sh": "−2", "col": "0", "wb": "Daylight", "rb": "R+3 B+6", "de": 5.3, "img": "preview-800z.webp", "weak": "dark_skin 10.6 · bluish_green 10.5 · black_2 8.5", "src": "eye"},
    {"name": "Ilford HP5 Plus 400", "brand": "RawTherapee", "sim": "Monochrome", "hl": "+2", "sh": "−2", "col": "0", "wb": "Daylight", "rb": "—", "de": 2.9, "img": "preview-hp400.webp", "weak": "bluish_green 9.6 · black_2 5.5 · blue_flower 5.2", "src": "eye", "bw": True},
]

COLOR = [("−2", "×0.895"), ("−1", "×0.913"), ("0", "×1.000"), ("+1", "×1.040"), ("+2", "×1.078")]
WB = [
    ("Auto 自動", "0.921", "0.897", "1.083"),
    ("Shade 陰影", "1.137", "0.940", "0.679"),
    ("Fluor 1（日光型）", "1.466", "0.883", "0.669"),
    ("Fluor 2（暖白光）", "1.079", "0.914", "0.984"),
    ("Fluor 3（冷白光）", "0.955", "0.932", "1.591"),
    ("Incandescent 鎢絲燈", "0.248", "0.831", "1.620"),
    ("Underwater 水下", "0.930", "0.940", "0.931"),
]
SHIFT = {
    "x": [-9, -8, -7, -6, -5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    "r": [0.126, 0.252, 0.378, 0.504, 0.567, 0.630, 0.693, 0.795, 0.898, 1.0, 1.032, 1.063, 1.095, 1.200, 1.306, 1.411, 1.736, 2.061, 2.386],
    "b": [0.299, 0.383, 0.468, 0.552, 0.625, 0.697, 0.770, 0.847, 0.923, 1.0, 1.013, 1.026, 1.039, 1.052, 1.064, 1.255, 1.391, 1.526, 1.789],
}

LIMITS = [
    ("冇顆粒、Clarity 同 Color Chrome", "X70 硬件冇呢啲選項；顆粒感同蝕刻菲林質感要靠後期加。"),
    ("L* > 65 以上嘅高光未經驗證", "螢幕標定白格只有 149/255，模型從未見過真正高光；高光色調（H-tone）實測接近平坦。"),
    ("動態範圍一律 DR100", "M 模式下 DR 會推高 ISO，同曝光增益分唔開，所以擬合唔到，全部配方統一用 DR100。"),
    ("ΔE00 係對開源目標，唔係對真實菲林掃描", "黑白配方誤差（2.9）天然較低，因為只係純 L* 亮度映射，唔代表更貼近真實底片。"),
    ("青綠色（bluish_green）係全機結構性弱點", "X70 冇逐色相旋轉功能，所以每款配方喺青綠色段都最易偏離目標。"),
]

STEPS = [
    ("01", "標定一次", "螢幕 24 格色卡拍 41 張，每張只動一個掣，量出機身對每個設定嘅實際反應。"),
    ("02", "喺電腦上擬合", "輸入任何 .cube 菲林目標 LUT，程式搜尋最貼近嘅 X70 選單參數組合。"),
    ("03", "設定到相機", "照配方撥入 X70 選單，DR100 直接影 JPEG，唔使轉檔。"),
    ("04", "後期補足", "相機做唔到嘅顆粒、halation 同紙質紋理，交畀後製加上。"),
]

# 本站原創「鴨嘴獸＋青蛙」漫畫插圖嘅黑白化版本（灰階＋輕微顆粒），
# 只作黑白視覺配搭，唔係 X70 實拍底片掃描。
COMICS = [
    ("ramen-bw.png", 447, 348, "拉麵開餐", "鴨嘴獸同青蛙喺拉麵檔開餐，新幹線喺旁邊兜圈"),
    ("bridge-bw.png", 462, 341, "出發", "鴨嘴獸舉旗帶住青蛙行過紅橋出發"),
    ("gashapon-bw.png", 469, 332, "秋葉原扭蛋", "青蛙扭蛋、打鼓同打機"),
    ("darts-bw.png", 454, 332, "飛鏢定行程", "鴨嘴獸同青蛙對住日本地圖玩飛鏢計劃行程"),
    ("japanmap-bw.png", 606, 271, "路線卷軸", "日本地圖卷軸，東京京都路線連埋一齊"),
    ("onsen-bw.png", 330, 257, "浸溫泉", "鴨嘴獸同青蛙浸溫泉，舉手鬆一口氣"),
]


def _grade(de: float) -> str:
    return "A" if de < 7 else "B"


def _menu_rows(f: dict) -> str:
    rows = [
        ("菲林模擬 <small>FILM SIMULATION</small>", f["sim"], True),
        ("動態範圍 <small>DYNAMIC RANGE</small>", "DR100", False),
        ("高光色調 <small>HIGHLIGHT TONE</small>", f["hl"], False),
        ("陰影色調 <small>SHADOW TONE</small>", f["sh"], False),
        ("色彩 <small>COLOR</small>", f["col"], False),
        ("白平衡 <small>WHITE BALANCE</small>", f["wb"], False),
        ("白平衡偏移 <small>WB SHIFT · R, B</small>", f["rb"], False),
    ]
    return "".join(
        f'<div class="x70-row{" is-sim" if sel else ""}"><span class="k">{k}</span><span class="v">{esc(v)}</span></div>'
        for k, v, sel in rows
    )


def _recipe_json() -> str:
    payload = [
        {
            "name": f["name"], "brand": f["brand"], "sim": f["sim"], "hl": f["hl"],
            "sh": f["sh"], "col": f["col"], "wb": f["wb"], "rb": f["rb"],
            "de": f["de"], "src": SRC_ZH[f["src"]], "weak": f["weak"],
            "img": "/x70/assets/" + f["img"], "bw": bool(f.get("bw")),
        }
        for f in FILMS
    ]
    return json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")


def _shift_svg() -> str:
    w, h, pad, ymax = 920, 340, 56, 2.6
    px = lambda x: pad + (x + 9) / 18 * (w - 2 * pad)
    py = lambda v: h - pad - v / ymax * (h - 2 * pad)
    line = lambda arr, color: (
        '<polyline points="' +
        " ".join(f"{px(SHIFT['x'][i]):.1f},{py(v):.1f}" for i, v in enumerate(arr)) +
        f'" fill="none" stroke="{color}" stroke-width="2.5"/>'
    )
    ticks = "".join(
        f'<text x="{px(x):.1f}" y="{h - pad + 22}" fill="#6b7480" font-size="12" text-anchor="middle" font-family="monospace">{("+" + str(x)) if x > 0 else x}</text>'
        for i, x in enumerate(SHIFT["x"]) if i % 2 == 0
    )
    return (
        f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="X70 白平衡 R、B 偏移增益曲線，由 −9 至 +9">'
        f'<line x1="{pad}" y1="{h - pad}" x2="{w - pad}" y2="{h - pad}" stroke="#262a30"/>'
        f'<line x1="{pad}" y1="{pad}" x2="{pad}" y2="{h - pad}" stroke="#262a30"/>'
        f'<line x1="{pad}" y1="{py(1):.1f}" x2="{w - pad}" y2="{py(1):.1f}" stroke="#3a3f46" stroke-dasharray="5 5"/>'
        f'<text x="{pad + 6}" y="{py(1) - 8:.1f}" fill="#6b7480" font-size="12" font-family="monospace">×1.0</text>'
        + line(SHIFT["r"], "#e2573f") + line(SHIFT["b"], "#46b3a2")
        + ticks
        + f'<text x="{w / 2 - 70:.0f}" y="26" fill="#e2573f" font-size="13" font-family="monospace">R 增益</text>'
        + f'<text x="{w / 2 + 16:.0f}" y="26" fill="#46b3a2" font-size="13" font-family="monospace">B 增益</text>'
        + "</svg>"
    )


def _chips_html() -> str:
    return "".join(
        f'<button type="button" class="x70-chip" data-pick="{esc(f["name"])}">{esc(f["name"])}</button>'
        for f in FILMS
    )


def _brands_html() -> str:
    out = []
    for brand in dict.fromkeys(f["brand"] for f in FILMS):
        rows = "".join(
            f'<button type="button" class="x70-film-btn" data-pick="{esc(f["name"])}">'
            f'{esc(f["name"])}<span class="d">{f["de"]:.1f}</span></button>'
            for f in FILMS if f["brand"] == brand
        )
        out.append(f'<div class="x70-brand"><h4>{esc(BRAND_ZH[brand])}</h4>{rows}</div>')
    return "".join(out)


def _all_table_html() -> str:
    rows = "".join(
        "<tr>"
        f'<td class="x70-film-cell">{esc(f["name"])}</td>'
        f"<td>{esc(f['sim'])}</td>"
        f"<td>{esc(f['hl'])}</td><td>{esc(f['sh'])}</td><td>{esc(f['col'])}</td>"
        f"<td>{esc(f['wb'])}</td><td>{esc(f['rb'])}</td>"
        f"<td><b>{f['de']:.1f}</b> <small>{_grade(f['de'])} 級</small></td>"
        f'<td class="x70-tag">{esc(SRC_ZH[f["src"]])}</td>'
        "</tr>"
        for f in FILMS
    )
    return (
        '<div class="x70-scroll"><table class="x70-table">'
        "<thead><tr><th>菲林</th><th>菲林模擬</th><th>高光</th><th>陰影</th><th>色彩</th>"
        "<th>白平衡</th><th>R,B 偏移</th><th>ΔE00</th><th>目標類型</th></tr></thead>"
        f"<tbody>{rows}</tbody></table></div>"
    )


def _static_film_cards() -> str:
    """無 JavaScript 亦可讀取嘅完整 13 款配方設定（對 SEO／內容價值重要）。"""
    cards = []
    for f in FILMS:
        tags = (
            '<div class="x70-card-meta">'
            f'<span class="x70-de">ΔE00 <b>{f["de"]:.1f}</b> · {_grade(f["de"])} 級</span>'
            f'<span class="x70-src">{esc(SRC_ZH[f["src"]])}</span>'
            "</div>"
        )
        bw = " · 黑白為純 L* 亮度映射" if f.get("bw") else ""
        cards.append(
            f'<article class="x70-card" id="recipe-{esc(f["name"].lower().replace(" ", "-"))}">'
            f'<div class="x70-card-head"><h3>{esc(f["name"])}</h3><span>{esc(BRAND_ZH[f["brand"]])}</span></div>'
            + tags
            + '<div class="x70-menu"><div class="x70-mhead"><b>IQ MENU</b><span>FILM RECIPE · X70</span></div>'
            + _menu_rows(f) + "</div>"
            + f'<p class="x70-weak">最弱三格：<b>{esc(f["weak"])}</b>{bw}</p>'
            + "</article>"
        )
    return "".join(cards)


def _comics_html() -> str:
    """黑白化嘅本站原創鴨嘴獸＋青蛙漫畫插圖（無 JS 亦可完整顯示）。"""
    items = "".join(
        '<figure class="x70-comic-item">'
        f'<img src="/x70/assets/bw/{esc(name)}" alt="{esc(cap)}（黑白漫畫插圖）" '
        f'width="{w}" height="{h}" loading="lazy">'
        f'<figcaption><b>{esc(title)}</b><span>{esc(cap)}</span></figcaption>'
        "</figure>"
        for name, w, h, title, cap in COMICS
    )
    return (
        '<div class="x70-comic-hero">'
        '<img src="/x70/assets/bw/hero-comic-bw.jpg" '
        'alt="鴨嘴獸同青蛙嘅四格黑白漫畫：計劃、盛宴、挑戰、放鬆" '
        'width="800" height="800" loading="lazy">'
        "<p>四格黑白漫畫：計劃・盛宴・挑戰・放鬆（由本站原創彩色漫畫轉為灰階＋輕微顆粒）</p>"
        "</div>"
        f'<div class="x70-comic-grid">{items}</div>'
        '<div class="x70-comic-pair">'
        "<b>想喺 X70 影出相近嘅黑白調子？</b> "
        '可以試試 <a href="#recipe-ilford-hp5-plus-400">Ilford HP5 Plus 400 配方</a>：'
        "<code>Monochrome · DR100 · H+2 · S−2 · Color 0 · Daylight</code>，"
        "ΔE00 2.9（A 級）。黑白配方誤差較低只因係純 L* 亮度映射，唔代表更貼近真實底片；"
        "相機冇顆粒選項，要留住似呢度嘅紙感，仍要靠後期加上。"
        "</div>"
    )


def build_page(meta: dict) -> str:
    site = (meta.get("siteUrl") or bp.SITE_FALLBACK).rstrip("/")
    first = FILMS[0]
    lastmod = bp.source_lastmod(Path(__file__), DATA_FILE) or CALIB_DATE

    body = (
        '<main class="x70">'
        '<div class="x70-wrap">'
        '<header class="x70-hero">'
        '<p class="x70-kicker">X70 FILM LAB · 繁體中文版</p>'
        '<h1>讓你的 X70，<em>真正出菲林味。</em></h1>'
        '<p class="x70-lede">十三款菲林配方，由開源菲林模擬數據擬合，再用 41 張本機標定照驗證。'
        '設定選單、影 JPEG，唔使帶電腦出街。</p>'
        f'<div class="x70-chipwall" aria-label="快速揀選菲林">{_chips_html()}</div>'
        '<div class="x70-cta">'
        '<a class="x70-btn primary" href="#films">睇十三款配方 →</a>'
        '<a class="x70-btn ghost" href="#comics">黑白漫畫</a>'
        '<a class="x70-btn ghost" href="#calib">標定點樣做出嚟</a>'
        "</div>"
        '<p class="x70-legal">非官方配方 · 與 FUJIFILM 無關 · ΔE00 只係對開源目標、'
        '喺標定範圍內量測，唔係對真實底片掃描。</p>'
        "</header>"
        '<div class="x70-stats">'
        '<div><b>13</b><span>款菲林配方</span></div>'
        '<div><b>4</b><span>種菲林模擬</span></div>'
        '<div><b>41</b><span>張標定照</span></div>'
        '<div><b>&lt;7</b><span>ΔE00（A 級範圍）</span></div>'
        '<div><b>DR100</b><span>一律固定</span></div>'
        "</div>"

        '<section class="x70-sec" id="films">'
        '<h2>一款菲林，<em>一套配方。</em></h2>'
        '<p class="x70-sub">揀一款菲林，睇 X70 選單嘅確實設定。每款配方都以開源菲林 LUT 為目標擬合，'
        '再用 CIEDE2000 喺 24 格色卡上評分。</p>'
        '<div class="x70-browser">'
        f'<div class="x70-brands">{_brands_html()}</div>'
        '<div class="x70-detail" id="x70-detail" aria-live="polite">'
        f'<img src="/x70/assets/{esc(first["img"])}" alt="{esc(first["name"])} 24 格色卡對照" width="720" height="420">'
        '<div class="x70-cap">24 格色卡對照：開源目標 × X70 配方渲染</div>'
        '<div class="x70-dmeta">'
        f'<span class="x70-de">ΔE00 <b>{first["de"]:.1f}</b> · {_grade(first["de"])} 級</span>'
        f'<span class="x70-src">{esc(SRC_ZH[first["src"]])}</span>'
        f'<button type="button" class="x70-copy" id="x70-copy" data-name="{esc(first["name"])}">複製配方</button>'
        "</div>"
        '<div class="x70-menu"><div class="x70-mhead"><b>IQ MENU</b><span>FILM RECIPE · X70</span></div>'
        f'<div id="x70-rows">{_menu_rows(first)}</div></div>'
        f'<div class="x70-weak" id="x70-weak">最弱三格：<b>{esc(first["weak"])}</b></div>'
        "</div></div>"
        '<p class="x70-note">以下列出全部十三款配方嘅完整選單，方便直接抄落相機或列印攞去拍攝：</p>'
        f'<div class="x70-cards">{_static_film_cards()}</div>'
        "</section>"

        '<section class="x70-sec" id="comics">'
        '<h2>黑白漫畫｜<em>鴨嘴獸同青蛙。</em></h2>'
        '<p class="x70-sub">呢度係 Fly &amp; Feast HK 原創嘅鴨嘴獸同青蛙漫畫插圖，'
        '特登轉做黑白灰階、加少少幼顆粒，配合 X70 嘅 Monochrome 黑白配方一齊睇。'
        '插圖只係黑白化處理嘅漫畫，唔係 X70 實拍或者底片掃描。</p>'
        + _comics_html()
        + "</section>"

        '<section class="x70-sec" id="all">'
        '<h2>全部配方，<em>一覽無遺。</em></h2>'
        '<p class="x70-sub">「量測級目標」＝對開源量測數據擬合；「衍生近似」＝由量測結果推導；'
        '「憑眼社區目標」＝ RawTherapee 憑眼調製 look，唔係光譜數據。</p>'
        + _all_table_html()
        + "</section>"

        '<section class="x70-sec" id="calib">'
        '<h2>建基於<em>你部相機。</em></h2>'
        '<p class="x70-sub">X70 唔收電腦寫入嘅配方，所以反過嚟標定相機本身：'
        '螢幕 24 格色卡拍 41 張、每張只動一個掣，建成機身模型，再將開源菲林 LUT 映射到呢個模型之上。</p>'
        '<div class="x70-calgrid">'
        '<div class="x70-panel"><h3>色彩飽和倍率</h3>'
        '<table class="x70-table"><thead><tr><th>設定</th><th>倍率</th></tr></thead><tbody>'
        + "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td></tr>" for a, b in COLOR)
        + "</tbody></table></div>"
        '<div class="x70-panel"><h3>白平衡增益（相對日光 Daylight）</h3>'
        '<table class="x70-table"><thead><tr><th>預設</th><th>R</th><th>G</th><th>B</th></tr></thead><tbody>'
        + "".join(f"<tr><td>{esc(r[0])}</td><td>{esc(r[1])}</td><td>{esc(r[2])}</td><td>{esc(r[3])}</td></tr>" for r in WB)
        + "</tbody></table></div>"
        '<div class="x70-panel x70-svgbox"><h3>白平衡偏移增益曲線，R / B −9…+9（非線性）</h3>'
        + _shift_svg()
        + "</div></div></section>"

        '<section class="x70-sec" id="limits">'
        '<h2>誠實<em>限制。</em></h2>'
        '<p class="x70-sub">呢啲配方做到咩、做唔到咩，照講，唔誇大。</p>'
        '<ul class="x70-limits">'
        + "".join(f'<li><b>{esc(t)}</b> — {esc(d)}</li>' for t, d in LIMITS)
        + "</ul></section>"

        '<section class="x70-sec" id="workflow">'
        '<h2>由色卡，<em>到相機。</em></h2>'
        '<div class="x70-steps">'
        + "".join(
            f'<div class="x70-step"><span class="n">STEP {esc(n)}</span><h3>{esc(t)}</h3><p>{esc(d)}</p></div>'
            for n, t, d in STEPS
        )
        + "</div></section>"

        '<section class="x70-sec x70-sources" id="sources">'
        '<h2>資料來源與<em>免責聲明</em></h2>'
        '<p>標定日期：2026-11-19。數據來源：spektrafilm（CC BY-SA 4.0）、spectral_film_lut（MIT）、'
        'songjiun10-collab/Hncs（MIT）、RawTherapee Film Simulation（CC BY-SA 4.0，經 Norton0924/OpenSourceLuts 重取樣）。'
        '螢幕標定有輕微環境光干擾，飽和度可能較實際低 5–15%。</p>'
        '<p>黑白漫畫插圖（鴨嘴獸同青蛙）為 Fly &amp; Feast HK 原創角色插圖，'
        '黑白版由原有彩色圖以灰階與輕微顆粒處理而成，並非相機實拍或底片掃描；'
        '角色與插圖版權屬本站，未經授權請勿轉載。</p>'
        '<p>本專欄為英文原站 <a href="' + SITE_ORIGIN + '" target="_blank" rel="noopener noreferrer">X70 FILM LAB</a> '
        '之繁體中文整理版，配方與標定數據版權屬原作者；非官方項目，與 FUJIFILM Corporation 無隸屬關係，'
        'X70 為其權利人商標。所有設定請以相機實際提示與拍攝結果為準。</p>'
        "</section>"
        "</div>"
        '<script id="x70-data" type="application/json">' + _recipe_json() + "</script>"
        '<script src="/x70/x70.js" defer></script>'
        "</main>"
    )

    return bp.layout(
        title="X70 菲林實驗室｜Fujifilm X70 十三款菲林配方與機身標定｜Fly & Feast HK 飛嚐香港",
        desc="十三款 Fujifilm X70 菲林配方，由開源菲林模擬數據擬合，再用 41 張標定照同 CIEDE2000 驗證。附完整選單設定、標定曲線、鴨嘴獸同青蛙黑白漫畫插圖同誠實限制。",
        path="/x70/",
        body=body,
        meta=meta,
        active="x70",
        ld=[
            {
                "@context": "https://schema.org",
                "@type": "Article",
                "headline": "X70 菲林實驗室：Fujifilm X70 十三款菲林配方與機身標定",
                "description": "以 41 張標定照建立 X70 機身模型，擬合十三款菲林配方，附完整選單設定、CIEDE2000 評分、黑白漫畫插圖與誠實限制。",
                "inLanguage": "zh-Hant-HK",
                "datePublished": CALIB_DATE,
                "dateModified": lastmod,
                "author": {"@type": "Organization", "name": "Fly & Feast HK 飛嚐香港"},
                "publisher": {"@type": "Organization", "name": "Fly & Feast HK 飛嚐香港"},
                "mainEntityOfPage": site + "/x70/",
            },
            bp.breadcrumb_ld([("X70 菲林實驗室", "/x70/")], site),
        ],
        extra_head='<link rel="stylesheet" href="/x70/x70.css">\n',
    )


def main() -> int:
    meta, _ = bp.load()
    bp.write_page(OUTPUT, build_page(meta))
    print("  X70 菲林實驗室：x70/index.html 已產生")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
