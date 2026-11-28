"""省錢工具頁面：/tools/ 總覽、/tools/card/ 這筆刷哪張。由 render.py 呼叫。"""
from __future__ import annotations

import html
import json
import pathlib

e = html.escape
ROOT = pathlib.Path(__file__).resolve().parent
DATA = ROOT / "tools_data"

TOOLS = [
    # slug, 標籤, 標題, 說明, 小字, 按鈕, 背景色, 是否完成(檔案存在)
    ("card", "刷卡筆記", "這筆刷哪張？", "依消費通路和金額，比較熱門權益切換卡的回饋金額與該切哪個方案。",
     "國泰 CUBE・台新 Richart・玉山 Unicard", "開始比較回饋", "#fff1d6"),
    ("pass", "旅行算帳", "旅行 Pass，買了真的有省嗎？", "選城市票券、勾選要去的景點，跟原價門票加總比一比，看划不划算。",
     "城市景點通票・交通周遊券", "選擇旅行 Pass", "#ffeef0"),
    ("coupang", "低價雷達", "酷澎標錯價雷達", "定時掃描酷澎商品價格，找出疑似標錯價和歷史新低。",
     "價格以酷澎頁面為準", "查看低價商品", "#f1ede4"),
    ("shopee", "連結工具", "蝦皮推廣連結轉換器", "貼上蝦皮商品連結，轉成推廣專屬連結。",
     "免費使用", "開始轉換網址", "#fff8e6"),
]


def ready(slug: str) -> bool:
    return (DATA / f"{slug}.json").exists() or (DATA / f"{slug}.ready").exists()


def hub_page(head, foot, T) -> str:
    rel = "../"
    cards = []
    for slug, tag, title, desc, small, btn, bg in TOOLS:
        ok = ready(slug)
        action = (f'<a class="tbtn" href="{slug}/">{e(btn)} ↗</a>' if ok
                  else f'<span class="tbtn off">{T("準備中", "Coming soon")}</span>')
        cards.append(f"""<article class="tool" style="--bg:{bg}">
<span class="ttag">{e(tag)}</span><h2>{e(title)}</h2><p>{e(desc)}</p><small>{e(small)}</small>{action}</article>""")
    return head("省錢工具｜每日好康懶人包", rel, "刷卡回饋比較、旅行 Pass 試算等省錢小工具") + f"""
<section class="page-h"><h1>{T("省錢工具", "Money Tools")}</h1><p>{T("把回饋與條件一起算清楚，再做決定。", "Do the math on rewards and conditions before you decide.")}</p></section>
<div class="tools-list">{''.join(cards)}</div>""" + foot(rel)


def card_page(head, foot, T) -> str:
    rel = "../../"
    data = json.loads((DATA / "card.json").read_text(encoding="utf-8"))
    opts = "".join(f'<option value="{c["id"]}">{c["icon"]} {e(c["name"])}</option>' for c in data["categories"])
    notes = "".join(f'<li><b>{e(c["name"])}</b>：{e(c["levelNote"])}。{e(c["how"])}。'
                    f'<a href="{e(c["link"])}" target="_blank" rel="noopener">官方說明 ↗</a></li>' for c in data["cards"])
    return head("這筆刷哪張？｜省錢工具", rel, "比較 CUBE、Richart、Unicard 在不同通路的回饋") + f"""
<nav class="pager"><a class="pg" href="../">‹ {T("省錢工具", "Money Tools")}</a><span></span><span></span></nav>
<section class="page-h"><span class="ttag">刷卡筆記</span><h1>{T("這筆刷哪張？", "Which card should I use?")}</h1>
<p>{T("選消費通路、輸入金額，馬上比較三張權益切換卡能拿多少回饋、要切哪個方案。", "Pick a category and amount to compare rewards across three popular switchable cards.")}</p></section>
<div class="calc">
<label>{T("消費通路", "Category")}<select id="cat">{opts}</select></label>
<label>{T("金額（元）", "Amount (NT$)")}<input id="amt" type="number" min="0" step="100" value="3000" inputmode="numeric"></label>
<label class="chk"><input type="checkbox" id="lv2" checked> {T("已設定本行帳戶自動扣繳卡費（CUBE、Richart 升級、Unicard 基本 1%）", "Auto-pay set up with the issuing bank (higher tier)")}</label>
</div>
<div id="result" class="result"></div>
<div class="fine"><h3>{T("計算說明", "Notes")}</h3><ul>{notes}
<li>本頁依各銀行公告整理（{e(data["periods"])}），整理日 {e(data["updated"])}。各方案的「指定通路」清單很長，這裡以類別概略歸納，實際是否適用、排除項目與上限以銀行官網為準。</li>
<li>回饋為點數（小樹點、台新 Point、玉山 e point，1 點約 1 元）。未計入各家限時加碼活動與新戶優惠。</li>
<li>本工具僅供試算比較，不構成理財建議。</li></ul></div>
<script>window.CARD_DATA = {json.dumps(data, ensure_ascii=False)};</script>
<script src="{rel}tools.js"></script>""" + foot(rel)


def build(write, docs: pathlib.Path, head, foot, T):
    write(docs / "tools" / "index.html", hub_page(head, foot, T))
    if (DATA / "card.json").exists():
        write(docs / "tools" / "card" / "index.html", card_page(head, foot, T))
