"""旅遊攻略頁面：/travel/ 總覽、/travel/<slug>/ 單篇。內容依官方與旅遊平台公開資訊整理，不是親身遊記。"""
from __future__ import annotations

import html
import json
import pathlib

e = html.escape
ROOT = pathlib.Path(__file__).resolve().parent
DATA = ROOT / "tools_data" / "travel.json"

ART = {
    "osaka": """<svg viewBox="0 0 320 150" aria-hidden="true"><rect width="320" height="150" fill="#fdf3e3"/>
<circle cx="262" cy="34" r="16" fill="#ffd43b"/><path d="M0 120 Q80 105 160 118 T320 112 V150 H0Z" fill="#cde7f0"/>
<g fill="#fff" stroke="#3f2a22" stroke-width="2.5"><rect x="70" y="72" width="60" height="44"/><path d="M60 74 L100 50 L140 74Z" fill="#7ec4a8"/>
<rect x="80" y="44" width="40" height="18"/><path d="M72 46 L100 28 L128 46Z" fill="#7ec4a8"/><rect x="92" y="92" width="16" height="24" fill="#e4572e"/></g>
<g stroke="#3f2a22" stroke-width="2.5" fill="none"><path d="M210 116 L222 40 L234 116"/><path d="M214 86 H230 M218 62 H226"/><rect x="214" y="30" width="16" height="12" fill="#ffb4c1"/></g>
<g fill="#e4572e"><circle cx="180" cy="128" r="3"/><circle cx="196" cy="131" r="3"/></g></svg>""",
    "busan": """<svg viewBox="0 0 320 150" aria-hidden="true"><rect width="320" height="150" fill="#eaf4fb"/>
<circle cx="56" cy="34" r="15" fill="#ffd43b"/><path d="M0 100 H320 V150 H0Z" fill="#7cc0e3"/>
<g stroke="#3f2a22" stroke-width="2.5" fill="none"><path d="M20 100 Q90 40 160 100 Q230 40 300 100"/><path d="M90 66 V100 M230 66 V100"/>
<path d="M40 100 L90 66 M140 100 L90 66 M180 100 L230 66 M280 100 L230 66"/></g>
<g fill="#fff" stroke="#3f2a22" stroke-width="2.5"><rect x="250" y="40" width="14" height="60"/><rect x="268" y="56" width="12" height="44"/></g>
<path d="M30 120 q10 -6 20 0 t20 0" stroke="#fff" stroke-width="3" fill="none"/><path d="M200 128 q10 -6 20 0 t20 0" stroke="#fff" stroke-width="3" fill="none"/></svg>""",
}


def load():
    return json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else {"guides": []}


def stat(label, value):
    return f'<div class="st"><small>{e(label)}</small><b>{e(value)}</b></div>'


def index_page(head, foot, T, data) -> str:
    rel = "../"
    countries = sorted({g["country"] for g in data["guides"]})
    chips = f'<button class="chip on" data-c="">{T("全部", "All")}</button>' + "".join(
        f'<button class="chip" data-c="{e(c)}">{e(c)}</button>' for c in countries)
    cards = "".join(f"""<a class="guide" href="{g['slug']}/" data-c="{e(g['country'])}">
<div class="gart">{ART.get(g['art'], '')}</div><div class="gbd"><small>{e(g['region'])}</small><h2>{e(g['title'])}</h2>
<p>{e(g['summary'])}</p><div class="gtags">{''.join(f'<span>{e(t)}</span>' for t in g['tags'])}</div>
<div class="gstats">{stat('建議天數', g['days'])}{stat('票券價格', g['pass'])}</div>
<div class="gfoot">{T("查看旅遊攻略", "Read guide")}<span>→</span></div></div></a>""" for g in data["guides"])
    return head("旅遊攻略｜每日好康懶人包", rel, "票券怎麼用最划算的旅遊攻略") + f"""
<section class="page-h"><h1>{T("旅遊攻略", "Travel Guides")}</h1><p>{T("票券怎麼買、景點怎麼排，把錢花在刀口上。", "Which passes to buy and how to route your day.")}</p></section>
<div class="chips">{chips}</div><p class="note">共 {len(data['guides'])} 篇攻略</p>
<div class="guides">{cards}</div>
<script>
document.querySelectorAll('.chip').forEach(function(b){{b.onclick=function(){{
document.querySelectorAll('.chip').forEach(function(x){{x.classList.remove('on')}});b.classList.add('on');
document.querySelectorAll('.guide').forEach(function(g){{g.style.display=(!b.dataset.c||g.dataset.c===b.dataset.c)?'':'none'}});}}}});
</script>""" + foot(rel)


def guide_page(head, foot, T, g, updated) -> str:
    rel = "../../"
    plan = "".join(f'<li><span class="pt">{e(p["t"])}</span><div><b>{e(p["n"])}</b><p>{e(p["d"])}</p></div></li>' for p in g["plan"])
    tips = "".join(f"<li>{e(t)}</li>" for t in g["tips"])
    return head(f"{g['title']}｜旅遊攻略", rel, g["summary"]) + f"""
<nav class="pager"><a class="pg" href="../">‹ {T("旅遊攻略", "Travel Guides")}</a><span></span><span></span></nav>
<article class="gpage"><div class="gart big">{ART.get(g['art'], '')}</div>
<small class="greg">{e(g['region'])}</small><h1>{e(g['title'])}</h1><p class="lead">{e(g['summary'])}</p>
<div class="gstats">{stat('建議天數', g['days'])}{stat('票券價格', g['pass'])}{stat('照這樣排可省', g['save'])}</div>
<h2>{T("行程怎麼排", "Suggested route")}</h2><ol class="plan">{plan}</ol>
<h2>{T("出發前提醒", "Before you go")}</h2><ul class="tips">{tips}</ul>
<a class="tbtn" href="{g['tool']}">{T("用試算工具算算看", "Try the calculator")} ↗</a>
<p class="fine">本文依官方與旅遊平台公開資訊整理（整理日 {e(updated)}），票價與營業時間以官方公告為準。</p></article>""" + foot(rel)


def build(write, docs: pathlib.Path, head, foot, T):
    data = load()
    if not data["guides"]:
        return
    write(docs / "travel" / "index.html", index_page(head, foot, T, data))
    for g in data["guides"]:
        write(docs / "travel" / g["slug"] / "index.html", guide_page(head, foot, T, g, data["updated"]))
