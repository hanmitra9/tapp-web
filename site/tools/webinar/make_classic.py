#!/usr/bin/env python3
"""Webinar poster, classic event-talk layout (bold Montserrat uppercase): logo lockup + tab, hashtag pill,
two-tier title, speaker in a slanted flat-blue card (head breaking out), venue/date row, outlined CTA bar,
candles + large faint mark in the background.
Renders webinar-classic-feed.png (1080x1350) and webinar-classic-story.png (1080x1920) @2x.
  python3 site/tools/webinar/make_classic.py OUT
Montserrat (OFL) lives in assets/. No money amounts anywhere."""
import argparse, math, pathlib, random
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
DC = '<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="#fff" style="flex:none"><path d="M19.3 5.3A16.6 16.6 0 0 0 15.2 4l-.5 1a15.4 15.4 0 0 0-5.4 0l-.5-1a16.5 16.5 0 0 0-4.1 1.3C2 9.2 1.3 13 1.6 16.8a16.7 16.7 0 0 0 5 2.5l1.1-1.7a10.8 10.8 0 0 1-1.7-.8l.4-.3a11.9 11.9 0 0 0 11.2 0l.4.3c-.5.3-1.1.6-1.7.8l1.1 1.7a16.6 16.6 0 0 0 5-2.5c.4-4.4-.7-8.2-3.1-11.5zM8.5 14.5c-1 0-1.8-.9-1.8-2s.8-2 1.8-2 1.8.9 1.8 2-.8 2-1.8 2zm7 0c-1 0-1.8-.9-1.8-2s.8-2 1.8-2 1.8.9 1.8 2-.8 2-1.8 2z"/></svg>'
MIC = '<svg viewBox="0 0 24 24" width="34" height="34" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round"><rect x="9" y="2.5" width="6" height="11" rx="3"/><path d="M5.5 10.5a6.5 6.5 0 0 0 13 0M12 17v4"/></svg>'

CSS = f'''
@font-face{{font-family:M;src:url('{(H / "assets/Montserrat.woff2").as_uri()}');font-weight:100 900}}
@font-face{{font-family:M;src:url('{(H / "assets/Montserrat-Italic.woff2").as_uri()}');font-weight:100 900;font-style:italic}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;overflow:hidden;position:relative;color:#fff;font-family:M;
  background:linear-gradient(180deg,#03040A 0%,#050818 45%,#0A1546 85%,#14257A 100%)}}
.abs{{position:absolute}}
.tab{{position:absolute;right:0;top:0;height:104px;padding:0 54px 0 60px;display:flex;align-items:center;gap:16px;
  border-bottom-left-radius:52px;background:#2A3BD1;font:500 25px M;color:#E6EBFF}}
.tab b{{font-weight:700;color:#fff}}
.tab i{{width:10px;height:10px;border-radius:50%;background:#ff4d5e;box-shadow:0 0 10px #ff4d5e}}
.hash{{display:inline-block;padding:10px 30px;border-radius:12px;background:#3D55F0;font:700 40px M}}
.t1{{font:600 46px M;text-transform:uppercase;text-align:center;letter-spacing:.5px}}
.t2{{font:800 88px/1.08 M;text-transform:uppercase;text-align:center;letter-spacing:.5px}}
.card{{position:absolute;transform:skewX(-9deg);background:linear-gradient(180deg,#3550F2,#2B42DC)}}
.who{{position:absolute}}
.who b{{display:block;font:italic 700 38px M}}
.who span{{font:italic 400 25px M;color:#E8ECFF}}
.k{{font:700 38px M}} .s{{font:500 27px M;color:#E3E8FA;margin-top:6px}}
.bar{{position:absolute;left:50%;transform:translateX(-50%);display:flex;align-items:center;gap:26px;padding:20px 48px;white-space:nowrap;
  border-radius:20px;border:3px solid #3D55F0;background:rgba(3,5,14,.75);font:500 32px M}}
.bar .b{{display:flex;align-items:center;gap:12px;font:800 32px M;padding-left:26px;border-left:2px solid rgba(255,255,255,.3)}}
.cd{{position:absolute;background:rgba(55,80,240,.20)}}
'''

PLAY = '<svg viewBox="0 0 24 24" width="40" height="40" fill="rgba(120,145,255,.55)"><path d="M8 5v14l11-7z"/></svg>'
def clips(h):
    spots = [(-40, .14, -12), (820, .10, 10), (900, .62, -8), (-60, .66, 9), (760, .86, 14)]
    return ''.join(f'<div class="abs" style="left:{x}px;top:{int(h * t)}px;width:230px;height:409px;border-radius:30px;'
                   f'border:2px solid rgba(90,115,255,.22);background:linear-gradient(180deg,rgba(55,80,240,.10),rgba(55,80,240,.02));'
                   f'transform:rotate({r}deg);display:grid;place-items:center">{PLAY}</div>' for x, t, r in spots)

def candles(h):
    r = random.Random(7); out = []; lvl = 0
    for i in range(12):
        lvl += r.choice([-40, 50, 70, -25, 60, 80]); x = 20 + i * 90; hg = r.randint(70, 170); top = h - 260 - lvl - hg
        out.append(f'<div class="cd" style="left:{x + 13}px;top:{top - 40}px;width:4px;height:{hg + 80}px"></div>'
                   f'<div class="cd" style="left:{x}px;top:{top}px;width:30px;height:{hg}px"></div>')
    return ''.join(out)

def poster(h, y):
    cw, ch, cy = y['cw'], y['ch'], y['card']; cx = (1080 - cw) // 2
    pw, lift = cw + 60, y['lift']; L = (1080 - pw) // 2
    d = math.tan(math.radians(9)) * ch / 2
    clip = (f"polygon(0 0,{pw}px 0,{cx + cw + d - L:.0f}px {lift}px,{cx + cw - d - L:.0f}px {lift + ch}px,"
            f"{cx - d - L:.0f}px {lift + ch}px,{cx + d - L:.0f}px {lift}px)")
    return f'''<!doctype html><meta charset="utf-8"><style>{CSS}body{{height:{h}px}}</style><body>
{clips(h)}
<div class="abs" style="left:-140px;top:{h - 560}px;opacity:.10">{mk(640, 'transform:rotate(-8deg)')}</div>
<div class="abs" style="left:-200px;bottom:-300px;width:900px;height:700px;border-radius:50%;background:radial-gradient(closest-side,rgba(50,80,255,.35),transparent)"></div>
<div class="abs" style="left:56px;top:30px;display:flex;align-items:center;gap:22px">
  <span style="display:flex;align-items:center;gap:12px">{mk(56)}<span style="font:800 46px M;letter-spacing:1px">TAPP</span></span>
  <span style="width:2px;height:58px;background:rgba(255,255,255,.35)"></span>
  <span style="display:flex;align-items:center;gap:6px;font:700 30px/0.95 M">TAPP<br>talks{MIC}</span></div>
<div class="tab"><i></i>Webinar Gratis · <b>Live di Discord</b></div>
<div class="abs" style="left:0;right:0;top:{y['hash']}px;text-align:center"><span class="hash">#TAPPTalks</span></div>
<div class="abs t1" style="left:0;right:0;top:{y['t1']}px">Side Hustle dari Rumah :</div>
<div class="abs t2" style="left:0;right:0;top:{y['t2']}px">Clipping<br>Tanpa Modal</div>
<div class="card" style="left:{cx}px;top:{cy}px;width:{cw}px;height:{ch}px"></div>
<div class="abs" style="left:{L}px;top:{cy - lift}px;width:{pw}px;height:{ch + lift}px;clip-path:{clip}">
  <img src="{SPK}" style="display:block;width:{pw}px;-webkit-mask-image:linear-gradient(180deg,#000 58%,transparent 82%)"></div>
<div class="who" style="left:{cx + 34}px;top:{cy + ch - 118}px"><b>{a.nama}</b><span>{a.peran}</span></div>
<div class="abs" style="left:70px;top:{y['info']}px"><div class="k">Online via Discord</div><div class="s">Link di bio</div></div>
<div class="abs" style="right:70px;top:{y['info']}px;text-align:right"><div class="k">{a.tanggal}</div><div class="s">{a.jam}</div></div>
<div class="bar" style="top:{y['bar']}px">Gratis untuk umum<span class="b">{DC.format(s=36)}Gabung Discord</span></div>
</body>'''

feed = poster(1350, dict(hash=176, t1=262, t2=330, card=636, cw=560, ch=446, lift=122, info=1116, bar=1234))
story = poster(1920, dict(hash=250, t1=350, t2=424, card=830, cw=660, ch=640, lift=180, info=1560, bar=1712))

OUT.mkdir(parents=True, exist_ok=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium')
    for name, html, h in (('webinar-classic-feed', feed, 1350), ('webinar-classic-story', story, 1920)):
        pg = br.new_page(viewport={'width': 1080, 'height': h}, device_scale_factor=2)
        f = OUT / f'_{name}.html'; f.write_text(html); pg.goto(f.as_uri()); pg.wait_for_timeout(700)
        pg.screenshot(path=str(OUT / f'{name}.png')); f.unlink(); pg.close()
    br.close()
print(OUT)
