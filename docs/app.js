// 每日好康懶人包 — 前端互動：已結束判斷、搜尋、隱藏已結束、複製代碼、頁籤高亮
(function () {
  var cards = [].slice.call(document.querySelectorAll('.card'));
  var now = new Date();
  var today = new Date(now.getFullYear(), now.getMonth(), now.getDate());

  // 效期 "11/27–11/29" → 結束日早於今天就標「已結束」
  cards.forEach(function (c) {
    var m = (c.dataset.valid || '').match(/[–-]\s*(\d{1,2})\/(\d{1,2})/);
    if (!m) return;
    var y = today.getFullYear(), mo = +m[1] - 1;
    if (mo - today.getMonth() > 6) y -= 1;      // 去年底的活動
    if (today.getMonth() - mo > 6) y += 1;      // 跨年活動
    if (new Date(y, mo, +m[2]) < today) c.classList.add('is-ended');
  });

  var q = document.getElementById('q');
  var hide = document.getElementById('hideEnded');
  try { if (hide && localStorage.getItem('hideEnded') === '1') hide.checked = true; } catch (e) {}
  function apply() {
    var kw = q ? q.value.trim().toLowerCase() : '';
    cards.forEach(function (c) {
      var off = (kw && c.dataset.q.indexOf(kw) < 0) || (hide && hide.checked && c.classList.contains('is-ended'));
      c.classList.toggle('hide', !!off);
    });
  }
  if (q) q.addEventListener('input', apply);
  if (hide) hide.addEventListener('change', function () {
    try { localStorage.setItem('hideEnded', hide.checked ? '1' : '0'); } catch (e) {}
    apply();
  });
  apply();

  // 複製優惠碼
  document.addEventListener('click', function (ev) {
    var b = ev.target.closest && ev.target.closest('.code');
    if (!b) return;
    var t = b.dataset.code;
    (navigator.clipboard ? navigator.clipboard.writeText(t) : Promise.reject()).then(function () {
      b.classList.add('ok'); b.textContent = '已複製 ✓';
      setTimeout(function () { b.classList.remove('ok'); b.textContent = t; }, 1400);
    }).catch(function () {});
  });

  // 捲動時高亮對應頁籤
  var tabs = {};
  [].forEach.call(document.querySelectorAll('.tab'), function (a) { tabs[a.getAttribute('href').slice(1)] = a; });
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        if (!en.isIntersecting) return;
        Object.keys(tabs).forEach(function (k) { tabs[k].classList.toggle('on', k === en.target.id); });
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    [].forEach.call(document.querySelectorAll('.sec'), function (s) { io.observe(s); });
  }
})();
