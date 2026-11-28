"""離線測試：用假的 PTT 頁面驗證解析與產生網頁流程（不連網）。
執行：python tests/test_offline.py
"""
import datetime as dt
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import scraper  # noqa: E402
import render  # noqa: E402

TZ = scraper.TZ
END = dt.datetime(2026, 11, 27, 17, tzinfo=TZ)
t = lambda h: int((END - dt.timedelta(hours=h)).timestamp())  # noqa: E731

POSTS = [  # (ts, 推文, 標題, 內文)
    (t(1), "爆", "[情報] 頂呱呱 黑五分享桶 $449",
     "活動期間：11/26~11/30\n原價681元，全台門市（機場店除外）\nhttps://www.dingguagua.com.tw/news\n"),
    (t(3), "35", "[情報] 酷澎 AirTag 4入 2755元", "一個688\nhttps://www.coupang.com/vp/products/123\n"),
    (t(5), "12", "[分享] KKday 黑五 5折券", "優惠碼：BF2026TW\n11/27 12:00 開搶\nhttps://www.kkday.com/zh-tw/promo\n"),
    (t(8), "8", "[情報] 全家 填問卷送霜淇淋", "11/25-12/1 填完問卷抽 100 名\n"),
    (t(10), "", "[問題] 這個券還能用嗎", "請問…"),
    (t(12), "3", "[情報] 蝦皮 ARIEL 洗衣精 57元", "用65%券後\nhttps://s.shopee.tw/abc\n"),
    (t(30), "5", "[情報] 太舊不該出現", "x"),
]


def index_html():
    rows = "".join(
        f'<div class="r-ent"><div class="nrec"><span>{p}</span></div>'
        f'<div class="title"><a href="/bbs/Lifeismoney/M.{ts}.A.ABC.html">{title}</a></div></div>'
        for ts, p, title, _ in sorted(POSTS))
    sep = ('<div class="r-list-sep"></div><div class="r-ent"><div class="title">'
           '<a href="/bbs/Lifeismoney/M.1500000000.A.PIN.html">[公告] 置底</a></div></div>')
    return f'<div class="btn-group-paging"><a>‹ 上頁</a></div><div class="r-list-container">{rows}{sep}</div>'


def article_html(body):
    links = "".join(f'<a href="{ln}">{ln}</a>' for ln in body.split("\n") if ln.startswith("http"))
    return (f'<div id="main-content"><div class="article-metaline">作者 x</div>{body}{links}'
            f'\n--\n<span class="f2">※ 發信站</span><div class="push">推 好</div></div>')


def fake_get(url, tries=3):
    if url.endswith("index.html"):
        return index_html()
    for ts, _, _, body in POSTS:
        if f"M.{ts}." in url:
            return article_html(body)
    return ""


def main():
    scraper.get = fake_get
    scraper.BOARDS = ["Lifeismoney"]
    data = scraper.run(END.date())
    s = data["sections"]
    assert data["scanned"] == 6, data["scanned"]          # 太舊的、置底的不算
    assert data["count"] == 5, data["count"]              # [問題] 被排除
    allitems = sum(s.values(), [])
    top = s["picks"][0]
    assert top["store"] == "頂呱呱" and top["price"] == "$449" and top["valid"] == "11/26–11/30", top
    kk = next(i for i in allitems if i["store"] == "KKday")
    assert kk["codes"] == ["BF2026TW"] and kk["category"] == "coupons", kk
    fm = next(i for i in allitems if i["store"] == "全家")
    assert fm["category"] == "draws", fm
    cp = next(i for i in allitems if i["store"] == "酷澎")
    assert cp["link"].startswith("https://www.coupang.com") and cp["icon"] == "📱", cp

    with tempfile.TemporaryDirectory() as tmp:
        render.DOCS = pathlib.Path(tmp)
        render.DATA = render.DOCS / "data"
        render.DATA.mkdir()
        import json
        (render.DATA / "2026-11-27.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        render.main()
        page = (render.DOCS / "index.html").read_text(encoding="utf-8")
        assert "11/27 好康懶人包" in page and "BF2026TW" in page
        assert "2026-11-27.html" in (render.DOCS / "archive.html").read_text(encoding="utf-8")
        (pathlib.Path(__file__).parent / "preview.html").write_text(
            page.replace('href="style.css"', 'href="../docs/style.css"'), encoding="utf-8")
    print("全部測試通過")


if __name__ == "__main__":
    main()
