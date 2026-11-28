# 每日好康懶人包

每天台北時間 17:05 自動抓取 PTT 省錢（Lifeismoney）、電子優惠券（e-coupon）、超商（CVS）、行動支付（MobilePay）等看板過去 24 小時（前一天 17:00 ~ 當天 17:00）的 `[情報]`、`[分享]` 文章，
再加上各大賣場／通路（全聯、家樂福、好市多、7-11、全家、momo、PChome、蝦皮、酷澎、麥當勞…共 28 家）透過 Google 新聞 RSS 找到的近 24 小時優惠新聞，
分成四區產生靜態網頁，發佈在 GitHub Pages：

| 區塊 | 規則 |
|---|---|
| 💥 今日超值精選 | 推文數最高的前幾則（最多 8 則、最多佔全部 1/3） |
| 🧧 優惠券情報 | 標題含 券／優惠碼／回饋／點數／免運… |
| 🛍️ 限時特價 | 其餘特價情報 |
| 🎟️ 每日抽獎區 | 標題含 抽獎／轉盤／問卷… |

每則會整理：店家、效期、價格、內文重點、優惠碼、原連結、PTT 原文連結、推文數。

## 網址
- 最新一期：`https://<帳號>.github.io/deals/`
- 指定日期：`https://<帳號>.github.io/deals/2026-11-27.html`
- 月曆總覽：`/archive.html`，RSS：`/feed.xml`

## 第一次設定
1. Settings → Pages → Source 選 **Deploy from a branch**，Branch 選 `main`、資料夾選 `/docs`。
2. Actions → 「每日好康懶人包」→ **Run workflow**，先手動跑一次產生第一期（可填日期補抓過去幾天）。
3. 之後每天自動更新。

## 本機執行
```bash
pip install -r requirements.txt
python scraper.py            # 或 python scraper.py 2026-11-27
python render.py
python tests/test_offline.py # 離線測試
```

## 調整
- `scraper.py` 的 `STORES`／`ICONS`／`DRAW_RE`／`COUPON_RE` 可自行增加店家、圖示與分類關鍵字。
- `sources_news.py` 的 `RETAILERS` 可增減賣場；`NEWS_PER_STORE` 控制每家最多幾則（預設 3）；`NEWS=0` 可關閉。
- 環境變數 `PTT_BOARDS`（逗號分隔）可增減看板，例如 `Lifeismoney,e-coupon,CVS`。
