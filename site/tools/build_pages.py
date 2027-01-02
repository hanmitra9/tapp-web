import re
"""Build the sub-pages (campaigns, privacy, terms) with the shared header/footer. Run: python3 site/tools/build_pages.py"""
import json, os, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'src' / 'generator'))
from footer import footer, CSS as FOOT_CSS
SITE_URL = os.environ.get('SITE_URL', 'https://tappcreators.com').rstrip('/')
ROOT = pathlib.Path(__file__).resolve().parents[1]

def head(title, desc, path='', extra=''):
    return f'''<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#07070A">
<link rel="icon" href="assets/tapp-mark.svg" type="image/svg+xml">
<link rel="icon" href="assets/icons/favicon-48.png" sizes="48x48" type="image/png">
<link rel="icon" href="assets/icons/icon-192.png" sizes="192x192" type="image/png">
<link rel="icon" href="assets/icons/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="assets/icons/apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<meta property="og:type" content="website">
<meta property="og:site_name" content="TAPP">
<meta property="og:locale" content="id_ID">
<meta property="og:image" content="__SITE_URL__/assets/og-image.png?v=5">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="__SITE_URL__/{path}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="__SITE_URL__/{path}">
<link rel="preload" href="assets/fonts/Geist-Variable.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/site.css">
{extra}</head>
<body>
<div class="wrap">
<div class="glow-top" aria-hidden="true"></div>'''

# Webinar is hidden for now (registrations stay in public.webinar_registrations); True brings back nav, page and sitemap.
SHOW_WEBINAR = False

def header(active):
    on = lambda k: ' on' if k == active else ''
    wb = f'<a class="nl{on("webinar")}" href="webinar.html">Webinar</a>' if SHOW_WEBINAR else ''
    wbm = '{wbm}' if SHOW_WEBINAR else ''
    return f'''<header class="top">
  <a class="logo" href="index.html" aria-label="TAPP beranda"><img src="assets/tapp-mark.svg" alt=""></a>
  <nav><a class="nl{on('campaigns')}" href="campaigns.html">Campaigns</a>{wb}<a class="nl" href="index.html#alur">Cara Kerja</a><a class="nl{on('blog')}" href="blog.html">Blog</a><a class="nl{on('contact')}" href="contact.html">Contact</a><a class="nl" href="#app:/login">Log In</a></nav>
  <a class="btn" href="#app:/register" style="height: 42px; padding: 0 20px; font-size: 14px">Sign Up</a>
  <button type="button" class="hb" aria-label="Buka menu" aria-expanded="false" aria-controls="mmenu"><span></span><span></span></button>
  <div class="mmenu" id="mmenu"><nav class="mm-links"><a href="campaigns.html">Campaigns</a>{wbm}<a href="index.html#alur">Cara Kerja</a><a href="blog.html">Blog</a><a href="contact.html">Contact</a></nav><div class="mm-act"><a class="mm-btn ghost" href="#app:/login">Log In</a><a class="mm-btn pri" href="#app:/register">Sign Up</a></div></div>
</header>'''

FOOT = footer('assets/tapp-mark.svg', 'index.html') + '''
</div>
<script src="assets/config.js"></script>
<script src="assets/links.js?v=8"></script>'''

# ───────────────────────────── Campaigns (live) ─────────────────────────────
CAMPAIGNS = head('TAPP | Clip Jadi Penghasilan', 'Daftar campaign yang sedang dibuka di TAPP: tarif per 1.000 views, minimal views, dan platform.', 'campaigns', '<style>.explore.done{margin-top:56px}.cc-done .cc-media .bn{filter:saturate(.85)}</style>\n') + header('campaigns') + '''
<main class="cp">
  <section class="feat" id="feat" aria-roledescription="carousel" aria-label="Campaign unggulan">
    <div class="feat-track" id="featTrack"><div class="feat-slide sk"></div></div>
    <div class="feat-ui" id="featUi" hidden>
      <div class="feat-bars" id="featBars"></div>
      <div class="feat-nav"><span class="feat-count tab" id="featCount"></span><button type="button" id="featPrev" aria-label="Sebelumnya">&#8249;</button><button type="button" id="featNext" aria-label="Berikutnya">&#8250;</button></div>
    </div>
  </section>

  <section class="stats" id="stats" aria-label="Ringkasan"><div class="st sk"></div><div class="st sk"></div><div class="st sk"></div></section>

  <section class="explore" aria-labelledby="exploreTitle">
    <div class="ex-head">
      <div><h2 id="exploreTitle">Jelajahi Semua Campaign</h2><p id="exCount" class="ex-sub">Memuat campaign…</p></div>
    </div>
    <div class="ex-bar" role="search">
      <label class="ex-search"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg><input id="q" type="search" placeholder="Cari campaign atau brand" aria-label="Cari campaign atau brand" autocomplete="off"></label>
      <label class="ex-sel"><span class="sr">Kategori</span><select id="cat" aria-label="Kategori"><option value="all">Semua kategori</option></select></label>
      <label class="ex-sel"><span class="sr">Urutkan</span><select id="sort" aria-label="Urutkan"><option value="new">Terbaru</option><option value="rate">Tarif tertinggi</option><option value="end">Segera berakhir</option><option value="budget">Budget terbanyak</option></select></label>
      <div class="ex-plat" role="group" aria-label="Filter platform" id="plat"></div>
    </div>
    <div id="list" class="grid" aria-live="polite"></div>
  </section>

  <section class="explore done" id="doneSec" aria-labelledby="doneTitle" hidden>
    <div class="ex-head"><div><h2 id="doneTitle">Campaign Selesai</h2><p class="ex-sub">Brand yang sudah menjalankan campaign bersama creator TAPP.</p></div></div>
    <div id="doneList" class="grid"></div>
  </section>
</main>
''' + FOOT + r'''
<script>
(function () {
  var c = window.TAPP_CONFIG || {};
  var $ = function (id) { return document.getElementById(id); };
  var ICON = {
    tiktok: '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M16.6 5.8A4.3 4.3 0 0 1 15 3.2h-2.7v11.6a2.3 2.3 0 1 1-2.4-2.3c.2 0 .5 0 .7.1V9.8a5.1 5.1 0 1 0 4.4 5V9.2c1 .7 2.2 1.1 3.5 1.1V7.6c-.8 0-1.6-.3-2.3-.8z"/></svg>',
    instagram: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r="1" fill="currentColor"/></svg>',
    youtube: '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M21.6 7.2a2.6 2.6 0 0 0-1.8-1.8C18.2 5 12 5 12 5s-6.2 0-7.8.4A2.6 2.6 0 0 0 2.4 7.2 27 27 0 0 0 2 12a27 27 0 0 0 .4 4.8 2.6 2.6 0 0 0 1.8 1.8C5.8 19 12 19 12 19s6.2 0 7.8-.4a2.6 2.6 0 0 0 1.8-1.8A27 27 0 0 0 22 12a27 27 0 0 0-.4-4.8zM10 15V9l5.2 3z"/></svg>'
  };
  var NAME = { tiktok: 'TikTok', instagram: 'Instagram', youtube: 'YouTube', x: 'X', facebook: 'Facebook', other: 'Lainnya' };
  var TYPE = { entertainment: 'Entertainment', brand: 'Brand', music: 'Music', podcast: 'Podcast', gaming: 'Gaming', sports: 'Sports', lifestyle: 'Lifestyle', education: 'Education', other: 'Lainnya' };
  var typeLabel = function (v) { return TYPE[v] || (v ? String(v).charAt(0).toUpperCase() + String(v).slice(1).replace(/_/g, ' ') : 'Lainnya'); };
  var nf = new Intl.NumberFormat('id-ID');
  var short = function (n) { return n >= 1e6 ? nf.format(Math.round(n / 1e5) / 10) + ' jt' : n >= 1000 ? nf.format(Math.round(n / 100) / 10) + 'K' : nf.format(n); };
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (m) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]; }); };
  var app = (c.APP_URL || '').replace(/\/$/, '');
  var hrefOf = function (k) { return c.APP_URL ? app + '/campaign/' + encodeURIComponent(k.id) : '#'; };
  var hasBanner = function (k) { return /^https:\/\//.test(k.banner_url || ''); };
  var daysLeft = function (k) { return k.submission_deadline ? Math.ceil((new Date(k.submission_deadline) - Date.now()) / 864e5) : null; };
  var deadline = function (k) { var d = daysLeft(k); return d == null ? 'Tanpa batas waktu' : d <= 0 ? 'Berakhir hari ini' : d + ' hari lagi'; };
  // Challenges (0071) show their total prize instead of a per-view rate; prize totals come from challenge_info.
  var prize = {};
  var isChal = function (k) { return k.content_type === 'challenge'; };
  var rateHtml = function (k, unit) { return isChal(k) ? 'Rp' + nf.format(prize[k.id] || 0) + '<small> total hadiah</small>' : 'Rp' + nf.format(k.cpm) + '<small> ' + unit + '</small>'; };
  var maxViews = function (k) { return k.max_earning_per_submission ? Math.round(k.max_earning_per_submission / k.cpm * 1000) : null; };
  var plats = function (k) { return (k.platforms || []).map(function (p) { return '<span class="pi" title="' + esc(NAME[p] || p) + '">' + (ICON[p] || esc(NAME[p] || p)) + '</span>'; }).join(''); };
  var art = function (k, big) {
    return '<div class="bn art"><span class="ring r1"></span><span class="ring r2"></span><span class="ring r3"></span><img class="mk" src="assets/tapp-mark-white.svg" alt="">' + (big || hasBanner(k) ? '' : '<span class="art-t">' + esc(k.title) + '</span>') + '</div>'
      + (hasBanner(k) ? '<img class="bn" src="' + esc(k.banner_url) + '" alt="" loading="' + (big ? 'eager' : 'lazy') + '" onerror="this.remove()">' : '');
  };
  var joined = function (k) {
    var n = k.creators_joined || 0, ini = (k.joined_initials || []).slice(0, 4);
    if (!n) return '<span class="jn"><span class="jn-t">Jadi creator pertama yang ikut</span></span>';
    return '<span class="jn"><span class="jn-av">' + ini.map(function (i) { return '<i>' + esc(i) + '</i>'; }).join('') + (n > ini.length ? '<i class="more">+' + short(n - ini.length) + '</i>' : '') + '</span><span class="jn-t"><b>' + nf.format(n) + '</b> creator ikut</span></span>';
  };
  var all = [], state = { q: '', cat: 'all', sort: 'new', plat: 'all' };

  // ── Featured carousel ──
  var fi = 0, timer = null, feat = [];
  function slide(k, i) {
    return '<article class="feat-slide' + (i === 0 ? ' on' : '') + '" aria-roledescription="slide" aria-label="' + (i + 1) + ' dari ' + feat.length + '">'
      + art(k, true) + '<div class="feat-shade"></div>'
      + '<div class="feat-body">'
      + '<div class="feat-meta"><span class="tag">' + esc(typeLabel(k.category)) + '</span><span class="brand"><img src="assets/tapp-mark-white.svg" alt="">' + esc(k.brand_name) + '</span>' + (k.status === 'ending' ? '<span class="tag warn">Segera berakhir</span>' : '') + '</div>'
      + '<h1 class="feat-t">' + esc(k.title) + '</h1>'
      + '<div class="feat-row tab"><span class="rate">' + rateHtml(k, '/ 1.000 views') + '</span><span class="sep"></span><span class="pl">' + plats(k) + '</span><span class="sep"></span><span class="dl">' + deadline(k) + '</span></div>'
      + joined(k)
      + '<div class="feat-cta"><a class="btn" href="' + hrefOf(k) + '">Ambil Campaign</a><a class="btn ghost" href="' + hrefOf(k) + '">Lihat Detail</a></div>'
      + '</div></article>';
  }
  function go(i) {
    if (!feat.length) return;
    fi = (i + feat.length) % feat.length;
    document.querySelectorAll('#featTrack .feat-slide').forEach(function (s, j) { s.classList.toggle('on', j === fi); });
    document.querySelectorAll('#featBars button').forEach(function (b, j) { b.classList.toggle('on', j === fi); b.classList.toggle('done', j < fi); b.setAttribute('aria-current', j === fi); });
    $('featCount').textContent = String(fi + 1).padStart(2, '0') + ' / ' + String(feat.length).padStart(2, '0');
    clearTimeout(timer); if (feat.length > 1) timer = setTimeout(function () { go(fi + 1); }, 6500);
  }
  function drawFeat() {
    feat = all.slice().sort(function (a, b) { return (hasBanner(b) - hasBanner(a)) || (b.cpm - a.cpm); }).slice(0, 5);
    if (!feat.length) { $('feat').classList.add('none'); $('featTrack').innerHTML = '<div class="feat-slide on">' + art({ title: '' }, true) + '<div class="feat-shade"></div><div class="feat-body"><h1 class="feat-t">Campaign Pertama Segera Dibuka</h1><p class="feat-p">Daftar sekarang supaya akunmu sudah terverifikasi saat brief dibuka.</p><div class="feat-cta"><a class="btn" href="' + (c.APP_URL ? app + '/register' : '#') + '">Daftar Gratis</a></div></div></div>'; return; }
    $('featTrack').innerHTML = feat.map(slide).join('');
    $('featUi').hidden = feat.length < 2;
    $('featBars').innerHTML = feat.map(function (k, j) { return '<button type="button" aria-label="Campaign ' + (j + 1) + '"><i></i></button>'; }).join('');
    document.querySelectorAll('#featBars button').forEach(function (b, j) { b.onclick = function () { go(j); }; });
    go(0);
  }
  $('featPrev').onclick = function () { go(fi - 1); };
  $('featNext').onclick = function () { go(fi + 1); };
  var tx = null, track = $('featTrack');
  track.addEventListener('touchstart', function (e) { tx = e.touches[0].clientX; }, { passive: true });
  track.addEventListener('touchend', function (e) { if (tx == null) return; var d = e.changedTouches[0].clientX - tx; if (Math.abs(d) > 40) go(fi + (d < 0 ? 1 : -1)); tx = null; });

  // ── Stats ──
  function drawStats() {
    if (!all.length) { $('stats').hidden = true; return; }
    var top = all.reduce(function (m, k) { return isChal(k) ? m : Math.max(m, k.cpm || 0); }, 0);
    var ps = Array.from(new Set([].concat.apply([], all.map(function (k) { return k.platforms || []; }))));
    var cell = function (l, v, s) { return '<div class="st"><span class="st-l">' + l + '</span><b class="st-v tab">' + v + '</b><span class="st-s">' + s + '</span></div>'; };
    $('stats').innerHTML = cell('Campaign aktif', nf.format(all.length), 'Terbuka untuk semua creator')
      + cell('Tarif tertinggi', 'Rp' + nf.format(top), 'per 1.000 qualified views')
      + cell('Platform', '<span class="st-ic">' + ps.map(function (p) { return ICON[p] || ''; }).join('') + '</span>', ps.map(function (p) { return NAME[p] || p; }).join(' · '));
  }

  // ── Explore ──
  function card(k) {
    var mv = maxViews(k), d = daysLeft(k);
    return '<a class="cc" href="' + hrefOf(k) + '" aria-label="' + esc(k.title) + ' oleh ' + esc(k.brand_name) + '">'
      + '<div class="cc-media">' + art(k) + '<span class="tag">' + esc(typeLabel(k.category)) + '</span>' + (k.status === 'ending' || (d != null && d <= 3) ? '<span class="tag warn r">Segera berakhir</span>' : '') + '</div>'
      + '<div class="cc-body">'
      + '<span class="cc-brand"><img src="assets/tapp-mark-white.svg" alt="">' + esc(k.brand_name) + '</span>'
      + '<h3 class="cc-t">' + esc(k.title) + '</h3>'
      + '<div class="cc-rate tab"><b>' + rateHtml(k, '/ 1K views').replace('<small>', '</b><small>') + '<span class="pl">' + plats(k) + '</span></div>'
      + '<div class="cc-kv tab"><span><small>Min. klaim</small>' + short(k.min_views_to_qualify || 0) + '</span><span><small>Maks. per clip</small>' + (mv ? short(mv) : 'Tanpa batas') + '</span><span><small>Sisa waktu</small>' + (d == null ? '—' : d <= 0 ? 'Hari ini' : d + ' hari') + '</span></div>'
      + joined(k)
      + '<div class="cc-bud tab"><span>Budget tersisa</span><b>' + k.budget_left_pct + '%</b></div><div class="bar"><i style="width: ' + k.budget_left_pct + '%"></i></div>'
      + '<span class="cc-go">Ambil Campaign<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></span>'
      + '</div></a>';
  }
  // Finished campaigns (0085): portfolio cards, no spend or result numbers.
  function doneCard(k) {
    var logo = /^https:\/\//.test(k.brand_logo || '') ? '<img src="' + esc(k.brand_logo) + '" alt="" style="background:#fff;padding:0" onerror="this.src=\'assets/tapp-mark-white.svg\'">' : '<img src="assets/tapp-mark-white.svg" alt="">';
    var ended = k.ended_at ? new Date(k.ended_at).toLocaleDateString('id-ID', { month: 'short', year: 'numeric' }) : '';
    return '<article class="cc cc-done" aria-label="' + esc(k.title) + ' oleh ' + esc(k.brand_name) + ' (selesai)">'
      + '<div class="cc-media">' + art(k) + '<span class="tag">' + esc(typeLabel(k.category)) + '</span></div>'
      + '<div class="cc-body">'
      + '<span class="cc-brand">' + logo + esc(k.brand_name) + '</span>'
      + '<h3 class="cc-t">' + esc(k.title) + '</h3>'
      + '<div class="cc-rate tab"><b>' + rateHtml(k, '/ 1K views').replace('<small>', '</b><small>') + '<span class="pl">' + plats(k) + '</span></div>'
      + (ended ? '<div class="cc-bud tab"><span>Berakhir</span><b>' + esc(ended) + '</b></div>' : '')
      + '<div class="cc-bud tab"><span>Budget tersisa</span><b>0%</b></div><div class="bar"><i style="width: 0%"></i></div>'
      + '</div></article>';
  }
  function loadDone() {
    fetch(c.SUPABASE_URL + '/rest/v1/rpc/public_finished_campaigns', { method: 'POST', headers: { apikey: c.SUPABASE_ANON_KEY, 'Content-Type': 'application/json' }, body: '{}' })
      .then(function (r) { return r.ok ? r.json() : []; })
      .then(function (rows) { if (!rows || !rows.length) return; $('doneList').innerHTML = rows.map(doneCard).join(''); $('doneSec').hidden = false; })
      .catch(function () {});
  }
  loadDone();
  function empty(t, b) { return '<div class="empty"><img src="assets/tapp-mark.svg" alt=""><h3>' + t + '</h3><p>' + b + '</p></div>'; }
  function drawList() {
    var q = state.q.trim().toLowerCase();
    var shown = all.filter(function (k) {
      return (state.plat === 'all' || (k.platforms || []).indexOf(state.plat) >= 0)
        && (state.cat === 'all' || k.category === state.cat)
        && (!q || (k.title + ' ' + k.brand_name).toLowerCase().indexOf(q) >= 0);
    });
    var far = function (k) { var d = daysLeft(k); return d == null ? 1e9 : d; };
    shown.sort(state.sort === 'rate' ? function (a, b) { return b.cpm - a.cpm; } : state.sort === 'end' ? function (a, b) { return far(a) - far(b); } : state.sort === 'budget' ? function (a, b) { return b.budget_left_pct - a.budget_left_pct; } : function () { return 0; });
    $('exCount').textContent = all.length ? (shown.length === all.length ? all.length + ' campaign sedang dibuka' : shown.length + ' dari ' + all.length + ' campaign') : 'Belum ada campaign yang dibuka';
    $('list').innerHTML = shown.length ? shown.map(card).join('') : all.length ? empty('Tidak ada yang cocok', 'Coba kata kunci, kategori, atau platform lain.') : empty('Campaign pertama segera dibuka', 'Daftar sekarang supaya akunmu sudah terverifikasi saat campaign dibuka.');
  }
  function drawFilters() {
    var cats = Array.from(new Set(all.map(function (k) { return k.category; }).filter(Boolean)));
    $('cat').innerHTML = '<option value="all">Semua kategori</option>' + cats.map(function (v) { return '<option value="' + esc(v) + '">' + esc(typeLabel(v)) + '</option>'; }).join('');
    var ps = ['tiktok', 'instagram', 'youtube'];
    $('plat').innerHTML = ps.map(function (p) { return '<button type="button" data-p="' + p + '" aria-pressed="false" aria-label="' + NAME[p] + '" title="' + NAME[p] + '">' + ICON[p] + '</button>'; }).join('');
    $('plat').querySelectorAll('button').forEach(function (b) {
      b.onclick = function () {
        var p = b.getAttribute('data-p'); state.plat = state.plat === p ? 'all' : p;
        $('plat').querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x.getAttribute('data-p') === state.plat); });
        drawList();
      };
    });
  }
  $('q').oninput = function () { state.q = this.value; drawList(); };
  $('cat').onchange = function () { state.cat = this.value; drawList(); };
  $('sort').onchange = function () { state.sort = this.value; drawList(); };

  $('list').innerHTML = [0, 1, 2].map(function () { return '<div class="cc sk"></div>'; }).join('');
  fetch(c.SUPABASE_URL + '/rest/v1/rpc/public_campaigns', { method: 'POST', headers: { apikey: c.SUPABASE_ANON_KEY, 'Content-Type': 'application/json' }, body: '{}' })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (rows) {
      all = rows || [];
      var ch = all.filter(isChal).map(function (k) { return k.id; });
      if (!ch.length) return;
      return fetch(c.SUPABASE_URL + '/rest/v1/rpc/challenge_info', { method: 'POST', headers: { apikey: c.SUPABASE_ANON_KEY, 'Content-Type': 'application/json' }, body: JSON.stringify({ p_ids: ch }) })
        .then(function (r) { return r.ok ? r.json() : []; }).then(function (xs) { (xs || []).forEach(function (x) { prize[x.id] = x.prize_pool; }); }).catch(function () {});
    })
    .then(function () { drawFeat(); drawStats(); drawFilters(); drawList(); })
    .catch(function () {
      // Keep the banner and stats boxes in place (no layout jump); just say what happened.
      $('featTrack').innerHTML = '<div class="feat-slide on">' + art({ title: '' }, true) + '<div class="feat-shade"></div><div class="feat-body"><h1 class="feat-t">Campaign TAPP</h1><p class="feat-p">Daftar campaign belum bisa dimuat. Periksa koneksi lalu muat ulang halaman.</p></div></div>';
      $('stats').style.visibility = 'hidden'; $('exCount').textContent = '';
      $('list').innerHTML = '<div class="err">Daftar campaign belum bisa dimuat. Periksa koneksi lalu muat ulang halaman.</div>';
    });
})();
</script>
</body>
</html>
'''
(ROOT / 'campaigns.html').write_text(CAMPAIGNS.replace('__SITE_URL__', SITE_URL))

# ───────────────────────────── Shared campaign report (0075) ─────────────────────────────
# Opened from a brand's share link: laporan.html?t=<token>. Read-only, no login, no money shown.
REPORT_CSS = '''<meta name="robots" content="noindex, nofollow">
<style>
.rp{max-width:880px;margin:0 auto;padding:24px 16px 72px}
.rp-brand{display:flex;align-items:center;gap:10px;color:var(--t2);font-size:14px}
.rp-brand img{width:28px;height:28px;border-radius:8px;object-fit:cover}
.rp h1{font-size:clamp(26px,5vw,38px);letter-spacing:-.02em;margin:10px 0 6px;line-height:1.15}
.rp-meta{color:var(--t3);font-size:14px;margin:0}
.rp-kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:28px 0}
.rp-k{background:var(--s1);border:1px solid var(--line);border-radius:16px;padding:16px}
.rp-k b{display:block;font-size:24px;font-variant-numeric:tabular-nums;letter-spacing:-.01em}
.rp-k span{color:var(--t3);font-size:13px}
.rp-box{background:var(--s1);border:1px solid var(--line);border-radius:16px;padding:18px;margin-top:14px}
.rp-box h2{font-size:16px;margin:0 0 14px}
.rp-chart{display:flex;align-items:flex-end;gap:3px;height:160px}
.rp-bar{flex:1;background:var(--blue);border-radius:3px 3px 0 0;min-height:2px}
.rp-bar.z{background:rgba(255,255,255,.08)}
.rp-axis{display:flex;justify-content:space-between;color:var(--t3);font-size:12px;margin-top:8px}
.rp-row{display:flex;align-items:center;gap:12px;padding:10px 0;border-top:1px solid var(--line);color:var(--text);text-decoration:none}
.rp-row:first-of-type{border-top:0}
.rp-rank{width:22px;text-align:center;color:var(--t3);font-variant-numeric:tabular-nums}
.rp-row .n{margin-left:auto;font-variant-numeric:tabular-nums;white-space:nowrap}
.rp-sub{color:var(--t3);font-size:13px;font-weight:400}
.rp-plat{display:flex;justify-content:space-between;gap:12px;padding:8px 0;border-top:1px solid var(--line)}
.rp-plat:first-of-type{border-top:0}
.rp-foot{margin-top:28px;color:var(--t3);font-size:13px;text-align:center}
.rp-foot a{color:var(--bl)}
.rp-msg{padding:80px 0;text-align:center;color:var(--t2)}
.rp .sk{background:var(--s1);border-radius:16px;height:86px}
@media (max-width:640px){.rp-kpis{grid-template-columns:repeat(2,minmax(0,1fr))}}
</style>
'''
REPORT_JS = r'''<script>
(function () {
  var c = window.TAPP_CONFIG || {}, $ = function (i) { return document.getElementById(i); };
  var MAP = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (x) { return MAP[x]; }); };
  var num = function (n) { return Number(n || 0).toLocaleString('id-ID'); };
  var compact = function (n) { n = Number(n || 0); return n >= 1e6 ? (n / 1e6).toFixed(n >= 1e7 ? 0 : 1).replace('.', ',') + ' jt' : n >= 1e3 ? (n / 1e3).toFixed(n >= 1e4 ? 0 : 1).replace('.', ',') + ' rb' : String(n); };
  var day = function (iso, o) { return new Date(iso.length <= 10 ? iso + 'T00:00:00' : iso).toLocaleDateString('id-ID', o || { day: 'numeric', month: 'short', year: 'numeric' }); };
  var SHORT = { day: 'numeric', month: 'short' };
  var NAME = { tiktok: 'TikTok', instagram: 'Instagram', youtube: 'YouTube' };
  var STATUS = { active: 'Berjalan', ending: 'Hampir selesai', paused: 'Dijeda', completed: 'Selesai', archived: 'Selesai', cancelled: 'Dibatalkan', pending_approval: 'Menunggu' };
  var safeUrl = function (u) { return /^https:\/\//i.test(u || '') ? u : '#'; };
  var t = new URLSearchParams(location.search).get('t');
  function fail(msg) { $('rp').innerHTML = '<div class="rp-msg">' + msg + '</div>'; }
  if (!t) return fail('Link laporan tidak lengkap.');
  fetch(c.SUPABASE_URL + '/rest/v1/rpc/public_campaign_report', { method: 'POST', headers: { apikey: c.SUPABASE_ANON_KEY, 'Content-Type': 'application/json' }, body: JSON.stringify({ p_token: t }) })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (d) {
      if (!d) return fail('Link laporan ini sudah tidak aktif. Minta link baru ke pemilik campaign.');
      document.title = d.title + ' · Laporan TAPP';
      var max = Math.max.apply(null, d.daily.map(function (x) { return x.views; }).concat([1]));
      var gain = d.daily.reduce(function (a, x) { return a + x.views; }, 0);
      var eng = d.engagement == null ? '—' : (d.engagement * 100).toFixed(1).replace('.', ',') + '%';
      var period = (d.starts_at ? day(d.starts_at) : '') + (d.ends_at ? ' – ' + day(d.ends_at) : '');
      $('rp').innerHTML =
        '<div class="rp-brand">' + (d.logo ? '<img src="' + esc(safeUrl(d.logo)) + '" alt="">' : '') + '<span>' + esc(d.brand) + '</span></div>' +
        '<h1>' + esc(d.title) + '</h1>' +
        '<p class="rp-meta">' + esc(STATUS[d.status] || d.status) + (period ? ' · ' + esc(period) : '') + (d.platforms.length ? ' · ' + d.platforms.map(function (p) { return NAME[p] || esc(p); }).join(', ') : '') + '</p>' +
        '<div class="rp-kpis">' +
          '<div class="rp-k"><b>' + compact(d.views) + '</b><span>Total views</span></div>' +
          '<div class="rp-k"><b>' + num(d.clips) + '</b><span>Klip tayang</span></div>' +
          '<div class="rp-k"><b>' + num(d.creators) + '</b><span>Kreator</span></div>' +
          '<div class="rp-k"><b>' + eng + '</b><span>Engagement</span></div>' +
        '</div>' +
        '<section class="rp-box"><h2>Views terverifikasi · 30 hari terakhir <span class="rp-sub">(+' + num(gain) + ')</span></h2>' +
          '<div class="rp-chart" role="img" aria-label="' + num(gain) + ' views terverifikasi dalam 30 hari">' + d.daily.map(function (x) {
            return '<div class="rp-bar' + (x.views ? '' : ' z') + '" style="height:' + Math.max(2, Math.round(x.views / max * 100)) + '%" title="' + day(x.day, SHORT) + ': ' + num(x.views) + '"></div>'; }).join('') + '</div>' +
          '<div class="rp-axis"><span>' + day(d.daily[0].day, SHORT) + '</span><span>' + day(d.daily[d.daily.length - 1].day, SHORT) + '</span></div>' +
        '</section>' +
        (d.top.length ? '<section class="rp-box"><h2>Klip terbaik</h2>' + d.top.map(function (k, i) {
          return '<a class="rp-row" href="' + esc(safeUrl(k.url)) + '" target="_blank" rel="noopener noreferrer"><span class="rp-rank">' + (i + 1) + '</span><span>@' + esc(k.creator || 'kreator') +
            '<br><span class="rp-sub">' + (NAME[k.platform] || esc(k.platform)) + '</span></span><span class="n">' + compact(k.views) + ' views ↗</span></a>'; }).join('') + '</section>' : '') +
        (d.per_platform.length > 1 ? '<section class="rp-box"><h2>Per platform</h2>' + d.per_platform.map(function (p) {
          return '<div class="rp-plat"><span>' + (NAME[p.platform] || esc(p.platform)) + '</span><span class="rp-sub">' + num(p.clips) + ' klip · ' + compact(p.views) + ' views</span></div>'; }).join('') + '</section>' : '') +
        '<p class="rp-foot">' + (d.updated_at ? 'Data diperbarui ' + day(d.updated_at, { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }) + '. ' : '') +
          'Views dicek otomatis dan disaring dari views bot. Dibuat dengan <a href="index.html">TAPP</a>.</p>';
    })
    .catch(function () { fail('Laporan belum bisa dimuat. Periksa koneksi lalu muat ulang halaman.'); });
})();
</script>
</body>
</html>
'''
REPORT = (head('TAPP | Clip Jadi Penghasilan', 'Hasil campaign clipping di TAPP: views, klip, dan kreator.', 'laporan', REPORT_CSS) + header('') +
  '\n<main class="rp" id="rp" aria-live="polite">\n  <div class="rp-kpis"><div class="sk"></div><div class="sk"></div><div class="sk"></div><div class="sk"></div></div>\n</main>\n'
  + FOOT + '\n' + REPORT_JS)
(ROOT / 'laporan.html').write_text(REPORT.replace('__SITE_URL__', SITE_URL))

# ───────────────────────────── Meeting booking (brands) ─────────────────────────────
MEETING = head('TAPP | Clip Jadi Penghasilan', 'Pilih jadwal 30–60 menit dengan tim TAPP untuk membahas tujuan, audiens, platform, dan budget campaign brand-mu.', 'meeting') + header('meeting') + '''
<main>
  <div class="mtg">
    <div style="display: flex; flex-direction: column; gap: 18px; align-items: flex-start">
      <span class="pill">Book a Meeting</span>
      <h1 class="h1">Jadwalkan<br><span>Meeting Strategi</span></h1>
      <p class="lead">Pilih waktu yang paling longgar. Kita petakan tujuan, audiens, platform, dan tarif per 1.000 views. Kamu pulang dengan angka yang jelas, bukan janji.</p>
      <div class="mtg-points">
        <div><b>30–60 menit</b><span>Online, link dikirim lewat email</span></div>
        <div><b>Tanpa biaya</b><span>Tidak ada komitmen sampai brief disetujui</span></div>
        <div><b>Senin–Jumat</b><span>10.00–17.00 WIB</span></div>
      </div>
    </div>
    <form id="mtg" class="mtg-card" novalidate>
      <div class="mtg-step"><span class="mtg-n">01</span><b>Pilih tanggal</b></div>
      <div class="cal-head"><button type="button" id="prev" aria-label="Bulan sebelumnya">&#8249;</button><b id="month"></b><button type="button" id="next" aria-label="Bulan berikutnya">&#8250;</button></div>
      <div class="cal" id="cal" role="group" aria-label="Tanggal"></div>
      <div class="mtg-step"><span class="mtg-n">02</span><b>Pilih jam <span class="mtg-muted">(WIB)</span></b></div>
      <div class="slots" id="slots" aria-live="polite"><span class="mtg-muted">Pilih tanggal dulu.</span></div>
      <div class="mtg-step"><span class="mtg-n">03</span><b>Tentang brand-mu</b></div>
      <div class="fgrid">
        <label>Nama<input name="name" autocomplete="name" required maxlength="80"></label>
        <label>Brand / perusahaan<input name="company" autocomplete="organization" required maxlength="120"></label>
        <label>Email kerja<input name="email" type="email" autocomplete="email" required maxlength="160"></label>
        <label><span>WhatsApp <span class="mtg-muted">(opsional)</span></span><input name="whatsapp" type="tel" autocomplete="tel" placeholder="+62…" maxlength="20"></label>
        <label class="wide">Perkiraan budget<select name="budget"><option value="">Belum tahu</option><option value="<10jt">Di bawah Rp10 juta</option><option value="10-50jt">Rp10–50 juta</option><option value="50-100jt">Rp50–100 juta</option><option value=">100jt">Di atas Rp100 juta</option></select></label>
        <label class="wide"><span>Tujuan campaign <span class="mtg-muted">(opsional)</span></span><textarea name="goal" rows="3" maxlength="1000" placeholder="Misal: launching produk baru, target Gen Z di TikTok"></textarea></label>
      </div>
      <div id="msg" role="alert"></div>
      <button class="btn" id="go" type="submit" style="width: 100%; height: 50px">Kirim Permintaan Meeting</button>
    </form>
  </div>
  '''+(ROOT / 'src' / 'generator' / 'contact_cards.html').read_text()+'''
</main>
<style>
.mtg{display:grid;grid-template-columns:minmax(0,0.9fr) minmax(0,1.1fr);gap:56px;align-items:start}
.mtg-points{display:flex;flex-direction:column;gap:10px;margin-top:10px;width:100%}
.mtg-points div{display:flex;flex-direction:column;gap:2px;padding:14px 16px;border-radius:14px;background:#0F0F13;border:1px solid var(--line)}
.mtg-points b{font-size:15px}.mtg-points span{font-size:14px;color:var(--t2)}
.mtg-card{display:flex;flex-direction:column;gap:14px;padding:24px;border-radius:20px;background:linear-gradient(180deg,#15151D,#0D0D12 55%,#0A0A0E);border:1px solid rgba(255,255,255,0.08);box-shadow:inset 0 1px 0 rgba(255,255,255,0.05),0 30px 70px -40px rgba(12,101,196,0.7)}
.mtg-step{display:flex;align-items:center;gap:10px;margin-top:6px;font-size:15px}
.mtg-n{display:inline-flex;width:28px;height:28px;align-items:center;justify-content:center;border-radius:9px;background:rgba(12,101,196,0.18);border:1px solid rgba(117,178,244,0.35);font-size:12px;color:var(--bl2)}
.mtg-muted{color:var(--t3);font-weight:400}
.cal-head{display:flex;align-items:center;justify-content:space-between}
.cal-head button{width:34px;height:34px;border-radius:10px;border:1px solid var(--line);background:#111116;color:#F4F4F5;font-size:20px;cursor:pointer}
.cal-head button:disabled{opacity:.3;cursor:default}
.cal{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:6px;text-align:center}
.cal .dow{font-size:12px;color:var(--t3);padding:4px 0}
.cal button{height:40px;border-radius:10px;border:1px solid transparent;background:transparent;color:#D4D4D8;font:inherit;font-size:14px;cursor:pointer}
.cal button:hover:not(:disabled){background:#17171E}
.cal button:disabled{color:#3F3F46;cursor:default}
.cal button.on,.slots button.on{background:linear-gradient(180deg,#55A0F1,#0C65C4);border-color:rgba(194,221,250,0.4);color:#FFFFFF}
.slots{display:grid;grid-template-columns:repeat(auto-fill,minmax(78px,1fr));gap:8px;min-height:40px}
.slots button{height:38px;border-radius:10px;border:1px solid var(--line);background:#111116;color:#E4E4E7;font:inherit;font-size:14px;cursor:pointer;font-variant-numeric:tabular-nums}
.slots button:disabled{text-decoration:line-through;color:#4A4A52;cursor:default}
.fgrid{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.fgrid label{display:flex;flex-direction:column;gap:6px;font-size:13px;color:var(--t2)}
.fgrid .wide{grid-column:1/-1}
.fgrid input,.fgrid select,.fgrid textarea{font:inherit;font-size:15px;color:#F4F4F5;background:#0B0B10;border:1px solid rgba(255,255,255,0.1);border-radius:10px;padding:11px 12px;outline:none}
.fgrid input:focus,.fgrid select:focus,.fgrid textarea:focus{border-color:#55A0F1}
#msg:empty{display:none}
#msg{padding:12px 14px;border-radius:12px;font-size:14px;line-height:21px}
#msg.err{background:rgba(255,90,95,0.1);border:1px solid rgba(255,90,95,0.35);color:#FFB4B6}
.mtg-done{display:flex;flex-direction:column;gap:12px;align-items:flex-start}
.mtg-done h2{font-size:26px;font-weight:500;letter-spacing:-0.02em}
.mtg-done p{color:var(--t2);font-size:15px;line-height:24px}
@media (max-width:900px){.bcontact{grid-template-columns:minmax(0,1fr) !important}.mtg{grid-template-columns:minmax(0,1fr);gap:32px}.fgrid{grid-template-columns:minmax(0,1fr)}.mtg-card{padding:18px}}
</style>
''' + FOOT + r'''
<script>
(function () {
  var c = window.TAPP_CONFIG || {};
  var form = document.getElementById('mtg'), cal = document.getElementById('cal'), slotsEl = document.getElementById('slots'), msg = document.getElementById('msg');
  var monthEl = document.getElementById('month'), prev = document.getElementById('prev'), next = document.getElementById('next'), go = document.getElementById('go');
  var MONTHS = ['Januari','Februari','Maret','April','Mei','Juni','Juli','Agustus','September','Oktober','November','Desember'];
  var DOW = ['Sen','Sel','Rab','Kam','Jum','Sab','Min'];
  var TIMES = []; for (var h = 10; h <= 16; h++) { TIMES.push([h, 0]); TIMES.push([h, 30]); }
  // Jakarta is UTC+7 all year (no DST): a WIB wall-clock time maps to one fixed instant.
  var jkt = function (y, m, d, h, mi) { return new Date(Date.UTC(y, m, d, h - 7, mi)); };
  var nowJ = new Date(Date.now() + 7 * 3600e3);                     // "now" read as Jakarta wall clock via UTC getters
  var today = { y: nowJ.getUTCFullYear(), m: nowJ.getUTCMonth(), d: nowJ.getUTCDate() };
  var minAt = Date.now() + 12 * 3600e3, maxAt = Date.now() + 45 * 864e5;   // same window the server enforces
  var view = { y: today.y, m: today.m }, day = null, slot = null, taken = {};
  var pad = function (n) { return (n < 10 ? '0' : '') + n; };
  // Near the end of a month there may be no bookable day left: open on the next month instead.
  (function () { var n = new Date(Date.UTC(view.y, view.m + 1, 0)).getUTCDate();
    for (var d = today.d; d <= n; d++) if (bookable(view.y, view.m, d)) return;
    view = view.m === 11 ? { y: view.y + 1, m: 0 } : { y: view.y, m: view.m + 1 }; })();

  function bookable(y, m, d) {
    var dow = new Date(Date.UTC(y, m, d)).getUTCDay();             // 0 Sunday
    if (dow === 0 || dow === 6) return false;
    return TIMES.some(function (t) { var at = jkt(y, m, d, t[0], t[1]).getTime(); return at >= minAt && at <= maxAt; });
  }
  function drawCal() {
    monthEl.textContent = MONTHS[view.m] + ' ' + view.y;
    prev.disabled = view.y === today.y && view.m === today.m;
    var lastAllowed = new Date(maxAt + 7 * 3600e3);
    next.disabled = view.y > lastAllowed.getUTCFullYear() || (view.y === lastAllowed.getUTCFullYear() && view.m >= lastAllowed.getUTCMonth());
    var first = (new Date(Date.UTC(view.y, view.m, 1)).getUTCDay() + 6) % 7, days = new Date(Date.UTC(view.y, view.m + 1, 0)).getUTCDate();
    var html = DOW.map(function (d) { return '<span class="dow">' + d + '</span>'; }).join('');
    for (var i = 0; i < first; i++) html += '<span></span>';
    for (var d = 1; d <= days; d++) {
      var ok = bookable(view.y, view.m, d), on = day && day.y === view.y && day.m === view.m && day.d === d;
      html += '<button type="button" data-d="' + d + '"' + (ok ? '' : ' disabled') + (on ? ' class="on" aria-pressed="true"' : '') + '>' + d + '</button>';
    }
    cal.innerHTML = html;
    cal.querySelectorAll('button[data-d]').forEach(function (b) { b.onclick = function () { day = { y: view.y, m: view.m, d: +b.getAttribute('data-d') }; slot = null; drawCal(); drawSlots(); }; });
  }
  function drawSlots() {
    if (!day) { slotsEl.innerHTML = '<span class="mtg-muted">Pilih tanggal dulu.</span>'; return; }
    slotsEl.innerHTML = TIMES.map(function (t) {
      var at = jkt(day.y, day.m, day.d, t[0], t[1]), iso = at.toISOString(), ms = at.getTime();
      var off = ms < minAt || ms > maxAt || taken[ms];
      return '<button type="button" data-iso="' + iso + '"' + (off ? ' disabled' : '') + (slot === iso ? ' class="on" aria-pressed="true"' : '') + '>' + pad(t[0]) + '.' + pad(t[1]) + '</button>';
    }).join('');
    slotsEl.querySelectorAll('button[data-iso]').forEach(function (b) { b.onclick = function () { slot = b.getAttribute('data-iso'); drawSlots(); }; });
  }
  prev.onclick = function () { view.m--; if (view.m < 0) { view.m = 11; view.y--; } drawCal(); };
  next.onclick = function () { view.m++; if (view.m > 11) { view.m = 0; view.y++; } drawCal(); };
  drawCal();

  var api = function (fn, body) {
    return fetch(c.SUPABASE_URL + '/rest/v1/rpc/' + fn, { method: 'POST', headers: { apikey: c.SUPABASE_ANON_KEY, 'Content-Type': 'application/json' }, body: JSON.stringify(body || {}) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { if (!r.ok) { var e = new Error(j.message || ('http_' + r.status)); throw e; } return j; }); });
  };
  api('meeting_slots_taken', { p_days: 45 }).then(function (rows) { (rows || []).forEach(function (iso) { taken[new Date(iso).getTime()] = true; }); drawSlots(); }).catch(function () {});

  var ERR = {
    meeting_slot_taken: 'Jam itu baru saja diambil. Pilih jam lain.',
    meeting_slot_invalid: 'Jam itu di luar jadwal meeting. Pilih jam lain.',
    meeting_slot_out_of_range: 'Pilih jadwal minimal 12 jam dari sekarang dan maksimal 45 hari ke depan.',
    meeting_too_many_open: 'Email ini sudah punya permintaan meeting yang menunggu konfirmasi. Kami akan segera menghubungimu.',
    meeting_rate_limited: 'Sedang banyak permintaan. Coba lagi beberapa menit lagi.',
  };
  function fail(text, withMail) {
    msg.className = 'err';
    msg.innerHTML = text + (withMail && c.SUPPORT_EMAIL ? ' Atau kirim email ke <a href="' + mailto() + '" style="color:#C2DDFA;text-decoration:underline">' + c.SUPPORT_EMAIL + '</a>.' : '');
  }
  function mailto() {
    var f = form.elements, when = slot ? new Date(slot).toLocaleString('id-ID', { timeZone: 'Asia/Jakarta', dateStyle: 'full', timeStyle: 'short' }) + ' WIB' : '-';
    var body = 'Nama: ' + f.name.value + '\nBrand: ' + f.company.value + '\nWhatsApp: ' + f.whatsapp.value + '\nJadwal pilihan: ' + when + '\nBudget: ' + f.budget.value + '\nTujuan: ' + f.goal.value;
    return 'mailto:' + c.SUPPORT_EMAIL + '?subject=' + encodeURIComponent('Permintaan meeting: ' + f.company.value) + '&body=' + encodeURIComponent(body);
  }
  form.onsubmit = function (e) {
    e.preventDefault(); msg.textContent = '';
    var f = form.elements;
    if (!slot) return fail('Pilih tanggal dan jam meeting dulu.');
    if (f.name.value.trim().length < 2) return fail('Isi namamu.');
    if (f.company.value.trim().length < 2) return fail('Isi nama brand atau perusahaan.');
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f.email.value.trim())) return fail('Email belum valid.');
    var wa = f.whatsapp.value.trim();
    if (wa && !/^\+?[0-9][0-9 -]{7,19}$/.test(wa)) return fail('Nomor WhatsApp belum valid.');
    go.disabled = true; go.textContent = 'Mengirim…';
    api('request_meeting', { p_name: f.name.value.trim(), p_company: f.company.value.trim(), p_email: f.email.value.trim(), p_slot: slot,
      p_whatsapp: wa || null, p_goal: f.goal.value.trim() || null, p_budget_range: f.budget.value || null })
      .then(function () {
        var when = new Date(slot).toLocaleString('id-ID', { timeZone: 'Asia/Jakarta', weekday: 'long', day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' });
        form.innerHTML = '<div class="mtg-done"><span class="mtg-n">&#10003;</span><h2>Permintaan terkirim</h2><p>Jadwal pilihanmu: <b style="color:#F4F4F5">' + when + ' WIB</b>. Tim TAPP akan mengonfirmasi dan mengirim link meeting ke <b style="color:#F4F4F5">' + f.email.value.trim().replace(/[<>&"]/g, '') + '</b>, biasanya dalam 1 hari kerja.</p><a class="btn ghost" href="index.html?mode=brand">Kembali ke beranda</a></div>';
      })
      .catch(function (err) {
        go.disabled = false; go.textContent = 'Kirim Permintaan Meeting';
        var key = Object.keys(ERR).filter(function (k) { return String(err.message).indexOf(k) === 0; })[0];
        if (key === 'meeting_slot_taken') { taken[new Date(slot).getTime()] = true; slot = null; drawSlots(); }
        if (key) fail(ERR[key]); else fail('Permintaan belum terkirim karena gangguan koneksi.', true);
      });
  };
})();
</script>
</body>
</html>
'''
(ROOT / 'meeting.html').write_text(MEETING.replace('__SITE_URL__', SITE_URL))

# ───────────────────────────── Webinar registration (/webinar) ─────────────────────────────
WEBINAR = head('Daftar Webinar Gratis TAPP: Side Hustle dari Rumah, Tanpa Modal', 'Webinar gratis bareng Arya Satria (Co-Founder TAPP): cara dapat cuan dari HP lewat clipping. Minggu, 27 Desember 2026, 19.00 WIB, online.', 'webinar') + header('webinar') + '''
<main>
  <section id="eplist" class="epl">
    <span class="pill">#TAPPTalks · Webinar Series</span>
    <h1 class="h1">Belajar Clipping,<br><span>Gratis Bareng TAPP</span></h1>
    <p class="lead">Seri webinar online buat kamu yang mau mulai dapat penghasilan dari klip. Pilih webinar di bawah untuk lihat detail dan daftar.</p>
    <div class="eps">
      <a class="ep on" href="#ep1">
        <div class="ep-top"><span class="ep-n">#1</span><span class="ep-date"><i>27</i><span>Des<br>19.00 WIB</span></span></div>
        <b class="ep-h">Side Hustle dari Rumah, <i>Tanpa Modal</i></b>
        <p class="ep-p">Cara dapat cuan dari HP: ambil campaign, bikin klip FYP, cairkan ke e-wallet.</p>
        <div class="ep-who"><img src="assets/webinar-speaker.webp" alt="" width="36" height="36"><span><b>Arya Satria</b><small>Co-Founder TAPP</small></span></div>
        <span class="ep-go">Lihat &amp; daftar <svg width="12" height="12" viewBox="0 0 12 12" fill="none"><path d="M2 6h8M6.5 2.5 10 6l-3.5 3.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
      </a>
      <div class="ep soon" aria-disabled="true"><div class="ep-top"><span class="ep-n">#2</span><span class="ep-k">Segera</span></div><b class="ep-h">Topik berikutnya</b><p class="ep-p">Diumumkan di grup WhatsApp peserta webinar #1.</p></div>
      <div class="ep soon" aria-disabled="true"><div class="ep-top"><span class="ep-n">#3</span><span class="ep-k">Segera</span></div><b class="ep-h">Nantikan</b><p class="ep-p">Seri TAPPTalks berlanjut setiap bulan.</p></div>
    </div>
  </section>
  <a id="epback" class="epb" href="#" hidden>&larr; Semua webinar</a>
  <div class="mtg" id="ep1" hidden>
    <div style="display: flex; flex-direction: column; gap: 18px; align-items: flex-start">
      <span class="pill">Webinar #1 · Gratis · #TAPPTalks</span>
      <h1 class="h1">Side Hustle dari Rumah<br><span>Tanpa Modal</span></h1>
      <p class="lead">Belajar cara dapat cuan dari HP lewat clipping: ambil campaign, bikin klip FYP, dan cairkan penghasilan ke e-wallet. Daftar dulu, link grup WhatsApp peserta muncul setelah kamu kirim form.</p>
      <div class="wb-spk"><img src="assets/webinar-speaker.webp" alt="Arya Satria" width="56" height="56"><div><b>Arya Satria</b><span>Pembicara · Co-Founder TAPP</span></div></div>
      <div class="mtg-points">
        <div><b>Minggu, 27 Desember 2026</b><span>19.00 WIB – selesai</span></div>
        <div><b>Online, dari mana saja</b><span>Link grup WhatsApp muncul setelah daftar</span></div>
        <div><b>Gratis untuk umum</b><span>Cukup HP, tanpa modal</span></div>
      </div>
    </div>
    <form id="wb" class="mtg-card" novalidate>
      <div class="mtg-step"><span class="mtg-n">01</span><b>Data diri</b></div>
      <div class="fgrid">
        <label>Nama lengkap<input name="name" autocomplete="name" required maxlength="80"></label>
        <label>Nomor WhatsApp<input name="whatsapp" type="tel" autocomplete="tel" required placeholder="08…" maxlength="20"></label>
        <label><span>Email <span class="mtg-muted">(opsional)</span></span><input name="email" type="email" autocomplete="email" maxlength="160"></label>
        <label>Kota domisili<input name="city" autocomplete="address-level2" required maxlength="60"></label>
        <label>Usia<select name="age" required><option value="">Pilih</option><option value="<18">Di bawah 18</option><option value="18-22">18–22</option><option value="23-27">23–27</option><option value="28-35">28–35</option><option value=">35">Di atas 35</option></select></label>
        <label>Kesibukan<select name="occupation" required><option value="">Pilih</option><option value="pelajar">Pelajar</option><option value="mahasiswa">Mahasiswa</option><option value="karyawan">Karyawan</option><option value="freelancer">Freelancer</option><option value="belum-bekerja">Belum bekerja</option><option value="lainnya">Lainnya</option></select></label>
      </div>
      <div class="mtg-step"><span class="mtg-n">02</span><b>Konten</b></div>
      <div class="fgrid">
        <div class="wide"><span class="wb-l">Platform yang kamu pakai</span><div class="wb-chips" id="plat"><button type="button" data-v="tiktok" aria-pressed="false">TikTok</button><button type="button" data-v="instagram" aria-pressed="false">Instagram</button><button type="button" data-v="youtube" aria-pressed="false">YouTube</button></div></div>
        <label class="wide"><span>Username TikTok / IG <span class="mtg-muted">(opsional)</span></span><input name="handle" placeholder="@" maxlength="60"></label>
        <label>Pernah bikin klip?<select name="exp" required><option value="">Pilih</option><option value="belum">Belum pernah</option><option value="pernah">Pernah coba</option><option value="rutin">Sudah rutin</option></select></label>
        <label>Tahu TAPP dari mana?<select name="source" required><option value="">Pilih</option><option value="instagram">Instagram</option><option value="tiktok">TikTok</option><option value="teman">Teman</option><option value="discord">Discord</option><option value="lainnya">Lainnya</option></select></label>
        <label class="wide"><span>Pertanyaan untuk pembicara <span class="mtg-muted">(opsional)</span></span><textarea name="question" rows="3" maxlength="500"></textarea></label>
      </div>
      <div id="msg" role="alert"></div>
      <button class="btn" id="go" type="submit" style="width: 100%; height: 50px">Daftar Sekarang, Gratis</button>
    </form>
  </div>
</main>
<style>
.mtg{display:grid;grid-template-columns:minmax(0,0.9fr) minmax(0,1.1fr);gap:56px;align-items:start}
.mtg-points{display:flex;flex-direction:column;gap:10px;width:100%}
.mtg-points div{display:flex;flex-direction:column;gap:2px;padding:14px 16px;border-radius:14px;background:#0F0F13;border:1px solid var(--line)}
.mtg-points b{font-size:15px}.mtg-points span{font-size:14px;color:var(--t2)}
.mtg-card{display:flex;flex-direction:column;gap:14px;padding:24px;border-radius:20px;background:linear-gradient(180deg,#15151D,#0D0D12 55%,#0A0A0E);border:1px solid rgba(255,255,255,0.08);box-shadow:inset 0 1px 0 rgba(255,255,255,0.05),0 30px 70px -40px rgba(12,101,196,0.7)}
.mtg-step{display:flex;align-items:center;gap:10px;margin-top:6px;font-size:15px}
.mtg-n{display:inline-flex;width:28px;height:28px;align-items:center;justify-content:center;border-radius:9px;background:rgba(12,101,196,0.18);border:1px solid rgba(117,178,244,0.35);font-size:12px;color:var(--bl2)}
.mtg-muted{color:var(--t3);font-weight:400}
.fgrid{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.fgrid label{display:flex;flex-direction:column;gap:6px;font-size:13px;color:var(--t2)}
.fgrid .wide{grid-column:1/-1}
.fgrid input,.fgrid select,.fgrid textarea{font:inherit;font-size:15px;color:#F4F4F5;background:#0B0B10;border:1px solid rgba(255,255,255,0.1);border-radius:10px;padding:11px 12px;outline:none}
.fgrid input:focus,.fgrid select:focus,.fgrid textarea:focus{border-color:#55A0F1}
.wb-l{display:block;font-size:13px;color:var(--t2);margin-bottom:6px}
[hidden]{display:none !important}
.epl{display:flex;flex-direction:column;gap:18px;align-items:flex-start}
.eps{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;width:100%;margin-top:22px}
.ep{position:relative;display:flex;flex-direction:column;gap:12px;padding:22px;border-radius:26px 26px 26px 8px;background:#0F0F13;border:1px solid var(--line);color:#E4E4E7;text-decoration:none;transition:transform .2s,box-shadow .2s}
.ep-top{display:flex;align-items:center;justify-content:space-between}
.ep-n{display:grid;place-items:center;width:44px;height:44px;border-radius:15px 15px 15px 5px;background:#17171d;border:1px solid var(--line);font-weight:600;font-size:16px;color:#A1A1AA}
.ep-h{font-size:21px;font-weight:500;letter-spacing:-.02em;line-height:1.25;color:#F4F4F5}
.ep-h i{font-style:normal;background:linear-gradient(96deg,#E2EFFD,#A4CCF8 32%,#54A0F1 68%,#0E64C0);-webkit-background-clip:text;background-clip:text;color:transparent}
.ep-p{font-size:14px;line-height:21px;color:#8A8A94;margin:0}
.ep-who{display:flex;align-items:center;gap:10px;margin-top:4px}.ep-who img{width:36px;height:36px;border-radius:11px;object-fit:cover;object-position:50% 12%;background:linear-gradient(180deg,#55A0F1,#0C65C4 50%,#104F92)}
.ep-who b{display:block;font-size:14px;font-weight:600}.ep-who small{display:block;font-size:12.5px;color:#A4CCF8;margin-top:2px}
.ep-go{display:inline-flex;align-items:center;justify-content:center;gap:8px;height:44px;margin-top:6px;border-radius:12px;background:linear-gradient(180deg,#55A0F1 0%,#0C65C4 50%,#104F92 100%);color:#fff;font-weight:500;font-size:15px}
.ep-go svg{transition:transform .2s}
.ep.on{background:linear-gradient(180deg,rgba(85,160,241,.13),rgba(12,101,196,.04) 60%) padding-box,linear-gradient(150deg,rgba(164,204,248,.7),rgba(14,100,192,.2) 55%,rgba(164,204,248,.35)) border-box;border:1px solid transparent;box-shadow:0 24px 60px -28px rgba(37,128,235,.75)}
.ep.on:hover{transform:translateY(-3px);box-shadow:0 30px 70px -26px rgba(37,128,235,.9)}.ep.on:hover .ep-go svg{transform:translateX(3px)}
.ep.on .ep-n{background:linear-gradient(180deg,#55A0F1 0%,#0C65C4 50%,#104F92 100%);border-color:rgba(194,221,250,.4);color:#fff}
@font-face{font-family:"WbSerif";src:url(assets/fonts/InstrumentSerif-Italic.woff2) format("woff2");font-style:italic;font-display:swap}
.ep-date{display:flex;align-items:center;gap:8px;padding-left:12px;border-left:1px solid rgba(164,204,248,.22)}
.ep-date i{font-family:WbSerif,Georgia,serif;font-size:38px;line-height:.9;background:linear-gradient(96deg,#E2EFFD,#A4CCF8 40%,#54A0F1);-webkit-background-clip:text;background-clip:text;color:transparent;padding-right:2px}
.ep-date span{font-size:11px;line-height:14px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:#A4CCF8}
.ep-k{font-size:11px;font-weight:600;letter-spacing:.2em;text-transform:uppercase;color:#71717A}
.ep.soon{border-style:dashed;background:transparent}.ep.soon .ep-h{color:#A1A1AA}
.epb{display:inline-flex;margin-bottom:26px;color:#A4CCF8;font-size:14px;text-decoration:none}.epb:hover{color:#fff}
@media (max-width:900px){.eps{grid-template-columns:minmax(0,1fr);gap:14px}}
.wb-chips{display:flex;gap:8px;flex-wrap:wrap}
.wb-chips button{height:40px;padding:0 16px;border-radius:10px;border:1px solid var(--line);background:#111116;color:#E4E4E7;font:inherit;font-size:14px;cursor:pointer}
.wb-chips button.on{background:linear-gradient(180deg,#55A0F1,#0C65C4);border-color:rgba(194,221,250,0.4);color:#FFFFFF}
.wb-spk{display:flex;align-items:center;gap:14px;padding:10px 18px 10px 10px;border-radius:18px;background:#0F0F13;border:1px solid var(--line)}
.wb-spk img{width:56px;height:56px;border-radius:14px;object-fit:cover;object-position:50% 12%;background:linear-gradient(180deg,#55A0F1,#0C65C4 50%,#104F92)}
.wb-spk b{display:block;font-size:16px}.wb-spk span{font-size:13px;color:var(--bl2)}
#msg:empty{display:none}
#msg{padding:12px 14px;border-radius:12px;font-size:14px;line-height:21px}
#msg.err{background:rgba(255,90,95,0.1);border:1px solid rgba(255,90,95,0.35);color:#FFB4B6}
.mtg-done{display:flex;flex-direction:column;gap:12px;align-items:flex-start}
.mtg-done h2{font-size:26px;font-weight:500;letter-spacing:-0.02em}
.mtg-done p{color:var(--t2);font-size:15px;line-height:24px}
@media (max-width:900px){.mtg{grid-template-columns:minmax(0,1fr);gap:32px}.fgrid{grid-template-columns:minmax(0,1fr)}.mtg-card{padding:18px}}
</style>
''' + FOOT + r'''
<script>
(function () {
  var list = document.getElementById('eplist'), ep = document.getElementById('ep1'), back = document.getElementById('epback');
  function route() { var on = location.hash === '#ep1'; list.hidden = on; ep.hidden = !on; back.hidden = !on; window.scrollTo(0, 0); }
  back.addEventListener('click', function (e) { e.preventDefault(); history.pushState(null, '', location.pathname); route(); });
  window.addEventListener('hashchange', route); window.addEventListener('popstate', route); route();
})();
(function () {
  var c = window.TAPP_CONFIG || {};
  var form = document.getElementById('wb'), msg = document.getElementById('msg'), go = document.getElementById('go'), plat = document.getElementById('plat');
  plat.querySelectorAll('button').forEach(function (b) { b.onclick = function () { b.classList.toggle('on'); b.setAttribute('aria-pressed', String(b.classList.contains('on'))); }; });
  function fail(t) { msg.className = 'err'; msg.textContent = t; }
  var ERR = { webinar_invalid: 'Ada isian yang belum valid. Cek lagi ya.', webinar_rate_limited: 'Sedang ramai. Coba lagi beberapa menit lagi.', webinar_closed: 'Pendaftaran webinar ini sudah ditutup.' };
  form.onsubmit = function (e) {
    e.preventDefault(); msg.textContent = '';
    var f = form.elements, wa = f.whatsapp.value.trim(), em = f.email.value.trim();
    var platforms = Array.prototype.map.call(plat.querySelectorAll('button.on'), function (b) { return b.getAttribute('data-v'); });
    if (f.name.value.trim().length < 2) return fail('Isi nama lengkapmu.');
    if (!/^\+?[0-9][0-9 -]{7,19}$/.test(wa)) return fail('Nomor WhatsApp belum valid.');
    if (em && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(em)) return fail('Email belum valid.');
    if (f.city.value.trim().length < 2) return fail('Isi kota domisilimu.');
    if (!f.age.value) return fail('Pilih usia.');
    if (!f.occupation.value) return fail('Pilih kesibukanmu saat ini.');
    if (!platforms.length) return fail('Pilih minimal satu platform.');
    if (!f.exp.value) return fail('Pilih pengalaman bikin klip.');
    if (!f.source.value) return fail('Pilih dari mana kamu tahu TAPP.');
    go.disabled = true; go.textContent = 'Mengirim…';
    fetch(c.SUPABASE_URL + '/rest/v1/rpc/register_webinar', { method: 'POST', headers: { apikey: c.SUPABASE_ANON_KEY, 'Content-Type': 'application/json' },
      body: JSON.stringify({ p_name: f.name.value.trim(), p_whatsapp: wa, p_city: f.city.value.trim(), p_age_range: f.age.value, p_occupation: f.occupation.value,
        p_platforms: platforms, p_experience: f.exp.value, p_source: f.source.value, p_email: em || null, p_handle: f.handle.value.trim() || null, p_question: f.question.value.trim() || null }) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { if (!r.ok) throw new Error(j.message || 'http'); return j; }); })
      .then(function () {
        var dc = c.WEBINAR_WA_URL || '#';
        form.innerHTML = '<div class="mtg-done"><span class="mtg-n">&#10003;</span><h2>Kamu sudah terdaftar!</h2><p>Sampai ketemu <b style="color:#F4F4F5">Minggu, 27 Desember 2026 pukul 19.00 WIB</b>. Semua info dan link webinar dibagikan di grup WhatsApp peserta, gabung sekarang supaya tidak ketinggalan.</p><a class="btn" href="' + dc + '" target="_blank" rel="noopener" style="height:50px;padding:0 26px">Gabung Grup WhatsApp</a><p style="font-size:13px">Kalau ada perubahan jadwal, kami kabari di grup.</p></div>';
      })
      .catch(function (err) {
        go.disabled = false; go.textContent = 'Daftar Sekarang, Gratis';
        var key = Object.keys(ERR).filter(function (k) { return String(err.message).indexOf(k) === 0; })[0];
        fail(key ? ERR[key] : 'Pendaftaran belum terkirim karena gangguan koneksi. Coba lagi.');
      });
  };
})();
</script>
</body>
</html>
'''
if SHOW_WEBINAR:
    (ROOT / 'webinar.html').write_text(WEBINAR.replace('__SITE_URL__', SITE_URL))
else:
    (ROOT / 'webinar.html').unlink(missing_ok=True)

# ───────────────────────────── Contact ─────────────────────────────
_cards = (ROOT / 'src' / 'generator' / 'contact_cards.html').read_text()
_svgs = re.findall(r'<svg.*?</svg>', _cards, flags=re.S)
WA_ICON, ARROW, MAIL_ICON = _svgs[0], _svgs[1], _svgs[2]
def contact_card(icon, label, href, text, cfg=''):
    return (f'<div class="ct-card" data-hide-empty>{icon}<span class="ct-label">{label}</span>'
            f'<a href="{href}" class="ct-link"><span{cfg}>{text}</span>{ARROW}</a></div>')
GLOBE_SVG = (ROOT / 'src' / 'generator' / 'globe.svg.frag').read_text().replace('/_blob/2d5aebeddb5d0a63b818258d6ea37530', 'assets/tapp-mark-white.svg?v=2')
CONTACT = head('TAPP | Clip Jadi Penghasilan', 'Hubungi tim TAPP lewat WhatsApp atau email, untuk creator maupun brand.', 'contact') + header('contact') + f"""
<main class="ct">
 <div class="ct-left">
  <section class="ct-hero">
    <h1>Ngobrol Langsung <br><span>Dengan Tim TAPP</span></h1>
    <p>Creator yang mau mulai, atau brand yang siap bikin campaign. Kami balas secepatnya.</p>
  </section>
  <section class="ct-grid">
    {contact_card(WA_ICON, 'WhatsApp untuk Creator', '#whatsapp', 'Chat tim creator TAPP')}
    {contact_card(WA_ICON, 'WhatsApp untuk Brand', '#whatsapp-brand', 'Chat tim brand TAPP')}
    {contact_card(MAIL_ICON, 'Hubungi kami di Email', '#mail', 'tappcreators@gmail.com', ' data-config-text="SUPPORT_EMAIL"')}
  </section>
 </div>
  <div class="ct-globe" aria-hidden="true">{GLOBE_SVG}</div>
</main>
""" + FOOT + '\n</body>\n</html>\n'
(ROOT / 'contact.html').write_text(CONTACT.replace('__SITE_URL__', SITE_URL))


# ───────────────────────────── Legal pages ─────────────────────────────
def legal(fname, title, lead, sections, desc):
    toc = ''.join(f'<a href="#{sid}">{t}</a>' for sid, t, _ in sections)
    body = ''.join(f'<h2 id="{sid}">{t}</h2>{html}' for sid, t, html in sections)
    page = head('TAPP | Clip Jadi Penghasilan', desc, fname.replace('.html', '')) + header('') + f'''
<main>
  <div style="display: flex; flex-direction: column; gap: 16px; align-items: flex-start">
    <span class="pill">Berlaku sejak 30 September 2026</span>
    <h1 class="h1">{title}</h1>
    <p class="lead">{lead}</p>
  </div>
  <div class="legal">
    <nav class="toc" aria-label="Daftar isi">{toc}</nav>
    <article class="doc">{body}
      <p class="note">Dokumen ini disusun sebagai dasar awal dan perlu ditinjau oleh konsultan hukum sebelum TAPP diluncurkan secara resmi. Setelah TAPP memiliki badan usaha, nama dan alamat resminya perlu ditambahkan di dokumen ini.</p>
    </article>
  </div>
</main>
''' + FOOT + '\n</body>\n</html>\n'
    (ROOT / fname).write_text(page.replace('__SITE_URL__', SITE_URL))

P = lambda *xs: ''.join(f'<p>{x}</p>' for x in xs)
UL = lambda *xs: '<ul>' + ''.join(f'<li>{x}</li>' for x in xs) + '</ul>'
MAIL = '<a href="#mail">email support TAPP</a>'

legal('privacy.html', 'Kebijakan Privasi', 'Bagaimana TAPP mengumpulkan, memakai, dan melindungi data pribadimu saat kamu memakai website dan aplikasi TAPP.', [
  ('ringkas', 'Ringkasan', P('TAPP adalah platform distribusi konten berbasis performa yang dikelola oleh tim TAPP ("TAPP", "kami"). Kebijakan ini menjelaskan data yang kami kumpulkan dari creator, brand, dan pengunjung, untuk apa data itu dipakai, dan hak yang kamu miliki berdasarkan Undang-Undang Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi.', 'Kami tidak menjual data pribadimu. Data dipakai untuk menjalankan campaign, memverifikasi views, membayar creator, dan menjaga platform dari penipuan.')),
  ('data', 'Data yang kami kumpulkan', '<h3>Data yang kamu berikan</h3>' + UL('Akun: nama lengkap, username, email, kata sandi (disimpan dalam bentuk terenkripsi), dan kota.', 'Akun media sosial: platform, username, link profil, dan jumlah pengikut yang kamu masukkan.', 'Metode pencairan: nama bank atau e-wallet, nama pemilik, dan nomor rekening atau nomor e-wallet.', 'Submission: link postingan, tanggal posting, catatan, dan tangkapan layar yang kamu unggah.', 'Pesan ke tim TAPP: pertanyaan support dan pengajuan keberatan.') + '<h3>Data yang tercatat saat kamu memakai TAPP</h3>' + UL('Metrik postingan: views, likes, komentar, share, dan simpanan yang dicatat tim TAPP atau diambil otomatis lewat API resmi platform untuk menghitung qualified views.', 'Riwayat aktivitas penting di akun, misalnya perubahan metode pencairan dan keputusan review, untuk keperluan audit dan keamanan.', 'Data penggunaan aplikasi dan website secara umum (halaman yang dibuka, fitur yang dipakai) yang dikaitkan hanya dengan ID akun, tanpa nama atau email.', 'Token perangkat untuk mengirim notifikasi push, jika kamu mengaktifkannya.')),
  ('terhubung', 'Akun TikTok dan Instagram yang kamu hubungkan', P('Jika kamu menekan "Hubungkan dengan TikTok" atau "Hubungkan dengan Instagram", kamu login langsung di TikTok atau Instagram dan memberi izin kepada TAPP. Kami tidak pernah melihat kata sandi akun tersebut.') + UL(
    '<b>Yang kami ambil:</b> ID akun, username, jumlah pengikut, serta views, likes, komentar, share, dan simpanan dari postingan yang <b>kamu submit ke campaign</b>. Postingan lain tidak kami simpan.',
    '<b>Untuk apa:</b> membuktikan akun itu milikmu (satu akun hanya untuk satu creator) dan menghitung bayaranmu per 1.000 qualified views secara otomatis.',
    '<b>Yang tidak kami lakukan:</b> memposting, mengirim pesan, atau mengubah apa pun di akunmu, dan menjual atau membagikan data ini ke pihak lain selain brand campaign terkait (sebatas metrik clip).',
    '<b>Keamanan:</b> token akses disimpan terenkripsi dan hanya dipakai di server TAPP.',
    f'<b>Memutus dan menghapus data:</b> kamu bisa mencabut izin kapan saja dari pengaturan aplikasi TikTok/Instagram, atau meminta kami lewat {MAIL}. Saat diputus, token langsung dihapus. Untuk penghapusan seluruh data, lihat bagian "Hak kamu".')),
  ('pakai', 'Untuk apa data dipakai', UL('Membuat dan mengelola akun, serta memverifikasi email dan akun media sosialmu.', 'Mencocokkan creator dengan campaign yang relevan berdasarkan platform dan rekam jejak.', 'Mereview submission dan memverifikasi views, termasuk mendeteksi bot, akun palsu, dan lonjakan views yang janggal.', 'Menghitung penghasilan dan memproses pencairan ke rekening bank atau e-wallet milikmu.', 'Menyusun laporan campaign untuk brand.', 'Mengirim notifikasi terkait akun, campaign, submission, dan pencairan.', 'Menanggapi pertanyaan support dan keberatan.', 'Memenuhi kewajiban hukum, termasuk perpajakan dan pencegahan penipuan.')),
  ('bagi', 'Dengan siapa data dibagikan', UL('<b>Brand</b> yang campaign-nya kamu kerjakan dapat melihat username TAPP-mu, link postingan, platform, dan metrik clip untuk campaign tersebut. Brand tidak melihat email, nomor rekening, atau data pencairanmu.', '<b>Penyedia layanan</b> yang membantu TAPP beroperasi: penyimpanan data dan autentikasi (Supabase), pengiriman email, analitik produk (PostHog), dan hosting website. Mereka hanya memproses data sesuai instruksi kami.', '<b>Bank dan penyedia e-wallet</b> saat kami memproses pencairan.', '<b>Otoritas yang berwenang</b> jika diwajibkan oleh hukum.') + P('Sebagian penyedia layanan dapat menyimpan data di server di luar Indonesia. Dalam hal itu kami memastikan ada perlindungan yang memadai sesuai ketentuan pelindungan data pribadi yang berlaku.')),
  ('simpan', 'Berapa lama data disimpan', P('Data akun disimpan selama akunmu aktif. Catatan keuangan (penghasilan dan pencairan) serta catatan audit disimpan selama diwajibkan oleh ketentuan perpajakan dan akuntansi, paling lama 10 (sepuluh) tahun setelah transaksi sesuai ketentuan perpajakan. Setelah akun ditutup, data yang tidak lagi dibutuhkan dihapus atau dianonimkan.')),
  ('aman', 'Keamanan data', P('Akses ke data dibatasi per peran: creator hanya melihat datanya sendiri, brand hanya melihat data campaign miliknya, dan admin TAPP bekerja lewat fungsi yang tercatat. Kata sandi disimpan dalam bentuk terenkripsi, koneksi memakai HTTPS, dan riwayat perubahan sensitif dicatat. Nomor rekening di catatan audit hanya disimpan empat digit terakhir.')),
  ('hak', 'Hak kamu', UL('Mengakses dan mendapatkan salinan data pribadimu.', 'Memperbaiki data yang tidak akurat, sebagian besar bisa langsung lewat halaman profil di aplikasi.', 'Meminta penghapusan data atau penutupan akun, dengan pengecualian data yang wajib kami simpan menurut hukum.', 'Menarik persetujuan, misalnya mematikan notifikasi push.', 'Mengajukan keberatan atas pemrosesan data tertentu.') + P(f'Ajukan permintaan lewat {MAIL}. Kami menanggapi paling lambat 3 x 24 jam untuk konfirmasi penerimaan dan menyelesaikannya sesuai jangka waktu yang ditetapkan peraturan.')),
  ('anak', 'Pengguna di bawah umur', P('TAPP ditujukan untuk pengguna berusia 17 tahun ke atas. Pengguna berusia 17 tahun yang belum dewasa menurut hukum harus mendapat izin orang tua atau wali untuk mendaftar dan menerima pembayaran. Jika kami mengetahui akun dibuat tanpa izin tersebut, akun dapat dibatasi.')),
  ('ubah', 'Perubahan kebijakan', P('Kami dapat memperbarui kebijakan ini. Perubahan penting akan kami umumkan lewat aplikasi atau email sebelum berlaku. Tanggal berlaku terbaru selalu tercantum di bagian atas halaman ini.')),
  ('kontak', 'Kontak', P(f'Pertanyaan tentang privasi dapat dikirim ke {MAIL}. Kami menanggapi dalam 3 x 24 jam hari kerja.')),
], 'Kebijakan Privasi TAPP: data yang dikumpulkan, penggunaannya, dan hak pengguna menurut UU PDP.')

legal('terms.html', 'Syarat Layanan', 'Aturan memakai TAPP untuk creator dan brand. Dengan membuat akun, kamu menyetujui syarat ini.', [
  ('umum', 'Ketentuan umum', P('Syarat Layanan ini mengatur penggunaan website dan aplikasi TAPP yang dikelola oleh tim TAPP ("TAPP", "kami"). TAPP mempertemukan brand yang ingin kontennya didistribusikan dengan creator yang membuat dan memposting clip pendek, lalu membayar creator berdasarkan views yang lolos verifikasi.', 'Dengan mendaftar atau memakai TAPP, kamu menyetujui Syarat Layanan ini dan <a href="privacy.html">Kebijakan Privasi</a>.')),
  ('akun', 'Akun', UL('Kamu harus berusia minimal 17 tahun. Jika belum dewasa menurut hukum, kamu wajib mendapat izin orang tua atau wali.', 'Data yang kamu masukkan harus benar dan milikmu sendiri. Satu orang hanya boleh memiliki satu akun creator.', 'Akun media sosial yang dihubungkan harus milikmu dan hanya boleh terhubung ke satu akun TAPP.', 'Kamu bertanggung jawab menjaga kerahasiaan kata sandi dan semua aktivitas di akunmu.', 'Akun creator dapat digunakan untuk campaign setelah disetujui tim TAPP.')),
  ('creator', 'Ketentuan untuk creator', '<h3>Campaign dan submission</h3>' + UL('Setiap campaign punya brief, tarif per 1.000 views, platform, batas waktu, minimal views untuk klaim, dan batas maksimal per clip. Aturan di halaman campaign berlaku untuk campaign tersebut.', 'Clip harus diposting dari akun yang terhubung ke profil TAPP-mu, setelah kamu bergabung ke campaign, dan dikirim sebelum batas waktu.', 'Satu postingan hanya boleh disubmit satu kali di seluruh TAPP.', 'Tim TAPP dapat menyetujui, meminta revisi, menolak, atau menandai submission. Alasannya akan ditampilkan kepadamu.') + '<h3>Penghasilan</h3>' + UL('Penghasilan dihitung dari qualified views, yaitu views yang lolos verifikasi, dikali tarif campaign per 1.000 views, sampai batas maksimal per clip dan selama budget campaign masih tersedia.', 'Setelah clip diterima, bayarannya masuk ke saldo TAPP-mu dan bisa ditarik 7 hari kemudian (masa tahan untuk cek views palsu atau video dihapus). Saldo ditarik ke rekening bank atau e-wallet atas nama yang sesuai di profilmu, minimal Rp50.000, dan diproses maksimal 2x24 jam hari kerja. Ada batas per penarikan sesuai rank (New Rp5 juta, Rising Rp10 juta, Verified Rp25 juta, Proven Rp50 juta, Elite Rp100 juta); sisanya bisa ditarik di penarikan berikutnya. Rekening atau e-wallet tujuan wajib milik pribadimu.', 'Tarif yang tampil sudah bersih setelah fee platform 20%. Setiap penarikan dikenakan biaya transfer Rp5.000, tanpa potongan persen lagi. Creator level Rising ke atas mendapat bonus dari TAPP saat menarik saldo, makin tinggi level makin besar bonusnya. Rinciannya terlihat di riwayat pencairanmu.', 'Kamu bertanggung jawab atas kewajiban pajak atas penghasilanmu, kecuali TAPP diwajibkan memotong pajak menurut peraturan yang berlaku.') + '<h3>Yang dilarang</h3>' + UL('Membeli views, memakai bot, akun palsu, atau cara lain untuk menaikkan angka secara tidak wajar.', 'Memakai akun media sosial milik orang lain.', 'Mengirim ulang postingan lama, postingan orang lain, atau konten yang menyesatkan.', 'Menghapus atau mengubah postingan menjadi privat sebelum masa pelacakan campaign selesai.', 'Konten yang melanggar hukum, hak cipta, atau pedoman komunitas platform tempat konten diposting.') + P('Pelanggaran dapat membuat submission ditolak, penghasilan dari submission tersebut dibatalkan, dan akun ditangguhkan atau ditutup. Untuk kecurangan berat (bot, akun palsu, penipuan), email, akun sosial, dan rekeningmu masuk blacklist permanen sehingga tidak bisa dipakai lagi di TAPP. Banding dapat diajukan ke admin.')),
  ('brand', 'Ketentuan untuk brand', UL('Akses brand dibuka lewat undangan dari tim TAPP.', 'Brief, tarif per 1.000 views, platform, dan budget reward disepakati bersama TAPP sebelum campaign disetujui. Setelah disetujui, syarat komersial campaign terkunci.', 'Brand menjamin memiliki hak atas konten sumber dan materi yang diberikan kepada creator.') + '<h3>Budget</h3>' + UL('Budget disepakati dengan account manager dan disetor lewat kanal resmi TAPP. Biaya layanan platform 18% dipotong dari setoran; sisanya menjadi budget campaign. Contoh: setor Rp10.000.000, budget Rp8.200.000.', 'Budget dipotong saat klip disetujui, sebesar qualified views dikali tarif per 1.000 views. Views yang belum lolos verifikasi tidak memotong budget.', 'Pengeluaran tidak pernah melebihi budget. Saat budget habis, campaign otomatis berhenti membayar views baru.', 'Biaya yang dikenakan bank atau penyedia jasa pembayaran saat setoran menjadi tanggungan brand.') + '<h3>Refund</h3>' + UL('Sisa budget yang belum terpotong dapat ditarik kembali atas permintaan brand, dengan potongan biaya penarikan dana 11% dari nilai yang ditarik.', 'Budget yang sudah terpotong untuk klip yang disetujui tidak dapat direfund, termasuk karena ketidakpuasan atas hasil campaign. Klip yang dihapus creator setelah dibayar juga tidak menimbulkan hak refund.', 'Permintaan refund diajukan lewat kanal resmi TAPP. Campaign dihentikan, klip yang masih direview diselesaikan, lalu sisa budget dikembalikan paling lambat 3 hari kerja ke rekening yang sama dengan rekening penyetoran.', 'Jika campaign terhenti karena kesalahan TAPP, sisa budget direfund tanpa potongan biaya layanan.', 'Pembatalan atau penarikan kembali transfer atas budget yang sudah terpakai merupakan pelanggaran; kekurangannya menjadi kewajiban brand untuk dilunasi paling lambat 7 hari kerja.')),
  ('konten', 'Konten dan hak kekayaan intelektual', P('Konten sumber dan materi brand tetap milik brand. Creator memperoleh izin terbatas untuk memakai materi tersebut hanya untuk campaign yang diikuti. Clip yang diposting creator tetap berada di akun creator. Dengan mengirim submission, creator memberi TAPP dan brand terkait izin untuk menampilkan link, cuplikan, dan metrik clip tersebut dalam laporan campaign dan materi promosi TAPP.', 'Nama, logo, dan tampilan TAPP adalah milik TAPP dan tidak boleh dipakai tanpa izin tertulis.')),
  ('keberatan', 'Keberatan dan support', P(f'Jika kamu tidak setuju dengan keputusan review atau pembayaran, ajukan keberatan dari aplikasi. Tim TAPP akan meninjau ulang dan mengabarkan keputusannya. Pertanyaan lain dapat dikirim lewat menu Bantuan di aplikasi atau {MAIL}.')),
  ('tutup', 'Penangguhan dan penutupan akun', P('Kamu dapat meminta penutupan akun kapan saja. Clip yang sudah diterima akan dibayar terlebih dahulu. TAPP dapat menangguhkan atau menutup akun yang melanggar Syarat Layanan ini, dengan memberitahukan alasannya.')),
  ('batas', 'Batasan tanggung jawab', P('TAPP disediakan sebagaimana adanya. Metrik bergantung pada data dari platform media sosial pihak ketiga yang dapat berubah atau tidak tersedia. Sejauh diizinkan hukum, TAPP tidak bertanggung jawab atas kerugian tidak langsung, termasuk kehilangan pendapatan, akibat gangguan layanan pihak ketiga, perubahan kebijakan platform, atau tindakan pengguna lain.')),
  ('hukum', 'Hukum yang berlaku', P('Syarat Layanan ini diatur oleh hukum Republik Indonesia. Perselisihan akan diupayakan diselesaikan secara musyawarah terlebih dahulu, dan jika tidak berhasil, melalui Pengadilan Negeri Denpasar.')),
  ('ubah', 'Perubahan syarat', P('Kami dapat memperbarui Syarat Layanan ini. Perubahan penting akan diumumkan lewat aplikasi atau email sebelum berlaku. Dengan tetap memakai TAPP setelah perubahan berlaku, kamu menyetujui syarat yang baru.')),
], 'Syarat Layanan TAPP untuk creator dan brand: akun, campaign, penghasilan, pencairan, dan aturan konten.')

# ───────────────────────────── 404 ─────────────────────────────
NOTFOUND = head('Halaman tidak ditemukan | TAPP', 'Halaman ini tidak ada di TAPP.', '404') + header('') + """
<main style="min-height: 60vh; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; gap: 18px">
  <img src="assets/tapp-mark.svg" alt="" style="width: 72px; height: 72px; filter: drop-shadow(0 0 24px rgba(12,101,196,0.45))">
  <span class="pill">404</span>
  <h1 class="h1">Halaman Ini<br><span>Tidak Ditemukan</span></h1>
  <p class="lead">Mungkin link-nya salah atau halamannya sudah dipindah.</p>
  <div style="display: flex; gap: 12px; flex-wrap: wrap; justify-content: center"><a class="btn" href="index.html">Ke beranda</a><a class="btn ghost" href="campaigns.html">Lihat campaign</a></div>
</main>
""" + FOOT + '\n</body>\n</html>\n'
# 404 pages are served from any path, so asset links must be absolute
(ROOT / '404.html').write_text(NOTFOUND.replace('__SITE_URL__', SITE_URL).replace('href="assets/', 'href="/assets/').replace('src="assets/', 'src="/assets/').replace('href="index.html', 'href="/index.html').replace('href="campaigns.html', 'href="/campaigns.html').replace('href="privacy.html', 'href="/privacy.html').replace('href="terms.html', 'href="/terms.html').replace('href="site.webmanifest', 'href="/site.webmanifest').replace('href="assets/fonts', 'href="/assets/fonts'))

# ───────────────────────────── robots + sitemap ─────────────────────────────
(ROOT / 'robots.txt').write_text(f"User-agent: *\nAllow: /\nDisallow: /src/\nDisallow: /tools/\n\nSitemap: {SITE_URL}/sitemap.xml\n")
from blog_posts import POSTS as _BP
urls = ['', 'campaigns', 'privacy', 'terms', 'meeting'] + (['webinar'] if SHOW_WEBINAR else []) + ['contact', 'blog'] + [f"blog-{b['slug']}" for b in _BP]
# lastmod = last commit that touched the page (helps search engines re-crawl changed pages, e.g. the favicon)
import subprocess, datetime
def _lastmod(u):
    f = ROOT / ('index.html' if u == '' else f'{u}.html')
    try:
        d = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', str(f)], cwd=ROOT, capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:
        d = ''
    return d or datetime.date.today().isoformat()
(ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
  + ''.join(f'  <url><loc>{SITE_URL}/{u}</loc><lastmod>{_lastmod(u)}</lastmod><changefreq>{"daily" if u == "campaigns" else "weekly"}</changefreq></url>\n' for u in urls) + '</urlset>\n')
print('pages built for', SITE_URL)

# ───────────────────────────── Blog ─────────────────────────────
from blog_posts import POSTS
MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']
def tgl(iso):
    y, m, d = iso.split('-')
    return f'{int(d)} {MONTHS[int(m) - 1]} {y}'
POSTS = sorted(POSTS, key=lambda p: p['date'], reverse=True)
url = lambda p: f"blog-{p['slug']}.html"
meta = lambda p: f'<span class="bl-meta"><b>{p["cat"]}</b> · {tgl(p["date"])}</span>'
ART_V = 3   # bump when the covers are re-rendered, so browsers drop the cached images
# Covers: 1600px for the wide slides and the article header, 800px for cards (assets/blog/<id>-800.webp).
art = lambda p, i: (f'<div class="bl-art"><img src="assets/blog/{p["cover"]}.webp?v={ART_V}" srcset="assets/blog/{p["cover"]}-800.webp?v={ART_V} 800w, assets/blog/{p["cover"]}.webp?v={ART_V} 1600w" '
                    f'sizes="{"(max-width: 900px) 100vw, 1100px" if str(i)[0] in "fc" else "(max-width: 700px) 100vw, 400px"}" alt="" '
                    f'loading="{"eager" if str(i)[0] in "fc" else "lazy"}" width="1600" height="900"></div>')

def card(p, i, cls='bl-card'):
    return (f'<a class="{cls}" href="{url(p)}" data-cat="{p["cat"]}" data-q="{(p["title"] + " " + p["excerpt"]).lower()}">'
            f'{art(p, i)}<div class="bl-body">{meta(p)}<h3>{p["title"]}</h3></div></a>')

feat = POSTS[:4]
slides = ''.join(f'<a class="bl-slide" href="{url(p)}">{art(p, f"f{i}")}<div class="bl-over">{meta(p)}<h2 class="bl-st">{p["title"]}</h2></div></a>' for i, p in enumerate(feat))
dots = ''.join(f'<i{" class=on" if i == 0 else ""}></i>' for i in range(len(feat)))
latest = ''.join(card(p, f'l{i}', 'bl-row') for i, p in enumerate(POSTS[:4]))
popular = ''.join(card(p, f'p{i}', 'bl-card bl-big') for i, p in enumerate([p for p in POSTS if p.get('popular')][:3]))
explore = ''.join(card(p, f'e{i}') for i, p in enumerate(POSTS))
tabs = ''.join(f'<button type="button" class="bl-tab{" on" if c == "Terbaru" else ""}" data-cat="{c}" aria-pressed="{"true" if c == "Terbaru" else "false"}">{c}</button>' for c in ['Terbaru', 'Panduan', 'Produk', 'News', 'Brand'])

BLOG_JS = '''<script>
(function () {
  var t = document.getElementById('blTrack'), d = document.querySelectorAll('#blDots i');
  if (t) {
    t.addEventListener('scroll', function () { var i = Math.round(t.scrollLeft / t.clientWidth); d.forEach(function (x, k) { x.className = k === i ? 'on' : ''; }); }, { passive: true });
    var auto = setInterval(function () { var i = Math.round(t.scrollLeft / t.clientWidth) + 1; t.scrollTo({ left: (i >= d.length ? 0 : i) * t.clientWidth, behavior: 'smooth' }); }, 5000);
    t.addEventListener('pointerdown', function () { clearInterval(auto); });
  }
  var cat = 'Terbaru', q = document.getElementById('blQ'), cards = document.querySelectorAll('#blGrid .bl-card'), empty = document.getElementById('blEmpty');
  function apply() {
    var s = (q.value || '').trim().toLowerCase(), n = 0;
    cards.forEach(function (c) { var ok = (cat === 'Terbaru' || c.dataset.cat === cat) && (!s || c.dataset.q.indexOf(s) >= 0); c.hidden = !ok; if (ok) n++; });
    empty.hidden = n > 0;
  }
  document.querySelectorAll('.bl-tab').forEach(function (b) { b.addEventListener('click', function () {
    cat = b.dataset.cat; document.querySelectorAll('.bl-tab').forEach(function (x) { x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', x === b); }); apply(); }); });
  q.addEventListener('input', apply);
  document.getElementById('blForm').addEventListener('submit', function (e) { e.preventDefault(); apply(); });
})();
</script>'''

BLOG = head('TAPP | Clip Jadi Penghasilan', 'Update produk, panduan clipping, dan kabar terbaru dari TAPP untuk creator dan brand.', 'blog') + header('blog') + f'''
<main class="bl">
  <section class="bl-hero"><h1>Update, Panduan, dan <span>Info Terbaru</span></h1>
  <p>Kabar produk, panduan clipping, dan tips dari tim TAPP untuk creator dan brand.</p></section>
  <section class="bl-feat"><div class="bl-track" id="blTrack">{slides}</div><div class="bl-dots" id="blDots">{dots}</div></section>
  <section class="bl-sec"><h2>Artikel Terbaru</h2><div class="bl-rows">{latest}</div></section>
  <section class="bl-sec"><h2>Populer</h2><div class="bl-grid">{popular}</div></section>
  <section class="bl-sec" id="eksplor"><h2>Eksplor Artikel</h2>
    <div class="bl-tabs" role="group" aria-label="Kategori artikel">{tabs}</div>
    <form class="bl-search" id="blForm" role="search"><input id="blQ" type="search" placeholder="Cari panduan, update, atau info lain" aria-label="Cari artikel">
      <button type="submit" aria-label="Cari"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg></button></form>
    <div class="bl-grid" id="blGrid">{explore}</div><p class="bl-empty" id="blEmpty" hidden>Belum ada artikel yang cocok.</p>
  </section>
</main>
''' + FOOT + BLOG_JS + '\n</body>\n</html>\n'
(ROOT / 'blog.html').write_text(BLOG.replace('__SITE_URL__', SITE_URL))

for p in POSTS:
    more = ''.join(card(o, f'm{i}') for i, o in enumerate([o for o in POSTS if o is not p][:3]))
    cta = ('<a class="btn" href="meeting.html">Jadwalkan Meeting</a>' if p['cat'] == 'Brand'
           else '<a class="btn" href="#app:/register">Mulai Sekarang</a><a class="btn ghost" href="campaigns.html">Jelajahi Campaign</a>')
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': p['title'], 'description': p['excerpt'],
                     'datePublished': p['date'], 'inLanguage': 'id-ID', 'image': '__SITE_URL__/assets/og-image.png?v=5',
                     'mainEntityOfPage': f'__SITE_URL__/{url(p)[:-5]}', 'author': {'@type': 'Organization', 'name': 'TAPP'},
                     'publisher': {'@type': 'Organization', 'name': 'TAPP', 'logo': {'@type': 'ImageObject', 'url': '__SITE_URL__/assets/icons/icon-512.png'}}},
                    ensure_ascii=False)
    page = head(f'{p["title"]} · Blog TAPP', p['excerpt'], url(p)[:-5], f'<script type="application/ld+json">{ld}</script>\n') + header('blog') + f'''
<main class="bl bl-post">
  <a class="bl-back" href="blog.html">&#8249; Semua artikel</a>
  <header class="bl-ph">{meta(p)}<h1>{p["title"]}</h1><p>{p["excerpt"]}</p></header>
  <div class="bl-cover">{art(p, "c")}</div>
  <article class="bl-prose">{p["body"]}</article>
  <div class="bl-cta">{cta}</div>
  <section class="bl-sec"><h2>Artikel Lainnya</h2><div class="bl-grid">{more}</div></section>
</main>
''' + FOOT + '\n</body>\n</html>\n'
    page = page.replace('<meta property="og:type" content="website">', f'<meta property="og:type" content="article">\n<meta property="article:published_time" content="{p["date"]}">', 1)
    (ROOT / url(p)).write_text(page.replace('__SITE_URL__', SITE_URL))
