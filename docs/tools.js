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
