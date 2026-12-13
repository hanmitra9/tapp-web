#!/usr/bin/env python3
"""Free webinar poster in the tappcreators.com hero style: side hustle from home, no capital: clipping on TAPP.
Glowing TAPP hub wired to small cards, Inter Tight 500 headline with the site's blue gradient line,
glossy blue primary button. Renders an IG feed post (1080x1350) and an IG Story (1080x1920), both @2x.
  python3 site/tools/webinar/make.py OUT [--tanggal "Sabtu, 20 Desember 2026"] [--jam "19.00 WITA"] [--via "Zoom"]
No money amounts anywhere (the hub cards show views, never payouts)."""
import argparse, pathlib
H = pathlib.Path(__file__).resolve().parent
R = H.parents[1]
ap = argparse.ArgumentParser(); ap.add_argument('out')
ap.add_argument('--tanggal', default='Minggu, 27 Des 2026'); ap.add_argument('--jam', default='19.00 WIB'); ap.add_argument('--via', default='Discord')
a = ap.parse_args()
OUT = pathlib.Path(a.out).resolve()
MARK = (R / 'assets/tapp-mark-white.svg').read_text()
mk = lambda w: MARK.replace('<svg', f'<svg style="width:{w}px;height:{w * .93:.0f}px;flex:none"', 1)
TT = '<svg viewBox="0 0 24 24" width="22" height="22" fill="#fff"><path d="M16.6 5.8A4.3 4.3 0 0 1 15 3.2h-2.7v11.6a2.3 2.3 0 1 1-2.4-2.3c.2 0 .5 0 .7.1V9.8a5.1 5.1 0 1 0 4.4 5V9.2c1 .7 2.2 1.1 3.5 1.1V7.6c-.8 0-1.6-.3-2.3-.8z"/></svg>'
HOME = '<svg viewBox="0 0 24 24" width="40" height="40" fill="none" stroke="#75B2F4" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/></svg>'

CSS = f'''
@font-face{{font-family:IT;src:url('{R.as_uri()}/assets/fonts/InterTight-Variable.woff2')}}
@font-face{{font-family:G;src:url('{R.as_uri()}/assets/fonts/Geist-Variable.woff2')}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;overflow:hidden;position:relative;color:#F4F4F5;font-family:G;background:#060608}}
.cols{{position:absolute;inset:0;background:repeating-linear-gradient(90deg,rgba(255,255,255,.028) 0 1px,transparent 1px 90px);
  mask-image:radial-gradient(70% 55% at 50% 30%,#000,transparent 80%)}}
.glow{{position:absolute;left:50%;width:900px;height:700px;margin-left:-450px;border-radius:50%;background:radial-gradient(closest-side,rgba(20,100,220,.30),transparent);filter:blur(20px)}}
.pill{{display:inline-flex;align-items:center;gap:14px;padding:14px 26px 14px 16px;border-radius:999px;background:rgba(255,255,255,.04);
  border:1px solid rgba(255,255,255,.10);font:500 26px G;color:#d8e8fb;letter-spacing:.3px}}
.pill .d{{width:34px;height:34px;border-radius:10px;display:grid;place-items:center;background:linear-gradient(180deg,#55A0F1,#0C65C4 50%,#104F92)}}
.pill i{{width:9px;height:9px;border-radius:50%;background:#34d27b;box-shadow:0 0 10px #34d27b}}
/* stage */
.stage{{position:absolute;left:0;width:1080px;height:640px}}
.hub{{position:absolute;left:445px;top:225px;width:190px;height:190px;border-radius:48px;display:grid;place-items:center;
  background:linear-gradient(180deg,#55A0F1 0%,#0C65C4 50%,#104F92 100%);border:1px solid rgba(194,221,250,.35);
  box-shadow:0 0 0 18px rgba(40,120,240,.06),0 0 120px rgba(40,130,255,.65),inset 0 2px 0 rgba(255,255,255,.35),inset 0 -2px 0 rgba(0,0,0,.25)}}
.ring{{position:absolute;border-radius:50%;border:1px solid rgba(117,178,244,.14)}}
.card{{position:absolute;background:linear-gradient(180deg,#121319,#0c0d11);border:1px solid rgba(255,255,255,.09);border-radius:24px;padding:20px;
  box-shadow:0 30px 60px rgba(0,0,0,.5)}}
.k{{font:400 20px G;color:#8b8f98}} .v{{font:500 32px G;color:#fff}}
.chip{{font:600 16px G;letter-spacing:1px;padding:6px 12px;border-radius:8px;background:rgba(255,255,255,.07);color:#cfd3da}}
.ban{{height:92px;border-radius:14px;display:flex;align-items:center;justify-content:space-between;padding:0 20px;
  background:linear-gradient(120deg,#0C65C4,#104F92 60%,#0a2c5a);font:600 24px G}}
/* copy */
h1{{font:500 96px/1.05 IT;letter-spacing:-2px;text-align:center}}
h1 span{{background:linear-gradient(96deg,#E2EFFD,#A4CCF8 32%,#54A0F1 68%,#0E64C0);-webkit-background-clip:text;color:transparent}}
.sub{{font:400 32px/1.5 G;color:#a1a5ae;text-align:center;max-width:820px;margin:0 auto}}
.info{{display:flex;gap:16px;justify-content:center}}
.info div{{padding:18px 26px;border-radius:18px;background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.09);text-align:left;min-width:220px}}
.info small{{display:block;font:500 18px G;letter-spacing:2px;color:#75B2F4;text-transform:uppercase}} .info b{{display:block;margin-top:6px;font:500 28px G}}
.btns{{display:flex;gap:18px;justify-content:center}}
.bp{{padding:26px 48px;border-radius:18px;font:500 32px G;color:#fff;background:linear-gradient(180deg,#55A0F1 0%,#0C65C4 50%,#104F92 100%);
  border:1px solid rgba(194,221,250,.28);box-shadow:0 18px 50px -14px rgba(12,101,196,.95),inset 0 1px 0 rgba(255,255,255,.28),inset 0 -1px 0 rgba(0,0,0,.25)}}
.bs{{padding:26px 44px;border-radius:18px;font:500 32px G;color:#fff;background:#111216;border:1px solid rgba(255,255,255,.12)}}
'''

def wire(d):
    return (f'<path d="{d}" fill="none" stroke="url(#w)" stroke-width="2.2"/>'
            f'<path d="{d}" fill="none" stroke="#5aa6ff" stroke-width="7" opacity=".12"/>')

STAGE = f'''<div class="stage" style="top:{{top}}px">
<div class="ring" style="left:390px;top:170px;width:300px;height:300px"></div><div class="ring" style="left:320px;top:100px;width:440px;height:440px;border-color:rgba(117,178,244,.08)"></div>
<svg width="1080" height="640" style="position:absolute;left:0;top:0"><defs><linearGradient id="w" x1="0" x2="1"><stop offset="0" stop-color="#75B2F4" stop-opacity=".2"/><stop offset=".5" stop-color="#75B2F4"/><stop offset="1" stop-color="#75B2F4" stop-opacity=".25"/></linearGradient></defs>
{wire('M375 250 C 420 250, 410 320, 445 320')}{wire('M635 290 C 690 290, 680 150, 720 150')}{wire('M635 360 C 700 360, 690 470, 730 470')}
<circle cx="375" cy="250" r="5" fill="#9cc8f7"/><circle cx="720" cy="150" r="5" fill="#9cc8f7"/><circle cx="730" cy="470" r="5" fill="#9cc8f7"/></svg>
<div class="card" style="left:40px;top:120px;width:335px">
  <div class="ban">TAPP Campaign{mk(46)}</div>
  <div style="display:flex;justify-content:space-between;align-items:center;margin-top:16px"><span style="display:flex;gap:10px;align-items:center;font:500 22px G">{mk(22)}Video sumber</span><span class="chip">CLIPPING</span></div>
  <div class="k" style="margin-top:10px">Ambil, potong, jadi klip 9:16</div></div>
<div class="hub">{mk(92)}</div>
<div class="card" style="left:720px;top:70px;width:320px">
  <div style="display:flex;gap:10px;align-items:center;font:500 24px G">{TT}@akunkamu</div>
  <div class="k" style="margin-top:14px">Qualified views</div><div class="v">86K</div></div>
<div class="card" style="left:730px;top:400px;width:300px;text-align:center">
  {HOME}<div class="v" style="font-size:28px;margin-top:6px">Dari rumah</div><div class="k">Tanpa modal · cukup HP</div></div>
</div>'''

HEAD = '<h1>Side Hustle dari Rumah<br><span>Tanpa Modal</span></h1>'
SUB = 'Webinar gratis: belajar clipping, ubah video brand jadi klip pendek, posting di akunmu, dan dibayar dari views lewat TAPP.'
INFO = f'<div class="info"><div><small>Tanggal</small><b>{a.tanggal}</b></div><div><small>Jam</small><b>{a.jam}</b></div><div><small>Via</small><b>{a.via}</b></div></div>'
PILL = f'<span class="pill"><span class="d">{mk(20)}</span><i></i>Webinar Gratis by TAPP</span>'
DC = '<svg viewBox="0 0 24 24" width="34" height="34" fill="#fff" style="flex:none"><path d="M19.3 5.3A16.6 16.6 0 0 0 15.2 4l-.5 1a15.4 15.4 0 0 0-5.4 0l-.5-1a16.5 16.5 0 0 0-4.1 1.3C2 9.2 1.3 13 1.6 16.8a16.7 16.7 0 0 0 5 2.5l1.1-1.7a10.8 10.8 0 0 1-1.7-.8l.4-.3a11.9 11.9 0 0 0 11.2 0l.4.3c-.5.3-1.1.6-1.7.8l1.1 1.7a16.6 16.6 0 0 0 5-2.5c.4-4.4-.7-8.2-3.1-11.5zM8.5 14.5c-1 0-1.8-.9-1.8-2s.8-2 1.8-2 1.8.9 1.8 2-.8 2-1.8 2zm7 0c-1 0-1.8-.9-1.8-2s.8-2 1.8-2 1.8.9 1.8 2-.8 2-1.8 2z"/></svg>'
BTNS = f'<div class="btns"><span class="bp" style="display:inline-flex;align-items:center;gap:14px">{DC}Gabung Discord</span><span class="bs">Link di bio</span></div>'

def page(h, body):
    return f'<!doctype html><meta charset="utf-8"><style>{CSS}body{{height:{h}px}}</style><body><div class="cols"></div>{body}</body>'

story = page(1920, f'''<div class="glow" style="top:200px"></div>
<div style="position:absolute;top:190px;left:0;right:0;text-align:center">{PILL}</div>
{STAGE.format(top=300)}
<div style="position:absolute;top:990px;left:0;right:0">{HEAD}<p class="sub" style="margin-top:34px">{SUB}</p>
  <div style="margin-top:54px">{INFO}</div><div style="margin-top:46px">{BTNS}</div></div>''')

feed = page(1350, f'''<div class="glow" style="top:20px"></div>
<div style="position:absolute;top:56px;left:0;right:0;text-align:center">{PILL}</div>
<div style="position:absolute;top:120px;left:0;width:1080px;height:640px;transform:scale(.82);transform-origin:50% 0">{STAGE.format(top=0)}</div>
<div style="position:absolute;top:660px;left:0;right:0">{HEAD.replace('<h1>', '<h1 style="font-size:90px">')}<p class="sub" style="margin-top:24px;font-size:29px;max-width:860px">{SUB}</p>
  <div style="margin-top:38px">{INFO}</div><div style="margin-top:34px">{BTNS}</div></div>''')

OUT.mkdir(parents=True, exist_ok=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium')
    for name, html, h in (('webinar-feed', feed, 1350), ('webinar-story', story, 1920)):
        pg = br.new_page(viewport={'width': 1080, 'height': h}, device_scale_factor=2)
        f = OUT / f'_{name}.html'; f.write_text(html); pg.goto(f.as_uri()); pg.wait_for_timeout(600)
        pg.screenshot(path=str(OUT / f'{name}.png')); f.unlink(); pg.close()
    br.close()
print(OUT)
