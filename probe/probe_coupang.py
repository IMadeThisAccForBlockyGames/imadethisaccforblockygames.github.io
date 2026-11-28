"""一次性測試：GitHub 伺服器能否讀取酷澎搜尋頁與商品資料。結果寫入 probe/result.txt"""
import re, requests, json, pathlib
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
     "Accept-Language": "zh-TW,zh;q=0.9", "Accept": "text/html,application/xhtml+xml"}
out = []
for url in ["https://www.tw.coupang.com/", "https://www.tw.coupang.com/search?q=%E8%A1%9B%E7%94%9F%E7%B4%99"]:
    try:
        r = requests.get(url, headers=H, timeout=30)
        t = r.text
        out.append(f"{url}\n status={r.status_code} len={len(t)} title={re.search(r'<title>(.*?)</title>', t, re.S).group(1)[:60] if '<title>' in t else '-'}"
                   f" products={t.count('/products/')} prices={len(re.findall(r'[$＄][0-9,]{2,}', t))} next_data={'__NEXT_DATA__' in t}"
                   f" blocked={'Access Denied' in t or 'captcha' in t.lower()}")
    except Exception as e:
        out.append(f"{url}\n ERROR {e}")
pathlib.Path("probe/result.txt").write_text("\n".join(out), encoding="utf-8")
print("\n".join(out))
