"""把 docs/data/*.json 產生成靜態網頁：每日一頁、首頁(最新一期)、月曆總覽、RSS。"""
from __future__ import annotations

import calendar
import datetime as dt
import html
import json
import os
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
DOCS = ROOT / "docs"
DATA = DOCS / "data"
SITE_NAME = os.environ.get("SITE_NAME", "每日好康懶人包")
SITE_URL = os.environ.get("SITE_URL", "").rstrip("/")  # 例：https://m1isty.github.io/deals
WEEK = "一二三四五六日"
SECTIONS = [
    ("picks", "💥", "今日超值精選"),
    ("coupons", "🧧", "優惠券情報"),
    ("sales", "🛍️", "限時特價"),
    ("draws", "🎟️", "每日抽獎區"),
]
e = html.escape


def load_all() -> list[dict]:
    eds = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(DATA.glob("*.json"))]
    return sorted(eds, key=lambda d: d["date"])


def label(d: str) -> str:
    x = dt.date.fromisoformat(d)
    return f"{x.month}/{x.day}"


def head(title: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<link rel="stylesheet" href="style.css">
<link rel="alternate" type="application/rss+xml" title="{e(SITE_NAME)}" href="feed.xml">
</head><body>
<header class="top"><a class="logo" href="index.html">🐱 {e(SITE_NAME)}</a>
<nav><a href="index.html">最新一期</a><a href="archive.html">月曆總覽</a><a href="feed.xml">RSS</a></nav></header>
<main>"""


FOOT = """</main>
<footer><p>資料自動整理自 PTT 省錢、電子優惠券、超商、行動支付等看板的網友分享，以及各大賣場／通路的活動新聞（Google 新聞），每日台北時間 17:00 更新。
價格與活動以各店家官方公告為準，購買前請再次確認。本站與各品牌、PTT 無關。</p>
<p><a href="archive.html">月曆總覽</a> · <a href="feed.xml">RSS</a></p></footer>
</body></html>"""


def card(it: dict) -> str:
    notes = "".join(f"<li>{e(n)}</li>" for n in it.get("notes", []))
    codes = " ".join(f"<code>{e(c)}</code>" for c in it.get("codes", []))
    links = []
    if it.get("link"):
        lab = "原連結 ↗" if it.get("ptt") else "活動新聞 ↗"
        links.append(f'<a href="{e(it["link"])}" target="_blank" rel="noopener nofollow">{lab}</a>')
    if it.get("ptt"):
        links.append(f'<a href="{e(it["ptt"])}" target="_blank" rel="noopener">PTT {e(it.get("board", ""))} 原文 ↗</a>')
    price = f'<span class="price">{e(it["price"])}</span>' if it.get("price") else ""
    push = f'<span class="push">推 {it["push"]}</span>' if it.get("push", 0) > 0 else ""
    return f"""<article class="card">
<div class="meta"><span class="icon">{it['icon']}</span><span class="store">{e(it['store'])}</span>
<span class="valid">{e(it['valid'])}</span>{push}</div>
<h3>{e(it['title'])}</h3>{price}
{f'<ul>{notes}</ul>' if notes else ''}{f'<p class="codes">代碼：{codes}</p>' if codes else ''}
<p class="links">{' · '.join(links)}<span class="posted">{e(it['posted'])}</span></p>
</article>"""


def edition_page(ed: dict, prev: str | None, nxt: str | None) -> str:
    d = dt.date.fromisoformat(ed["date"])
    title = f"{d.month}/{d.day} 好康懶人包"
    secs = ed["sections"]
    jump = "".join(
        f'<a href="#{k}">{ic} {name} <b>{len(secs.get(k, []))}</b></a>' for k, ic, name in SECTIONS)
    body = []
    for k, ic, name in SECTIONS:
        items = secs.get(k, [])
        cards = "".join(card(i) for i in items) or '<p class="empty">今天這區沒有新情報</p>'
        body.append(f'<section id="{k}"><h2>{ic} {name}<small>{len(items)} 則</small></h2>'
                    f'<div class="grid">{cards}</div></section>')
    nav = (f'<a href="{prev}.html">‹ {label(prev)}</a>' if prev else "<span></span>") + \
          '<a href="archive.html">月曆</a>' + \
          (f'<a href="{nxt}.html">{label(nxt)} ›</a>' if nxt else "<span></span>")
    return head(f"{title}｜{SITE_NAME}") + f"""
<div class="banner"><h1>{e(title)}</h1>
<p>{d.year}/{d.month:02d}/{d.day:02d}（{WEEK[d.weekday()]}）· 涵蓋 {e(ed['start'])} ~ {e(ed['end'])}
· 掃描 PTT {ed['scanned']} 篇 · 收錄 {ed['count']} 則（PTT {ed.get('ptt_count', ed['count'])}、賣場 {ed.get('news_count', 0)}）</p></div>
<nav class="jump">{jump}</nav>
{''.join(body)}
<nav class="pager">{nav}</nav>""" + FOOT


def archive_page(eds: list[dict]) -> str:
    have = {ed["date"]: ed["count"] for ed in eds}
    months = sorted({d[:7] for d in have}, reverse=True)
    out = []
    for ym in months:
        y, m = map(int, ym.split("-"))
        rows = ["<tr>" + "".join(f"<th>{w}</th>" for w in WEEK) + "</tr>"]
        for wk in calendar.Calendar().monthdayscalendar(y, m):
            cells = []
            for day in wk:
                key = f"{y:04d}-{m:02d}-{day:02d}"
                if not day:
                    cells.append("<td></td>")
                elif key in have:
                    cells.append(f'<td class="on"><a href="{key}.html">{day}<small>{have[key]} 則</small></a></td>')
                else:
                    cells.append(f"<td>{day}</td>")
            rows.append("<tr>" + "".join(cells) + "</tr>")
        out.append(f'<h2>{y} 年 {m} 月</h2><table class="cal">{"".join(rows)}</table>')
    return head(f"月曆總覽｜{SITE_NAME}") + '<div class="banner"><h1>月曆總覽</h1></div>' + \
        ("".join(out) or '<p class="empty">還沒有任何一期。</p>') + FOOT


def rss(eds: list[dict]) -> str:
    items = []
    for ed in reversed(eds[-30:]):
        url = f"{SITE_URL}/{ed['date']}.html" if SITE_URL else f"{ed['date']}.html"
        titles = "、".join(i["title"] for i in ed["sections"].get("picks", [])[:5])
        items.append(f"<item><title>{e(label(ed['date']))} 好康懶人包（{ed['count']} 則）</title>"
                     f"<link>{e(url)}</link><guid>{e(url)}</guid>"
                     f"<description>{e(titles)}</description></item>")
    return ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>'
            f"<title>{e(SITE_NAME)}</title><link>{e(SITE_URL or '.')}</link>"
            f"<description>每日好康懶人包</description>{''.join(items)}</channel></rss>")


def main():
    eds = load_all()
    dates = [ed["date"] for ed in eds]
    for i, ed in enumerate(eds):
        page = edition_page(ed, dates[i - 1] if i else None, dates[i + 1] if i + 1 < len(dates) else None)
        (DOCS / f"{ed['date']}.html").write_text(page, encoding="utf-8")
    if eds:
        (DOCS / "index.html").write_text(
            edition_page(eds[-1], dates[-2] if len(dates) > 1 else None, None), encoding="utf-8")
    else:
        (DOCS / "index.html").write_text(
            head(SITE_NAME) + '<div class="banner"><h1>準備中</h1><p>第一期會在下次排程執行後出現。</p></div>' + FOOT,
            encoding="utf-8")
    (DOCS / "archive.html").write_text(archive_page(eds), encoding="utf-8")
    (DOCS / "feed.xml").write_text(rss(eds), encoding="utf-8")
    (DOCS / ".nojekyll").write_text("")
    print(f"產生 {len(eds)} 期頁面")


if __name__ == "__main__":
    main()
