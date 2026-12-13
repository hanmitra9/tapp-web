#!/usr/bin/env python3
"""Free webinar poster (v2, bolder): side hustle from home, no capital: clipping on TAPP.
Left-aligned Inter Tight headline with a tilted GRATIS sticker, large speaker cutout with blue backlight and
beams, calendar tile, floating views card, three "yang dipelajari" chips, full-width registration CTA (Google Form, link in bio).
Renders an IG feed post (1080x1350) and an IG Story (1080x1920), both @2x.
  python3 site/tools/webinar/make.py OUT [--tanggal 27 --bulan DES --hari Minggu --jam "19.00 WIB" --via Discord]
No money amounts anywhere (the cards show views, never payouts)."""
import argparse, pathlib
H = pathlib.Path(__file__).resolve().parent
R = H.parents[1]
ap = argparse.ArgumentParser(); ap.add_argument('out')
ap.add_argument('--tanggal', default='27'); ap.add_argument('--bulan', default='DES'); ap.add_argument('--hari', default='Minggu')
ap.add_argument('--jam', default='19.00 WIB'); ap.add_argument('--via', default='Discord')
ap.add_argument('--nama', default='Arya Satria'); ap.add_argument('--peran', default='Co-Founder TAPP')
a = ap.parse_args()
OUT = pathlib.Path(a.out).resolve()
MARK = (R / 'assets/tapp-mark-white.svg').read_text()
mk = lambda w: MARK.replace('<svg', f'<svg style="width:{w}px;height:{w * .93:.0f}px;flex:none"', 1)
SPK = (H / 'assets/speaker.png').as_uri()
DC = '<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="#fff" style="flex:none"><path d="M19.3 5.3A16.6 16.6 0 0 0 15.2 4l-.5 1a15.4 15.4 0 0 0-5.4 0l-.5-1a16.5 16.5 0 0 0-4.1 1.3C2 9.2 1.3 13 1.6 16.8a16.7 16.7 0 0 0 5 2.5l1.1-1.7a10.8 10.8 0 0 1-1.7-.8l.4-.3a11.9 11.9 0 0 0 11.2 0l.4.3c-.5.3-1.1.6-1.7.8l1.1 1.7a16.6 16.6 0 0 0 5-2.5c.4-4.4-.7-8.2-3.1-11.5zM8.5 14.5c-1 0-1.8-.9-1.8-2s.8-2 1.8-2 1.8.9 1.8 2-.8 2-1.8 2zm7 0c-1 0-1.8-.9-1.8-2s.8-2 1.8-2 1.8.9 1.8 2-.8 2-1.8 2z"/></svg>'
TT = '<svg viewBox="0 0 24 24" width="24" height="24" fill="#fff"><path d="M16.6 5.8A4.3 4.3 0 0 1 15 3.2h-2.7v11.6a2.3 2.3 0 1 1-2.4-2.3c.2 0 .5 0 .7.1V9.8a5.1 5.1 0 1 0 4.4 5V9.2c1 .7 2.2 1.1 3.5 1.1V7.6c-.8 0-1.6-.3-2.3-.8z"/></svg>'
CHK = '<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#7DB8F6" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" style="flex:none"><path d="M20 6 9 17l-5-5"/></svg>'

CSS = f'''
@font-face{{font-family:IT;src:url('{R.as_uri()}/assets/fonts/InterTight-Variable.woff2')}}
@font-face{{font-family:G;src:url('{R.as_uri()}/assets/fonts/Geist-Variable.woff2')}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;overflow:hidden;position:relative;color:#F4F4F5;font-family:G;background:#050609}}
.abs{{position:absolute}}
.cols{{position:absolute;inset:0;background:repeating-linear-gradient(90deg,rgba(255,255,255,.03) 0 1px,transparent 1px 90px);
  mask-image:linear-gradient(180deg,transparent,#000 20%,#000 60%,transparent)}}
.beam{{position:absolute;width:140px;height:1700px;transform-origin:50% 0;background:linear-gradient(180deg,rgba(90,160,245,.0),rgba(90,160,245,.16) 45%,transparent);filter:blur(18px)}}
.halo{{position:absolute;border-radius:50%;background:radial-gradient(closest-side,rgba(45,140,255,.75),rgba(20,90,210,.28) 55%,transparent)}}
.arc{{position:absolute;border-radius:50%;border:1.5px solid rgba(117,178,244,.18)}}
.pill{{display:inline-flex;align-items:center;gap:14px;padding:12px 24px 12px 12px;border-radius:999px;background:rgba(255,255,255,.05);
  border:1px solid rgba(255,255,255,.12);font:500 25px G;color:#d8e8fb;letter-spacing:.4px}}
.pill .d{{width:36px;height:36px;border-radius:10px;display:grid;place-items:center;background:linear-gradient(180deg,#55A0F1,#0C65C4 50%,#104F92)}}
.pill i{{width:10px;height:10px;border-radius:50%;background:#ff4d5e;box-shadow:0 0 12px #ff4d5e}}
h1{{font:500 128px/.98 IT;letter-spacing:-4px}}
h1 .g{{background:linear-gradient(96deg,#E2EFFD,#A4CCF8 30%,#54A0F1 66%,#1A73D6);-webkit-background-clip:text;color:transparent}}
.sticker{{display:inline-flex;align-items:center;padding:14px 30px;border-radius:20px;font:600 40px IT;letter-spacing:3px;color:#fff;
  background:linear-gradient(180deg,#55A0F1 0%,#0C65C4 50%,#104F92 100%);border:1px solid rgba(194,221,250,.4);
  box-shadow:0 20px 50px -12px rgba(12,101,196,.95),inset 0 2px 0 rgba(255,255,255,.35);transform:rotate(-7deg)}}
.glass{{background:linear-gradient(180deg,rgba(24,27,36,.92),rgba(12,13,18,.92));border:1px solid rgba(255,255,255,.12);border-radius:28px;
  box-shadow:0 30px 70px rgba(0,0,0,.6),inset 0 1px 0 rgba(255,255,255,.08);backdrop-filter:blur(14px)}}
.cal{{width:210px;overflow:hidden;text-align:center}}
.cal .m{{padding:12px 0;font:600 26px G;letter-spacing:5px;background:linear-gradient(180deg,#55A0F1,#0C65C4);}}
.cal .n{{font:500 124px/1 IT;letter-spacing:-4px;padding:14px 0 2px}}
.cal .w{{font:400 24px G;color:#9aa3b2;padding-bottom:18px}}
.k{{font:400 22px G;color:#8b93a1}}
.spark{{display:block;margin-top:10px}}
.chips{{display:flex;gap:12px;white-space:nowrap}}
.chip{{display:inline-flex;align-items:center;gap:10px;padding:14px 18px;border-radius:16px;font:500 24px G;background:rgba(255,255,255,.045);border:1px solid rgba(255,255,255,.1)}}
.cta{{display:flex;align-items:center;justify-content:center;gap:18px;height:118px;border-radius:28px;font:500 40px G;color:#fff;
  background:linear-gradient(180deg,#55A0F1 0%,#0C65C4 50%,#104F92 100%);border:1px solid rgba(194,221,250,.32);
  box-shadow:0 24px 70px -16px rgba(12,101,196,1),inset 0 2px 0 rgba(255,255,255,.3),inset 0 -2px 0 rgba(0,0,0,.25)}}
.cta small{{font:400 26px G;color:#d4e6fb;padding-left:18px;border-left:1px solid rgba(255,255,255,.3)}}
.tag{{display:inline-flex;align-items:center;gap:16px;padding:14px 28px 14px 14px;border-radius:999px;background:rgba(8,10,16,.82);
  border:1px solid rgba(255,255,255,.14);backdrop-filter:blur(12px);box-shadow:0 20px 50px rgba(0,0,0,.5)}}
.tag .d{{width:52px;height:52px;border-radius:14px;display:grid;place-items:center;background:linear-gradient(180deg,#55A0F1,#0C65C4 50%,#104F92)}}
'''

SPARK = ('<svg class="spark" width="230" height="64" viewBox="0 0 230 64"><defs><linearGradient id="sg" x1="0" x2="0" y1="0" y2="1">'
         '<stop offset="0" stop-color="#4C9BF0" stop-opacity=".45"/><stop offset="1" stop-color="#4C9BF0" stop-opacity="0"/></linearGradient></defs>'
         '<path d="M0 58 C30 54 40 50 60 46 S100 40 120 30 S170 22 190 12 S220 6 230 4 V64 H0z" fill="url(#sg)"/>'
         '<path d="M0 58 C30 54 40 50 60 46 S100 40 120 30 S170 22 190 12 S220 6 230 4" fill="none" stroke="#7DB8F6" stroke-width="3"/>'
         '<circle cx="226" cy="5" r="5" fill="#fff"/></svg>')
VIEWS = (f'<div class="glass" style="padding:22px 24px;width:290px">'
         f'<div style="display:flex;gap:10px;align-items:center;font:500 23px G">{TT}@akunkamu</div>'
         f'<div class="k" style="margin-top:12px">Qualified views</div>'
         f'<div style="display:flex;align-items:baseline;gap:12px"><span style="font:500 52px IT;letter-spacing:-1px">86K</span>'
         f'<span style="font:500 20px G;color:#34d27b">▲ naik</span></div>{SPARK}</div>')
CAL = (f'<div class="glass cal"><div class="m">{a.bulan}</div><div class="n">{a.tanggal}</div>'
       f'<div class="w">{a.hari}</div></div>')
TIME = (f'<div class="glass" style="padding:18px 22px;width:210px;margin-top:14px">'
        f'<div class="k" style="font-size:19px;letter-spacing:2px;color:#75B2F4">JAM</div><div style="font:500 30px G;margin-top:2px">{a.jam}</div>'
        f'<div class="k" style="font-size:19px;letter-spacing:2px;color:#75B2F4;margin-top:10px">VIA</div><div style="font:500 30px G;margin-top:2px">{a.via}</div></div>')
TAG = (f'<div class="tag"><span class="d">{mk(28)}</span><span><b style="display:block;font:500 30px G">{a.nama}</b>'
       f'<span style="font:400 21px G;color:#8fb9ee">Pembicara · {a.peran}</span></span></div>')
PILL = f'<span class="pill"><span class="d">{mk(20)}</span><i></i>LIVE · Webinar Gratis by TAPP</span>'
LEARN = ['Cara dapat cuan dari HP', 'Bikin klip FYP', 'Cairin ke e-wallet']
CHIPS = '<div class="chips">' + ''.join(f'<span class="chip">{CHK}{t}</span>' for t in LEARN) + '</div>'
FORM = '<svg viewBox="0 0 24 24" width="44" height="44" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="flex:none"><rect x="5" y="3.5" width="14" height="18" rx="2.5"/><path d="M9 3.5h6v3H9zM8.5 11.5l1.5 1.5 3-3M8.5 17h7"/></svg>'
CTA = f'<div class="cta">{FORM}Daftar Sekarang<small>Isi form · link di bio</small></div>'

def speaker(left, top, w):
    return (f'<div class="abs" style="left:{left}px;top:{top}px;width:{w}px;'
            f'filter:drop-shadow(0 0 2px rgba(160,205,255,.9)) drop-shadow(0 0 34px rgba(50,140,255,.5))">'
            f'<img src="{SPK}" style="display:block;width:100%;filter:saturate(.95) contrast(1.05);'
            f'-webkit-mask-image:linear-gradient(180deg,#000 64%,transparent 95%)"></div>')

def backdrop(cx, cy, s):
    return (f'<div class="beam" style="left:{cx - 70}px;top:-200px;transform:rotate(18deg)"></div>'
            f'<div class="beam" style="left:{cx - 70}px;top:-200px;transform:rotate(-14deg);opacity:.8"></div>'
            f'<div class="beam" style="left:{cx - 70}px;top:-200px;transform:rotate(3deg);opacity:.6"></div>'
            f'<div class="arc" style="left:{cx - s*.62}px;top:{cy - s*.62}px;width:{s*1.24}px;height:{s*1.24}px"></div>'
            f'<div class="arc" style="left:{cx - s*.85}px;top:{cy - s*.85}px;width:{s*1.7}px;height:{s*1.7}px;border-color:rgba(117,178,244,.09)"></div>'
            f'<div class="halo" style="left:{cx - s/2}px;top:{cy - s/2}px;width:{s}px;height:{s}px"></div>')

def page(h, body):
    return f'<!doctype html><meta charset="utf-8"><style>{CSS}body{{height:{h}px}}</style><body><div class="cols"></div>{body}</body>'

story = page(1920, f'''
{backdrop(700, 980, 760)}
<div class="abs" style="left:72px;top:150px">{PILL}</div>
<h1 class="abs" style="left:68px;top:238px">Side Hustle<br>dari Rumah,<br><span class="g">Tanpa Modal.</span></h1>
<div class="abs" style="left:770px;top:300px"><span class="sticker">GRATIS</span></div>
{speaker(250, 640, 860)}
<div class="abs" style="left:64px;top:760px;transform:rotate(-4deg)">{CAL}{TIME}</div>
<div class="abs" style="left:770px;top:1180px;transform:rotate(4deg)">{VIEWS}</div>
<div class="abs" style="left:330px;top:1410px">{TAG}</div>
<div class="abs" style="left:72px;right:72px;top:1530px">
  <div style="font:500 22px G;letter-spacing:4px;color:#75B2F4;margin-bottom:16px">YANG KAMU PELAJARI</div>{CHIPS}</div>
<div class="abs" style="left:72px;right:72px;top:1720px">{CTA}</div>
''')

feed = page(1350, f'''
{backdrop(760, 700, 640)}
<div class="abs" style="left:64px;top:60px">{PILL}</div>
<h1 class="abs" style="left:60px;top:140px;font-size:112px">Side Hustle<br>dari Rumah,<br><span class="g">Tanpa Modal.</span></h1>
<div class="abs" style="left:700px;top:180px"><span class="sticker" style="font-size:34px">GRATIS</span></div>
{speaker(420, 470, 680)}
<div class="abs" style="left:60px;top:520px;transform:rotate(-4deg)">{CAL}{TIME}</div>
<div class="abs" style="left:836px;top:880px;transform:rotate(5deg) scale(.86);transform-origin:0 0">{VIEWS}</div>
<div class="abs" style="left:440px;top:1020px">{TAG}</div>
<div class="abs" style="left:64px;right:64px;top:1160px">{CTA.replace('height:118px', '')}</div>
''')

OUT.mkdir(parents=True, exist_ok=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium')
    for name, html, h in (('webinar-feed', feed, 1350), ('webinar-story', story, 1920)):
        pg = br.new_page(viewport={'width': 1080, 'height': h}, device_scale_factor=2)
        f = OUT / f'_{name}.html'; f.write_text(html); pg.goto(f.as_uri()); pg.wait_for_timeout(700)
        pg.screenshot(path=str(OUT / f'{name}.png')); f.unlink(); pg.close()
    br.close()
print(OUT)
