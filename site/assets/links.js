// Rewrites placeholder links (#app:/path, #mail, #discord, #instagram, #whatsapp, #whatsapp-brand, #mail-brand) from config.js.
// Links whose target isn't configured are hidden instead of pointing nowhere.
(function () {
  function apply(root) {
    var c = window.TAPP_CONFIG || {};
    var map = { '#mail': c.SUPPORT_EMAIL ? 'mailto:' + c.SUPPORT_EMAIL : '', '#discord': c.DISCORD_URL, '#instagram': c.INSTAGRAM_URL, '#whatsapp': c.WHATSAPP_URL, '#whatsapp-brand': c.WHATSAPP_BRAND_URL,
      '#mail-brand': c.BRAND_EMAIL ? 'mailto:' + c.BRAND_EMAIL : '' };
    (root || document).querySelectorAll('a[href]').forEach(function (a) {
      var h = a.getAttribute('href');
      if (h.indexOf('#app:') === 0) {
        if (c.APP_URL) a.setAttribute('href', c.APP_URL.replace(/\/$/, '') + h.slice(5));
        else a.setAttribute('href', '#');
        return;
      }
      if (Object.prototype.hasOwnProperty.call(map, h)) {
        if (map[h]) { a.setAttribute('href', map[h]); if (h !== '#mail' && h !== '#mail-brand') { a.target = '_blank'; a.rel = 'noopener'; } }
        else a.style.display = 'none';
      }
    });
    // Show configured values as link text (e.g. the brand email address).
    (root || document).querySelectorAll('[data-config-text]').forEach(function (el) {
      var v = c[el.getAttribute('data-config-text')]; if (v) el.textContent = v;
    });
    // Signed in already (the app shares this site's storage): the header offers Dashboard instead of Log In / Sign Up.
    if (signedIn() && c.APP_URL) {
      var home = c.APP_URL.replace(/\/$/, '');
      (root || document).querySelectorAll('header a').forEach(function (a) {
        var t = (a.textContent || '').trim();
        if (t === 'Log In') a.style.display = 'none';
        if (t === 'Sign Up') { a.textContent = 'Dashboard'; a.setAttribute('href', home + '/dashboard'); }
      });
    }
    // Signed in: "Ambil campaign" on a landing card opens that campaign in the app instead of the sign-up page.
    if (signedIn() && c.APP_URL && c.SUPABASE_URL && c.SUPABASE_ANON_KEY) {
      var cards = (root || document).querySelectorAll('a[data-campaign]');
      if (cards.length) {
        fetch(c.SUPABASE_URL + '/rest/v1/rpc/public_campaigns', { method: 'POST', headers: { apikey: c.SUPABASE_ANON_KEY, 'Content-Type': 'application/json' }, body: '{}' })
          .then(function (r) { return r.ok ? r.json() : []; })
          .then(function (list) {
            var byTitle = {};
            (list || []).forEach(function (k) { byTitle[String(k.title).toLowerCase()] = k.id; });
            cards.forEach(function (a) {
              var id = byTitle[a.getAttribute('data-campaign').toLowerCase()];
              a.setAttribute('href', c.APP_URL.replace(/\/$/, '') + (id ? '/campaign/' + encodeURIComponent(id) : '/dashboard/campaigns'));
            });
          })
          .catch(function () { /* keep the default link */ });
      }
    }
    // "N creator ikut" on landing campaign cards (public list; cached so re-renders refill it at once).
    var jn = (root || document).querySelectorAll('[data-joined]');
    if (jn.length && c.SUPABASE_URL && c.SUPABASE_ANON_KEY) {
      if (!window.__tappJoined) window.__tappJoined = fetch(c.SUPABASE_URL + '/rest/v1/rpc/public_campaigns', { method: 'POST', headers: { apikey: c.SUPABASE_ANON_KEY, 'Content-Type': 'application/json' }, body: '{}' })
        .then(function (r) { return r.ok ? r.json() : []; }).catch(function () { return []; });
      window.__tappJoined.then(function (list) {
        var by = {}; (list || []).forEach(function (k) { by[String(k.title).toLowerCase()] = k; });
        jn.forEach(function (el) {
          var k = by[el.getAttribute('data-joined').toLowerCase()]; if (!k || !k.creators_joined) return;
          var esc = function (s) { return String(s).replace(/[&<>"']/g, function (m) { return '&#' + m.charCodeAt(0) + ';'; }); };
          var ini = (k.joined_initials || []).slice(0, 4), n = k.creators_joined;
          el.innerHTML = '<span class="jn-av">' + ini.map(function (i) { return '<i>' + esc(i) + '</i>'; }).join('') + (n > ini.length ? '<i class="more">+' + (n - ini.length) + '</i>' : '')
            + '</span><span class="jn-t"><b>' + n.toLocaleString('id-ID') + '</b> creator ikut</span>';
        });
      });
    }
    // "Budget tersisa" on landing campaign cards: the live share of budget not yet paid out (same as campaigns.html).
    var bud = (root || document).querySelectorAll('[data-budget]');
    if (bud.length && c.SUPABASE_URL && c.SUPABASE_ANON_KEY) {
      if (!window.__tappJoined) window.__tappJoined = fetch(c.SUPABASE_URL + '/rest/v1/rpc/public_campaigns', { method: 'POST', headers: { apikey: c.SUPABASE_ANON_KEY, 'Content-Type': 'application/json' }, body: '{}' })
        .then(function (r) { return r.ok ? r.json() : []; }).catch(function () { return []; });
      window.__tappJoined.then(function (list) {
        var by = {}; (list || []).forEach(function (k) { by[String(k.title).toLowerCase()] = k; });
        bud.forEach(function (el) {
          var k = by[el.getAttribute('data-budget').toLowerCase()];
          var pct = k ? Math.max(0, Math.min(100, Number(k.budget_left_pct) || 0)) : 0;   // not open any more → 0%
          var t = el.querySelector('[data-budget-pct]'), b = el.querySelector('[data-budget-bar]');
          if (t) t.textContent = pct + '%';
          if (b) b.style.width = pct + '%';
        });
      });
    }
    // Hide a group (e.g. the footer "Social" column) when none of its links are configured.
    (root || document).querySelectorAll('[data-hide-empty]').forEach(function (g) {
      var visible = Array.prototype.some.call(g.querySelectorAll('a'), function (a) { return a.style.display !== 'none'; });
      if (!visible) { if (!g.hasAttribute('data-hid')) { g.setAttribute('data-hid', g.style.display || ''); g.style.display = 'none'; } }
      else if (g.hasAttribute('data-hid')) { g.style.display = g.getAttribute('data-hid'); g.removeAttribute('data-hid'); }
    });
  }
  function signedIn() {
    try {
      for (var i = 0; i < localStorage.length; i++) {
        var k = localStorage.key(i);
        if (/^sb-.+-auth-token$/.test(k) && localStorage.getItem(k)) return true;
      }
    } catch (e) { /* storage blocked */ }
    return false;
  }
  window.TAPP_applyLinks = apply;
  document.addEventListener('DOMContentLoaded', function () { apply(document); });
})();
// Mobile header menu (hamburger). State lives on <html> so a re-render of the header keeps it.
(function () {
  var root = document.documentElement;
  function set(open) {
    root.classList.toggle('menu-open', open);
    document.querySelectorAll('.hb').forEach(function (b) { b.setAttribute('aria-expanded', open); b.setAttribute('aria-label', open ? 'Tutup menu' : 'Buka menu'); });
  }
  document.addEventListener('click', function (e) {
    var t = e.target;
    if (t.closest && t.closest('.hb')) { set(!root.classList.contains('menu-open')); return; }
    if (!root.classList.contains('menu-open')) return;
    if (!t.closest || !t.closest('.mmenu') || t.closest('a')) set(false);
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') set(false); });
  window.addEventListener('resize', function () { if (window.innerWidth > 900) set(false); });
})();

// Announcement bar for Webinar #1, shown on every site page except /webinar until the event is over. Hidden for now (SHOW).
(function () {
  var SHOW = false;
  if (!SHOW) return;
  var END = Date.parse('2026-12-27T23:00:00+07:00');
  if (Date.now() > END || /\/webinar(\.html)?$/.test(location.pathname) || document.getElementById('wbbar')) return;
  var css = '#wbbar{position:relative;z-index:60;display:flex;align-items:center;justify-content:center;gap:16px;height:46px;padding:0 16px;overflow:hidden;'
    + 'background:radial-gradient(60% 140% at 50% 0%,rgba(37,128,235,.22),transparent 70%),#07070A;'
    + 'font:400 14px/1 "Inter Tight",Inter,system-ui,sans-serif;color:#A1A1AA;text-decoration:none;white-space:nowrap}'
    + '#wbbar::before{content:"";position:absolute;left:0;right:0;bottom:0;height:1px;background:linear-gradient(90deg,transparent,rgba(164,204,248,.55) 30%,rgba(84,160,241,.9) 50%,rgba(164,204,248,.55) 70%,transparent)}'
    + '#wbbar::after{content:"";position:absolute;top:0;bottom:0;width:160px;left:-200px;background:linear-gradient(100deg,transparent,rgba(164,204,248,.09),transparent);animation:wbsh 6s ease-in-out infinite}'
    + '@keyframes wbsh{0%,55%{left:-200px}100%{left:110%}}'
    + '#wbbar .wb-sep{width:1px;height:16px;background:rgba(255,255,255,.14)}'
    + '#wbbar .wb-h{color:#E4E4E7;font-weight:400;font-size:14.5px;letter-spacing:-.005em}#wbbar .wb-h b{color:#A4CCF8;font-weight:600}'
    + '#wbbar .wb-d{color:#8A8A94}'
    + '#wbbar .wb-go{display:inline-flex;align-items:center;gap:6px;color:#F4F4F5;font-weight:500;font-size:13.5px;padding:7px 13px;border-radius:999px;border:1px solid rgba(164,204,248,.28);background:rgba(255,255,255,.03);transition:border-color .2s,background .2s}'
    + '#wbbar .wb-go svg{transition:transform .2s}'
    + '#wbbar:hover .wb-go{border-color:rgba(164,204,248,.6);background:rgba(85,160,241,.12)}#wbbar:hover .wb-go svg{transform:translateX(3px)}'
    + '@media (max-width:720px){#wbbar{gap:10px;justify-content:space-between}#wbbar .wb-d,#wbbar .wb-sep.s2{display:none}#wbbar .wb-h{font-size:13.5px}#wbbar .wb-go{padding:6px 11px}}'
    + '@media (max-width:440px){#wbbar .wb-lg{display:none}}'
    + '@media (prefers-reduced-motion:reduce){#wbbar::after{display:none}}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
  var a = document.createElement('a'); a.id = 'wbbar'; a.href = 'webinar.html#ep1';
  a.innerHTML = '<span class="wb-h"><b>Webinar:</b> Side Hustle <span class="wb-lg">dari Rumah, </span>Tanpa Modal</span><span class="wb-sep s2"></span>'
    + '<span class="wb-d">Minggu, 27 Des · 19.00 WIB · Gratis</span>'
    + '<span class="wb-go">Daftar <svg width="12" height="12" viewBox="0 0 12 12" fill="none"><path d="M2 6h8M6.5 2.5 10 6l-3.5 3.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg></span>';
  document.body.insertBefore(a, document.body.firstChild);
})();

// First-party page-view counter (0099): anonymous browser id + page + where the visit came from. No cookies, no names,
// no IPs stored. Shown in Admin → Dashboard → Traffic website.
(function () {
  try {
    var c = window.TAPP_CONFIG || {};
    if (!c.SUPABASE_URL || !c.SUPABASE_ANON_KEY || navigator.webdriver || /bot|crawl|spider|lighthouse/i.test(navigator.userAgent)) return;
    var ls = window.localStorage, vid = ls.getItem('tapp:vid');
    if (!vid) { vid = (crypto.randomUUID ? crypto.randomUUID() : String(Math.random()).slice(2) + Date.now()); ls.setItem('tapp:vid', vid); }
    var q = new URLSearchParams(location.search), ref = '';
    try { var h = document.referrer ? new URL(document.referrer).hostname : ''; ref = h && h !== location.hostname ? h.replace(/^www\./, '') : ''; } catch (e) { /* bad referrer */ }
    var body = { p_path: location.pathname.replace(/\.html$/, '').replace(/\/index$/, '/') || '/', p_ref: ref || null, p_vid: vid,
      p_utm_source: q.get('utm_source'), p_utm_medium: q.get('utm_medium'), p_utm_campaign: q.get('utm_campaign'),
      p_device: matchMedia('(max-width: 760px)').matches ? 'mobile' : 'desktop' };
    fetch(c.SUPABASE_URL + '/rest/v1/rpc/track_visit', { method: 'POST', keepalive: true,
      headers: { apikey: c.SUPABASE_ANON_KEY, 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).catch(function () {});
  } catch (e) { /* storage blocked: skip */ }
})();
