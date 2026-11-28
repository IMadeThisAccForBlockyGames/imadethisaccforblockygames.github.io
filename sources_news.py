"""各大賣場／通路活動：用 Google 新聞 RSS 搜尋各家近 24 小時的優惠新聞。"""
from __future__ import annotations

import datetime as dt
import email.utils
import os
import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET

# (顯示名稱, 搜尋關鍵字)
RETAILERS = [
    ("全聯", "全聯"), ("家樂福", "家樂福"), ("好市多", "好市多 OR Costco"), ("大潤發", "大潤發"),
    ("愛買", "愛買"), ("美廉社", "美廉社"), ("LOPIA", "LOPIA"), ("IKEA", "IKEA"),
    ("7-ELEVEN", "7-11 OR 統一超商"), ("全家", "全家便利商店"), ("萊爾富", "萊爾富"), ("OK超商", "OK超商"),
    ("momo", "momo購物"), ("PChome", "PChome"), ("蝦皮", "蝦皮"), ("酷澎", "酷澎 OR Coupang"),
    ("Yahoo", "Yahoo購物"), ("屈臣氏", "屈臣氏"), ("康是美", "康是美"), ("寶雅", "寶雅"),
    ("大創", "大創"), ("麥當勞", "麥當勞"), ("肯德基", "肯德基"), ("星巴克", "星巴克"),
    ("必勝客", "必勝客"), ("達美樂", "達美樂"), ("摩斯", "摩斯漢堡"), ("漢堡王", "漢堡王"),
]
DEAL_WORDS = "優惠 OR 特價 OR 買一送一 OR 折扣 OR 限時 OR 免費"
DEAL_RE = re.compile(r"優惠|特價|折|買.{0,2}送|免費|限時|券|回饋|下殺|半價|週年慶|黑五|福袋|抽|搶|好康|\$\d|\d+元")
PER_STORE = int(os.environ.get("NEWS_PER_STORE", "3"))


def rss_url(q: str) -> str:
    query = f"({q}) ({DEAL_WORDS}) when:1d"
    return "https://news.google.com/rss/search?" + urllib.parse.urlencode(
        {"q": query, "hl": "zh-TW", "gl": "TW", "ceid": "TW:zh-Hant"})


def parse_rss(xml_text: str) -> list[dict]:
    out = []
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return out
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        src_el = it.find("source")
        source = (src_el.text or "").strip() if src_el is not None else ""
        if source and title.endswith(" - " + source):
            title = title[: -len(source) - 3].strip()
        try:
            when = email.utils.parsedate_to_datetime(it.findtext("pubDate") or "")
        except (TypeError, ValueError):
            continue
        out.append({"title": title, "link": (it.findtext("link") or "").strip(),
                    "source": source, "when": when})
    return out


def collect(get, start: dt.datetime, end: dt.datetime, helpers) -> list[dict]:
    """get: 抓網頁的函式；helpers: scraper 模組（共用分類、價格、圖示規則）。"""
    items, seen = [], set()
    for name, q in RETAILERS:
        try:
            rows = parse_rss(get(rss_url(q)))
        except Exception as err:  # 單一通路失敗不影響其他
            print(f"news {name}: {err}", file=sys.stderr)
            continue
        n = 0
        for r in sorted(rows, key=lambda r: r["when"], reverse=True):
            key = re.sub(r"\W", "", r["title"])[:30]
            if key in seen or not (start <= r["when"] < end) or not DEAL_RE.search(r["title"]):
                continue
            if not re.search(helpers.store_pattern(name), r["title"], re.I):
                continue  # 標題沒提到這家，多半不相關
            seen.add(key)
            t = r["title"]
            cat = ("draws" if re.search(helpers.DRAW_RE, t)
                   else "coupons" if re.search(helpers.COUPON_RE, t) else "sales")
            pm = helpers.PRICE_RE.search(t)
            rm = helpers.RANGE_RE.search(t)
            items.append({
                "title": t, "tag": "賣場", "category": cat, "store": name,
                "icon": helpers.find_icon(t, cat),
                "price": "$" + (pm.group(1) or pm.group(2)).replace(",", "") if pm else None,
                "valid": f"{rm.group(1)}–{rm.group(2)}" if rm else "效期未標示",
                "notes": [f"來源：{r['source']}"] if r["source"] else [],
                "codes": [], "link": r["link"], "ptt": None, "push": 0, "board": "",
                "posted": r["when"].astimezone(helpers.TZ).strftime("%m/%d %H:%M"),
            })
            n += 1
            if n >= PER_STORE:
                break
    return items
