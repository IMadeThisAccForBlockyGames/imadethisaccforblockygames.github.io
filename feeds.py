"""收集新聞媒體官方 RSS（含摘要），累積到 cache/feeds.json，保留 3 天。

媒體 RSS 只保留最新幾十則，所以由 .github/workflows/feeds.yml 每小時執行一次。
每日懶人包用它來：1) 幫新聞卡片補上說明與原文連結 2) 找出更多優惠新聞。
"""
from __future__ import annotations

import datetime as dt
import email.utils
import html
import json
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

import requests

TZ = dt.timezone(dt.timedelta(hours=8))
ROOT = pathlib.Path(__file__).resolve().parent
CACHE = ROOT / "cache" / "feeds.json"
KEEP_DAYS = 3

FEEDS = [
    ("自由時報", "https://news.ltn.com.tw/rss/life.xml"),
    ("自由時報", "https://news.ltn.com.tw/rss/business.xml"),
    ("ETtoday", "https://feeds.feedburner.com/ettoday/realtime"),
    ("ETtoday", "https://feeds.feedburner.com/ettoday/finance"),
]

UA = {"User-Agent": "Mozilla/5.0 (daily-deals-bot)"}


def clean(desc: str) -> str:
    desc = re.sub(r"<a [^>]*>.*?</a>", "", desc or "", flags=re.S)   # 去掉「詳全文」連結
    desc = re.sub(r"<[^>]+>", " ", desc)
    desc = html.unescape(desc)
    desc = re.sub(r"\s+", " ", desc).strip()
    return desc.rstrip("…").rstrip(".").strip()


def parse(xml_text: str, source: str) -> list[dict]:
    out = []
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return out
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        link = (it.findtext("link") or "").strip()
        try:
            when = email.utils.parsedate_to_datetime(it.findtext("pubDate") or "")
        except (TypeError, ValueError):
            continue
        if not title or not link:
            continue
        out.append({"title": title, "link": link, "desc": clean(it.findtext("description") or ""),
                    "source": source, "when": when.astimezone(TZ).isoformat(timespec="minutes")})
    return out


def load() -> dict:
    if CACHE.exists():
        return json.loads(CACHE.read_text(encoding="utf-8"))
    return {}


def main():
    cache = load()
    added = 0
    for source, url in FEEDS:
        try:
            r = requests.get(url, headers=UA, timeout=20)
            r.raise_for_status()
        except Exception as err:
            print(f"{url}: {err}", file=sys.stderr)
            continue
        for it in parse(r.content.decode("utf-8", "replace"), source):
            if it["link"] not in cache:
                added += 1
            cache[it["link"]] = it
    cutoff = dt.datetime.now(TZ) - dt.timedelta(days=KEEP_DAYS)
    cache = {k: v for k, v in cache.items() if dt.datetime.fromisoformat(v["when"]) >= cutoff}
    CACHE.parent.mkdir(exist_ok=True)
    CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"新增 {added} 則，快取共 {len(cache)} 則")


def window(start: dt.datetime, end: dt.datetime) -> list[dict]:
    """取出區間內的 RSS 文章（when 轉回 datetime）。"""
    out = []
    for v in load().values():
        w = dt.datetime.fromisoformat(v["when"])
        if start <= w < end:
            out.append({**v, "when": w})
    return out


if __name__ == "__main__":
    main()
