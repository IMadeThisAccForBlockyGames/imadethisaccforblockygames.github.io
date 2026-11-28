// 這筆刷哪張：依類別與金額計算各卡回饋
(function () {
  var D = window.CARD_DATA; if (!D) return;
  var cat = document.getElementById('cat'), amt = document.getElementById('amt'),
      lv2 = document.getElementById('lv2'), out = document.getElementById('result');
  var names = {}; D.cards.forEach(function (c) { names[c.id] = c.name; });
  function fmt(n) { return Math.floor(n).toLocaleString('zh-TW'); }
  function calc() {
    var c = D.categories.filter(function (x) { return x.id === cat.value; })[0];
    var a = Math.max(0, +amt.value || 0), hi = lv2.checked, rows = [];
    ['cube', 'richart'].forEach(function (id) {
      var r = c.rates[id], rate = hi ? r.l2 : r.l1;
      rows.push({ card: names[id], plan: r.plan, rate: rate, pts: a * rate / 100, note: '' });
    });
    var u = c.rates.unicard, base = hi ? 1 : 0.3;
    if (u.bonus) {
      [['簡單選', 2, 1000, ''], ['UP選', 3.5, 5000, '需達任務或每月 149 點訂閱']].forEach(function (p) {
        var bonus = Math.min(a * p[1] / 100, p[2]), pts = a * base / 100 + bonus;
        var capped = a * p[1] / 100 > p[2];
        rows.push({ card: names.unicard + '（' + p[0] + '）', plan: u.plan, rate: base + p[1], pts: pts,
                    note: (capped ? '加碼已達月上限 ' + fmt(p[2]) + ' 點。' : '') + p[3] });
      });
    } else {
      rows.push({ card: names.unicard, plan: u.plan, rate: base, pts: a * base / 100, note: '' });
    }
    rows.sort(function (x, y) { return y.pts - x.pts; });
    var best = rows[0].pts;
    out.innerHTML = rows.map(function (r, i) {
      return '<div class="rrow' + (r.pts === best && best > 0 ? ' best' : '') + '">' +
        '<div class="rc"><b>' + r.card + '</b><small>切換：' + r.plan + '・' + r.rate + '%</small>' +
        (r.note ? '<small class="rn">' + r.note + '</small>' : '') + '</div>' +
        '<div class="rv">' + (r.pts === best && best > 0 ? '<span class="crown">最划算</span>' : '') +
        '約 <b>' + fmt(r.pts) + '</b> 點</div></div>';
    }).join('');
  }
  [cat, amt, lv2].forEach(function (el) { el.addEventListener('input', calc); el.addEventListener('change', calc); });
  calc();
})();

// 蝦皮推廣連結轉換器
(function () {
  var C = window.SHOPEE_CFG; if (!C) return;
  var src = document.getElementById('src'), sub = document.getElementById('sub'),
      go = document.getElementById('go'), out = document.getElementById('out');
  function clean(u) {
    u = u.trim(); if (!u) return null;
    if (!/^https?:\/\//.test(u)) u = 'https://' + u;
    var x; try { x = new URL(u); } catch (e) { return { err: '不是有效網址' }; }
    if (!/(^|\.)shopee\.tw$/.test(x.hostname) || x.hostname === 's.shopee.tw') {
      if (/shp\.ee|s\.shopee\.tw/.test(x.hostname)) return { err: '短網址請先打開，再貼完整網址' };
      return { err: '不是蝦皮網址' };
    }
    return { url: x.origin + x.pathname };
  }
  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  go.addEventListener('click', function () {
    var lines = src.value.split(/\s+/).filter(Boolean).slice(0, 20);
    var s = (sub.value || '').replace(/[^\w-]/g, '').slice(0, 50);
    out.innerHTML = lines.map(function (l) {
      var c = clean(l); if (!c) return '';
      if (c.err) return '<div class="rrow"><div class="rc"><b>' + esc(l) + '</b><small class="rn">' + c.err + '</small></div></div>';
      var link = 'https://s.shopee.tw/an_redir?origin_link=' + encodeURIComponent(c.url) +
                 '&affiliate_id=' + C.affiliate_id + (s ? '&sub_id=' + s : '');
      return '<div class="rrow"><div class="rc" style="min-width:0"><small>' + esc(c.url) + '</small>' +
             '<b style="word-break:break-all;font-size:.85rem">' + esc(link) + '</b></div>' +
             '<span class="codebox"><button class="code" data-code="' + esc(link) + '">複製</button></span></div>';
    }).join('') || '<p class="empty">請貼上蝦皮連結</p>';
  });
})();

// 旅行 Pass 試算
(function () {
  var D = window.PASS_DATA; if (!D) return;
  var ps = document.getElementById('ps'), fx = document.getElementById('fx'), tr = document.getElementById('tr'),
      trw = document.getElementById('trw'), att = document.getElementById('att'), res = document.getElementById('pres'),
      note = document.getElementById('pnote');
  function cur() { return D.passes.filter(function (p) { return p.id === ps.value; })[0]; }
  function list(p) { return typeof p.attractions === 'string' ? D.sets[p.attractions] : p.attractions; }
  function sym(p) { return p.currency === 'JPY' ? '¥' : '₩'; }
  function n(v) { return Math.round(v).toLocaleString('zh-TW'); }
  function draw() {
    var p = cur(); fx.value = p.rate; note.textContent = p.note;
    trw.style.display = p.transport ? '' : 'none';
    att.innerHTML = list(p).map(function (a, i) {
      return '<label class="ai"><input type="checkbox" data-i="' + i + '"><span>' + a.n +
        (a.z ? ' <em class="z z' + a.z + '">' + a.z + ' 區</em>' : '') + '</span><b>' + sym(p) + n(a.p) + '</b></label>';
    }).join('');
    calc();
  }
  function calc() {
    var p = cur(), L = list(p), rate = +fx.value || 0, picked = [];
    [].forEach.call(att.querySelectorAll('input:checked'), function (c) { picked.push(L[+c.dataset.i]); });
    var used = picked;
    if (p.type === 'pick') {
      var A = picked.filter(function (a) { return a.z === 'A'; }).sort(function (x, y) { return y.p - x.p; }).slice(0, p.pickA);
      var B = picked.filter(function (a) { return a.z === 'B'; }).sort(function (x, y) { return y.p - x.p; }).slice(0, p.pickB);
      used = A.concat(B);
    }
    var total = used.reduce(function (s, a) { return s + a.p; }, 0) + (p.transport ? (+tr.value || 0) : 0);
    var diff = total - p.price, s = sym(p);
    var verdict = diff > 0 ? '<span class="good">省下 ' + s + n(diff) + '（約 NT$' + n(diff * rate) + '）</span>'
                : diff < 0 ? '<span class="bad">多花 ' + s + n(-diff) + '（約 NT$' + n(-diff * rate) + '），不如單買</span>'
                : '<span>剛好打平</span>';
    var extra = (p.type === 'pick' && picked.length > used.length) ?
      '<small>已勾選 ' + picked.length + ' 個，這張票只能用 ' + (p.pickA + p.pickB) + ' 個（A 區 ' + p.pickA + '、B 區 ' + p.pickB + '），只計原價最高的組合。</small>' : '';
    res.innerHTML = '<div class="prow"><span>原價合計' + (p.transport ? '（含交通）' : '') + '</span><b>' + s + n(total) + '</b></div>' +
      '<div class="prow"><span>票券價格</span><b>' + s + n(p.price) + '</b></div>' +
      '<div class="verdict">' + (picked.length ? verdict : '勾選你要去的景點') + '</div>' + extra;
  }
  ps.addEventListener('change', draw); att.addEventListener('change', calc);
  [fx, tr].forEach(function (el) { el.addEventListener('input', calc); });
  draw();
})();
