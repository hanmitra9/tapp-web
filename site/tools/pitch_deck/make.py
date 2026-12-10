"""TAPP brand pitch deck: premium slides designed in HTML, rendered 1920x1080 @2x, packed into a PPTX.

Same visual language as the IG feed banners and the site: near-black canvas, blue glow, Inter Tight display,
glass/3D tiles. Never any money amounts.

  python3 site/tools/pitch_deck/make.py <out_dir>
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

CSS = f'''
@font-face{{font-family:IT;src:url('{U(A/"fonts/InterTight-Variable.woff2")}')}}
@font-face{{font-family:G;src:url('{U(A/"fonts/Geist-Variable.woff2")}')}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1920px;height:1080px}}
body{{background:#050507;color:#fff;font-family:G;overflow:hidden;position:relative;-webkit-font-smoothing:antialiased}}
.bg{{position:absolute;inset:0;z-index:0;pointer-events:none}}
.grain{{position:absolute;inset:0;z-index:50;pointer-events:none;opacity:.07;mix-blend-mode:overlay;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='100%25' height='100%25' filter='url(%23n)'/></svg>")}}
.z{{position:relative;z-index:2}}
.top{{position:absolute;left:96px;right:96px;top:64px;display:flex;align-items:center;justify-content:space-between;z-index:5}}
.brand{{display:flex;align-items:center;gap:14px;font:700 15px IT;letter-spacing:.32em;color:rgba(255,255,255,.9)}}
.mk{{height:30px;width:auto;display:block}}
.pg{{font:500 15px G;letter-spacing:.2em;color:rgba(255,255,255,.38)}}
.pg b{{color:#fff;font-weight:600}}
.k{{font:600 16px G;letter-spacing:.28em;text-transform:uppercase;color:#7CB8FF;display:flex;align-items:center;gap:12px}}
.k::before{{content:'';width:8px;height:8px;border-radius:50%;background:#3C8DFF;box-shadow:0 0 14px 3px rgba(60,141,255,.7)}}
h1,.h{{font-family:IT;font-weight:800;letter-spacing:-.045em;line-height:.95}}
h1{{font-size:92px}}
.mut{{color:rgba(235,238,248,.62)}}
.blue{{background:linear-gradient(180deg,#A9D1FF,#3C8DFF 70%,#1F6FE5);-webkit-background-clip:text;background-clip:text;color:transparent}}
.lead{{font:400 26px/1.45 G;color:rgba(235,238,248,.66);letter-spacing:-.005em}}
.glass{{background:linear-gradient(160deg,rgba(255,255,255,.075),rgba(255,255,255,.02) 45%,rgba(255,255,255,.035));border:1px solid rgba(255,255,255,.09);
  border-radius:28px;box-shadow:0 40px 80px -30px rgba(0,0,0,.9),inset 0 1px 0 rgba(255,255,255,.08);backdrop-filter:blur(20px)}}
.tile{{border-radius:28%;display:flex;align-items:center;justify-content:center;position:relative;
  background:linear-gradient(150deg,rgba(255,255,255,.22),rgba(255,255,255,.06) 50%,rgba(255,255,255,.1));border:1px solid rgba(255,255,255,.22);
  box-shadow:0 40px 70px -20px rgba(0,0,0,.9),0 0 120px -10px rgba(40,120,255,.7),inset 0 2px 0 rgba(255,255,255,.35)}}
.tile::before{{content:'';position:absolute;inset:0;border-radius:inherit;background:linear-gradient(160deg,rgba(255,255,255,.35),rgba(255,255,255,0) 40%)}}
.tile svg,.tile img{{position:relative}}
.ic{{width:64px;height:64px;border-radius:20px;display:flex;align-items:center;justify-content:center;color:#CFE4FF;
  background:linear-gradient(150deg,rgba(60,141,255,.35),rgba(20,70,160,.18));border:1px solid rgba(120,180,255,.28);box-shadow:0 0 40px -8px rgba(60,141,255,.6),inset 0 1px 0 rgba(255,255,255,.2)}}
.ic svg{{width:30px;height:30px}}
.out{{color:transparent;-webkit-text-stroke:1.5px rgba(255,255,255,.14)}}
'''

def glow(*g):  # (x%, y%, size px, rgba)
    return '<div class="bg" style="background:' + ','.join(f'radial-gradient({s}px {s}px at {x}% {y}%,{c},transparent 70%)' for x, y, s, c in g) + '"></div>'
STD = glow((96, -8, 1500, 'rgba(18,96,220,.42)'), (-6, 112, 1100, 'rgba(14,60,150,.28)'))

def frame(n, body, bg=STD, top=True):
    head = f'<div class="top"><div class="brand">{MARK}TAPP CREATORS</div><div class="pg"><b>{n:02d}</b> / 11</div></div>' if top else ''
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{bg}{head}{body}<div class="grain"></div></body></html>'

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

B = {k: U(A / 'banners' / f) for k, f in [('mega', 'tapp-mega-v4.jpg'), ('par', 'paradium-v3.jpg'), ('hal', 'halte-kopi-v3.jpg'), ('mega2', 'tapp-mega-v3.jpg'), ('par2', 'paradium-v2.jpg'), ('hal2', 'halte-kopi-v2.jpg')]}
PH = {'hal': U(P / 'halte-bg.jpg'), 'par': U(P / 'paradium-bg.jpg')}

S = []
# 1 · Cover ------------------------------------------------------------------------------------
S.append(frame(1, f'''
<div class="z" style="position:absolute;left:96px;top:300px;width:900px">
  <div class="k">Brand Deck 2026</div>
  <h1 style="font-size:132px;margin-top:34px">Clip organik.<br><span class="blue">Bayar yang<br>terbukti.</span></h1>
  <p class="lead" style="margin-top:44px;width:700px">Ratusan creator mengubah materi brand-mu jadi clip di TikTok, Instagram, dan YouTube. Kamu hanya membayar views yang lolos verifikasi.</p>
</div>
<div style="position:absolute;left:1000px;top:120px;width:860px;height:900px;z-index:1">
  {phone(B['par'], 'ig', 'dewi.klip', '214K', -10, 20, 210, 1.0, 1)}
  {phone(B['mega'], 'tt', 'rani.clips', '1,2M', 3, 290, 110, 1.12, 3)}
  {phone(B['hal'], 'yt', 'finclips.id', '386K', 14, 580, 230, 1.0, 2)}
</div>
<div style="position:absolute;left:96px;bottom:70px;font:500 18px G;color:rgba(255,255,255,.5);letter-spacing:.06em;z-index:3">tappcreators.com</div>
''', glow((78, 40, 1300, 'rgba(25,110,255,.5)'), (100, -10, 900, 'rgba(90,160,255,.25)'), (0, 110, 900, 'rgba(14,60,150,.3)'))))

# 2 · Problem ----------------------------------------------------------------------------------
probs = [('01', 'Iklan dilewati', 'Audiens menggeser iklan dalam hitungan detik, sementara biaya per hasil terus naik.'),
         ('02', 'Reach akun brand terbatas', 'Konten dari akun brand sendiri jarang menjangkau orang di luar followers.'),
         ('03', 'Bayar di depan, hasil belakangan', 'Fee influencer dibayar sebelum ada hasil, tanpa jaminan berapa views yang didapat.')]
S.append(frame(2, f'''
<div class="z" style="position:absolute;left:96px;top:200px">
  <div class="k">Masalahnya</div>
  <h1 style="margin-top:30px;font-size:104px">Perhatian audiens<br><span class="mut">makin mahal.</span></h1>
</div>
<div class="z" style="position:absolute;left:96px;right:96px;top:600px;display:grid;grid-template-columns:repeat(3,1fr);gap:64px">
  {''.join(f"""<div style="border-top:1px solid rgba(255,255,255,.14);padding-top:34px">
     <div class="h out" style="font-size:96px;line-height:.8">{n}</div>
     <div class="h" style="font-size:38px;margin-top:26px;letter-spacing:-.03em;line-height:1.05">{t}</div>
     <p class="lead" style="font-size:22px;margin-top:16px">{b}</p></div>""" for n, t, b in probs)}
</div>'''))

# 3 · Solution ---------------------------------------------------------------------------------
S.append(frame(3, f'''
<div class="z" style="position:absolute;left:96px;top:220px;width:760px">
  <div class="k">Solusinya</div>
  <h1 style="margin-top:30px;font-size:104px">Satu materi.<br><span class="blue">Ratusan clip.</span></h1>
  <p class="lead" style="margin-top:36px">Jaringan clipper terverifikasi memotong, mengedit, dan memposting materimu dari akun mereka sendiri. Algoritma yang menyebarkannya.</p>
  <div style="margin-top:46px;display:flex;flex-direction:column;gap:22px">
   {''.join(f'<div style="display:flex;gap:18px;align-items:center;font:500 24px G"><span style="width:34px;height:34px;border-radius:50%;background:rgba(52,208,122,.16);border:1px solid rgba(52,208,122,.5);color:#5BE39A;display:flex;align-items:center;justify-content:center"><span style="width:18px;height:18px;display:block">{I["check"]}</span></span>{t}</div>' for t in ['Terasa seperti konten, bukan iklan', 'Tersebar lewat algoritma, bukan slot iklan', 'Dibayar per 1.000 qualified views'])}
  </div>
</div>
<svg style="position:absolute;left:0;top:0;z-index:1" width="1920" height="1080"><g fill="none" stroke="rgba(110,170,255,.45)" stroke-width="2" stroke-dasharray="4 10">
  <path d="M1280 560 C1380 560 1400 300 1520 300"/><path d="M1280 560 C1400 560 1420 560 1520 560"/><path d="M1280 560 C1380 560 1400 820 1520 820"/></g></svg>
<div class="tile" style="position:absolute;left:1060px;top:450px;width:220px;height:220px;z-index:3;border-radius:60px">
  <div style="width:110px">{MARK.replace('class="mk"', 'style="width:110px;height:auto"')}</div></div>
<div style="position:absolute;left:1066px;top:700px;width:210px;text-align:center;font:600 20px G;color:rgba(255,255,255,.7);z-index:3">Materi brand</div>
{''.join(f"""<div class="glass" style="position:absolute;left:1520px;top:{y-80}px;width:300px;height:160px;z-index:3;display:flex;align-items:center;gap:22px;padding:0 30px">
  <div style="width:66px;height:66px;border-radius:20px;background:{bg};display:flex;align-items:center;justify-content:center;flex:none"><span style="width:34px;height:34px;color:#fff;display:block">{ico}</span></div>
  <div><div class="h" style="font-size:30px;letter-spacing:-.02em">{n}</div><div style="font:500 18px G;color:rgba(255,255,255,.5);margin-top:6px">Clip oleh creator</div></div></div>"""
  for y, n, ico, bg, c in [(300, 'TikTok', TT, '#000;border:1px solid rgba(255,255,255,.2)', '120+'), (560, 'Instagram', IG, 'linear-gradient(135deg,#F58529,#DD2A7B 50%,#8134AF)', '80+'), (820, 'YouTube', YT, '#E62117', '60+')])}
''', glow((70, 52, 1200, 'rgba(25,110,255,.38)'), (-5, 110, 900, 'rgba(14,60,150,.25)'))))

# 4 · How it works -----------------------------------------------------------------------------
steps = [('Meeting', 'Kita petakan tujuan, audiens, platform, dan tarif per 1.000 views.'),
         ('Brief & budget', 'Aturan konten dan materi disepakati. Budget dikunci saat campaign disetujui.'),
         ('Creator posting', 'Creator yang cocok mengolah materimu dan posting dari akun masing-masing.'),
         ('Report', 'Pantau qualified views, biaya per view, dan performa tiap creator.')]
S.append(frame(4, f'''
<div class="z" style="position:absolute;left:96px;top:200px">
  <div class="k">Cara kerja</div>
  <h1 style="margin-top:30px;font-size:96px">Dari meeting pertama<br><span class="mut">sampai laporan pertama.</span></h1>
</div>
<div class="z" style="position:absolute;left:96px;right:96px;top:560px;display:grid;grid-template-columns:repeat(4,1fr);gap:28px">
 {''.join(f"""<div class="glass" style="padding:40px 36px 44px;height:380px;position:relative;overflow:hidden{';background:linear-gradient(160deg,rgba(60,141,255,.35),rgba(20,80,200,.12));border-color:rgba(120,180,255,.35)' if i == 3 else ''}">
   <div class="h" style="font-size:150px;line-height:.75;position:absolute;right:22px;top:26px;color:transparent;-webkit-text-stroke:1.5px rgba(255,255,255,{.28 if i == 3 else .12})">{i+1}</div>
   <div style="font:600 16px G;letter-spacing:.24em;color:#7CB8FF">LANGKAH {i+1}</div>
   <div class="h" style="font-size:42px;margin-top:130px;letter-spacing:-.03em">{t}</div>
   <p class="lead" style="font-size:21px;margin-top:14px">{b}</p></div>""" for i, (t, b) in enumerate(steps))}
</div>
<div class="z" style="position:absolute;left:96px;bottom:60px;font:italic 400 22px G;color:#8FC2FF">Kamu tentukan arah, tarif, dan budget. Kami urus creator, verifikasi views, dan pembayarannya.</div>'''))

# 5 · Qualified views --------------------------------------------------------------------------
bars = [('Views mentah', 'Semua views dari clip yang disubmit', 100, 'rgba(255,255,255,.10)', 'rgba(255,255,255,.75)'),
        ('Saringan otomatis', 'Bot, lonjakan janggal, engagement tidak wajar ditahan', 86, 'rgba(60,141,255,.22)', '#BFDcff'),
        ('Review tim TAPP', 'Akun benar, konten sesuai brief', 78, 'rgba(60,141,255,.38)', '#DCEBFF'),
        ('Qualified views', 'Hanya ini yang kamu bayar', 72, 'linear-gradient(90deg,#1F6FE5,#4F9CFF)', '#fff')]
S.append(frame(5, f'''
<div class="z" style="position:absolute;left:96px;top:200px;width:1700px">
  <div class="k">Qualified views</div>
  <h1 style="margin-top:30px;font-size:96px">Kamu hanya membayar<br><span class="blue">views yang lolos verifikasi.</span></h1>
</div>
<div class="z" style="position:absolute;left:96px;right:96px;top:540px;display:flex;flex-direction:column;gap:18px">
 {''.join(f"""<div style="display:flex;align-items:center;gap:40px">
   <div style="width:{w}%;height:92px;border-radius:22px;background:{bg};border:1px solid rgba(255,255,255,{.25 if i == 3 else .08});display:flex;align-items:center;padding:0 34px;gap:22px;
     {'box-shadow:0 0 80px -10px rgba(60,141,255,.75),inset 0 1px 0 rgba(255,255,255,.3);' if i == 3 else ''}">
     <span class="h" style="font-size:34px;color:{tc};letter-spacing:-.025em;white-space:nowrap">{t}</span>
     <span style="font:400 20px G;color:{'rgba(255,255,255,.85)' if i == 3 else 'rgba(255,255,255,.5)'};white-space:nowrap">{b}</span></div></div>""" for i, (t, b, w, bg, tc) in enumerate(bars))}
</div>
<div class="z" style="position:absolute;left:96px;bottom:60px;font:400 22px G;color:rgba(255,255,255,.55)">Views mentah tetap tampil di laporan sebagai pembanding, jadi kamu bisa melihat persis berapa yang tersaring.</div>'''))

# 6 · Budget control ---------------------------------------------------------------------------
pts = [('lock', 'Budget terkunci', 'Pengeluaran tidak pernah melewati budget yang disepakati. Saat habis, campaign berhenti otomatis.'),
       ('layers', 'Batas per clip', 'Setiap clip punya batas views yang dibayar, jadi budget tersebar ke banyak creator.'),
       ('tag', 'Tarif all-in', 'Tarif per 1.000 views disepakati di awal, sudah termasuk creator, verifikasi, dan anti-bot.'),
       ('back', 'Sisa budget kembali', 'Budget yang tidak terpakai saat campaign selesai dikembalikan ke brand.')]
S.append(frame(6, f'''
<div class="tile" style="position:absolute;left:250px;top:330px;width:420px;height:420px;border-radius:110px;z-index:2;transform:rotate(-8deg)">
  <span style="width:190px;height:190px;color:#fff;display:block;filter:drop-shadow(0 10px 20px rgba(0,0,0,.4))">{fi('<rect x="4" y="11" width="16" height="10" rx="2.5"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/><circle cx="12" cy="16" r="1.3" fill="currentColor"/>', 1.6)}</span></div>
<div class="z" style="position:absolute;left:900px;top:190px;width:920px">
  <div class="k">Kontrol budget</div>
  <h1 style="margin-top:30px;font-size:80px">Budget aman, dari hari<br>pertama <span class="mut">sampai selesai.</span></h1>
  <div style="margin-top:56px;display:grid;grid-template-columns:1fr 1fr;gap:44px 56px">
   {''.join(f"""<div><div class="ic">{I[k]}</div><div class="h" style="font-size:32px;margin-top:22px;letter-spacing:-.025em">{t}</div>
     <p class="lead" style="font-size:20px;margin-top:10px">{b}</p></div>""" for k, t, b in pts)}
  </div>
</div>''', glow((24, 50, 1100, 'rgba(25,110,255,.45)'), (100, -10, 900, 'rgba(18,96,220,.25)'))))

# 7 · Dashboard --------------------------------------------------------------------------------
vals = [42, 61, 76, 69, 88, 102, 94, 118, 126, 121, 140, 152]
q = [int(v * .84) for v in vals]
def area(vs, top, h, w):
    mx = 160; pts_ = [(i * w / (len(vs) - 1), top + h - v / mx * h) for i, v in enumerate(vs)]
    d = 'M' + ' L'.join(f'{x:.0f} {y:.0f}' for x, y in pts_)
    return d, d + f' L{w:.0f} {top+h} L0 {top+h} Z'
d1, a1 = area(vals, 0, 260, 900); d2, a2 = area(q, 0, 260, 900)
kpi = lambda l, v, c, s='': f'<div style="flex:1;padding:22px 24px;border-radius:18px;background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.07)"><div style="font:500 15px G;color:rgba(255,255,255,.5)">{l}</div><div class="h" style="font-size:40px;margin-top:8px;color:{c};letter-spacing:-.03em">{v}<span style="font:500 16px G;color:#5BE39A;margin-left:10px;letter-spacing:0">{s}</span></div></div>'
creators = [('rani.clips', 'TikTok', '1,2 jt', 100), ('dewi.klip', 'Instagram', '860 rb', 72), ('bagas.edit', 'TikTok', '640 rb', 54), ('finclips.id', 'YouTube', '410 rb', 35)]
S.append(frame(7, f'''
<div class="z" style="position:absolute;left:96px;top:200px;width:560px">
  <div class="k">Dashboard brand</div>
  <h1 style="margin-top:30px;font-size:80px">Pantau setiap view, <span class="mut">setiap creator.</span></h1>
  <div style="margin-top:46px;display:flex;flex-direction:column;gap:26px">
   {''.join(f'<div><div class="h" style="font-size:26px;letter-spacing:-.02em">{t}</div><div style="font:400 19px G;color:rgba(255,255,255,.55);margin-top:6px">{b}</div></div>' for t, b in [('Views mentah vs qualified', 'Lihat berapa yang tersaring, setiap hari.'), ('Performa tiap creator', 'Clip terbaik dan kontribusi masing-masing.'), ('Jangkauan hashtag', 'Total views hashtag campaign di TikTok.'), ('Prediksi budget', 'Perkiraan kapan budget habis dari kecepatan views.')])}
  </div>
</div>
<div class="glass" style="position:absolute;left:740px;top:170px;width:1090px;height:800px;z-index:3;padding:40px 44px;transform:perspective(2400px) rotateY(-7deg) rotateX(2deg);transform-origin:left center;
  background:linear-gradient(160deg,rgba(22,26,38,.92),rgba(10,12,18,.96));box-shadow:0 80px 140px -40px rgba(0,0,0,1),0 0 140px -40px rgba(40,120,255,.6),inset 0 1px 0 rgba(255,255,255,.08)">
  <div style="display:flex;align-items:center;justify-content:space-between">
    <div><div style="font:500 15px G;color:rgba(255,255,255,.45)">Campaign</div><div class="h" style="font-size:34px;letter-spacing:-.025em;margin-top:4px">Product Launch</div></div>
    <div style="display:flex;align-items:center;gap:10px;padding:10px 18px;border-radius:99px;background:rgba(52,208,122,.12);border:1px solid rgba(52,208,122,.4);font:600 16px G;color:#5BE39A">
      <span style="width:9px;height:9px;border-radius:50%;background:#5BE39A;box-shadow:0 0 10px #5BE39A"></span>Live</div>
  </div>
  <div style="display:flex;gap:16px;margin-top:30px">{kpi('Qualified views', '4,0 jt', '#fff', '+12%')}{kpi('Views mentah', '4,8 jt', 'rgba(255,255,255,.75)')}{kpi('Clip', '186', '#9FCBFF')}{kpi('Creator', '64', '#9FCBFF')}</div>
  <div style="display:flex;gap:28px;margin-top:30px">
    <div style="flex:1.55">
      <div style="display:flex;gap:22px;font:500 15px G;color:rgba(255,255,255,.55)"><span><i style="display:inline-block;width:10px;height:10px;border-radius:3px;background:rgba(255,255,255,.3);margin-right:8px"></i>Views mentah</span><span><i style="display:inline-block;width:10px;height:10px;border-radius:3px;background:#4F9CFF;margin-right:8px"></i>Qualified views</span></div>
      <svg viewBox="0 -10 900 290" style="width:100%;height:330px;margin-top:14px;overflow:visible">
        <defs><linearGradient id="ga" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3C8DFF" stop-opacity=".55"/><stop offset="1" stop-color="#3C8DFF" stop-opacity="0"/></linearGradient></defs>
        {''.join(f'<line x1="0" x2="900" y1="{y}" y2="{y}" stroke="rgba(255,255,255,.06)"/>' for y in (0, 65, 130, 195, 260))}
        <path d="{d1}" fill="none" stroke="rgba(255,255,255,.35)" stroke-width="3" stroke-dasharray="2 8" stroke-linecap="round"/>
        <path d="{a2}" fill="url(#ga)"/><path d="{d2}" fill="none" stroke="#6AAEFF" stroke-width="4" stroke-linejoin="round"/>
        <circle cx="900" cy="{260 - q[-1]/160*260:.0f}" r="8" fill="#fff" stroke="#3C8DFF" stroke-width="4"/>
      </svg>
    </div>
    <div style="flex:1">
      <div style="font:500 15px G;color:rgba(255,255,255,.55)">Creator teratas</div>
      <div style="display:flex;flex-direction:column;gap:14px;margin-top:16px">
      {''.join(f"""<div style="padding:14px 16px;border-radius:14px;background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.06)">
        <div style="display:flex;justify-content:space-between;font:600 17px G"><span>@{h}</span><span style="color:#9FCBFF">{v}</span></div>
        <div style="font:400 13px G;color:rgba(255,255,255,.45);margin-top:3px">{p}</div>
        <div style="margin-top:10px;height:5px;border-radius:9px;background:rgba(255,255,255,.07)"><div style="width:{w}%;height:100%;border-radius:9px;background:linear-gradient(90deg,#1F6FE5,#6AAEFF)"></div></div></div>""" for h, p, v, w in creators)}
      </div>
    </div>
  </div>
</div>
<div style="position:absolute;right:96px;bottom:40px;font:italic 400 16px G;color:rgba(255,255,255,.35);z-index:4">Ilustrasi tampilan dashboard brand</div>
''', glow((70, 50, 1400, 'rgba(25,110,255,.35)'), (-5, 110, 900, 'rgba(14,60,150,.25)'))))

# 8 · Reports ----------------------------------------------------------------------------------
rep = [('Dashboard real-time', 'Views, clip, dan creator diperbarui sepanjang campaign.'),
       ('Laporan harian', 'Qualified views baru per campaign, langsung ke email.'),
       ('Laporan mingguan', 'Clip terbaik minggu ini dan prediksi sampai selesai.'),
       ('Export CSV & PDF', 'Data lengkap untuk laporan internal atau presentasi.')]
rows = [('Qualified views baru', '+412.580'), ('Product Launch', '268.120 qualified'), ('Clip terbaik', '@rani.clips · 96 rb'), ('Menunggu verifikasi', '38.400 views')]
S.append(frame(8, f'''
<div class="z" style="position:absolute;left:96px;top:200px;width:860px">
  <div class="k">Laporan otomatis</div>
  <h1 style="margin-top:30px;font-size:96px">Tidak perlu<br><span class="mut">menagih update.</span></h1>
  <div style="margin-top:54px;display:grid;grid-template-columns:1fr 1fr;gap:40px 48px">
   {''.join(f'<div style="border-top:1px solid rgba(255,255,255,.14);padding-top:22px"><div class="h" style="font-size:30px;letter-spacing:-.025em">{t}</div><p class="lead" style="font-size:20px;margin-top:10px">{b}</p></div>' for t, b in rep)}
  </div>
  <div style="margin-top:44px;font:italic 400 22px G;color:#8FC2FF">Satu account manager mendampingi dari brief sampai laporan akhir.</div>
</div>
<div style="position:absolute;left:1180px;top:110px;width:440px;height:900px;transform:rotate(6deg);z-index:3;border-radius:64px;padding:14px;background:linear-gradient(160deg,#2a2d38,#0d0e13);
  box-shadow:0 80px 140px -30px rgba(0,0,0,1),0 0 160px -30px rgba(40,120,255,.7),0 0 0 1px rgba(255,255,255,.08),inset 0 1px 0 rgba(255,255,255,.15)">
  <div style="width:100%;height:100%;border-radius:52px;overflow:hidden;background:#050507">
    <div style="padding:34px 28px 30px;background:radial-gradient(120% 140% at 100% 0%,#096EDA,rgba(12,101,196,.35) 35%,transparent 70%),linear-gradient(135deg,#051629,#092D52 60%,#104F92)">
      <div style="display:flex;align-items:center;gap:10px;font:700 20px IT">{MARK.replace('class="mk"', 'style="height:24px;width:auto"')}TAPP</div>
      <div style="margin-top:26px;font:600 12px G;letter-spacing:.2em;color:#A4CCF8">LAPORAN HARIAN</div></div>
    <div style="padding:26px 28px">
      <div class="h" style="font-size:30px;letter-spacing:-.025em;line-height:1.05">Laporan harian brand-mu</div>
      <div style="font:400 15px/1.5 G;color:rgba(255,255,255,.55);margin-top:12px">Ringkasan kemarin (WIB). Qualified views sudah melalui verifikasi tim TAPP.</div>
      <div style="margin-top:22px;border-radius:16px;background:#0D0D13;border:1px solid #23232E">
       {''.join(f'<div style="display:flex;justify-content:space-between;gap:10px;padding:15px 16px;{"border-top:1px solid #1D1D27;" if i else ""}font:500 14px G"><span style="color:#8E8E99">{k}</span><span style="font-weight:600;text-align:right">{v}</span></div>' for i, (k, v) in enumerate(rows))}
      </div>
      <div style="margin-top:22px;display:inline-block;padding:14px 22px;border-radius:12px;background:linear-gradient(180deg,#55A0F1,#0C65C4 50%,#104F92);border:1px solid #65A9F2;font:600 15px G">Buka dashboard brand &rarr;</div>
    </div></div></div>
''', glow((72, 45, 1300, 'rgba(25,110,255,.4)'), (-5, 110, 900, 'rgba(14,60,150,.25)'))))

# 9 · Use cases --------------------------------------------------------------------------------
uc = [('rocket', 'Launch produk', 'Produk baru terlihat di mana-mana di minggu pertama.'),
      ('gift', 'Promo musiman', 'Natal, Ramadan, 12.12: dorong promo selagi momennya hangat.'),
      ('pin', 'Event & outlet baru', 'Ramaikan pembukaan cabang atau event offline.'),
      ('phone', 'Aplikasi & layanan digital', 'Dorong unduhan dan pendaftaran lewat clip yang relatable.'),
      ('coffee', 'F&B dan retail', 'Menu dan produk yang enak dilihat cocok jadi clip.'),
      ('mic', 'Podcast & konten panjang', 'Potong satu episode jadi puluhan momen terbaik.')]
S.append(frame(9, f'''
<div class="z" style="position:absolute;left:96px;top:200px">
  <div class="k">Cocok untuk</div>
  <h1 style="margin-top:30px;font-size:96px">Campaign yang butuh<br><span class="blue">banyak mata, cepat.</span></h1>
</div>
<div class="z" style="position:absolute;left:96px;right:96px;top:560px;display:grid;grid-template-columns:repeat(3,1fr);gap:0 64px">
 {''.join(f"""<div style="display:flex;gap:26px;padding:34px 0;border-top:1px solid rgba(255,255,255,.12)">
   <div class="ic" style="flex:none">{I[k]}</div>
   <div><div class="h" style="font-size:32px;letter-spacing:-.025em;line-height:1.05">{t}</div><p class="lead" style="font-size:20px;margin-top:10px">{b}</p></div></div>""" for k, t, b in uc)}
</div>'''))

# 10 · Brands ----------------------------------------------------------------------------------
def brandcard(x, ph, filt, tint, tile_bg, logo, lw, name, camp, glowc):
    return f'''<div style="position:absolute;left:{x}px;top:300px;width:540px;height:690px;border-radius:36px;overflow:hidden;z-index:2;
      box-shadow:0 60px 120px -40px rgba(0,0,0,1),0 0 0 1px rgba(255,255,255,.1)">
      <div style="position:absolute;inset:0;background:url({ph}) center/cover;filter:{filt}"></div>
      <div style="position:absolute;inset:0;background:{tint}"></div>
      <div style="position:absolute;left:50%;top:250px;transform:translate(-50%,-50%) rotate(-6deg);width:230px;height:230px;border-radius:60px;background:{tile_bg};display:flex;align-items:center;justify-content:center;
        box-shadow:0 40px 60px -16px rgba(0,0,0,.9),0 0 120px -10px {glowc},inset 0 3px 0 rgba(255,255,255,.7),inset 0 -10px 24px rgba(0,0,0,.2)">
        <img src="{logo}" style="width:{lw}%;filter:drop-shadow(0 6px 8px rgba(0,0,0,.25))"></div>
      <div style="position:absolute;left:44px;right:44px;bottom:44px">
        <div style="font:600 15px G;letter-spacing:.24em;color:rgba(255,255,255,.6)">CAMPAIGN</div>
        <div class="h" style="font-size:50px;letter-spacing:-.035em;margin-top:10px">{name}</div>
        <div style="font:400 21px G;color:rgba(255,255,255,.72);margin-top:8px">{camp}</div></div></div>'''
S.append(frame(10, f'''
<div class="z" style="position:absolute;left:96px;top:140px">
  <div class="k">Sudah bergabung</div>
  <h1 style="margin-top:22px;font-size:64px">Brand yang sudah jalan bersama TAPP.</h1>
</div>
{brandcard(96, PH['par'], 'saturate(.9) brightness(.42)', 'linear-gradient(180deg,rgba(2,8,30,.4),rgba(10,50,140,.35) 40%,rgba(2,5,15,.92) 85%)', 'linear-gradient(150deg,#fff,#e9eef7 60%,#c9d3e4)', U(P/'paradium-mark.png'), 56, 'Paradium', 'Paradium Launch', '#2f7bffaa')}
{brandcard(690, PH['hal'], 'saturate(1.05) brightness(.55)', 'linear-gradient(180deg,rgba(10,6,2,.45),rgba(40,20,0,.15) 40%,rgba(5,3,1,.92) 85%)', 'linear-gradient(150deg,#FFD84D,#F5B300 55%,#D98E00)', U(P/'halte-ink.png'), 70, 'Halte Kopi', 'Halte Kopi Christmas Promo', '#ffb21aaa')}
<div style="position:absolute;left:1284px;top:300px;width:540px;height:690px;border-radius:36px;z-index:2;border:2px dashed rgba(120,180,255,.4);
  background:radial-gradient(80% 60% at 50% 40%,rgba(40,120,255,.22),transparent 70%);display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 60px">
  <div class="tile" style="width:150px;height:150px;border-radius:44px"><span style="width:64px;height:64px;display:block;color:#fff">{I['plus']}</span></div>
  <div class="h" style="font-size:50px;letter-spacing:-.035em;margin-top:52px;line-height:1">Brand-mu<br>berikutnya</div>
  <p class="lead" style="font-size:21px;margin-top:20px">Slot campaign dibuka bertahap supaya setiap brand mendapat creator terbaik.</p></div>
'''))

# 11 · CTA -------------------------------------------------------------------------------------
S.append(frame(11, f'''
<div class="tile" style="position:absolute;left:50%;top:150px;transform:translateX(-50%);width:170px;height:170px;border-radius:48px;z-index:3">
  {MARK.replace('class="mk"', 'style="width:84px;height:auto"')}</div>
<div class="z" style="position:absolute;left:0;right:0;top:390px;text-align:center">
  <h1 style="font-size:124px">Mulai campaign<br><span class="blue">pertamamu.</span></h1>
  <p class="lead" style="margin:40px auto 0;width:960px">Jadwalkan meeting 30–60 menit bersama tim TAPP. Kita petakan tujuan, platform, dan tarif yang pas untuk brand-mu.</p>
  <div style="margin-top:50px;display:inline-flex;align-items:center;gap:14px;padding:26px 52px;border-radius:99px;font:600 26px G;
    background:linear-gradient(180deg,#5FA8FF,#1F6FE5 55%,#134FA8);border:1px solid #79B5FF;box-shadow:0 0 90px -6px rgba(60,141,255,.8),inset 0 1px 0 rgba(255,255,255,.4)">Jadwalkan meeting &rarr;</div>
</div>
<div class="z" style="position:absolute;left:0;right:0;bottom:78px;display:flex;justify-content:center;gap:64px;font:500 22px G;color:rgba(255,255,255,.8)">
  {''.join(f'<span style="display:flex;align-items:center;gap:14px"><span style="width:26px;height:26px;display:block;color:#8FC2FF">{ic}</span>{t}</span>' for ic, t in [(I['globe'], 'tappcreators.com'), (I['chat'], 'WhatsApp +62 823-2916-0953'), (IG, '@tappcreators')])}
</div>''', glow((50, 118, 1700, 'rgba(25,110,255,.6)'), (50, 20, 700, 'rgba(60,141,255,.2)')), top=False))

NOTES = [
 'Buka dengan satu kalimat: TAPP menyebarkan materi brand lewat ratusan creator, dan brand hanya membayar views yang lolos verifikasi.',
 'Tiga masalah yang paling sering kita dengar dari brand. Tekankan poin terakhir: bayar sebelum ada hasil.',
 'Konten dipublikasikan dari akun creator, jadi tersebar lewat algoritma. Nama dan angka di slide ini ilustrasi.',
 'Empat langkah. Brand hanya terlibat di meeting dan brief; sisanya TAPP yang jalankan.',
 'Pembeda utama TAPP. Views yang tidak lolos tidak memotong budget.',
 'Jawab kekhawatiran soal budget sebelum ditanya: terkunci, tersebar, tarif all-in, sisa kembali.',
 'Angka di dashboard ini ilustrasi. Brand mendapat akses dashboard sendiri sejak campaign live.',
 'Brand tidak perlu minta update; semuanya otomatis. Isi email di layar adalah ilustrasi.',
 'Pilih satu-dua contoh yang paling dekat dengan brand yang diajak bicara.',
 'Sebut campaign yang sedang atau sudah berjalan. Jangan sebut angka budget brand lain.',
 'Tutup dengan ajakan menjadwalkan meeting. Link meeting dan WhatsApp bisa diklik.',
]
TITLES = ['Clip organik. Bayar yang terbukti.', 'Perhatian audiens makin mahal', 'Satu materi. Ratusan clip.', 'Dari meeting pertama sampai laporan pertama',
          'Kamu hanya membayar views yang lolos verifikasi', 'Budget aman, dari hari pertama sampai selesai', 'Pantau setiap view, setiap creator',
          'Tidak perlu menagih update', 'Campaign yang butuh banyak mata, cepat', 'Brand yang sudah bergabung', 'Mulai campaign pertamamu']

async def render(out):
    from playwright.async_api import async_playwright
    (out / 'slides').mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        exe = '/opt/pw-browsers/chromium'
        b = await p.chromium.launch(executable_path=exe if pathlib.Path(exe).exists() else None)
        pg = await b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=2)
        for i, html in enumerate(S, 1):
            f = out / 'slides' / f'{i:02d}.html'; f.write_text(html)
            await pg.goto(f.as_uri()); await pg.wait_for_timeout(400)
            await pg.screenshot(path=str(out / 'slides' / f'{i:02d}.png'))
        await b.close()

def pack(out):
    from pptx import Presentation
    from pptx.util import Emu
    from PIL import Image
    prs = Presentation(); prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)
    blank = prs.slide_layouts[6]
    links = {11: [((0.36, 0.565, 0.28, 0.1), 'https://tappcreators.com/meeting.html')]}
    for i in range(1, len(S) + 1):
        png = out / 'slides' / f'{i:02d}.png'; jpg = out / 'slides' / f'{i:02d}.jpg'
        Image.open(png).convert('RGB').save(jpg, quality=92)
        s = prs.slides.add_slide(blank)
        pic = s.shapes.add_picture(str(jpg), 0, 0, prs.slide_width, prs.slide_height)
        pic.name = TITLES[i - 1]
        pic._element.nvPicPr.cNvPr.set('descr', TITLES[i - 1])
        s.notes_slide.notes_text_frame.text = NOTES[i - 1]
        for (x, y, w, h), url in links.get(i, []):
            r = s.shapes.add_shape(1, int(prs.slide_width * x), int(prs.slide_height * y), int(prs.slide_width * w), int(prs.slide_height * h))
            r.fill.background(); r.line.fill.background(); r.click_action.hyperlink.address = url; r.name = 'Link'
    prs.core_properties.title = 'TAPP Creators — Brand Deck'
    prs.save(out / 'TAPP-Brand-Deck.pptx')

if __name__ == '__main__':
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'deck_out').resolve()
    asyncio.run(render(out)); pack(out); print('wrote', out / 'TAPP-Brand-Deck.pptx')
