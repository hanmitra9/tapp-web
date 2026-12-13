#!/usr/bin/env python3
"""Free webinar poster: side hustle from home, no capital: clipping on TAPP.
Renders an IG feed post (1080x1350) and an IG Story (1080x1920), both @2x.
  python3 site/tools/webinar/make.py OUT [--tanggal "Sabtu, 20 Desember 2026"] [--jam "19.00 WITA"] [--via "Zoom"]
Regular-weight type (no heavy display fonts), one real app screen in a phone frame, no money amounts."""
import argparse, pathlib
H = pathlib.Path(__file__).resolve().parent
R = H.parents[1]
ap = argparse.ArgumentParser(); ap.add_argument('out')
ap.add_argument('--tanggal', default='Segera diumumkan'); ap.add_argument('--jam', default='Malam hari'); ap.add_argument('--via', default='Zoom')
a = ap.parse_args()
OUT = pathlib.Path(a.out).resolve()
MARK = (R / 'assets/tapp-mark-white.svg').read_text().replace('<svg', '<svg class="mk"', 1)
SHOT = (H / 'assets/app-done.jpg').as_uri()

TOPICS = ['Apa itu clipping dan kenapa brand butuh kreator', 'Cara ikut campaign di TAPP, dari daftar sampai submit',
          'Bikin klip yang ditonton: hook, format 9:16, caption', 'Tanya jawab langsung']

def css(h):
    return f'''
@font-face{{font-family:S;font-style:italic;src:url('{(R / "tools/brand_story/InstrumentSerif-Italic.woff2").as_uri()}')}}
@font-face{{font-family:G;src:url('{R.as_uri()}/assets/fonts/Geist-Variable.woff2')}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:{h}px;overflow:hidden;position:relative;color:#fff;font-family:G;
  background:radial-gradient(60% 40% at 85% 70%,rgba(30,110,235,.35),transparent 70%),radial-gradient(50% 30% at 0% 0%,rgba(30,90,200,.18),transparent 70%),#05070d}}
.grid{{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);background-size:72px 72px;
  mask-image:linear-gradient(180deg,#000,transparent 80%)}}
.mk{{width:58px;height:54px}}
.tag{{display:inline-flex;align-items:center;gap:12px;padding:12px 24px;border:1.5px solid rgba(120,180,255,.5);border-radius:999px;font:500 26px G;letter-spacing:3px;color:#9cc8f7}}
.tag i{{width:10px;height:10px;border-radius:50%;background:#34d27b;box-shadow:0 0 12px #34d27b}}
h1{{font:400 92px/1.04 G;letter-spacing:-2.5px}} h1 em{{font:italic 400 104px/1 S;letter-spacing:-1px;color:#6FB0F6}}
.sub{{font:400 32px/1.45 G;color:rgba(255,255,255,.72)}}
.li{{display:flex;gap:18px;align-items:baseline;font:400 29px/1.35 G;color:rgba(255,255,255,.85);padding:14px 0;border-top:1px solid rgba(255,255,255,.1)}}
.li b{{font:500 22px G;color:#6FB0F6;min-width:34px}}
.meta{{margin-top:30px;border:1.5px solid rgba(255,255,255,.16);border-radius:20px;background:rgba(255,255,255,.03);padding:6px 26px}}
.meta .row{{display:flex;justify-content:space-between;align-items:baseline;padding:16px 0;border-top:1px solid rgba(255,255,255,.1)}} .meta .row:first-child{{border-top:0}}
.meta small{{font:500 19px G;letter-spacing:2.5px;color:rgba(255,255,255,.5);text-transform:uppercase}}
.meta span{{font:500 28px G;text-align:right}}
.cta{{display:inline-flex;align-items:center;gap:16px;padding:26px 44px;border-radius:20px;background:#fff;color:#05070d;font:500 34px G}}
.phone{{position:absolute;width:470px;height:1000px;border-radius:72px;padding:11px;transform:rotate(4deg);
  background:linear-gradient(145deg,#4a4f5a,#1b1d22 30%,#0c0d10 60%,#3a3e47);box-shadow:0 0 0 2px #5d636e,0 40px 110px rgba(0,40,160,.55)}}
.phone .s{{width:100%;height:100%;border-radius:62px;overflow:hidden;background:#0a0d14 url({SHOT}) center 46px/100% auto no-repeat;position:relative}}
.phone .s:before{{content:'';position:absolute;top:16px;left:50%;margin-left:-64px;width:128px;height:38px;border-radius:20px;background:#000}}
.free{{position:absolute;width:210px;height:210px;border-radius:50%;display:grid;place-items:center;text-align:center;transform:rotate(-10deg);
  background:#1E6FD9;font:500 30px/1.1 G;box-shadow:0 20px 50px rgba(0,30,120,.6)}} .free em{{display:block;font:italic 400 64px/1 S}}
'''

def topics(n=4):
    return ''.join(f'<div class="li"><b>0{i}</b>{t}</div>' for i, t in enumerate(TOPICS[:n], 1))

META = ''.join(f'<div class="row"><small>{k}</small><span>{v}</span></div>' for k, v in (('Tanggal', a.tanggal), ('Jam', a.jam), ('Via', a.via)))
HEAD = '<h1>Side hustle dari rumah,<br><em>tanpa modal.</em></h1>'
SUB = 'Belajar clipping: ubah video brand jadi klip pendek, posting di akunmu, dan dibayar dari views lewat TAPP.'
TOP = f'<div style="display:flex;align-items:center;gap:20px">{MARK}<span class="tag"><i></i>WEBINAR GRATIS</span></div>'

feed = f'''<!doctype html><meta charset="utf-8"><style>{css(1350)}</style><body><div class="grid"></div>
<div style="position:absolute;left:72px;top:64px">{TOP}</div>
<div style="position:absolute;left:72px;right:72px;top:180px">{HEAD}<p class="sub" style="margin-top:24px;max-width:900px;font-size:30px">{SUB}</p></div>
<div class="phone" style="left:690px;top:600px;width:380px;height:820px;border-radius:60px"><div class="s" style="border-radius:50px"></div></div>
<div style="position:absolute;left:72px;top:600px;width:560px">{topics()}<div class="meta">{META}</div></div>
<div style="position:absolute;left:72px;top:1250px;font:400 28px G;color:rgba(255,255,255,.7)">Daftar gratis lewat <b style="color:#fff;font-weight:500">link di bio</b> · tappcreators.com</div>
</body>'''

story = f'''<!doctype html><meta charset="utf-8"><style>{css(1920)}</style><body><div class="grid"></div>
<div style="position:absolute;left:80px;top:200px">{TOP}</div>
<div style="position:absolute;left:80px;right:80px;top:330px">{HEAD.replace('<h1>', '<h1 style="font-size:88px">')}<p class="sub" style="margin-top:30px;max-width:880px">{SUB}</p></div>
<div class="phone" style="left:650px;top:820px;width:420px;height:900px;border-radius:64px"><div class="s" style="border-radius:54px"></div></div>
<div style="position:absolute;left:80px;top:820px;width:530px">{topics()}<div class="meta">{META}</div>
  <div style="margin-top:40px"><span class="cta">Daftar gratis</span></div>
  <div style="margin-top:22px;font:400 26px G;color:rgba(255,255,255,.6)">Link di bio · tappcreators.com</div></div>
</body>'''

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
