#!/usr/bin/env python3
"""Webinar poster in the style of the /webinar episode card: the #1 bubble card blown up (gradient-bordered
bubble, #1 tile, serif italic date mark, Inter Tight headline with gradient line, speaker, primary button),
with the upcoming #2/#3 bubbles hinted below.
Renders webinar-card-feed.png (1080x1350) and webinar-card-story.png (1080x1920) @2x.
  python3 site/tools/webinar/make_card.py OUT
No money amounts anywhere."""
import argparse, pathlib
H = pathlib.Path(__file__).resolve().parent
R = H.parents[1]
ap = argparse.ArgumentParser(); ap.add_argument('out')
ap.add_argument('--tgl', default='27'); ap.add_argument('--bln', default='Des'); ap.add_argument('--hari', default='Minggu')
ap.add_argument('--jam', default='19.00 WIB'); ap.add_argument('--nama', default='Arya Satria'); ap.add_argument('--peran', default='Co-Founder TAPP')
ap.add_argument('--link', default='tappcreators.com/webinar')
a = ap.parse_args()
OUT = pathlib.Path(a.out).resolve()
MARK = (R / 'assets/tapp-mark-white.svg').read_text()
mk = lambda w: MARK.replace('<svg', f'<svg style="width:{w}px;height:{w * .93:.0f}px;flex:none"', 1)
SPK = (H / 'assets/speaker.png').as_uri()
ARROW = '<svg width="30" height="30" viewBox="0 0 12 12" fill="none"><path d="M2 6h8M6.5 2.5 10 6l-3.5 3.5" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
GRAD = 'linear-gradient(96deg,#E2EFFD,#A4CCF8 32%,#54A0F1 68%,#0E64C0)'
BTN = 'linear-gradient(180deg,#55A0F1 0%,#0C65C4 50%,#104F92 100%)'

CSS = f'''
@font-face{{font-family:IT;src:url('{R.as_uri()}/assets/fonts/InterTight-Variable.woff2')}}
@font-face{{font-family:SI;src:url('{(R / 'tools/brand_story/InstrumentSerif-Italic.woff2').as_uri()}')}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;background:#060608;font-family:IT;color:#F4F4F5;overflow:hidden;position:relative}}
.bg{{position:absolute;inset:0;background:radial-gradient(70% 45% at 50% 30%,rgba(37,128,235,.28),transparent 70%),radial-gradient(50% 30% at 50% 100%,rgba(14,100,192,.18),transparent 70%)}}
.cols{{position:absolute;inset:0;background:repeating-linear-gradient(90deg,rgba(255,255,255,.035) 0 1px,transparent 1px 180px);-webkit-mask:linear-gradient(180deg,transparent,#000 20%,#000 80%,transparent)}}
.top{{position:absolute;left:80px;right:80px;display:flex;align-items:center;justify-content:space-between}}
.brand{{display:flex;align-items:center;gap:18px;font-size:30px;font-weight:600;letter-spacing:-.01em}}
.brand span{{color:#8A8A94;font-weight:400}}
.free{{font-size:22px;font-weight:600;letter-spacing:.22em;color:#A4CCF8;text-transform:uppercase}}
.card{{position:absolute;left:80px;right:80px;padding:56px 56px 52px;border-radius:64px 64px 64px 18px;
  background:linear-gradient(180deg,rgba(85,160,241,.16),rgba(12,101,196,.05) 55%,rgba(8,8,12,.6)) padding-box,
  linear-gradient(150deg,rgba(164,204,248,.75),rgba(14,100,192,.2) 55%,rgba(164,204,248,.4)) border-box;
  border:2px solid transparent;box-shadow:0 60px 140px -50px rgba(37,128,235,.8);overflow:hidden}}
.row{{display:flex;align-items:center;justify-content:space-between}}
.n{{display:grid;place-items:center;width:104px;height:104px;border-radius:34px 34px 34px 12px;background:{BTN};border:2px solid rgba(194,221,250,.4);font-size:40px;font-weight:600;box-shadow:0 20px 50px -20px rgba(37,128,235,.9)}}
.date{{display:flex;align-items:center;gap:18px;padding-left:28px;border-left:2px solid rgba(164,204,248,.25)}}
.date i{{font-family:SI;font-size:120px;line-height:.85;background:linear-gradient(96deg,#E2EFFD,#A4CCF8 40%,#54A0F1);-webkit-background-clip:text;background-clip:text;color:transparent;padding-right:6px}}
.date span{{font-size:24px;line-height:34px;font-weight:600;letter-spacing:.16em;text-transform:uppercase;color:#A4CCF8}}
.k{{margin-top:44px;font-size:24px;font-weight:600;letter-spacing:.2em;color:#A4CCF8;text-transform:uppercase}}
h1{{margin-top:14px;font-weight:500;letter-spacing:-.035em;line-height:1.02}}
h1 em{{font-style:normal;background:{GRAD};-webkit-background-clip:text;background-clip:text;color:transparent}}
.p{{margin-top:24px;font-size:30px;line-height:1.45;color:#A1A1AA;max-width:560px}}
.row,.k,h1,.p,.who,.go{{position:relative;z-index:2}}
.spk{{position:absolute;z-index:1;right:-20px;width:470px;-webkit-mask:linear-gradient(180deg,#000 70%,transparent 98%);filter:drop-shadow(0 30px 60px rgba(0,0,0,.6))}}
.who{{display:flex;align-items:center;gap:18px;margin-top:34px}}
.who .bar{{width:4px;height:64px;border-radius:4px;background:{BTN}}}
.who b{{display:block;font-size:34px;font-weight:600}}.who small{{display:block;font-size:24px;color:#A4CCF8;margin-top:4px}}
.go{{position:relative;display:flex;align-items:center;justify-content:center;gap:16px;height:104px;border-radius:28px;background:{BTN};font-size:36px;font-weight:500;box-shadow:inset 0 2px 0 rgba(255,255,255,.25),0 24px 60px -24px rgba(37,128,235,.9)}}
.go small{{font-size:26px;color:rgba(255,255,255,.75);font-weight:400}}
.next{{position:absolute;left:80px;right:80px;display:grid;grid-template-columns:1fr 1fr;gap:24px}}
.nx{{display:flex;align-items:center;gap:20px;padding:24px 28px;border-radius:36px 36px 36px 12px;border:2px dashed rgba(255,255,255,.1)}}
.nx .n{{width:72px;height:72px;font-size:28px;border-radius:24px 24px 24px 9px;background:#17171d;border:2px solid rgba(255,255,255,.08);color:#A1A1AA;box-shadow:none}}
.nx b{{font-size:28px;font-weight:500;color:#A1A1AA}}.nx div span{{display:block;font-size:20px;font-weight:600;letter-spacing:.2em;color:#71717A;margin-top:6px}}
'''


def poster(h, c):
    nxt = '' if c.get('next') is None else f'''<div class="next" style="top:{c['next']}px">
  <div class="nx"><span class="n">#2</span><div><b>Topik berikutnya</b><span>SEGERA</span></div></div>
  <div class="nx"><span class="n">#3</span><div><b>Nantikan</b><span>SEGERA</span></div></div></div>'''
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body style="height:{h}px">
<div class="bg"></div><div class="cols"></div>
<div class="top" style="top:{c['top']}px"><div class="brand">{mk(54)}TAPPTalks <span>· Webinar Series</span></div><div class="free">Gratis</div></div>
<div class="card" style="top:{c['card']}px;height:{c['ch']}px">
  <div class="row"><span class="n">#1</span><span class="date"><i>{a.tgl}</i><span>{a.bln}<br>{a.jam}</span></span></div>
  <div class="k">Webinar #1 · {a.hari}</div>
  <h1 style="font-size:{c['fs']}px">Side Hustle<br>dari Rumah,<br><em>Tanpa Modal</em></h1>
  <p class="p">Cara dapat cuan dari HP: ambil campaign, bikin klip FYP, cairkan ke e-wallet.</p>
  <img class="spk" src="{SPK}" style="top:{c['sy']}px;width:{c['sw']}px">
  <div class="who"><span class="bar"></span><div><b>{a.nama}</b><small>{a.peran}</small></div></div>
  <div class="go" style="position:absolute;left:56px;right:56px;bottom:52px">Daftar gratis {ARROW}<small>{a.link}</small></div>
</div>
{nxt}
</body></html>'''


feed = poster(1350, dict(top=70, card=170, ch=1100, fs=104, sy=470, sw=500))
story = poster(1920, dict(top=150, card=270, ch=1300, fs=120, sy=600, sw=600, next=1640))

OUT.mkdir(parents=True, exist_ok=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium')
    for name, html, h in (('webinar-card-feed', feed, 1350), ('webinar-card-story', story, 1920)):
        pg = br.new_page(viewport={'width': 1080, 'height': h}, device_scale_factor=2)
        f = OUT / f'_{name}.html'; f.write_text(html); pg.goto(f.as_uri()); pg.wait_for_timeout(700)
        pg.screenshot(path=str(OUT / f'{name}.png')); f.unlink(); pg.close()
    br.close()
print(OUT)
