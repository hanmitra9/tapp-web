#!/usr/bin/env python3
"""Webinar poster, "talks" event layout in the tappcreators.com style: nav header, hashtag pill, Inter Tight 500
headline with the site's gradient line, speaker inside the glowing blue hub tile (head breaking out of the top)
wired to HUD cards, Tanggal/Jam/Via chips, site primary + secondary buttons.
Renders webinar-talks-feed.png (1080x1350) and webinar-talks-story.png (1080x1920) @2x.
  python3 site/tools/webinar/make_talks.py OUT
No money amounts anywhere."""
import argparse, pathlib
H = pathlib.Path(__file__).resolve().parent
R = H.parents[1]
ap = argparse.ArgumentParser(); ap.add_argument('out')
ap.add_argument('--tanggal', default='Minggu, 27 Des 2026'); ap.add_argument('--jam', default='19.00 WIB')
ap.add_argument('--nama', default='Arya Satria'); ap.add_argument('--peran', default='Co-Founder TAPP')
a = ap.parse_args()
OUT = pathlib.Path(a.out).resolve()
MARK = (R / 'assets/tapp-mark-white.svg').read_text()
mk = lambda w, extra='': MARK.replace('<svg', f'<svg style="width:{w}px;height:{w * .93:.0f}px;flex:none;{extra}"', 1)
SPK = (H / 'assets/speaker.png').as_uri()
DC = '<svg viewBox="0 0 24 24" width="38" height="38" fill="#fff" style="flex:none"><path d="M19.3 5.3A16.6 16.6 0 0 0 15.2 4l-.5 1a15.4 15.4 0 0 0-5.4 0l-.5-1a16.5 16.5 0 0 0-4.1 1.3C2 9.2 1.3 13 1.6 16.8a16.7 16.7 0 0 0 5 2.5l1.1-1.7a10.8 10.8 0 0 1-1.7-.8l.4-.3a11.9 11.9 0 0 0 11.2 0l.4.3c-.5.3-1.1.6-1.7.8l1.1 1.7a16.6 16.6 0 0 0 5-2.5c.4-4.4-.7-8.2-3.1-11.5zM8.5 14.5c-1 0-1.8-.9-1.8-2s.8-2 1.8-2 1.8.9 1.8 2-.8 2-1.8 2zm7 0c-1 0-1.8-.9-1.8-2s.8-2 1.8-2 1.8.9 1.8 2-.8 2-1.8 2z"/></svg>'

CSS = f'''
@font-face{{font-family:IT;src:url('{R.as_uri()}/assets/fonts/InterTight-Variable.woff2')}}
@font-face{{font-family:G;src:url('{R.as_uri()}/assets/fonts/Geist-Variable.woff2')}}
@font-face{{font-family:SI;src:url('{(R / 'tools/brand_story/InstrumentSerif-Italic.woff2').as_uri()}')}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;overflow:hidden;position:relative;color:#F4F4F5;font-family:G;background:#060608}}
.abs{{position:absolute}}
.cols{{position:absolute;inset:0;background:repeating-linear-gradient(90deg,rgba(255,255,255,.028) 0 1px,transparent 1px 90px);
  -webkit-mask-image:radial-gradient(75% 60% at 50% 45%,#000,transparent 85%)}}
.glow{{position:absolute;left:50%;border-radius:50%;background:radial-gradient(closest-side,rgba(20,100,220,.34),transparent);filter:blur(20px)}}
.nav{{display:flex;align-items:center;gap:14px;padding:12px 22px;border-radius:999px;background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.1);font:500 24px G;color:#d8e8fb}}
.nav i{{width:10px;height:10px;border-radius:50%;background:#34d27b;box-shadow:0 0 10px #34d27b}}
.pill{{display:inline-flex;align-items:center;gap:14px;padding:12px 26px 12px 12px;border-radius:999px;background:rgba(255,255,255,.04);
  border:1px solid rgba(255,255,255,.10);font:500 26px G;color:#d8e8fb;letter-spacing:.3px}}
.pill .d{{width:36px;height:36px;border-radius:10px;display:grid;place-items:center;background:linear-gradient(180deg,#55A0F1,#0C65C4 50%,#104F92)}}
h1{{font:500 84px/1 IT;letter-spacing:-2.5px;text-align:center}}
h1 em{{display:block;font:italic 400 176px/.92 SI;letter-spacing:-3px;padding:0 20px 14px;
  background:linear-gradient(96deg,#F2F7FE,#A4CCF8 30%,#54A0F1 64%,#1A6FD2);-webkit-background-clip:text;color:transparent;
  filter:drop-shadow(0 10px 40px rgba(40,130,255,.35))}}
h1 .u{{display:block;width:360px;height:2px;margin:6px auto 0;background:linear-gradient(90deg,transparent,#75B2F4,transparent)}}
.tile{{position:absolute;border-radius:56px;background:linear-gradient(180deg,#55A0F1 0%,#0C65C4 50%,#104F92 100%);border:1px solid rgba(194,221,250,.35);
  box-shadow:0 0 0 18px rgba(40,120,240,.06),0 0 140px rgba(40,130,255,.55),inset 0 2px 0 rgba(255,255,255,.35),inset 0 -2px 0 rgba(0,0,0,.25)}}
.ring{{position:absolute;border-radius:50%;border:1px solid rgba(117,178,244,.14)}}
.card{{position:absolute;background:linear-gradient(180deg,#121319,#0c0d11);border:1px solid rgba(255,255,255,.09);border-radius:24px;padding:20px 22px;
  box-shadow:0 30px 60px rgba(0,0,0,.5)}}
.k{{font:400 20px G;color:#8b8f98}} .v{{font:500 32px G;color:#fff}}
.tag{{display:inline-flex;align-items:center;gap:14px;padding:12px 26px 12px 12px;border-radius:999px;background:rgba(8,10,16,.82);
  border:1px solid rgba(255,255,255,.14);backdrop-filter:blur(12px);box-shadow:0 20px 50px rgba(0,0,0,.5)}}
.tag .d{{width:48px;height:48px;border-radius:13px;display:grid;place-items:center;background:linear-gradient(180deg,#55A0F1,#0C65C4 50%,#104F92)}}
.info{{display:flex;gap:16px;justify-content:center}}
.info div{{padding:18px 26px;border-radius:18px;background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.09);min-width:220px}}
.info small{{display:block;font:500 18px G;letter-spacing:2px;color:#75B2F4;text-transform:uppercase}} .info b{{display:block;margin-top:6px;font:500 28px G}}
.btns{{display:flex;gap:18px;justify-content:center}}
.bp{{display:inline-flex;align-items:center;gap:14px;padding:26px 48px;border-radius:18px;font:500 32px G;color:#fff;background:linear-gradient(180deg,#55A0F1 0%,#0C65C4 50%,#104F92 100%);
  border:1px solid rgba(194,221,250,.28);box-shadow:0 18px 50px -14px rgba(12,101,196,.95),inset 0 1px 0 rgba(255,255,255,.28),inset 0 -1px 0 rgba(0,0,0,.25)}}
.bs{{padding:26px 44px;border-radius:18px;font:500 32px G;color:#fff;background:#111216;border:1px solid rgba(255,255,255,.12)}}
'''
TT = '<svg viewBox="0 0 24 24" width="24" height="24" fill="#fff"><path d="M16.6 5.8A4.3 4.3 0 0 1 15 3.2h-2.7v11.6a2.3 2.3 0 1 1-2.4-2.3c.2 0 .5 0 .7.1V9.8a5.1 5.1 0 1 0 4.4 5V9.2c1 .7 2.2 1.1 3.5 1.1V7.6c-.8 0-1.6-.3-2.3-.8z"/></svg>'
HOME = '<svg viewBox="0 0 24 24" width="36" height="36" fill="none" stroke="#75B2F4" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/></svg>'

def wire(d):
    return (f'<path d="{d}" fill="none" stroke="url(#w)" stroke-width="2.2"/>'
            f'<path d="{d}" fill="none" stroke="#5aa6ff" stroke-width="7" opacity=".12"/>')

def poster(h, y):
    tx, tw, ty, th, lift = y['tx'], y['tw'], y['ty'], y['th'], y['lift']; pw = tw + 70
    cx, cy = tx + tw / 2, ty + th / 2
    lc, rc = y['lc'], y['rc']   # (left, top) of the HUD cards
    w1 = f"M{lc[0] + 250} {lc[1] + 60} C {tx - 10} {lc[1] + 60}, {tx - 40} {cy - 40}, {tx} {cy - 40}"
    w2 = f"M{tx + tw} {cy + 60} C {tx + tw + 40} {cy + 60}, {rc[0] - 30} {rc[1] + 60}, {rc[0]} {rc[1] + 60}"
    return f'''<!doctype html><meta charset="utf-8"><style>{CSS}body{{height:{h}px}}</style><body><div class="cols"></div>
<div class="glow" style="top:{ty - 200}px;width:1000px;height:{th + 420}px;margin-left:-500px"></div>
<div class="ring" style="left:{cx - th * .85}px;top:{cy - th * .85}px;width:{th * 1.7}px;height:{th * 1.7}px"></div>
<div class="ring" style="left:{cx - th * 1.2}px;top:{cy - th * 1.2}px;width:{th * 2.4}px;height:{th * 2.4}px;border-color:rgba(117,178,244,.07)"></div>
<div class="abs" style="left:64px;top:44px;display:flex;align-items:center;gap:14px">
  <span style="width:56px;height:56px;border-radius:15px;display:grid;place-items:center;background:linear-gradient(180deg,#55A0F1,#0C65C4 50%,#104F92)">{mk(31)}</span>
  <span style="font:600 36px IT;letter-spacing:.5px">TAPP</span></div>
<div class="abs" style="right:64px;top:48px"><span class="nav"><i></i>Webinar Gratis · Live</span></div>
<div class="abs" style="left:0;right:0;top:{y['pill']}px;text-align:center"><span class="pill"><span class="d">{mk(20)}</span>#TAPPTalks · Belajar clipping</span></div>
<h1 class="abs" style="left:0;right:0;top:{y['h1']}px">Side Hustle dari Rumah<em>tanpa modal.</em><span class="u"></span></h1>
<svg class="abs" style="left:0;top:0" width="1080" height="{h}"><defs><linearGradient id="w" x1="0" x2="1"><stop offset="0" stop-color="#75B2F4" stop-opacity=".2"/><stop offset=".5" stop-color="#75B2F4"/><stop offset="1" stop-color="#75B2F4" stop-opacity=".25"/></linearGradient></defs>
{wire(w1)}{wire(w2)}<circle cx="{lc[0] + 250}" cy="{lc[1] + 60}" r="5" fill="#9cc8f7"/><circle cx="{rc[0]}" cy="{rc[1] + 60}" r="5" fill="#9cc8f7"/></svg>
<div class="tile" style="left:{tx}px;top:{ty}px;width:{tw}px;height:{th}px"></div>
<div class="abs" style="left:{tx}px;top:{ty - lift}px;width:{tw}px;height:{th + lift}px;overflow:hidden;border-radius:0 0 56px 56px">
  <img src="{SPK}" style="display:block;width:{pw}px;margin-left:-35px;-webkit-mask-image:linear-gradient(180deg,#000 62%,transparent 92%)"></div>
<div class="card" style="left:{lc[0]}px;top:{lc[1]}px;width:250px"><div style="display:flex;gap:10px;align-items:center;font:500 22px G">{TT}@akunkamu</div>
  <div class="k" style="margin-top:12px">Qualified views</div><div class="v">86K</div></div>
<div class="card" style="left:{rc[0]}px;top:{rc[1]}px;width:250px;text-align:center">{HOME}<div class="v" style="font-size:26px;margin-top:4px">Dari rumah</div><div class="k" style="font-size:18px">Tanpa modal · cukup HP</div></div>
<div class="abs" style="left:0;right:0;top:{ty + th - 46}px;text-align:center"><span class="tag"><span class="d">{mk(26)}</span><span style="text-align:left"><b style="display:block;font:500 28px G">{a.nama}</b><span style="font:400 20px G;color:#8fb9ee">Pembicara · {a.peran}</span></span></span></div>
<div class="abs" style="left:0;right:0;top:{y['info']}px"><div class="info"><div><small>Tanggal</small><b>{a.tanggal}</b></div><div><small>Jam</small><b>{a.jam}</b></div><div><small>Via</small><b>Discord</b></div></div></div>
<div class="abs" style="left:0;right:0;top:{y['btn']}px"><div class="btns"><span class="bp">{DC}Gabung Discord</span><span class="bs">Link di bio</span></div></div>
</body>'''

feed = poster(1350, dict(pill=140, h1=214, tx=350, tw=380, ty=620, th=360, lift=130, lc=(40, 600), rc=(790, 790), info=1056, btn=1190))
story = poster(1920, dict(pill=240, h1=326, tx=310, tw=460, ty=880, th=480, lift=170, lc=(40, 860), rc=(790, 1180), info=1500, btn=1660))

OUT.mkdir(parents=True, exist_ok=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium')
    for name, html, h in (('webinar-talks-feed', feed, 1350), ('webinar-talks-story', story, 1920)):
        pg = br.new_page(viewport={'width': 1080, 'height': h}, device_scale_factor=2)
        f = OUT / f'_{name}.html'; f.write_text(html); pg.goto(f.as_uri()); pg.wait_for_timeout(700)
        pg.screenshot(path=str(OUT / f'{name}.png')); f.unlink(); pg.close()
    br.close()
print(OUT)
