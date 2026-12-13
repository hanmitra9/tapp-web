#!/usr/bin/env python3
"""Webinar poster, "talks" event layout: logo header with a tab, hashtag pill, uppercase two-tier title,
speaker in a slanted blue card (head breaking out of the top), venue/date row, bottom CTA bar.
Renders webinar-talks-feed.png (1080x1350) and webinar-talks-story.png (1080x1920) @2x.
  python3 site/tools/webinar/make_talks.py OUT
No money amounts anywhere."""
import argparse, pathlib
H = pathlib.Path(__file__).resolve().parent
R = H.parents[1]
ap = argparse.ArgumentParser(); ap.add_argument('out')
ap.add_argument('--tanggal', default='Minggu, 27 Des 2026'); ap.add_argument('--jam', default='19.00 WIB – selesai')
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
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;overflow:hidden;position:relative;color:#F4F6FA;font-family:G;
  background:radial-gradient(120% 70% at 50% 100%,#0B2A66 0%,#06112A 45%,#04060C 80%)}}
.abs{{position:absolute}}
.tab{{position:absolute;right:0;top:0;height:112px;padding:0 56px 0 64px;display:flex;align-items:center;gap:18px;
  border-bottom-left-radius:56px;background:linear-gradient(90deg,#1B3FA6,#2453D6);font:500 26px G;color:#E6EEFF}}
.tab b{{font-weight:600;color:#fff}}
.tag{{display:inline-block;padding:14px 34px;border-radius:16px;background:linear-gradient(180deg,#4F7BFF,#2F5BEA);
  font:600 40px IT;letter-spacing:.5px;box-shadow:0 14px 40px -10px rgba(47,91,234,.9)}}
.t1{{font:500 50px IT;letter-spacing:2px;text-transform:uppercase;text-align:center;color:#EEF2FA}}
.t2{{font:600 104px/1.02 IT;letter-spacing:-1px;text-transform:uppercase;text-align:center}}
.t2 span{{background:linear-gradient(96deg,#E2EFFD,#A4CCF8 35%,#5B8CFF 75%);-webkit-background-clip:text;color:transparent}}
.card{{position:absolute;transform:skewX(-8deg);border-radius:6px;
  background:linear-gradient(180deg,#3A6BFF 0%,#2552E0 55%,#1A3DB0 100%);box-shadow:0 40px 90px -20px rgba(20,60,200,.8)}}
.who{{position:absolute;color:#fff}}
.who b{{display:block;font:600 40px IT;font-style:italic}}
.who span{{font:400 27px G;font-style:italic;color:#DCE6FF}}
.k{{font:600 40px IT}} .s{{font:400 30px G;color:#C9D4EA;margin-top:6px}}
.bar{{position:absolute;left:50%;transform:translateX(-50%);display:flex;align-items:center;gap:22px;padding:22px 46px;
  border-radius:22px;border:2px solid #4F7BFF;background:rgba(10,20,50,.6);font:500 34px G;white-space:nowrap}}
.bar .b{{display:flex;align-items:center;gap:14px;font:600 34px IT;padding-left:22px;border-left:1px solid rgba(255,255,255,.25)}}
.candle{{position:absolute;width:26px;border-radius:3px;background:rgba(60,110,255,.22)}}
.wick{{position:absolute;width:3px;background:rgba(60,110,255,.22)}}
'''

def candles(x0, base, n, step, seed):
    import random; r = random.Random(seed); out = []; y = 0
    for i in range(n):
        y += r.choice([-30, 40, 55, 70, -20, 60]); hgt = r.randint(60, 150); x = x0 + i * step
        top = base - 120 - y - hgt
        out.append(f'<div class="wick" style="left:{x+11}px;top:{top-30}px;height:{hgt+60}px"></div>'
                   f'<div class="candle" style="left:{x}px;top:{top}px;height:{hgt}px"></div>')
    return ''.join(out)

def header():
    return (f'<div class="abs" style="left:64px;top:30px;display:flex;align-items:center;gap:18px">'
            f'<span style="width:66px;height:66px;border-radius:18px;display:grid;place-items:center;background:linear-gradient(180deg,#55A0F1,#0C65C4 50%,#104F92)">{mk(38)}</span>'
            f'<span style="font:600 44px IT;letter-spacing:6px">TAPP</span></div>'
            f'<div class="tab">{DC.replace("38", "30")}Webinar Gratis · <b>Live di Discord</b></div>')

def poster(h, y):
    """y: dict of vertical anchors"""
    cw, ch, cx = 520, y['card_h'], (1080 - 520) // 2
    pw = y.get('pw', 560)
    return f'''<!doctype html><meta charset="utf-8"><style>{CSS}body{{height:{h}px}}</style><body>
<div class="abs" style="left:0;top:0;width:1080px;height:{h}px;opacity:.9">{candles(-10, h, 11, 100, 3)}</div>
<div class="abs" style="left:50%;top:{y['card'] - 40}px;width:900px;height:900px;margin-left:-450px;border-radius:50%;background:radial-gradient(closest-side,rgba(60,110,255,.35),transparent)"></div>
<div class="abs" style="right:-120px;bottom:-60px;opacity:.07">{mk(620)}</div>
{header()}
<div class="abs" style="left:0;right:0;top:{y['tag']}px;text-align:center"><span class="tag">#TAPPTalks</span></div>
<div class="abs t1" style="left:0;right:0;top:{y['t1']}px">Side Hustle dari Rumah :</div>
<div class="abs t2" style="left:0;right:0;top:{y['t2']}px">Clipping<br><span>Tanpa Modal</span></div>
<div class="card" style="left:{cx}px;top:{y['card']}px;width:{cw}px;height:{ch}px"></div>
<div class="abs" style="left:{(1080 - pw)//2 + 6}px;top:{y['card'] - 90 - (pw - 560) // 3}px;width:{pw}px;height:{ch + 90 + (pw - 560) // 3}px;overflow:hidden">
  <img src="{SPK}" style="width:{pw}px;display:block;-webkit-mask-image:linear-gradient(180deg,#000 62%,transparent 84%)"></div>
<div class="who" style="left:{cx + 40}px;top:{y['card'] + ch - 128}px"><b>{a.nama}</b><span>{a.peran}</span></div>
<div class="abs" style="left:80px;top:{y['info']}px"><div class="k">Online via Discord</div><div class="s">Link di bio</div></div>
<div class="abs" style="right:80px;top:{y['info']}px;text-align:right"><div class="k">{a.tanggal}</div><div class="s">{a.jam}</div></div>
<div class="bar" style="top:{y['bar']}px">Gratis untuk umum<span class="b">{DC}Gabung Discord</span></div>
</body>'''

feed = poster(1350, dict(tag=168, t1=262, t2=330, card=640, card_h=420, info=1110, bar=1228))
story = poster(1920, dict(tag=250, t1=360, t2=436, card=830, card_h=640, info=1560, bar=1730, pw=700))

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
