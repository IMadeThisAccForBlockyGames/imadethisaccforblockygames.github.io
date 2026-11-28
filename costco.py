"""熱門專題：好市多官網優惠（黑色購物週 / 本期優惠商品），含商品圖、特價、原價、限購。

資料來源：costco.com.tw 公開的分類頁資料（與網頁顯示相同）。
每次執行會把目前上架的優惠累積到 docs/topics/<slug>.json（依商品編號＋活動起日去重），
所以過去幾天公布、已下架的品項也會留在專題頁上。

用法：python costco.py
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import sys
import time

import requests

TZ = dt.timezone(dt.timedelta(hours=8))
BASE = "https://www.costco.com.tw"
API = BASE + "/rest/v2/taiwan/products/search"
ROOT = pathlib.Path(__file__).resolve().parent
TOPICS = ROOT / "docs" / "topics"

# slug, 分類代碼, 專題名稱, 說明
CATEGORIES = [
    ("costco-black-friday", "Hero_wowitem", "好市多黑色購物週 每日特價",
     "好市多官網「黑色購物週」優惠，每天自動更新：商品圖、特價、原價、省多少、限購一次看。"),
    ("costco-hot-buys", "hot-buys", "好市多本期優惠商品",
     "好市多官網「優惠商品」全部品項，含折扣金額與優惠期限。"),
]

S = requests.Session()
S.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/131.0 Safari/537.36",
    "Accept": "application/json",
    "Accept-Language": "zh-TW,zh;q=0.9",
    "Referer": BASE + "/",
})


def fetch_category(cat: str) -> list[dict]:
    out, page = [], 0
    while True:
        r = S.get(API, params={
            "fields": "FULL", "query": f":relevance:allCategories:{cat}", "pageSize": 100,
            "currentPage": page, "lang": "zh_TW", "curr": "TWD"}, timeout=30)
        r.raise_for_status()
        j = r.json()
        out += j.get("products") or []
        pg = j.get("pagination") or {}
        page += 1
        if page >= pg.get("totalPages", 1) or page > 20:
            break
        time.sleep(1)
    return out


def to_local(iso: str | None) -> str | None:
    if not iso:
        return None
    t = dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(TZ)
    return t.isoformat(timespec="minutes")


def pick_image(p: dict) -> str | None:
    imgs = p.get("images") or []
    for fmt in ("product", "zoom", "thumbnail"):
        for im in imgs:
            if im.get("format") == fmt and im.get("url"):
                u = im["url"]
                return u if u.startswith("http") else BASE + u
    return None


def normalize(p: dict) -> dict | None:
    price = (p.get("price") or {}).get("value")
    base = (p.get("basePrice") or {}).get("value")
    cd = p.get("couponDiscount") or {}
    disc = cd.get("discountValue") or 0
    if price is None:
        return None
    if not base or base <= price:
        base = price + disc if disc else None
    save = (base - price) if base else None
    start = to_local(cd.get("discountStartDate") or p.get("discountStartDate"))
    end = to_local(cd.get("discountEndDate") or p.get("discountEndDate"))
    limit = cd.get("maxQtyDiscount") or p.get("maxOrderQuantity")
    return {
        "code": str(p.get("code")),
        "name": (p.get("name") or "").strip(),
        "price": int(price),
        "base": int(base) if base else None,
        "save": int(save) if save else None,
        "pct": round(save / base * 100) if save and base else None,
        "limit": int(limit) if limit and int(limit) < 99 else None,
        "start": start,
        "end": end,
        "img": pick_image(p),
        "url": BASE + p["url"] if p.get("url") else f"{BASE}/p/{p.get('code')}",
        "online": bool(p.get("purchasable")),
    }


def update(slug: str, cat: str, title: str, desc: str) -> dict:
    TOPICS.mkdir(parents=True, exist_ok=True)
    path = TOPICS / f"{slug}.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"items": {}}
    items: dict = old.get("items", {})
    now = dt.datetime.now(TZ).isoformat(timespec="minutes")
    ok = True
    try:
        raw = fetch_category(cat)
    except Exception as err:  # 被擋或暫時失敗：保留舊資料
        print(f"[{slug}] 抓取失敗，保留舊資料：{err}", file=sys.stderr)
        raw, ok = [], False
    live = set()
    for p in raw:
        it = normalize(p)
        if not it:
            continue
        key = f"{it['code']}@{(it['start'] or '')[:10]}"
        live.add(key)
        prev = items.get(key, {})
        it["first_seen"] = prev.get("first_seen", now)
        items[key] = it
    if ok:
        for k, v in items.items():
            v["live"] = k in live
    data = {"slug": slug, "category": cat, "title": title, "desc": desc,
            "updated": now if ok else old.get("updated"), "items": items}
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[{slug}] 目前上架 {len(live)} 項，累積 {len(items)} 項")
    return data


def main():
    for c in CATEGORIES:
        update(*c)


if __name__ == "__main__":
    main()
