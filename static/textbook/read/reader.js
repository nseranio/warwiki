(function () {
  var $ = function (s) { return document.querySelector(s); };
  var body = document.body, side = $('#side'), menu = $('#menu');

  // Contents drawer on small screens.
  function drawer(open) { body.classList.toggle('open', open); menu.setAttribute('aria-expanded', open); }
  menu.addEventListener('click', function () { drawer(!body.classList.contains('open')); });
  $('#scrim').addEventListener('click', function () { drawer(false); });
  side.addEventListener('click', function (e) { if (e.target.closest('a')) drawer(false); });
  var here = side.querySelector('.here');
  if (here) side.scrollTop = Math.max(0, here.offsetTop - side.clientHeight / 3);

  // Light and dark.
  $('#theme').addEventListener('click', function () {
    var cur = document.documentElement.dataset.theme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
    var next = cur === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = next;
    try { localStorage.setItem('wtb-theme', next); } catch (e) {}
  });

  // Reading progress and the current section in the side list.
  var prog = $('#prog'), heads = [].slice.call(document.querySelectorAll('.ch h2[id]'));
  var links = {};
  [].forEach.call(side.querySelectorAll('.secs a'), function (a) { links[a.getAttribute('href').slice(1)] = a; });
  var tick = false;
  function onScroll() {
    tick = false;
    var max = document.documentElement.scrollHeight - innerHeight;
    if (document.querySelector('.ch')) prog.style.width = (max > 0 ? Math.min(100, scrollY / max * 100) : 0) + '%';
    var cur = null;
    for (var i = 0; i < heads.length; i++) { if (heads[i].getBoundingClientRect().top < 120) cur = heads[i].id; else break; }
    for (var k in links) links[k].classList.toggle('on', k === cur);
  }
  addEventListener('scroll', function () { if (!tick) { tick = true; requestAnimationFrame(onScroll); } }, { passive: true });
  onScroll();

  // Search: chapter titles, section headings and text.
  var q = $('#q'), hits = $('#hits'), data = null, loading = false, sel = -1;
  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function load() {
    if (data || loading) return; loading = true;
    fetch(WTB.base + '/search.json').then(function (r) { return r.json(); }).then(function (d) {
      d.s.forEach(function (s) { s.lh = s.h.toLowerCase(); s.lx = s.x.toLowerCase(); });
      data = d; run();
    });
  }
  function mark(text, terms) {
    var out = esc(text);
    terms.forEach(function (t) { out = out.replace(new RegExp('(' + t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'ig'), '<mark>$1</mark>'); });
    return out;
  }
  function run() {
    var v = q.value.trim().toLowerCase();
    if (v.length < 2) { hits.hidden = true; return; }
    if (!data) { hits.hidden = false; hits.innerHTML = '<p>Loading…</p>'; return; }
    var terms = v.split(/\s+/).filter(Boolean), res = [];
    Object.keys(data.ch).forEach(function (n) {
      var t = data.ch[n][0].toLowerCase();
      if (terms.every(function (x) { return t.indexOf(x) > -1; })) res.push({ score: 100, u: data.ch[n][1], b: n + '. ' + data.ch[n][0], sm: 'Chapter', sn: '' });
    });
    data.s.forEach(function (s) {
      var inH = terms.every(function (x) { return s.lh.indexOf(x) > -1; });
      if (!inH && !terms.every(function (x) { return s.lh.indexOf(x) > -1 || s.lx.indexOf(x) > -1; })) return;
      var at = Math.max(0, s.lx.indexOf(terms[0]) - 60), sn = '';
      if (!inH || s.lx.indexOf(terms[0]) > -1) sn = (at ? '… ' : '') + s.x.substr(at, 150) + ' …';
      var n = 0; terms.forEach(function (x) { n += s.lx.split(x).length - 1; });
      res.push({ score: (inH ? 50 : 0) + Math.min(n, 20), u: s.u, b: s.h, sm: s.c + '. ' + data.ch[s.c][0], sn: sn });
    });
    res.sort(function (a, b) { return b.score - a.score; });
    sel = -1;
    hits.innerHTML = res.length ? res.slice(0, 30).map(function (r) {
      return '<a href="' + r.u + '"><small>' + esc(r.sm) + '</small><b>' + mark(r.b, terms) + '</b>' + (r.sn ? '<span>' + mark(r.sn, terms) + '</span>' : '') + '</a>';
    }).join('') : '<p>Nothing found.</p>';
    hits.hidden = false;
  }
  q.addEventListener('focus', load);
  q.addEventListener('input', function () { load(); run(); });
  q.addEventListener('keydown', function (e) {
    var as = hits.querySelectorAll('a');
    if (e.key === 'Escape') { hits.hidden = true; q.blur(); }
    else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault(); if (!as.length) return;
      sel = (sel + (e.key === 'ArrowDown' ? 1 : -1) + as.length) % as.length;
      [].forEach.call(as, function (a, i) { a.classList.toggle('on', i === sel); });
      as[sel].scrollIntoView({ block: 'nearest' });
    } else if (e.key === 'Enter' && as.length) { location.href = as[Math.max(sel, 0)].href; }
  });
  document.addEventListener('click', function (e) { if (!e.target.closest('.find')) hits.hidden = true; });
  document.addEventListener('keydown', function (e) {
    if (e.key === '/' && !/input|textarea/i.test(document.activeElement.tagName)) { e.preventDefault(); q.focus(); }
  });
})();
