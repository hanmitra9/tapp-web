"""TAPP brand pitch deck: premium slides designed in HTML, rendered 1920x1080 @2x, packed into a PPTX.

Same visual language as the IG feed banners and the site: near-black canvas, blue glow, Inter Tight display,
glass/3D tiles. Never any money amounts.

  python3 site/tools/pitch_deck/make.py <out_dir> [--for "Nama Brand" --logo logo.png]
Writes <out_dir>/slides/NN.png and <out_dir>/TAPP-Brand-Deck.pptx (needs python-pptx + playwright).
"""
import asyncio, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[2]            # site/
A = R / 'assets'; P = R / 'tools' / 'ig_post' / 'assets'
U = lambda p: pathlib.Path(p).as_uri()

TT = '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M16.6 5.8A4.3 4.3 0 0 1 15 3.2h-2.7v11.6a2.3 2.3 0 1 1-2.4-2.3c.2 0 .5 0 .7.1V9.8a5.1 5.1 0 1 0 4.4 5V9.2c1 .7 2.2 1.1 3.5 1.1V7.6c-.8 0-1.6-.3-2.3-.8z"/></svg>'
IG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r="1" fill="currentColor"/></svg>'
YT = '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M21.6 7.2a2.6 2.6 0 0 0-1.8-1.8C18.2 5 12 5 12 5s-6.2 0-7.8.4A2.6 2.6 0 0 0 2.4 7.2 27 27 0 0 0 2 12a27 27 0 0 0 .4 4.8 2.6 2.6 0 0 0 1.8 1.8C5.8 19 12 19 12 19s6.2 0 7.8-.4a2.6 2.6 0 0 0 1.8-1.8A27 27 0 0 0 22 12a27 27 0 0 0-.4-4.8zM10 15V9l5.2 3z"/></svg>'
def fi(path, sw=1.8):  # feather-style line icon
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{path}</svg>'
I = dict(
  lock=fi('<rect x="4" y="11" width="16" height="10" rx="2.5"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>'),
  layers=fi('<path d="M12 3 2 8l10 5 10-5-10-5z"/><path d="m2 16 10 5 10-5"/><path d="m2 12 10 5 10-5"/>'),
  tag=fi('<path d="M20.6 13.4 13.4 20.6a2 2 0 0 1-2.8 0L3 13V3h10l7.6 7.6a2 2 0 0 1 0 2.8z"/><circle cx="7.5" cy="7.5" r="1.2"/>'),
  back=fi('<path d="M3 4v6h6"/><path d="M3.5 15a9 9 0 1 0 2.1-9.4L3 10"/>'),
  rocket=fi('<path d="M22 2 11 13"/><path d="M22 2 15 22l-4-9-9-4 20-7z"/>'),
  gift=fi('<rect x="3" y="8" width="18" height="4" rx="1"/><path d="M12 8v13M19 12v9H5v-9"/><path d="M7.5 8a2.5 2.5 0 0 1 0-5C11 3 12 8 12 8s1-5 4.5-5a2.5 2.5 0 0 1 0 5"/>'),
  pin=fi('<path d="M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/>'),
  phone=fi('<rect x="6" y="2" width="12" height="20" rx="2.5"/><path d="M11 18h2"/>'),
  coffee=fi('<path d="M17 8h1a4 4 0 0 1 0 8h-1"/><path d="M3 8h14v9a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V8z"/><path d="M6 2v3M10 2v3M14 2v3"/>'),
  mic=fi('<rect x="9" y="2" width="6" height="12" rx="3"/><path d="M19 10v1a7 7 0 0 1-14 0v-1M12 18v4"/>'),
  check=fi('<path d="M20 6 9 17l-5-5"/>', 2.4),
  mail=fi('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>'),
  globe=fi('<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>'),
  chat=fi('<path d="M21 11.5a8.4 8.4 0 0 1-12.3 7.5L3 21l2-5.7A8.4 8.4 0 1 1 21 11.5z"/>'),
  plus=fi('<path d="M12 5v14M5 12h14"/>', 2.2),
)
MARK = (A / 'tapp-mark-white.svg').read_text().replace('<svg ', '<svg class="mk" ', 1)

import random as _r
CSS = f'''
@font-face{{font-family:IT;src:url('{U(A/"fonts/InterTight-Variable.woff2")}')}}
@font-face{{font-family:G;src:url('{U(A/"fonts/Geist-Variable.woff2")}')}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1920px;height:1080px}}
body{{background:#060608;color:#F4F4F5;font-family:G;overflow:hidden;position:relative;-webkit-font-smoothing:antialiased}}
.bg{{position:absolute;inset:0;z-index:0;pointer-events:none}}
.z{{position:relative;z-index:2}}
.top{{position:absolute;left:96px;right:96px;top:60px;display:flex;align-items:center;justify-content:space-between;z-index:5}}
.brand{{display:flex;align-items:center;gap:14px;font:600 24px IT;letter-spacing:-.01em}}
.brand .sep{{width:1px;height:22px;background:rgba(255,255,255,.18)}}
.brand small{{font:400 17px G;color:rgba(255,255,255,.5);letter-spacing:0}}
.mk{{height:30px;width:auto;display:block}}
.pg{{font:500 16px G;letter-spacing:.14em;color:rgba(255,255,255,.35)}}
.pg b{{color:#75B2F4;font-weight:600}}
.k{{font:500 20px G;color:#75B2F4;letter-spacing:.01em}}
h1{{font-family:IT;font-weight:600;letter-spacing:-.035em;line-height:1.02;color:#F4F4F5}}
h1 span,.gr{{background:linear-gradient(96deg,#E2EFFD 0%,#A4CCF8 32%,#54A0F1 68%,#0E64C0 100%);-webkit-background-clip:text;background-clip:text;color:transparent;padding-bottom:.06em}}
.c{{text-align:center}}
.lead{{font:400 24px/1.5 G;color:rgba(228,228,235,.6)}}
.card{{background:linear-gradient(180deg,#101219,#0A0B10);border:1px solid rgba(255,255,255,.075);border-radius:26px;position:relative;
  box-shadow:0 40px 80px -40px rgba(0,0,0,1),inset 0 1px 0 rgba(255,255,255,.05)}}
.card.hi{{border-color:rgba(84,160,241,.45);box-shadow:0 0 90px -20px rgba(30,120,255,.75),0 40px 80px -40px #000,inset 0 1px 0 rgba(255,255,255,.08)}}
.ct{{font:600 30px IT;letter-spacing:-.02em}}
.cb{{font:400 19px/1.5 G;color:rgba(228,228,235,.55);margin-top:10px}}
.bt{{border-radius:30%;display:flex;align-items:center;justify-content:center;position:relative;
  background:linear-gradient(160deg,#4C9BFF 0%,#1F6FE5 45%,#0B4FB8 100%);border:1px solid rgba(160,205,255,.55);
  box-shadow:0 0 0 1px rgba(10,60,160,.6),0 0 140px -6px rgba(30,120,255,.85),0 40px 60px -20px rgba(0,0,0,.9),inset 0 2px 0 rgba(255,255,255,.45),inset 0 -12px 24px rgba(0,30,90,.45)}}
.bt::before{{content:'';position:absolute;inset:0;border-radius:inherit;background:linear-gradient(165deg,rgba(255,255,255,.4),rgba(255,255,255,0) 42%)}}
.bt>*{{position:relative}}
.ic{{width:68px;height:68px;border-radius:20px;display:flex;align-items:center;justify-content:center;color:#fff;
  background:linear-gradient(160deg,#3F8EF5,#155FD0 55%,#0B48A8);border:1px solid rgba(160,205,255,.45);box-shadow:0 0 50px -8px rgba(30,120,255,.8),inset 0 1px 0 rgba(255,255,255,.4)}}
.ic svg{{width:32px;height:32px}}
.pill{{display:inline-flex;align-items:center;gap:12px;padding:24px 48px;border-radius:16px;font:600 24px G;color:#fff;
  background:linear-gradient(180deg,#3B8CF2,#0C65C4 60%,#0A56AB);border:1px solid #65A9F2;box-shadow:0 0 70px -8px rgba(30,120,255,.9),inset 0 1px 0 rgba(255,255,255,.35)}}
.hud i{{position:absolute;width:26px;height:26px;border-color:#2F7BE0;border-style:solid;border-width:0}}
.hud i:nth-child(1){{left:-12px;top:-12px;border-left-width:2px;border-top-width:2px}}
.hud i:nth-child(2){{right:-12px;top:-12px;border-right-width:2px;border-top-width:2px}}
.hud i:nth-child(3){{left:-12px;bottom:-12px;border-left-width:2px;border-bottom-width:2px}}
.hud i:nth-child(4){{right:-12px;bottom:-12px;border-right-width:2px;border-bottom-width:2px}}
.chip{{display:inline-flex;align-items:center;padding:8px 16px;border-radius:999px;font:500 16px G;color:rgba(255,255,255,.75);background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.1)}}
'''
HUD = '<span class="hud"><i></i><i></i><i></i><i></i></span>'
def T(w):  # white TAPP mark at width w
    return MARK.replace('class="mk"', f'style="width:{w}px;height:auto;display:block;filter:drop-shadow(0 6px 10px rgba(0,20,80,.45))"')
def btile(size, rad=None, inner=None):
    return f'<div class="bt" style="width:{size}px;height:{size}px;border-radius:{rad or int(size*.28)}px">{inner or T(int(size*.5))}</div>'

def circuit(seed, n=16, dim=.55):
    """Thin board traces with 45-degree bends and end nodes, like the brand hero on the site."""
    rnd = _r.Random(seed); out = []
    for _ in range(n):
        left = rnd.random() < .5; y = rnd.uniform(60, 1020); x0 = 0 if left else 1920
        run = rnd.uniform(140, 520); d = 1 if left else -1
        x1 = x0 + d * run; dy = rnd.choice([-1, 1]) * rnd.uniform(40, 130); x2 = x1 + d * abs(dy); x3 = x2 + d * rnd.uniform(60, 260)
        out.append(f'<path d="M{x0:.0f} {y:.0f} L{x1:.0f} {y:.0f} L{x2:.0f} {y+dy:.0f} L{x3:.0f} {y+dy:.0f}"/><circle cx="{x3:.0f}" cy="{y+dy:.0f}" r="4.5"/>')
    return (f'<svg class="bg" width="1920" height="1080" style="opacity:{dim}"><g fill="none" stroke="#1E3F78" stroke-width="1.6">{"".join(o.split("<circle")[0] for o in out)}</g>'
            f'<g fill="#2F6FD0">{"".join("<circle" + o.split("<circle")[1] for o in out)}</g></svg>')
def glow(*g):  # (x%, y%, size px, rgba)
    return '<div class="bg" style="background:' + ','.join(f'radial-gradient({s}px {s*.7:.0f}px at {x}% {y}%,{c},transparent 70%)' for x, y, s, c in g) + '"></div>'
def BG(seed, *g):
    return glow(*g) + circuit(seed)
STD_G = ((50, -12, 1800, 'rgba(14,90,210,.38)'), (50, 120, 1500, 'rgba(10,50,130,.28)'))

import argparse as _ap
_p = _ap.ArgumentParser(); _p.add_argument('out', nargs='?', default='deck_out'); _p.add_argument('--for', dest='name'); _p.add_argument('--logo')
ARGS = _p.parse_args() if __name__ == '__main__' else _p.parse_args([])
FOR = dict(name=ARGS.name, logo=str(pathlib.Path(ARGS.logo).resolve()) if ARGS.logo else None)  # tailor the deck to one prospect
def frame(n, body, bg=None, top=True):
    n = len(S) + 1
    sub = f'Disiapkan untuk {FOR["name"]}' if FOR['name'] else 'Brand Deck 2026'
    head = (f'<div class="top"><div class="brand">{MARK}TAPP<span class="sep"></span><small>{sub}</small></div>'
            f'<div class="pg"><b>{n:02d}</b> / @@TOTAL@@</div></div>') if top else ''
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{bg or BG(n, *STD_G)}{head}{body}</body></html>'

def headc(k, a, b, size=96, top=150, sub=None, w=1300):
    return (f'<div class="z c" style="position:absolute;left:0;right:0;top:{top}px"><div class="k">{k}</div>'
            f'<h1 style="font-size:{size}px;margin-top:18px">{a}<br><span>{b}</span></h1>'
            + (f'<p class="lead" style="margin:26px auto 0;width:{w}px">{sub}</p>' if sub else '') + '</div>')

def phone(img, plat, handle, views, rot, x, y, s=1, z=1, pos='center'):
    ico = {'tt': TT, 'ig': IG, 'yt': YT}[plat]
    return f'''<div style="position:absolute;left:{x}px;top:{y}px;width:{300*s}px;height:{620*s}px;transform:rotate({rot}deg);z-index:{z};border-radius:{46*s}px;padding:{9*s}px;
      background:linear-gradient(160deg,#2a2d38,#0d0e13);box-shadow:0 60px 100px -30px rgba(0,0,0,.95),0 0 0 1px rgba(255,255,255,.08),inset 0 1px 0 rgba(255,255,255,.15)">
      <div style="position:relative;width:100%;height:100%;border-radius:{38*s}px;overflow:hidden;background:#000 url({img}) {pos}/cover">
        <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.35),transparent 22%,transparent 55%,rgba(0,0,0,.85))"></div>
        <div style="position:absolute;left:{18*s}px;top:{18*s}px;width:{30*s}px;height:{30*s}px;color:#fff">{ico}</div>
        <div style="position:absolute;left:{18*s}px;right:{18*s}px;bottom:{22*s}px">
          <div style="font:600 {16*s}px G;color:#fff">@{handle}</div>
          <div style="margin-top:{8*s}px;height:{6*s}px;width:70%;border-radius:9px;background:rgba(255,255,255,.35)"></div>
          <div style="margin-top:{6*s}px;height:{6*s}px;width:45%;border-radius:9px;background:rgba(255,255,255,.2)"></div>
        </div>
        <div style="position:absolute;right:{14*s}px;bottom:{90*s}px;display:flex;flex-direction:column;align-items:center;gap:{4*s}px;font:700 {15*s}px IT;color:#fff">
          <svg viewBox="0 0 24 24" width="{26*s}" height="{26*s}" fill="none" stroke="#fff" stroke-width="2"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8S1 12 1 12z"/><circle cx="12" cy="12" r="3"/></svg>{views}</div>
      </div></div>'''

B = {k: U(A / 'banners' / f) for k, f in [('mega', 'tapp-mega-v4.jpg'), ('par', 'paradium-v3.jpg'), ('hal', 'halte-kopi-v3.jpg'), ('mega2', 'tapp-mega-v3.jpg'), ('par2', 'paradium-v2.jpg'), ('hal2', 'halte-kopi-v2.jpg'), ('ncs', 'ncs.jpg')]}
PH = {'hal': U(P / 'halte-bg.jpg'), 'par': U(P / 'paradium-bg.jpg')}


S = []
def COVER_SIDE():
    if not FOR['logo']:
        return mini(230, 120, B['par'], 'Paradium Launch', 'Brand', -4) + mini(1390, 120, B['hal'], 'Halte Kopi Promo', 'Lifestyle', 4)
    return (f'''<div style="position:absolute;left:1110px;top:195px;width:210px;height:210px;border-radius:60px;z-index:4;display:flex;align-items:center;justify-content:center;
      background:linear-gradient(150deg,#fff,#eef2f8 60%,#d3dbe8);box-shadow:0 40px 60px -16px rgba(0,0,0,.9),0 0 120px -10px rgba(120,170,255,.6),inset 0 3px 0 #fff">
      <img src="{U(FOR['logo'])}" style="max-width:66%;max-height:66%"></div>
      <div class="c" style="position:absolute;left:1065px;top:425px;width:300px;font:600 22px IT;z-index:4">{FOR['name']}</div>
      <div class="c" style="position:absolute;left:900px;top:258px;width:120px;font:300 64px IT;color:rgba(255,255,255,.55);z-index:4">×</div>''')
# 1 · Cover ------------------------------------------------------------------------------------
def mini(x, y, img, title, tag, rot=0):
    return f'''<div class="card" style="position:absolute;left:{x}px;top:{y}px;width:300px;overflow:hidden;transform:rotate({rot}deg);z-index:3">
      <div style="height:150px;background:url({img}) center/cover"></div>
      <div style="padding:16px 20px 20px"><div style="display:flex;justify-content:space-between;align-items:center"><span style="font:600 17px IT">{title}</span><span class="chip" style="font-size:12px;padding:4px 10px">{tag}</span></div>
      <div style="margin-top:12px;height:6px;border-radius:9px;background:rgba(255,255,255,.08)"><div style="width:{60 if rot else 78}%;height:100%;border-radius:9px;background:linear-gradient(90deg,#0C65C4,#54A0F1)"></div></div></div></div>'''
S.append(frame(1, f'''
<svg class="bg" width="1920" height="1080" style="z-index:1"><g fill="none" stroke-width="2.5" stroke-linecap="round">
  <path d="M960 300 C 800 300 700 200 520 200" stroke="url(#l1)"/><path d="M960 300 C 1120 300 1220 200 1400 200" stroke="url(#l2)"/>
  <path d="M960 300 C 760 330 640 400 420 420" stroke="url(#l1)" opacity=".6"/><path d="M960 300 C 1160 330 1280 400 1500 420" stroke="url(#l2)" opacity=".6"/></g>
  <defs><linearGradient id="l1" x1="1" x2="0"><stop offset="0" stop-color="#54A0F1"/><stop offset="1" stop-color="#54A0F1" stop-opacity=".1"/></linearGradient>
  <linearGradient id="l2" x1="0" x2="1"><stop offset="0" stop-color="#54A0F1"/><stop offset="1" stop-color="#54A0F1" stop-opacity=".1"/></linearGradient></defs></svg>
{COVER_SIDE()}
<div style="position:absolute;left:{855 if not FOR['logo'] else 600}px;top:195px;z-index:4">{btile(210, 60)}</div>
<div class="z c" style="position:absolute;left:0;right:0;top:500px">
  <h1 style="font-size:136px">Clip Organik,<br><span>Bayar Yang Terbukti</span></h1>
  <p class="lead" style="margin:34px auto 0;width:1040px;font-size:26px">Creator terverifikasi mengubah materimu jadi clip di TikTok, Instagram, dan YouTube. Bayar hanya untuk views yang lolos verifikasi.</p>
</div>''', BG(1, (50, 22, 1500, 'rgba(20,100,240,.45)'), (50, 120, 1600, 'rgba(10,50,130,.3)'))))

# 2 · Problem ----------------------------------------------------------------------------------
probs = [('M5 4l10 8-10 8V4zM19 5v14', 'Iklan Dilewati', 'Audiens menggeser iklan dalam hitungan detik, sementara biaya per hasil terus naik.'),
         ('M1 12s4-8 11-8 11 8 11 8-4 8-11 8S1 12 1 12zM3 3l18 18', 'Reach Akun Brand Terbatas', 'Konten dari akun brand sendiri jarang menjangkau orang di luar followers.'),
         ('M12 8v4M12 16h.01M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z', 'Bayar Dulu, Hasil Belakangan', 'Fee influencer dibayar sebelum ada hasil, tanpa jaminan berapa views yang didapat.')]
S.append(frame(2, headc('Masalahnya', 'Perhatian Audiens', 'Makin Mahal', 104, 170) + f'''
<div class="z" style="position:absolute;left:150px;right:150px;top:520px;display:grid;grid-template-columns:repeat(3,1fr);gap:40px">
 {''.join(f"""<div class="card" style="padding:44px 42px 48px;height:400px">
    <div class="ic" style="width:84px;height:84px;border-radius:24px"><span style="width:40px;height:40px;display:block">{fi(f'<path d="{d}"/>', 2)}</span></div>
    <div class="ct" style="font-size:36px;margin-top:44px">{t}</div><p class="cb" style="font-size:21px">{b}</p></div>""" for d, t, b in probs)}
</div>
<div class="z c" style="position:absolute;left:0;right:0;bottom:56px;font:500 24px G;color:#A4CCF8">Brand butuh distribusi yang terasa organik, dengan biaya yang mengikuti hasil.</div>'''))

# 3 · Solution ---------------------------------------------------------------------------------
plats = [(TT, 'TikTok', '#000', 440), (IG, 'Instagram', 'linear-gradient(135deg,#F58529,#DD2A7B 50%,#8134AF)', 610), (YT, 'YouTube', '#E62117', 780)]
S.append(frame(3, headc('Solusinya', 'Satu Materi,', 'Jadi Banyak Clip', 96, 140) + f'''
<svg class="bg" width="1920" height="1080" style="z-index:1"><g fill="none" stroke="#54A0F1" stroke-width="2.5" opacity=".7">
  <path d="M640 610 L860 610"/>{''.join(f'<path d="M1060 600 C1180 610 1200 {y} 1300 {y}"/>' for *_, y in plats)}</g>
  <g fill="#54A0F1">{''.join(f'<circle cx="1300" cy="{y}" r="6"/>' for *_, y in plats)}<circle cx="640" cy="610" r="6"/></g></svg>
<div class="card" style="position:absolute;left:250px;top:490px;width:390px;height:240px;z-index:3;padding:36px">{HUD}
  <div style="font:500 16px G;color:rgba(255,255,255,.5)">Dari brand</div><div class="ct" style="font-size:34px;margin-top:8px">Materi Brand</div>
  <div style="display:flex;gap:10px;margin-top:22px"><span class="chip">Video</span><span class="chip">Podcast</span><span class="chip">Foto</span></div></div>
<div style="position:absolute;left:860px;top:510px;z-index:4">{btile(200, 56)}</div>
<div class="c" style="position:absolute;left:820px;top:740px;width:280px;font:500 19px G;color:rgba(255,255,255,.6);z-index:4">Creator TAPP mengolah</div>
{''.join(f"""<div class="card" style="position:absolute;left:1300px;top:{y-62}px;width:380px;height:124px;z-index:3;display:flex;align-items:center;gap:22px;padding:0 30px">
  <div style="width:68px;height:68px;border-radius:20px;background:{bg};border:1px solid rgba(255,255,255,.15);display:flex;align-items:center;justify-content:center;flex:none"><span style="width:34px;height:34px;color:#fff;display:block">{ico}</span></div>
  <div><div class="ct">{n}</div><div style="font:400 17px G;color:rgba(255,255,255,.5);margin-top:4px">Diposting dari akun creator</div></div></div>""" for ico, n, bg, y in plats)}
<div class="z c" style="position:absolute;left:0;right:0;bottom:56px;display:flex;justify-content:center;gap:56px;font:500 22px G;color:rgba(255,255,255,.8)">
 {''.join(f'<span style="display:flex;align-items:center;gap:12px"><span style="width:22px;height:22px;display:block;color:#34D07A">{I["check"]}</span>{t}</span>' for t in ['Terasa seperti konten, bukan iklan', 'Tersebar lewat algoritma', 'Dibayar per 1.000 qualified views'])}
</div>'''))

# · Comparison ---------------------------------------------------------------------------------
rows_c = [('Dasar bayar', 'Per tayang atau klik', 'Fee tetap per posting', 'Per 1.000 qualified views'),
          ('Terasa organik', 'Ditandai sebagai iklan', 'Ya', 'Ya, dari akun creator'),
          ('Kalau views-nya sedikit', 'Budget tetap terpakai', 'Fee tetap dibayar', 'Hanya bayar yang tercapai'),
          ('Jumlah akun', 'Akun brand saja', 'Satu atau beberapa', 'Banyak creator sekaligus'),
          ('Bot & views palsu', 'Diatur platform', 'Sulit dicek', 'Disaring sebelum dibayar'),
          ('Laporan', 'Dashboard iklan', 'Screenshot dari creator', 'Dashboard & laporan harian')]
def comp_row(i, a, b, c, d):
    last = 'border-bottom:1px solid rgba(84,160,241,.5);border-radius:0 0 24px 24px;' if i == len(rows_c) - 1 else ''
    bgc = .14 if i % 2 else .1
    cell = 'padding:20px 30px;border-top:1px solid rgba(255,255,255,.08);font:400 21px G;color:rgba(255,255,255,.7)'
    return (f'<div style="padding:20px 0;border-top:1px solid rgba(255,255,255,.08);font:500 21px G;color:rgba(255,255,255,.55)">{a}</div>'
            f'<div style="{cell}">{b}</div><div style="{cell}">{c}</div>'
            f'<div style="padding:20px 30px;border-top:1px solid rgba(84,160,241,.25);font:600 21px G;display:flex;gap:12px;align-items:center;'
            f'background:rgba(30,110,240,{bgc});border-left:1px solid rgba(84,160,241,.5);border-right:1px solid rgba(84,160,241,.5);{last}">'
            f'<span style="width:22px;height:22px;display:block;color:#34D07A;flex:none">{I["check"]}</span>{d}</div>')
S.append(frame(0, headc('Perbandingan', 'Kenapa Bukan Iklan', 'Atau Endorse Biasa?', 92, 120) + f'''
<div class="z" style="position:absolute;left:150px;right:150px;top:430px">
  <div style="display:grid;grid-template-columns:1.05fr 1fr 1fr 1.15fr;align-items:stretch">
    <div></div>
    <div style="padding:0 30px 22px;font:600 24px IT;color:rgba(255,255,255,.6)">Iklan Berbayar</div>
    <div style="padding:0 30px 22px;font:600 24px IT;color:rgba(255,255,255,.6)">Endorse Influencer</div>
    <div style="padding:24px 30px 22px;font:600 26px IT;border-radius:24px 24px 0 0;background:linear-gradient(180deg,rgba(30,110,240,.28),rgba(30,110,240,.14));border:1px solid rgba(84,160,241,.5);border-bottom:0;display:flex;align-items:center;gap:12px;margin-top:-24px">{btile(36, 10, T(18))}TAPP</div>
    {''.join(comp_row(i, *r) for i, r in enumerate(rows_c))}
  </div>
</div>'''))

# 4 · How it works -----------------------------------------------------------------------------
steps = [('Meeting', 'Strategi Dulu, Angka Kemudian', 'Kita petakan tujuan, audiens, platform, dan tarif per 1.000 views.'),
         ('Brief & Budget', 'Brief Tajam, Budget Terkunci', 'Aturan konten dan materi disepakati. Budget dikunci saat campaign disetujui.'),
         ('Creator Posting', 'Creator Yang Tepat Bergerak', 'Creator dipilih dari platform dan rekam jejak, lalu posting dari akun masing-masing.'),
         ('Report', 'Baca Hasil, Bayar Yang Terbukti', 'Qualified views, biaya per view, dan performa tiap creator di dashboard.')]
S.append(frame(4, headc('How It Works', 'Dari Meeting Pertama', 'Sampai Laporan Pertama', 96, 140) + f'''
<div class="z" style="position:absolute;left:120px;right:120px;top:470px;display:grid;grid-template-columns:repeat(4,1fr);gap:28px">
 {''.join(f"""<div class="card{' hi' if i == 0 else ''}" style="padding:38px 34px;height:470px">
    <div style="display:flex;align-items:center;justify-content:space-between"><span style="font:600 18px G;color:{'#75B2F4' if i == 0 else 'rgba(255,255,255,.45)'}">0{i+1}&nbsp; {k}</span>
      <span style="width:44px;height:44px;border-radius:50%;border:1px solid rgba(255,255,255,.14);display:flex;align-items:center;justify-content:center;font:600 18px IT">{i+1}</span></div>
    <div style="margin-top:64px;font:700 110px/1 IT;letter-spacing:-.05em;color:transparent;-webkit-text-stroke:1.5px rgba(84,160,241,{.6 if i == 0 else .25})">0{i+1}</div>
    <div class="ct" style="font-size:30px;margin-top:22px;line-height:1.1">{t}</div><p class="cb">{b}</p></div>""" for i, (k, t, b) in enumerate(steps))}
</div>'''))

# 5 · Qualified views (radar) ------------------------------------------------------------------
dots = [(300, 180, '#FF5A5A'), (190, 330, '#FF5A5A'), (420, 380, '#34D07A'), (330, 470, '#34D07A'), (470, 250, '#34D07A'), (230, 420, '#34D07A')]
S.append(frame(5, f'''
<div class="z" style="position:absolute;left:120px;top:210px;width:860px">
  <div class="k">Qualified Views</div>
  <h1 style="font-size:96px;margin-top:18px">Bayar Hanya Views<br><span>Yang Lolos Verifikasi</span></h1>
  <div style="margin-top:64px;display:flex;flex-direction:column;gap:34px">
   {''.join(f"""<div style="display:flex;align-items:center;gap:24px"><span class="ic" style="width:72px;height:72px;border-radius:20px;flex:none;{'' if i == 2 else 'background:rgba(255,255,255,.05);border-color:rgba(255,255,255,.12);box-shadow:none;'}"><span style="width:26px;height:26px;display:block">{ico}</span></span>
      <div><div class="ct" style="font-size:34px">{t}</div><div style="font:400 22px G;color:rgba(228,228,235,.55);margin-top:6px">{b}</div></div></div>"""
     for i, (ico, t, b) in enumerate([(fi('<path d="M22 3H2l8 9.5V19l4 2v-8.5L22 3z"/>'), 'Saringan otomatis', 'Bot, lonjakan janggal, dan engagement tidak wajar ditahan.'),
                                      (fi('<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>'), 'Review tim TAPP', 'Akun creator benar, konten sesuai brief.'),
                                      (I['check'], 'Qualified views', 'Hanya ini yang memotong budget-mu.')]))}
  </div>
</div>
<div class="card hi" style="position:absolute;left:1120px;top:190px;width:680px;height:740px;z-index:3;padding:40px">{HUD}
  <div style="display:flex;justify-content:space-between;align-items:center"><span class="ct" style="font-size:26px">Bot Detection</span><span class="chip" style="color:#5BE39A;border-color:rgba(52,208,122,.4)">Aktif 24/7</span></div>
  <div style="position:relative;width:600px;height:600px;margin-top:10px">
    <svg width="600" height="600" viewBox="0 0 600 600" style="position:absolute;inset:0">
      <defs><radialGradient id="rg"><stop offset="0" stop-color="#1F6FE5" stop-opacity=".35"/><stop offset="1" stop-color="#1F6FE5" stop-opacity="0"/></radialGradient>
        <linearGradient id="sw" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#54A0F1" stop-opacity="0"/><stop offset="1" stop-color="#54A0F1" stop-opacity=".55"/></linearGradient></defs>
      <circle cx="300" cy="300" r="280" fill="url(#rg)"/>
      {''.join(f'<circle cx="300" cy="300" r="{r}" fill="none" stroke="rgba(84,160,241,{a})" stroke-width="1.5"/>' for r, a in [(280, .5), (210, .35), (140, .3), (70, .25)])}
      <path d="M300 300 L300 20 A280 280 0 0 1 542 160 Z" fill="url(#sw)"/>
      <line x1="20" y1="300" x2="580" y2="300" stroke="rgba(84,160,241,.15)"/><line x1="300" y1="20" x2="300" y2="580" stroke="rgba(84,160,241,.15)"/>
      {''.join(f'<circle cx="{x}" cy="{y}" r="9" fill="{c}"/><circle cx="{x}" cy="{y}" r="22" fill="{c}" opacity=".18"/>' for x, y, c in dots)}
    </svg>
    <div style="position:absolute;left:230px;top:230px">{btile(140, 40)}</div>
  </div>
  <div style="display:flex;gap:28px;font:500 17px G;color:rgba(255,255,255,.65);margin-top:-14px"><span><b style="color:#34D07A">●</b> Lolos verifikasi</span><span><b style="color:#FF5A5A">●</b> Ditahan</span></div>
</div>''', BG(5, (75, 50, 1400, 'rgba(20,100,240,.35)'), (0, 120, 1200, 'rgba(10,50,130,.3)'))))

# 6 · Budget control ---------------------------------------------------------------------------
pts = [('lock', 'Budget Terkunci', 'Tidak pernah melewati budget yang disepakati. Saat habis, campaign berhenti otomatis.'),
       ('layers', 'Batas Per Clip', 'Setiap clip punya batas views yang dibayar, jadi budget tersebar ke banyak creator.'),
       ('tag', 'Tarif All-In', 'Tarif per 1.000 views disepakati di awal, termasuk creator, verifikasi, dan anti-bot.'),
       ('back', 'Sisa Budget Kembali', 'Budget yang tidak terpakai saat campaign selesai dikembalikan ke brand.')]
bars = [8, 12, 10, 16, 22, 19, 26, 31, 28, 36, 42, 39, 47, 53, 50, 58, 64, 61, 70, 76]
S.append(frame(6, headc('Kontrol Budget', 'Budget Aman, Dari Hari', 'Pertama Sampai Selesai', 92, 140) + f'''
<div class="card hi" style="position:absolute;left:120px;top:470px;width:760px;height:500px;z-index:3;padding:40px 44px">{HUD}
  <div style="display:flex;justify-content:space-between;align-items:center"><span style="display:flex;align-items:center;gap:14px"><span style="width:40px">{btile(40, 12, T(20))}</span><span class="ct" style="font-size:26px">Budget Campaign</span></span>
    <span class="chip" style="color:#A4CCF8;border-color:rgba(84,160,241,.4)">🔒 Terkunci</span></div>
  <div style="display:flex;justify-content:space-between;margin-top:42px;font:500 18px G;color:rgba(255,255,255,.55)"><span>Terpakai</span><span>Sisa</span></div>
  <div style="display:flex;justify-content:space-between;margin-top:6px"><span style="font:600 64px IT;letter-spacing:-.04em">62%</span><span style="font:600 64px IT;letter-spacing:-.04em;color:#75B2F4">38%</span></div>
  <div style="margin-top:16px;height:14px;border-radius:9px;background:rgba(255,255,255,.07)"><div style="width:62%;height:100%;border-radius:9px;background:linear-gradient(90deg,#0C65C4,#54A0F1);box-shadow:0 0 24px rgba(84,160,241,.7)"></div></div>
  <div style="display:flex;align-items:flex-end;gap:9px;height:150px;margin-top:40px">
   {''.join(f'<div style="flex:1;height:{h*1.9:.0f}px;border-radius:6px 6px 2px 2px;background:{"linear-gradient(180deg,#54A0F1,#0C65C4)" if i < 13 else "rgba(255,255,255,.08)"}"></div>' for i, h in enumerate(bars))}
  </div>
</div>
<div class="z" style="position:absolute;left:940px;right:120px;top:470px;display:grid;grid-template-columns:1fr 1fr;gap:28px">
 {''.join(f"""<div class="card" style="padding:32px 30px;height:236px"><div class="ic" style="width:58px;height:58px;border-radius:17px">{I[k]}</div>
   <div class="ct" style="font-size:26px;margin-top:22px">{t}</div><p class="cb" style="font-size:17px;margin-top:8px">{b}</p></div>""" for k, t, b in pts)}
</div>'''))

# · Pricing model (no numbers) -----------------------------------------------------------------
fees = [('M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6', 'Setor Budget', 'Kamu tentukan besar budget campaign dan setor di awal.'),
        ('M3 3h18v18H3zM3 9h18M9 21V9', 'Biaya Layanan', 'Sebagian kecil setoran untuk layanan TAPP: creator, verifikasi, anti-bot, account manager.'),
        ('M1 12s4-8 11-8 11 8 11 8-4 8-11 8S1 12 1 12z', 'Budget Views', 'Sisanya jadi budget views, terpakai hanya oleh qualified views.'),
        ('M3 4v6h6M3.5 15a9 9 0 1 0 2.1-9.4L3 10', 'Sisa Kembali', 'Budget views yang tidak terpakai saat campaign selesai dikembalikan.')]
def fee_card(i, d, t, b):
    return (f'<div class="card" style="padding:32px 30px;height:300px"><div style="display:flex;justify-content:space-between;align-items:center">'
            f'<div class="ic" style="width:60px;height:60px;border-radius:18px"><span style="width:28px;height:28px;display:block">{fi(f"<path d=\"{d}\"/>")}</span></div>'
            f'<span style="font:600 18px G;color:rgba(255,255,255,.35)">0{i+1}</span></div>'
            f'<div class="ct" style="font-size:28px;margin-top:26px">{t}</div><p class="cb" style="font-size:18px">{b}</p></div>')
S.append(frame(0, headc('Model Biaya', 'Sederhana, Transparan,', 'Bayar Sesuai Hasil', 92, 120) + f'''
<div class="card hi c" style="position:absolute;left:260px;right:260px;top:410px;height:150px;z-index:3;display:flex;align-items:center;justify-content:center;gap:30px">{HUD}
  <span style="font:600 40px IT;letter-spacing:-.02em">Qualified views</span><span style="font:300 44px IT;color:#75B2F4">÷ 1.000 ×</span>
  <span style="font:600 40px IT;letter-spacing:-.02em">Tarif campaign</span><span style="font:300 44px IT;color:#75B2F4">=</span>
  <span class="gr" style="font:700 44px IT;letter-spacing:-.02em">Yang kamu bayar</span></div>
<div class="z" style="position:absolute;left:150px;right:150px;top:610px;display:grid;grid-template-columns:repeat(4,1fr);gap:26px">
 {''.join(fee_card(i, *f) for i, f in enumerate(fees))}
</div>
<div class="z c" style="position:absolute;left:0;right:0;bottom:44px;font:500 21px G;color:#A4CCF8">Tarif per 1.000 views disepakati saat meeting, menyesuaikan platform, kategori, dan brief.</div>'''))

# 7 · Dashboard --------------------------------------------------------------------------------
vals = [42, 61, 76, 69, 88, 102, 94, 118, 126, 121, 140, 152]
q = [int(v * .84) for v in vals]
def area(vs, top, h, w):
    pts_ = [(i * w / (len(vs) - 1), top + h - v / 160 * h) for i, v in enumerate(vs)]
    d = 'M' + ' L'.join(f'{x:.0f} {y:.0f}' for x, y in pts_)
    return d, d + f' L{w:.0f} {top+h} L0 {top+h} Z'
d1, _ = area(vals, 0, 300, 1000); d2, a2 = area(q, 0, 300, 1000)
kpi = lambda l, v, c, s='': f'<div style="flex:1;padding:22px 26px;border-radius:18px;background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.07)"><div style="font:500 16px G;color:rgba(255,255,255,.5)">{l}</div><div style="font:600 44px IT;margin-top:8px;color:{c};letter-spacing:-.03em">{v}<span style="font:500 17px G;color:#34D07A;margin-left:10px;letter-spacing:0">{s}</span></div></div>'
creators = [('rani.clips', 'TikTok', '1,2 jt', 100), ('dewi.klip', 'Instagram', '860 rb', 72), ('bagas.edit', 'TikTok', '640 rb', 54), ('finclips.id', 'YouTube', '410 rb', 35)]
S.append(frame(7, headc('Realtime Dashboard', 'Pantau Setiap View,', 'Setiap Creator', 84, 120) + f'''
<div class="card hi" style="position:absolute;left:150px;right:150px;top:390px;height:620px;z-index:3;padding:36px 40px">{HUD}
  <div style="display:flex;align-items:center;justify-content:space-between">
    <div style="display:flex;align-items:center;gap:16px">{btile(48, 14, T(24))}<div><div style="font:500 15px G;color:rgba(255,255,255,.45)">Your Brand</div><div class="ct" style="font-size:28px">Product Launch</div></div></div>
    <div style="display:flex;gap:12px"><span class="chip">7 hari</span><span class="chip" style="color:#5BE39A;border-color:rgba(52,208,122,.45)">● Live</span></div></div>
  <div style="display:flex;gap:16px;margin-top:26px">{kpi('Qualified views', '4,0 jt', '#fff', '+12%')}{kpi('Views mentah', '4,8 jt', 'rgba(255,255,255,.7)')}{kpi('Clip', '186', '#A4CCF8')}{kpi('Creator', '64', '#A4CCF8')}{kpi('Hashtag views', '2,5 jt', '#A4CCF8')}</div>
  <div style="display:flex;gap:34px;margin-top:26px">
    <div style="flex:1.7"><div style="display:flex;gap:22px;font:500 15px G;color:rgba(255,255,255,.55)"><span>┄ Views mentah</span><span style="color:#75B2F4">━ Qualified views</span></div>
      <svg viewBox="0 -10 1000 320" style="width:100%;height:280px;margin-top:8px;overflow:visible">
        <defs><linearGradient id="ga" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3C8DFF" stop-opacity=".5"/><stop offset="1" stop-color="#3C8DFF" stop-opacity="0"/></linearGradient></defs>
        {''.join(f'<line x1="0" x2="1000" y1="{y}" y2="{y}" stroke="rgba(255,255,255,.06)"/>' for y in (0, 75, 150, 225, 300))}
        <path d="{d1}" fill="none" stroke="rgba(255,255,255,.35)" stroke-width="3" stroke-dasharray="2 9" stroke-linecap="round"/>
        <path d="{a2}" fill="url(#ga)"/><path d="{d2}" fill="none" stroke="#6AAEFF" stroke-width="4"/>
        <circle cx="1000" cy="{300 - q[-1]/160*300:.0f}" r="9" fill="#fff" stroke="#3C8DFF" stroke-width="4"/></svg></div>
    <div style="flex:1"><div style="font:500 15px G;color:rgba(255,255,255,.55)">Creator teratas</div>
      <div style="display:flex;flex-direction:column;gap:11px;margin-top:12px">
      {''.join(f"""<div style="padding:12px 16px;border-radius:14px;background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.06)">
        <div style="display:flex;justify-content:space-between;font:600 17px G"><span>@{h} <span style="font-weight:400;color:rgba(255,255,255,.4);font-size:14px">· {p}</span></span><span style="color:#A4CCF8">{v}</span></div>
        <div style="margin-top:8px;height:5px;border-radius:9px;background:rgba(255,255,255,.07)"><div style="width:{w}%;height:100%;border-radius:9px;background:linear-gradient(90deg,#0C65C4,#6AAEFF)"></div></div></div>""" for h, p, v, w in creators)}
      </div></div></div>
</div>
<div style="position:absolute;right:160px;bottom:30px;font:italic 400 15px G;color:rgba(255,255,255,.3);z-index:4">Ilustrasi tampilan dashboard brand</div>'''))

# 8 · Reports ----------------------------------------------------------------------------------
rep = [('M3 3h18v14H3zM8 21h8M12 17v4', 'Dashboard Realtime', 'Views, clip, dan creator diperbarui sepanjang campaign.'),
       ('M3 5h18v14H3zM3 7l9 6 9-6', 'Laporan Harian', 'Qualified views baru per campaign, langsung ke email.'),
       ('M12 2l3 7 7 .6-5.3 4.6 1.6 7L12 17.5 5.7 21.2l1.6-7L2 9.6 9 9z', 'Laporan Mingguan', 'Clip terbaik dan prediksi sampai campaign selesai.'),
       ('M4 9h16M4 15h16M10 3 8 21M16 3l-2 18', 'Hashtag Tracking', 'Views hashtag campaign dilacak di TikTok, Instagram, dan YouTube.')]
rows = [('Qualified views baru', '+412.580'), ('Product Launch', '268.120 qualified'), ('Clip terbaik', '@rani.clips · 96 rb'), ('Menunggu verifikasi', '38.400 views')]
S.append(frame(8, f'''
<div class="z" style="position:absolute;left:120px;top:200px;width:920px">
  <div class="k">Laporan Otomatis</div>
  <h1 style="font-size:96px;margin-top:18px">Tidak Perlu<br><span>Menagih Update</span></h1>
  <div style="margin-top:50px;display:grid;grid-template-columns:1fr 1fr;gap:24px">
   {''.join(f"""<div class="card" style="padding:28px 28px 30px;display:flex;gap:20px"><div class="ic" style="width:56px;height:56px;border-radius:16px;flex:none"><span style="width:26px;height:26px;display:block">{fi(f'<path d="{d}"/>')}</span></div>
     <div><div class="ct" style="font-size:25px">{t}</div><p class="cb" style="font-size:17px;margin-top:6px">{b}</p></div></div>""" for d, t, b in rep)}
  </div>
  <div style="margin-top:34px;font:500 21px G;color:#A4CCF8">Satu account manager mendampingi dari brief sampai laporan akhir.</div>
</div>
<div style="position:absolute;left:1240px;top:110px;width:460px;height:900px;transform:rotate(5deg);z-index:3;border-radius:66px;padding:14px;background:linear-gradient(160deg,#2a2d38,#0d0e13);
  box-shadow:0 80px 140px -30px #000,0 0 180px -30px rgba(30,120,255,.8),0 0 0 1px rgba(255,255,255,.08),inset 0 1px 0 rgba(255,255,255,.15)">
  <div style="width:100%;height:100%;border-radius:54px;overflow:hidden;background:#050507">
    <div style="padding:36px 30px 30px;background:radial-gradient(120% 140% at 100% 0%,#096EDA,rgba(12,101,196,.35) 35%,transparent 70%),linear-gradient(135deg,#051629,#092D52 60%,#104F92)">
      <div style="display:flex;align-items:center;gap:10px;font:700 22px IT">{T(26)}TAPP</div>
      <div style="margin-top:26px;font:600 12px G;letter-spacing:.2em;color:#A4CCF8">LAPORAN HARIAN</div></div>
    <div style="padding:28px 30px">
      <div style="font:600 30px/1.08 IT;letter-spacing:-.025em">Laporan harian brand-mu</div>
      <div style="font:400 15px/1.5 G;color:rgba(255,255,255,.55);margin-top:12px">Ringkasan kemarin (WIB). Qualified views sudah melalui verifikasi tim TAPP.</div>
      <div style="margin-top:22px;border-radius:16px;background:#0D0D13;border:1px solid #23232E">
       {''.join(f'<div style="display:flex;justify-content:space-between;gap:10px;padding:15px 16px;{"border-top:1px solid #1D1D27;" if i else ""}font:500 14px G"><span style="color:#8E8E99">{k}</span><span style="font-weight:600;text-align:right">{v}</span></div>' for i, (k, v) in enumerate(rows))}
      </div>
      <div style="margin-top:22px;display:inline-block;padding:14px 22px;border-radius:12px;background:linear-gradient(180deg,#55A0F1,#0C65C4 50%,#104F92);border:1px solid #65A9F2;font:600 15px G">Buka dashboard brand &rarr;</div>
    </div></div></div>''', BG(8, (75, 45, 1300, 'rgba(20,100,240,.4)'), (0, 120, 1200, 'rgba(10,50,130,.3)'))))

# 9 · Use cases --------------------------------------------------------------------------------
uc = [('rocket', 'Launch Produk', 'Produk baru terlihat di mana-mana di minggu pertama.'),
      ('gift', 'Promo Musiman', 'Natal, Ramadan, 12.12: dorong promo selagi momennya hangat.'),
      ('pin', 'Event & Outlet Baru', 'Ramaikan pembukaan cabang atau event offline.'),
      ('phone', 'Aplikasi & Layanan Digital', 'Dorong unduhan dan pendaftaran lewat clip yang relatable.'),
      ('coffee', 'F&B Dan Retail', 'Menu dan produk yang enak dilihat cocok jadi clip.'),
      ('mic', 'Podcast & Konten Panjang', 'Potong satu episode jadi puluhan momen terbaik.')]
S.append(frame(9, headc('Cocok Untuk', 'Campaign Yang Butuh', 'Banyak Mata, Cepat', 96, 140) + f'''
<div class="z" style="position:absolute;left:150px;right:150px;top:480px;display:grid;grid-template-columns:repeat(3,1fr);gap:28px">
 {''.join(f"""<div class="card" style="padding:34px 34px;height:250px;display:flex;flex-direction:column">
   <div style="display:flex;align-items:center;gap:20px"><div class="ic" style="flex:none">{I[k]}</div><div class="ct" style="font-size:28px;line-height:1.1">{t}</div></div>
   <p class="cb" style="font-size:19px;margin-top:22px">{b}</p></div>""" for k, t, b in uc)}
</div>'''))

# 10 · Brands (site campaign-card style, no amounts) --------------------------------------------
def ccard(x, img, logo, brand, title, tag, hi=False, bg='center/cover'):
    return f'''<div class="card{' hi' if hi else ''}" style="position:absolute;left:{x}px;top:440px;width:520px;height:500px;overflow:hidden;z-index:3">
      <div style="height:280px;background:#000 url({img}) {bg} no-repeat"></div>
      <div style="padding:28px 32px">
        <div style="display:flex;justify-content:space-between;align-items:center">
          <span style="display:flex;align-items:center;gap:12px;font:600 19px G"><span style="width:34px;height:34px;border-radius:9px;background:#fff url({logo}) center/70% no-repeat"></span>{brand}</span>
          <span class="chip" style="font-size:14px">Clipping</span></div>
        <div style="font:600 32px IT;letter-spacing:-.01em;margin-top:22px">{title}</div>
        <div style="display:flex;gap:14px;align-items:center;margin-top:18px;color:rgba(255,255,255,.7)">
          {''.join(f'<span style="width:22px;height:22px;display:block">{s}</span>' for s in (TT, IG, YT))}<span class="chip" style="font-size:13px;padding:5px 12px;margin-left:6px">{tag}</span></div>
      </div></div>'''
S.append(frame(10, headc('Campaign Berjalan', 'Brand Yang Sudah', 'Jalan Bareng TAPP', 92, 130) +
  ccard(150, B['ncs'], U(A/'brands'/'ncs.png'), 'NCS', 'NCS – NONAME COMBAT SPORTS', 'SPORTS', True, '-196px -16px/720px 360px') +
  ccard(700, B['par'], U(P/'paradium-mark.png'), 'Paradium', 'PARADIUM LAUNCH', 'BRAND') +
  ccard(1250, B['hal'], U(P/'halte-ink.png'), 'Halte Kopi', 'HALTE KOPI CHRISTMAS PROMO', 'LIFESTYLE')))

# 10b · Case study: NCS (real numbers from the TAPP dashboard, no money) ------------------------
NCS = dict(date='2 Januari 2027', days=4, qv='139.932', ht_videos='36', ht_views='159.844', cpm='Rp3.000', ecpm='Rp2.484', save='17%',
           daily=[('31 Des', 27676), ('1 Jan', 80160), ('2 Jan*', 19115)],
           plat=[('TikTok', TT, 46, 136490), ('YouTube', YT, 15, 3039), ('Instagram', IG, 15, 403)])
def stat(v, l, hi=False):
    return (f'<div class="card{" hi" if hi else ""}" style="padding:28px 30px"><div style="font:600 58px/1 IT;letter-spacing:-.04em">{v}</div>'
            f'<div style="font:500 18px G;color:rgba(255,255,255,.55);margin-top:12px">{l}</div></div>')
def bar(d, v, mx):
    return (f'<div style="flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%">'
            f'<div style="font:600 16px G;color:#A4CCF8;margin-bottom:8px">{v/1000:.0f} rb</div>'
            f'<div style="width:100%;height:{max(4, v/mx*140):.0f}px;border-radius:10px 10px 4px 4px;background:linear-gradient(180deg,#6AAEFF,#0C65C4)"></div>'
            f'<div style="font:500 15px G;color:rgba(255,255,255,.45);margin-top:10px">{d}</div></div>')
def prow(k, n, ic, c, v):
    line = 'border-top:1px solid rgba(255,255,255,.07);' if k else ''
    return (f'<div style="display:flex;align-items:center;gap:14px;padding:16px 0;{line}">'
            f'<span style="width:22px;height:22px;display:block;color:#fff">{ic}</span>'
            f'<span style="flex:1;font:600 19px G">{n}<span style="font:400 15px G;color:rgba(255,255,255,.45)"> · {c} clip</span></span>'
            f'<span style="font:600 19px G;color:#A4CCF8">{format(v, ",").replace(",", ".")}</span></div>')
_mx = max(v for _, v in NCS['daily'])
_pico = ''.join(f'<span style="width:38px;height:38px;border-radius:11px;background:rgba(0,0,0,.55);border:1px solid rgba(255,255,255,.15);display:flex;align-items:center;justify-content:center;color:#fff"><span style="width:20px;height:20px;display:block">{i}</span></span>' for i in (TT, IG, YT))
S.append(frame(0, f'''
<div class="z" style="position:absolute;left:120px;top:190px;width:700px">
  <div class="k">Studi Kasus</div>
  <h1 style="font-size:92px;margin-top:18px">NCS × TAPP<br><span>{NCS['days']} Hari Pertama</span></h1>
  <p class="lead" style="margin-top:28px;width:660px">Campaign clipping untuk Noname Combat Sports. Creator memotong momen pertarungan jadi clip pendek dan mempostingnya dari akun sendiri dengan hashtag #NCSxTAPP.</p>
  <div class="card" style="margin-top:40px;height:250px;overflow:hidden;background:url({U(P/'ncs-logo.png')}) 50% 28%/auto 150px no-repeat,#000 url({U(P/'ncs-bg.jpg')}) center/cover">
    <div style="position:absolute;inset:0;background:linear-gradient(180deg,transparent 40%,rgba(0,0,0,.85))"></div>
    <div style="position:absolute;left:26px;bottom:22px;display:flex;align-items:center;gap:14px;font:600 22px G">
      <span style="width:52px;height:52px;border-radius:14px;background:#000 url({U(A/'brands'/'ncs.png')}) center/cover;border:1px solid rgba(255,255,255,.2)"></span>NCS – Noname Combat Sports</div>
    <div style="position:absolute;right:22px;top:22px;display:flex;gap:10px">{_pico}</div>
  </div>
</div>
<div class="z" style="position:absolute;left:900px;right:120px;top:190px">
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:20px">
    {stat(NCS['qv'], 'Qualified views')}{stat(NCS['ht_views'], 'Views #NCSxTAPP di TikTok · ' + NCS['ht_videos'] + ' video')}
    <div class="card hi" style="grid-column:1/3;padding:28px 30px;display:flex;align-items:center;justify-content:space-between">
      <div><div style="font:600 58px/1 IT;letter-spacing:-.04em">{NCS['ecpm']} <span style="font:500 30px G;color:rgba(255,255,255,.45);letter-spacing:0">dari {NCS['cpm']}</span></div>
        <div style="font:500 18px G;color:rgba(255,255,255,.55);margin-top:12px">Effective CPM · biaya per 1.000 views: hashtag di TikTok + clip Instagram & YouTube</div></div>
      <span class="chip" style="font:600 22px G;color:#A4CCF8;border-color:rgba(84,160,241,.5);padding:12px 22px;white-space:nowrap;flex:none;margin-left:24px">{NCS['save']} lebih hemat</span></div>
  </div>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:20px">
    <div class="card" style="padding:26px 30px">
      <div style="font:500 17px G;color:rgba(255,255,255,.55)">Qualified views per hari</div>
      <div style="display:flex;align-items:flex-end;gap:22px;height:190px;margin-top:18px">{''.join(bar(d, v, _mx) for d, v in NCS['daily'])}</div></div>
    <div class="card" style="padding:26px 30px">
      <div style="font:500 17px G;color:rgba(255,255,255,.55)">Per platform</div>
      {''.join(prow(k, *x) for k, x in enumerate(NCS['plat']))}
    </div>
  </div>
</div>
<div style="position:absolute;right:120px;bottom:34px;font:400 15px G;color:rgba(255,255,255,.35);z-index:4">Data dashboard TAPP per {NCS['date']} · campaign masih berjalan · *hari berjalan</div>''',
  BG(21, (78, 40, 1400, 'rgba(20,100,240,.38)'), (0, 110, 1200, 'rgba(10,50,130,.3)'))))

# · Pilot offer --------------------------------------------------------------------------------
pil = [('Budget Kecil Dulu', 'Mulai dengan budget yang nyaman. Tetap hanya membayar views yang lolos.'),
       ('Satu Materi, Satu Tujuan', 'Fokus ke satu produk atau promo supaya hasilnya mudah dibaca.'),
       ('Ukur Biaya Per View', 'Bandingkan biaya per qualified view dengan channel yang sudah kamu pakai.'),
       ('Lanjut Kalau Cocok', 'Hasil bagus? Naikkan budget. Tidak cocok? Sisa budget kembali.')]
def pil_card(i, t, b):
    hi = ' hi' if i == 3 else ''
    return (f'<div class="card{hi}" style="padding:30px 34px;display:flex;gap:26px;align-items:center">'
            f'<span style="font:700 54px/1 IT;letter-spacing:-.04em;color:transparent;-webkit-text-stroke:1.5px rgba(84,160,241,.7);width:80px;flex:none">0{i+1}</span>'
            f'<div><div class="ct" style="font-size:29px">{t}</div><p class="cb" style="font-size:19px;margin-top:6px">{b}</p></div></div>')
S.append(frame(0, f'''
<div class="z" style="position:absolute;left:120px;top:200px;width:820px">
  <div class="k">Mulai Tanpa Risiko Besar</div>
  <h1 style="font-size:100px;margin-top:18px">Coba Dulu Lewat<br><span>Campaign Pilot</span></h1>
  <p class="lead" style="margin-top:30px;width:740px">Belum yakin? Jalankan satu campaign kecil, lihat angkanya sendiri di dashboard, baru putuskan langkah berikutnya.</p>
  <div style="margin-top:44px"><span class="pill">Ajukan Campaign Pilot &rarr;</span></div>
</div>
<div class="z" style="position:absolute;left:1040px;right:120px;top:190px;display:flex;flex-direction:column;gap:22px">
 {''.join(pil_card(i, *x) for i, x in enumerate(pil))}
</div>''', BG(13, (75, 50, 1400, 'rgba(20,100,240,.38)'), (0, 120, 1200, 'rgba(10,50,130,.3)'))))

# · Next steps ---------------------------------------------------------------------------------
tl = [('Hari 1', 'Meeting', 'Tujuan, audiens, platform, dan tarif.'),
      ('Hari 2–3', 'Brief & Budget', 'Materi, aturan konten, dan budget disepakati.'),
      ('Hari 3–5', 'Campaign Live', 'Creator mulai mengambil campaign dan posting.'),
      ('Setiap Hari', 'Laporan', 'Dashboard realtime dan email harian.'),
      ('Akhir', 'Evaluasi', 'Laporan akhir, sisa budget dikembalikan.')]
trust = ['Brief & tarif disepakati sebelum live', 'Budget dikunci, tidak bisa terlewati', 'Satu account manager khusus', 'Views disaring sebelum dibayar']
def tl_step(i, d, t, b):
    num = f'<span style="font:700 34px IT;color:#fff">{i+1}</span>'
    node = btile(90, 26, num) if i < 3 else (f'<div style="width:90px;height:90px;border-radius:26px;background:#0E1017;border:1px solid rgba(84,160,241,.45);'
                                             f'display:flex;align-items:center;justify-content:center;font:700 34px IT;color:#75B2F4">{i+1}</div>')
    return (f'<div><div style="width:90px;height:90px">{node}</div><div style="font:600 18px G;color:#75B2F4;margin-top:28px">{d}</div>'
            f'<div class="ct" style="font-size:30px;margin-top:8px">{t}</div><p class="cb" style="font-size:19px">{b}</p></div>')
S.append(frame(0, headc('Langkah Berikutnya', 'Dari Meeting Sampai Live', 'Dalam Hitungan Hari', 92, 120) + f'''
<div class="z" style="position:absolute;left:150px;right:150px;top:440px">
  <div style="position:absolute;left:60px;right:60px;top:44px;height:3px;background:linear-gradient(90deg,#54A0F1,rgba(84,160,241,.15))"></div>
  <div style="display:grid;grid-template-columns:repeat(5,1fr);gap:22px;position:relative">{''.join(tl_step(i, *x) for i, x in enumerate(tl))}</div>
</div>
<div class="z" style="position:absolute;left:150px;right:150px;bottom:78px;display:flex;gap:18px;justify-content:center;flex-wrap:wrap">
 {''.join(f'<span class="chip" style="font-size:19px;padding:14px 22px;gap:10px;color:rgba(255,255,255,.85)"><span style="width:20px;height:20px;display:block;color:#34D07A">{I["check"]}</span>{t}</span>' for t in trust)}
</div>
<div style="position:absolute;right:96px;bottom:30px;font:italic 400 15px G;color:rgba(255,255,255,.3);z-index:4">Perkiraan waktu, tergantung kesiapan materi</div>'''))

# 11 · CTA -------------------------------------------------------------------------------------
S.append(frame(11, f'''
<div style="position:absolute;left:870px;top:110px;z-index:4">{btile(180, 52)}</div>
<div class="z c" style="position:absolute;left:0;right:0;top:350px">
  <h1 style="font-size:128px">Mulai Campaign<br><span>Pertamamu</span></h1>
  <p class="lead" style="margin:30px auto 0;width:980px;font-size:26px">Jadwalkan meeting 30–60 menit bersama tim TAPP. Kita petakan tujuan, platform, dan tarif yang pas untuk brand-mu.</p>
  <div style="margin-top:44px"><span class="pill">Jadwalkan Meeting &rarr;</span></div>
</div>
<div class="z" style="position:absolute;left:0;right:0;bottom:64px;display:flex;justify-content:center;gap:24px">
 {''.join(f"""<div class="card" style="width:420px;padding:26px 30px;display:flex;align-items:center;gap:20px">
   <span style="width:52px;height:52px;border-radius:15px;background:{bg};display:flex;align-items:center;justify-content:center;flex:none"><span style="width:28px;height:28px;display:block;color:#fff">{ic}</span></span>
   <div><div style="font:500 15px G;color:rgba(255,255,255,.5)">{l}</div><div style="font:600 21px G;margin-top:4px">{t}</div></div></div>"""
   for ic, bg, l, t in [(I['chat'], '#25D366', 'WhatsApp', '+62 823-2916-0953'), (I['globe'], 'linear-gradient(160deg,#3F8EF5,#0B48A8)', 'Website', 'tappcreators.com'), (IG, 'linear-gradient(135deg,#F58529,#DD2A7B 50%,#8134AF)', 'Instagram', '@tappcreators')])}
</div>''', BG(11, (50, 30, 1600, 'rgba(20,100,240,.45)'), (50, 125, 1700, 'rgba(10,60,160,.45)')), top=False))

DECK = [  # (title for alt text, speaker note), same order as S
 ('Clip organik, bayar yang terbukti', 'Buka dengan satu kalimat: TAPP menyebarkan materi brand lewat creator terverifikasi, dan brand hanya membayar views yang lolos verifikasi.'),
 ('Perhatian audiens makin mahal', 'Tiga masalah yang paling sering kita dengar dari brand. Tanyakan mana yang paling mereka rasakan.'),
 ('Satu materi, jadi banyak clip', 'Konten dipublikasikan dari akun creator, jadi tersebar lewat algoritma, bukan slot iklan.'),
 ('Kenapa bukan iklan atau endorse biasa', 'Jangan menjelekkan channel lain. Posisikan TAPP sebagai pelengkap: distribusi organik yang dibayar sesuai hasil.'),
 ('Dari meeting pertama sampai laporan pertama', 'Empat langkah. Brand hanya terlibat di meeting dan brief; sisanya TAPP yang jalankan.'),
 ('Bayar hanya views yang lolos verifikasi', 'Pembeda utama TAPP. Views yang tidak lolos tidak memotong budget. Views mentah tetap terlihat sebagai pembanding.'),
 ('Budget aman dari awal sampai selesai', 'Jawab kekhawatiran soal budget sebelum ditanya: terkunci, tersebar, tarif all-in, sisa kembali.'),
 ('Model biaya: bayar sesuai hasil', 'Jelaskan strukturnya; angka dibahas sesuai brief. Siapkan tarif per platform kalau ditanya langsung.'),
 ('Pantau setiap view, setiap creator', 'Angka di dashboard ini ilustrasi. Brand mendapat akses dashboard sendiri sejak campaign live.'),
 ('Tidak perlu menagih update', 'Brand tidak perlu minta update; semuanya otomatis. Isi email di layar adalah ilustrasi.'),
 ('Campaign yang butuh banyak mata, cepat', 'Pilih satu-dua contoh yang paling dekat dengan brand yang diajak bicara.'),
 ('Brand yang sudah jalan bareng TAPP', 'Sebut campaign yang sedang atau sudah berjalan. Jangan sebut angka budget brand lain.'),
 ('Studi kasus: NCS × TAPP', 'Angka asli dari dashboard TAPP, bukan ilustrasi. Tekankan: 4 hari, 140 ribu qualified views, dan effective CPM Rp2.484 dari tarif Rp3.000 karena views organik di hashtag ikut terhitung. Jangan sebut budget NCS.'),
 ('Coba dulu lewat campaign pilot', 'Turunkan hambatan: tawarkan pilot kecil. Sepakati di meeting metrik keberhasilannya, misalnya biaya per qualified view.'),
 ('Dari meeting sampai live dalam hitungan hari', 'Waktu di slide ini perkiraan. Sesuaikan dengan kesiapan materi brand.'),
 ('Mulai campaign pertamamu', 'Tutup dengan ajakan menjadwalkan meeting atau pilot. Link meeting dan WhatsApp bisa diklik.'),
]

async def render(out):
    from playwright.async_api import async_playwright
    (out / 'slides').mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        exe = '/opt/pw-browsers/chromium'
        b = await p.chromium.launch(executable_path=exe if pathlib.Path(exe).exists() else None)
        pg = await b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=2)
        for i, html in enumerate(S, 1):
            f = out / 'slides' / f'{i:02d}.html'; f.write_text(html.replace('@@TOTAL@@', str(len(S))))
            await pg.goto(f.as_uri()); await pg.wait_for_timeout(400)
            await pg.screenshot(path=str(out / 'slides' / f'{i:02d}.png'))
        await b.close()

def pack(out):
    from pptx import Presentation
    from pptx.util import Emu
    from PIL import Image
    prs = Presentation(); prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)
    blank = prs.slide_layouts[6]
    links = {len(S): [((0.40, 0.70, 0.20, 0.085), 'https://tappcreators.com/meeting.html')]}
    for i in range(1, len(S) + 1):
        png = out / 'slides' / f'{i:02d}.png'; jpg = out / 'slides' / f'{i:02d}.jpg'
        Image.open(png).convert('RGB').save(jpg, quality=92)
        s = prs.slides.add_slide(blank)
        pic = s.shapes.add_picture(str(jpg), 0, 0, prs.slide_width, prs.slide_height)
        pic.name = DECK[i - 1][0]
        pic._element.nvPicPr.cNvPr.set('descr', DECK[i - 1][0])
        s.notes_slide.notes_text_frame.text = DECK[i - 1][1]
        for (x, y, w, h), url in links.get(i, []):
            r = s.shapes.add_shape(1, int(prs.slide_width * x), int(prs.slide_height * y), int(prs.slide_width * w), int(prs.slide_height * h))
            r.fill.background(); r.line.fill.background(); r.click_action.hyperlink.address = url; r.name = 'Link'
    prs.core_properties.title = 'TAPP Creators — Brand Deck'
    prs.save(out / 'TAPP-Brand-Deck.pptx')

if __name__ == '__main__':
    assert len(S) == len(DECK), (len(S), len(DECK))
    out = pathlib.Path(ARGS.out).resolve()
    asyncio.run(render(out)); pack(out); print('wrote', out / 'TAPP-Brand-Deck.pptx')
