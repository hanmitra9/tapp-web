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
body{{width:1080px;overflow:hidden;position:relative;color:#F4F6FA;font-family:G;background:#04060C}}
.abs{{position:absolute}}
.grid{{position:absolute;inset:0;background:repeating-linear-gradient(90deg,rgba(255,255,255,.035) 0 1px,transparent 1px 72px),
  repeating-linear-gradient(0deg,rgba(255,255,255,.025) 0 1px,transparent 1px 72px);
  -webkit-mask-image:radial-gradient(70% 55% at 50% 42%,#000,transparent 85%)}}
.cone{{position:absolute;left:50%;top:-80px;width:1300px;margin-left:-650px;clip-path:polygon(40% 0,60% 0,100% 100%,0 100%);
  background:linear-gradient(180deg,rgba(110,160,255,.22),rgba(60,110,255,.05) 60%,transparent);filter:blur(30px)}}
.grain{{position:absolute;inset:0;opacity:.06;mix-blend-mode:overlay}}
.tab{{position:absolute;right:0;top:0;height:108px;padding:0 52px 0 56px;display:flex;align-items:center;gap:14px;
  border-bottom-left-radius:54px;background:linear-gradient(90deg,rgba(36,70,170,.55),rgba(46,92,230,.75));
  border-left:1px solid rgba(160,190,255,.35);border-bottom:1px solid rgba(160,190,255,.35);font:500 25px G;color:#E6EEFF;backdrop-filter:blur(10px)}}
.tab i{{width:10px;height:10px;border-radius:50%;background:#ff4d5e;box-shadow:0 0 12px #ff4d5e}}
.tag{{display:inline-flex;align-items:center;gap:12px;padding:12px 28px;border-radius:999px;font:500 30px IT;letter-spacing:.5px;color:#DCE7FF;
  background:linear-gradient(180deg,rgba(70,110,255,.25),rgba(40,70,200,.12));border:1px solid rgba(130,165,255,.5);
  box-shadow:0 0 40px rgba(60,110,255,.25),inset 0 1px 0 rgba(255,255,255,.15)}}
.eb{{display:flex;align-items:center;justify-content:center;gap:24px;font:500 34px IT;letter-spacing:7px;text-transform:uppercase;color:#C8D5F0}}
.eb:before,.eb:after{{content:'';width:90px;height:1px;background:linear-gradient(90deg,transparent,#7FA3FF)}}
.eb:after{{transform:scaleX(-1)}}
.t2{{font:600 98px/1.0 IT;letter-spacing:-1.5px;text-transform:uppercase;text-align:center;
  background:linear-gradient(180deg,#FFFFFF,#CBD7EE);-webkit-background-clip:text;color:transparent}}
.t2 span{{background:linear-gradient(96deg,#E2EFFD,#A4CCF8 30%,#5B8CFF 70%,#3A66F0);-webkit-background-clip:text;color:transparent}}
.card{{position:absolute;transform:skewX(-8deg);border-radius:26px;overflow:hidden;
  background:linear-gradient(165deg,#3D72FF 0%,#2756E6 45%,#163FB4 100%);border:1px solid rgba(200,220,255,.35);
  box-shadow:0 50px 120px -30px rgba(30,80,240,.9),inset 0 1px 0 rgba(255,255,255,.35)}}
.card:after{{content:'';position:absolute;inset:0;background:linear-gradient(115deg,rgba(255,255,255,.22),transparent 38%)}}
.ghost{{position:absolute;transform:skewX(-8deg);border-radius:26px;border:1.5px solid rgba(120,160,255,.45)}}
.who{{position:absolute;display:flex;flex-direction:column;gap:4px;padding:18px 26px;border-radius:18px;
  background:rgba(6,14,40,.55);border:1px solid rgba(200,220,255,.22);backdrop-filter:blur(12px)}}
.who b{{font:600 38px IT;letter-spacing:-.3px}}
.who span{{font:400 24px G;color:#BFD0F5}}
.lbl{{position:absolute;font:500 20px G;letter-spacing:4px;color:#E3ECFF;padding:8px 16px;border-radius:999px;background:rgba(6,14,40,.45);border:1px solid rgba(200,220,255,.25)}}
.info{{position:absolute;left:72px;right:72px;display:flex;gap:16px}}
.pane{{flex:1;display:flex;align-items:center;gap:20px;padding:24px 26px;border-radius:24px;
  background:linear-gradient(180deg,rgba(22,28,46,.85),rgba(10,13,22,.85));border:1px solid rgba(255,255,255,.1);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.06)}}
.ico{{width:68px;height:68px;border-radius:18px;flex:none;display:grid;place-items:center;
  background:linear-gradient(180deg,#4F7BFF,#2552E0);box-shadow:0 10px 30px -8px rgba(47,91,234,.9),inset 0 1px 0 rgba(255,255,255,.3)}}
.k{{font:600 32px IT;letter-spacing:-.2px}} .s{{font:400 24px G;color:#9FAECB;margin-top:4px}}
.btn{{position:absolute;left:72px;right:72px;height:108px;border-radius:26px;display:flex;align-items:center;justify-content:center;gap:18px;
  font:500 38px G;color:#fff;background:linear-gradient(180deg,#5C88FF 0%,#2E5BEA 50%,#1E43C0 100%);border:1px solid rgba(200,220,255,.35);
  box-shadow:0 26px 70px -18px rgba(40,90,255,1),inset 0 2px 0 rgba(255,255,255,.3),inset 0 -2px 0 rgba(0,0,0,.25)}}
.btn small{{font:400 25px G;color:#DCE6FF;padding-left:18px;border-left:1px solid rgba(255,255,255,.3)}}
'''
CAL = '<svg viewBox="0 0 24 24" width="34" height="34" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round"><rect x="3.5" y="5" width="17" height="15.5" rx="3"/><path d="M3.5 10h17M8 3v4M16 3v4"/></svg>'
GRAIN = '<svg class="grain" width="1080" height="1920"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/></filter><rect width="100%" height="100%" filter="url(#n)"/></svg>'

def chart(h, y0):
    pts = [(0, 300), (120, 270), (220, 285), (330, 220), (440, 235), (560, 160), (670, 175), (780, 100), (900, 60), (1080, 0)]
    d = 'M' + ' L'.join(f'{x} {y}' for x, y in pts)
    return (f'<svg class="abs" style="left:0;top:{y0}px" width="1080" height="360" viewBox="0 0 1080 360">'
            '<defs><linearGradient id="cf" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#3D72FF" stop-opacity=".28"/><stop offset="1" stop-color="#3D72FF" stop-opacity="0"/></linearGradient>'
            '<linearGradient id="cs" x1="0" x2="1"><stop offset="0" stop-color="#3D72FF" stop-opacity="0"/><stop offset=".5" stop-color="#6E9BFF"/><stop offset="1" stop-color="#BFD3FF"/></linearGradient>'
            '<filter id="gl"><feGaussianBlur stdDeviation="6"/></filter></defs>'
            f'<path d="{d} L1080 360 L0 360z" fill="url(#cf)"/>'
            f'<path d="{d}" fill="none" stroke="#5B8CFF" stroke-width="8" opacity=".5" filter="url(#gl)"/>'
            f'<path d="{d}" fill="none" stroke="url(#cs)" stroke-width="3"/></svg>')

def header():
    return (f'<div class="abs" style="left:64px;top:26px;display:flex;align-items:center;gap:16px">'
            f'<span style="width:62px;height:62px;border-radius:17px;display:grid;place-items:center;background:linear-gradient(180deg,#55A0F1,#0C65C4 50%,#104F92);box-shadow:0 0 40px rgba(40,130,255,.45)">{mk(34)}</span>'
            f'<span style="font:600 40px IT;letter-spacing:7px">TAPP</span></div>'
            f'<div class="tab"><i></i>Webinar Gratis · <b style="font-weight:600;color:#fff">Live di Discord</b></div>')

def poster(h, y):
    cw, ch = 540, y['card_h']; cx = (1080 - cw) // 2; pw = y.get('pw', 580); lift = 90 + (pw - 560) // 3
    import math; d = math.tan(math.radians(8)) * ch / 2; L = (1080 - pw) // 2 + 10
    clip = (f"polygon(0 0,{pw}px 0,{cx+cw+d-L:.0f}px {lift}px,{cx+cw-d-L:.0f}px {lift+ch}px,"
            f"{cx-d-L:.0f}px {lift+ch}px,{cx+d-L:.0f}px {lift}px)")
    return f'''<!doctype html><meta charset="utf-8"><style>{CSS}body{{height:{h}px}}</style><body>
<div class="grid"></div><div class="cone" style="height:{y['card'] + ch}px"></div>
{chart(h, h - 420)}
<div class="abs" style="left:50%;top:{y['card'] - 60}px;width:1000px;height:1000px;margin-left:-500px;border-radius:50%;background:radial-gradient(closest-side,rgba(60,110,255,.32),transparent)"></div>
{GRAIN}
{header()}
<div class="abs" style="left:0;right:0;top:{y['tag']}px;text-align:center"><span class="tag">#TAPPTalks</span></div>
<div class="abs eb" style="left:0;right:0;top:{y['t1']}px">Side Hustle dari Rumah</div>
<div class="abs t2" style="left:0;right:0;top:{y['t2']}px">Clipping<br><span>Tanpa Modal</span></div>
<div class="ghost" style="left:{cx + 26}px;top:{y['card'] + 26}px;width:{cw}px;height:{ch}px"></div>
<div class="card" style="left:{cx}px;top:{y['card']}px;width:{cw}px;height:{ch}px"></div>
<div class="abs" style="left:{(1080 - pw)//2 + 10}px;top:{y['card'] - lift}px;width:{pw}px;height:{ch + lift}px;clip-path:{clip}">
  <img src="{SPK}" style="width:{pw}px;display:block;-webkit-mask-image:linear-gradient(180deg,#000 60%,transparent 86%)"></div>
<div class="lbl" style="left:{cx + 64}px;top:{y['card'] + 26}px">PEMBICARA</div>
<div class="who" style="left:{cx + 12}px;top:{y['card'] + ch - 150}px"><b>{a.nama}</b><span>{a.peran}</span></div>
<div class="info" style="top:{y['info']}px">
  <div class="pane"><span class="ico">{CAL}</span><div><div class="k">{a.tanggal}</div><div class="s">{a.jam}</div></div></div>
  <div class="pane" style="flex:.82"><span class="ico">{DC.replace('38', '36')}</span><div><div class="k">Online via Discord</div><div class="s">Gratis untuk umum</div></div></div></div>
<div class="btn" style="top:{y['btn']}px">{DC}Gabung Discord<small>Link di bio</small></div>
</body>'''

feed = poster(1350, dict(tag=142, t1=226, t2=284, card=590, card_h=380, info=1036, btn=1196))
story = poster(1920, dict(tag=230, t1=330, t2=394, card=780, card_h=580, info=1450, btn=1630, pw=700))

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
