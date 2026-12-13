#!/usr/bin/env python3
"""IG Story set for the "Untuk Brand" highlight (9:16, 1080x1920): cover, manifesto, consultation CTA.
  python3 site/tools/brand_story/make.py OUT
Slide 3 leaves the pill under the headline for Instagram's link sticker (WhatsApp link). No money amounts."""
import pathlib, sys
H = pathlib.Path(__file__).resolve().parent
R = H.parents[1]
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'brand-story').resolve()
MARK_URI = (R / 'assets/tapp-mark-white.svg').as_uri()
MARK_SVG = (R / 'assets/tapp-mark-white.svg').read_text().replace('<svg', '<svg class="ghost"', 1)
_n = 0
def mark(w, h):
    # Blue-gradient TAPP mark, inline (CSS masks with file:// SVGs do not render here).
    global _n; _n += 1
    g = f'<defs><linearGradient id="m{_n}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#E2EFFD"/><stop offset=".45" stop-color="#6FB0F6"/><stop offset="1" stop-color="#1268D0"/></linearGradient></defs>'
    svg = (R / 'assets/tapp-mark-white.svg').read_text().replace('fill="#FFFFFF"', f'fill="url(#m{_n})"')
    return svg.replace('<svg', f'<svg style="width:{w}px;height:{h}px;flex:none"', 1).replace('<title>TAPP</title>', '<title>TAPP</title>' + g, 1)
WA = '+62 823-2916-0953'

CSS = f'''
@font-face{{font-family:IT;src:url('{R.as_uri()}/assets/fonts/InterTight-Variable.woff2')}}
@font-face{{font-family:G;src:url('{R.as_uri()}/assets/fonts/Geist-Variable.woff2')}}
@font-face{{font-family:Sig;src:url('{(H / "MrsSaintDelafield.woff2").as_uri()}')}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;position:relative;color:#fff;font-family:G;
  background:radial-gradient(55% 35% at 18% 30%,rgba(40,110,220,.20),transparent 70%),radial-gradient(60% 40% at 90% 85%,rgba(30,90,200,.16),transparent 70%),linear-gradient(180deg,#0b0d12,#050608)}}
.grain{{position:absolute;inset:0;opacity:.35;background-image:radial-gradient(rgba(255,255,255,.05) 1px,transparent 1px);background-size:4px 4px}}
.logo{{display:flex;align-items:center;gap:26px;font:700 150px/1 IT;letter-spacing:-6px}}
.grad{{background:linear-gradient(96deg,#E2EFFD,#A4CCF8 30%,#54A0F1 65%,#1572DA);-webkit-background-clip:text;color:transparent}}
svg.ghost{{position:absolute}} svg.ghost path{{fill:rgba(255,255,255,.035);stroke:rgba(160,200,255,.10);stroke-width:1.2}}
.lines{{position:absolute;inset:0;background:repeating-linear-gradient(-48deg,rgba(150,190,255,.06) 0 2px,transparent 2px 70px);
  mask-image:radial-gradient(60% 45% at 50% 62%,transparent 35%,#000 75%)}}
'''

def page(body):
    return f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><body><div class="grain"></div>{body}</body>'

cover = page(f'''
{MARK_SVG.replace('class="ghost"', 'class="ghost" style="left:150px;top:720px;width:1150px;height:1070px"')}
<div style="position:absolute;left:90px;top:430px">
  <div class="logo">{mark(150, 140)}TAPP</div>
  <div style="text-align:right;font:500 40px G;color:rgba(255,255,255,.8);margin-top:14px">For Brand</div>
</div>
<p style="position:absolute;left:90px;right:220px;top:1560px;font:400 36px/1.45 G;color:rgba(255,255,255,.72)">
  Platform distribusi video pendek berbasis kreator. Bayar hanya untuk views yang terverifikasi.</p>
''')

manifesto = page(f'''
{MARK_SVG.replace('class="ghost"', 'class="ghost" style="left:-80px;top:1420px;width:1300px;height:1200px"')}
<div style="position:absolute;left:100px;right:100px;top:330px;font:400 41px/1.75 G;letter-spacing:1px;text-transform:uppercase;color:rgba(255,255,255,.82)">
  <b style="font-weight:700;color:#fff">Kami percaya konten yang bagus layak mendapat jangkauan yang luas.</b>
  TAPP dibangun untuk menghubungkan brand dengan jaringan kreator, menyebarkan kontenmu di TikTok, Reels, dan Shorts, dengan views yang terukur.
</div>
<div style="position:absolute;left:96px;top:1010px;font:400 230px/1 Sig;color:rgba(255,255,255,.9);transform:rotate(-4deg)">tapp</div>
<div class="logo" style="position:absolute;left:100px;top:1300px;font-size:64px;letter-spacing:-2px;gap:14px">{mark(64, 60)}TAPP</div>
''')

chat = f'''
<div style="position:absolute;left:50%;margin-left:-300px;top:960px;width:600px;height:1100px;border-radius:92px;padding:13px;
  background:linear-gradient(145deg,#4a4f5a,#1b1d22 30%,#0c0d10 60%,#3a3e47);box-shadow:0 0 0 2px #5d636e,0 40px 120px rgba(0,60,200,.35)">
 <div style="height:100%;border-radius:80px;overflow:hidden;background:#efe7dc;position:relative;color:#111;font-family:G">
  <div style="position:absolute;top:20px;left:50%;margin-left:-82px;width:164px;height:48px;background:#000;border-radius:30px"></div>
  <div style="display:flex;justify-content:space-between;padding:30px 52px 0 64px;font:600 24px G"><span>9:41</span><span>●●●</span></div>
  <div style="display:flex;align-items:center;gap:16px;padding:34px 30px 18px;background:#f6f2ec">
   <span style="font:400 38px G">‹</span>
   <span style="width:56px;height:56px;border-radius:50%;background:#0d1b33;display:grid;place-items:center">{mark(30, 28)}</span>
   <span style="font:600 27px G">TAPP</span></div>
  <div style="text-align:center;margin:22px 0"><span style="background:#fff;border-radius:10px;padding:6px 16px;font:500 20px G;color:#555">Hari ini</span></div>
  <div style="margin:0 24px 0 120px;background:#d8fdd2;border-radius:18px 18px 4px 18px;padding:16px 20px;font:400 24px/1.4 G">
    Halo TAPP, mau tanya soal campaign untuk brand dong<div style="text-align:right;font:400 17px G;color:#667">09:12 ✓✓</div></div>
  <div style="margin:18px 120px 0 24px;background:#fff;border-radius:18px 18px 18px 4px;padding:18px 20px;font:400 24px/1.45 G">
    Halo! Terima kasih sudah menghubungi TAPP.<br><br>Mau bahas yang mana?<br>1. Buat campaign baru<br>2. Skema kerja sama<br>3. Ngobrol dengan tim TAPP</div>
  <div style="position:absolute;left:0;right:0;bottom:140px;height:560px;background:linear-gradient(transparent,#050608 80%)"></div><div style="position:absolute;left:0;right:0;bottom:0;height:140px;background:#050608"></div>
 </div>
</div>'''

cta = page(f'''
<div class="lines"></div>
<div style="position:absolute;top:150px;left:0;right:0;display:flex;justify-content:center"><div class="logo" style="font-size:58px;letter-spacing:-2px;gap:14px">{mark(58, 54)}TAPP</div></div>
<div style="position:absolute;top:290px;left:0;right:0;text-align:center">
  <h1 style="font:800 112px/1.02 IT;letter-spacing:-4px">Siap <span class="grad">Scale</span><br>Konten Brand-mu?</h1>
  <p style="margin:34px auto 0;max-width:780px;font:400 38px/1.4 G;color:rgba(255,255,255,.72)">Konsultasi gratis bersama tim TAPP. Kami bantu susun campaign yang pas.</p>
  <div style="display:inline-flex;align-items:center;gap:18px;margin-top:52px;padding:30px 56px;border-radius:30px;background:#fff;color:#0b0d12;font:800 54px IT;letter-spacing:-1px">
    <svg width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="#1572DA" stroke-width="2.4" stroke-linecap="round"><path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7"/><path d="M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7"/></svg>WHATSAPP</div>
  <p style="margin-top:22px;font:500 30px G;color:rgba(255,255,255,.6)">{WA}</p>
</div>
{chat}
''')

OUT.mkdir(parents=True, exist_ok=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium')
    pg = br.new_page(viewport={'width': 1080, 'height': 1920})
    for i, h in enumerate([cover, manifesto, cta], 1):
        f = OUT / '_b.html'; f.write_text(h); pg.goto(f.as_uri()); pg.wait_for_timeout(500)
        pg.screenshot(path=str(OUT / f'brand-story-{i}.png')); f.unlink()
    br.close()
print(OUT)
