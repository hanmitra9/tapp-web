"""TAPP "Joins TAPP CREATORS" Instagram feed post (4:5, 1080x1350 rendered @2x).

The standard format for every brand feed banner:
  - metal TAPP mark only, top left (no wordmark)
  - brand photo as background (darkened + tinted in the brand colour), else a generated glow
  - brand logo on a 3D tile in the centre, no outlined brand name behind it
  - "<Brand>" (regular), "Joins TAPP CREATORS" (TAPP CREATORS white, extra bold, no glow)
  - Instagram / TikTok / YouTube icons, tappcreators.com, no underline
  - never any money amounts

Add a brand to THEMES (logo + background photo in assets/), then:
  python3 site/tools/ig_post/make.py [out_dir] [brand ...] [--story]   (--story: 9:16, 1080x1920)
"""
import asyncio, pathlib, random, sys
R = pathlib.Path(__file__).resolve().parents[2]; H = pathlib.Path(__file__).resolve().parent / 'assets'
TT='<svg viewBox="0 0 24 24" fill="currentColor"><path d="M16.6 5.8A4.3 4.3 0 0 1 15 3.2h-2.7v11.6a2.3 2.3 0 1 1-2.4-2.3c.2 0 .5 0 .7.1V9.8a5.1 5.1 0 1 0 4.4 5V9.2c1 .7 2.2 1.1 3.5 1.1V7.6c-.8 0-1.6-.3-2.3-.8z"/></svg>'
IG='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r="1" fill="currentColor"/></svg>'
YT='<svg viewBox="0 0 24 24" fill="currentColor"><path d="M21.6 7.2a2.6 2.6 0 0 0-1.8-1.8C18.2 5 12 5 12 5s-6.2 0-7.8.4A2.6 2.6 0 0 0 2.4 7.2 27 27 0 0 0 2 12a27 27 0 0 0 .4 4.8 2.6 2.6 0 0 0 1.8 1.8C5.8 19 12 19 12 19s6.2 0 7.8-.4a2.6 2.6 0 0 0 1.8-1.8A27 27 0 0 0 22 12a27 27 0 0 0-.4-4.8zM10 15V9l5.2 3z"/></svg>'

def bokeh(seed, colors, n, rmin, rmax, ymin, ymax, blur=(0, 6), op=(.25, .8)):
    rnd = random.Random(seed); out = []
    for _ in range(n):
        r = rnd.uniform(rmin, rmax); c = rnd.choice(colors)
        out.append(f'<i style="left:{rnd.uniform(-40,1080):.0f}px;top:{rnd.uniform(ymin,ymax):.0f}px;width:{r*2:.0f}px;height:{r*2:.0f}px;'
                   f'background:radial-gradient(circle,{c} 0%,{c}99 45%,transparent 72%);filter:blur({rnd.uniform(*blur):.1f}px);opacity:{rnd.uniform(*op):.2f}"></i>')
    return ''.join(out)

def snow(seed, n):
    rnd = random.Random(seed)
    return ''.join(f'<b style="left:{rnd.uniform(0,1080):.0f}px;top:{rnd.uniform(0,1350):.0f}px;width:{(s:=rnd.uniform(2,6)):.1f}px;height:{s:.1f}px;opacity:{rnd.uniform(.3,.9):.2f};filter:blur({rnd.uniform(0,1.5):.1f}px)"></b>' for _ in range(n))

THEMES = {
 'halte-kopi': dict(ws=168, name='Halte Kopi', word='HALTE KOPI', tile='linear-gradient(150deg,#FFD84D,#F5B300 55%,#D98E00)', logo='halte-ink.png', logo_w=74,
   bg='radial-gradient(70% 55% at 50% 42%,#5a2a06 0%,#2a1203 45%,#0c0602 80%,#050302 100%)',
   glow='#ffb21a', accent='#FFC21A',
   layers=lambda: f'<div class="photo" style="background-image:url({H.as_uri()}/halte-bg.jpg)"></div><div class="tint"></div>'
     + '<div class="lights soft">' + bokeh(9, ['#ffb84d', '#ff8a36', '#ffe3a0'], 14, 40, 90, 0, 700, (10, 20), (.12, .3)) + '</div>'),
 'ncs': dict(ws=0, name='NCS', tile='', logo='ncs-logo.png', logo_w=0, free=600, icons='ity',
   bg='#050303', glow='#d4202a', accent='#e0262f',
   layers=lambda: f'<div class="photo" style="background-image:url({H.as_uri()}/ncs-bg.jpg);background-position:center 62%;filter:blur(3px) saturate(.6) contrast(1.1) brightness(.55)"></div>'
     + '<div class="tint" style="background:linear-gradient(180deg,rgba(5,3,3,.5),rgba(60,8,10,.25) 30%,rgba(40,5,6,.2) 60%,rgba(3,2,2,.93) 82%)"></div>'),
 'paradium': dict(ws=196, name='Paradium', word='PARADIUM', tile='linear-gradient(150deg,#ffffff,#e9eef7 60%,#c9d3e4)', logo='paradium-mark.png', logo_w=62,
   bg='radial-gradient(70% 55% at 50% 42%,#0b3a8f 0%,#06194a 45%,#030a1f 80%,#02040b 100%)',
   glow='#2f7bff', accent='#3b8bff',
   layers=lambda: f'<div class="photo" style="background-image:url({H.as_uri()}/paradium-bg.jpg);filter:saturate(.9) brightness(.42)"></div>'
     + '<div class="tint" style="background:linear-gradient(180deg,rgba(2,8,30,.6),rgba(10,50,140,.35) 30%,rgba(8,40,120,.35) 60%,rgba(2,5,15,.92) 82%)"></div>'),
}

def page(t, h=1350):
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:IT;src:url('{R.as_uri()}/assets/fonts/InterTight-Variable.woff2')}}
@font-face{{font-family:G;src:url('{R.as_uri()}/assets/fonts/Geist-Variable.woff2')}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:{h}px;background:{t['bg']};color:#fff;font-family:G;overflow:hidden;position:relative}}
.lights i,.snow b{{position:absolute;border-radius:50%;display:block}}
.snow b{{background:#fff}}
.photo{{position:absolute;inset:0;background-size:cover;background-position:center 60%;filter:saturate(1.05) contrast(1.05) brightness(.62)}}
.tint{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,6,2,.55),rgba(40,20,0,.15) 30%,rgba(60,30,0,.25) 60%,rgba(5,3,1,.9) 82%);mix-blend-mode:normal}}
.lights.soft{{mix-blend-mode:screen}}
.beams s{{position:absolute;top:-200px;width:120px;height:1000px;transform-origin:top center;filter:blur(26px);
  background:linear-gradient(180deg,rgba(180,215,255,.55),rgba(60,130,255,.18) 55%,transparent);mix-blend-mode:screen}}
.stage u{{position:absolute;top:236px;width:20px;height:20px;border-radius:50%;background:radial-gradient(circle,#fff,#9cc6ff 40%,transparent 70%);box-shadow:0 0 30px 8px rgba(120,170,255,.5)}}
.steam{{position:absolute;left:340px;top:250px;width:400px;height:300px;filter:blur(40px);opacity:.25;
  background:radial-gradient(40% 50% at 40% 60%,#fff,transparent),radial-gradient(35% 45% at 65% 35%,#fff,transparent)}}
.word{{position:absolute;left:50%;top:600px;transform:translate(-50%,-50%);white-space:nowrap;font:900 {t['ws']}px/1 IT;letter-spacing:-4px;
  color:transparent;-webkit-text-stroke:2px rgba(255,255,255,.14)}}
.floorglow{{position:absolute;left:140px;top:420px;width:800px;height:500px;border-radius:50%;background:{t['glow']};filter:blur(140px);opacity:.45}}
.vig{{position:absolute;inset:0;background:radial-gradient(80% 70% at 50% 45%,transparent 45%,rgba(0,0,0,.85) 100%),linear-gradient(180deg,transparent 60%,rgba(0,0,0,.92) 88%)}}
.brand{{position:absolute;left:70px;top:60px;height:64px;filter:drop-shadow(0 4px 8px rgba(0,0,0,.6))}}
.wrap{{position:absolute;left:0;right:0;top:330px;display:flex;justify-content:center;perspective:1400px}}
.tile{{width:470px;height:470px;border-radius:96px;background:{t['tile']};display:flex;align-items:center;justify-content:center;position:relative;
  transform:rotateX(9deg) rotateY(-12deg) rotateZ(-4deg);
  box-shadow:0 60px 90px -20px rgba(0,0,0,.85),0 0 160px -10px {t['glow']}aa,inset 0 4px 0 rgba(255,255,255,.75),inset 0 -14px 30px rgba(0,0,0,.22),inset -10px 0 24px rgba(0,0,0,.08)}}
.tile::before{{content:'';position:absolute;inset:0;border-radius:inherit;background:linear-gradient(160deg,rgba(255,255,255,.55),rgba(255,255,255,0) 38%)}}
.tile::after{{content:'';position:absolute;left:4%;right:4%;bottom:-26px;height:40px;border-radius:0 0 90px 90px;background:rgba(0,0,0,.35);filter:blur(4px);z-index:-1}}
.tile img{{width:{t['logo_w']}%;position:relative;filter:drop-shadow(0 6px 8px rgba(0,0,0,.25))}}
.free{{position:absolute;left:50%;top:565px;transform:translate(-50%,-50%);filter:drop-shadow(0 40px 60px rgba(0,0,0,.85)) drop-shadow(0 0 80px {t['glow']}66)}}
.txt{{position:absolute;left:0;right:0;top:930px;text-align:center}}
.n{{font:400 60px IT;letter-spacing:.5px;opacity:.95}}
.j{{font:500 70px IT;letter-spacing:-1.5px;margin-top:6px}}
.j em{{font-style:normal;color:#fff;font-weight:900}}
.ic{{display:flex;justify-content:center;gap:26px;margin-top:34px;color:#fff}}
.ic svg{{width:46px;height:46px;filter:drop-shadow(0 0 10px rgba(255,255,255,.35))}}
.url{{margin-top:40px;font:400 34px G;color:rgba(255,255,255,.85)}}
.line{{width:360px;height:2px;margin:20px auto 0;background:linear-gradient(90deg,transparent,rgba(255,255,255,.7),transparent)}}
</style></head><body>
{t['layers']()}
<div class="vig"></div>
<div style="position:absolute;left:0;top:{(h - 1350) // 2}px;width:1080px;height:1350px">
<div class="floorglow"></div>
<img class="brand" src="{H.as_uri()}/tapp-metal.png">
{f'<img class="free" style="width:{t["free"]}px" src="{H.as_uri()}/{t["logo"]}">' if t.get('free') else f'<div class="wrap"><div class="tile"><img src="{H.as_uri()}/{t["logo"]}"></div></div>'}
<div class="txt"><div class="n">{t['name']}</div><div class="j">Joins <em>TAPP CREATORS</em></div>
<div class="ic">{''.join({'i': IG, 't': TT, 'y': YT}[c] for c in t.get('icons', 'ity'))}</div><div class="url">tappcreators.com</div></div>
</div>
</body></html>'''
async def main():
    from playwright.async_api import async_playwright
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.'); out.mkdir(parents=True, exist_ok=True)
    args = sys.argv[2:]; story = '--story' in args
    keys = [a for a in args if a != '--story'] or list(THEMES)
    h = 1920 if story else 1350; tag = 'story' if story else 'ig'
    exe = '/opt/pw-browsers/chromium'
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=exe if pathlib.Path(exe).exists() else None)
        pg = await b.new_page(viewport={'width': 1080, 'height': h}, device_scale_factor=2)
        for k in keys:
            html = out / f'{tag}-{k}.html'; html.write_text(page(THEMES[k], h))
            await pg.goto(html.as_uri()); await pg.wait_for_timeout(800)
            await pg.screenshot(path=str(out / f'{tag}-{k}.png')); html.unlink(); print(out / f'{tag}-{k}.png')
        await b.close()

if __name__ == '__main__':
    asyncio.run(main())
