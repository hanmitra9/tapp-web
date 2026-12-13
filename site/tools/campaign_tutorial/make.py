#!/usr/bin/env python3
"""Instagram carousel (4:5, 1080x1350): how to join a campaign, step by step, with app screenshots.

Screenshots come from capture.cjs (signed-in app pages against a mocked Supabase, local dist build):
  python3 site/tools/build_all.py https://tappcreators.com --skip-landing
  node app/e2e/serve.mjs &   NODE_PATH=$(npm root -g) node site/tools/campaign_tutorial/capture.cjs OUT/shots
  python3 site/tools/campaign_tutorial/make.py OUT
No money amounts besides the per-1K rate shown inside the app.
"""
import pathlib, sys
R = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'campaign-tutorial').resolve()
SH = OUT / 'shots'
MARK = (R / 'assets/tapp-mark-white.svg').read_text()

STEPS = [
  ('1-feed', 'Pilih', 'Campaign', 'Buka menu <b>Campaign</b> dan pilih yang cocok. Contoh: <b>TAPP Mega Campaign</b>.'),
  ('2-detail', 'Cek Detail,', 'Lalu Ambil', 'Lihat tarif per 1.000 views, platform, dan sisa budget. Tekan <b>Ambil Campaign</b>.'),
  ('3b-panduan', 'Baca', 'Panduannya', 'Wajib dibaca sebelum posting: format 9:16, hook, dan aturan caption.'),
  ('2b-guide', 'Download', 'Konten Sumber', 'Ambil bahan video di <b>Konten sumber</b>, lalu edit jadi klip vertikal yang menarik.'),
  ('4-take', 'Posting &', 'Submit Link', 'Posting dari akun yang sudah terhubung, tempel link-nya, lalu tekan <b>Submit</b>.'),
  ('6-activity', 'Tunggu Review,', 'Pantau Views', 'Tim TAPP mereview klipmu. Views yang lolos verifikasi masuk ke saldo.'),
]
N = len(STEPS) + 2

CSS = f'''
@font-face{{font-family:IT;src:url('{R.as_uri()}/assets/fonts/InterTight-Variable.woff2')}}
@font-face{{font-family:G;src:url('{R.as_uri()}/assets/fonts/Geist-Variable.woff2')}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;overflow:hidden;position:relative;color:#fff;font-family:G;
  background:radial-gradient(60% 45% at 50% 78%,rgba(30,110,230,.38),transparent 70%),radial-gradient(50% 30% at 50% 0%,rgba(30,100,220,.22),transparent 70%),#060608}}
.grid{{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);
  background-size:60px 60px;mask-image:radial-gradient(70% 60% at 50% 60%,#000,transparent)}}
.top{{position:absolute;left:64px;right:64px;top:56px;display:flex;align-items:center;justify-content:space-between}}
.mk{{width:46px;height:46px}} .mk svg{{width:100%;height:100%}}
.pg{{font:600 22px G;color:rgba(255,255,255,.45);letter-spacing:2px}}
.kick{{font:700 24px G;color:#75B2F4;letter-spacing:4px;text-transform:uppercase}}
h1{{font:800 84px/1.0 IT;letter-spacing:-2.5px}}
h1 span{{background:linear-gradient(96deg,#E2EFFD,#A4CCF8 32%,#54A0F1 68%,#0E64C0);-webkit-background-clip:text;color:transparent}}
.sub{{text-wrap:balance;font:400 29px/1.4 G;color:rgba(255,255,255,.72)}} .sub b{{color:#fff;font-weight:600}}
.head{{position:absolute;left:0;right:0;top:142px;text-align:center;padding:0 90px}}
.head h1{{margin:14px 0 18px}}
.phone{{position:absolute;left:50%;transform:translateX(-50%);width:430px;border-radius:58px;padding:12px;background:linear-gradient(160deg,#2a2d36,#101116 40%,#1d2029);
  box-shadow:0 0 0 2px rgba(255,255,255,.08),0 40px 120px rgba(20,100,240,.45),0 0 60px rgba(84,160,241,.18)}}
.phone img{{display:block;width:100%;border-radius:47px}}
.num{{position:absolute;width:92px;height:92px;border-radius:28px;display:flex;align-items:center;justify-content:center;font:800 46px IT;
  background:linear-gradient(160deg,#4FA0F4,#0C6ED7 60%,#0A57AD);box-shadow:0 18px 50px rgba(12,110,215,.6),inset 0 1px 0 rgba(255,255,255,.35)}}
.swipe{{position:absolute;right:64px;bottom:44px;font:600 22px G;color:rgba(255,255,255,.55)}}
.dots{{position:absolute;left:64px;bottom:52px;display:flex;gap:8px}} .dots i{{width:10px;height:10px;border-radius:5px;background:rgba(255,255,255,.2)}} .dots i.on{{width:30px;background:#54A0F1}}
'''
def dots(i): return '<div class="dots">' + ''.join(f'<i class="{"on" if k == i else ""}"></i>' for k in range(N)) + '</div>'
def frame(i, body, swipe=True):
    return (f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="grid"></div>'
            f'<div class="top"><div class="mk">{MARK}</div><div class="pg">{i+1:02d} / {N:02d}</div></div>{body}{dots(i)}'
            + ('<div class="swipe">Geser →</div>' if swipe else ''))
def shot(name): return (SH / f'{name}.png').as_uri()

slides = []
slides.append(frame(0, f'''
<div class="head" style="top:150px"><div class="kick">Panduan Creator</div>
<h1 style="font-size:104px;margin:18px 0 22px">Cara Ikut<br><span>Campaign TAPP</span></h1>
<div class="sub">Step by step dari pilih campaign sampai klipmu dibayar,<br>pakai contoh <b>TAPP Mega Campaign</b>.</div></div>
<div class="phone" style="top:640px;left:330px;transform:rotate(-8deg);width:360px"><img src="{shot('2-detail')}"></div>
<div class="phone" style="top:600px;left:540px;transform:rotate(6deg);width:380px"><img src="{shot('1-feed')}"></div>'''))
for k, (name, a, b, sub) in enumerate(STEPS):
    slides.append(frame(k + 1, f'''
<div class="head"><div class="kick">Langkah {k+1}</div><h1>{a}<br><span>{b}</span></h1><div class="sub">{sub}</div></div>
<div class="phone" style="top:468px"><img src="{shot(name)}"></div>
<div class="num" style="left:150px;top:520px">{k+1}</div>'''))
slides.append(frame(N - 1, f'''
<div class="head" style="top:300px"><div class="kick">Siap Mulai?</div>
<h1 style="font-size:100px;margin:20px 0 26px">Klip Pertamamu<br><span>Ditunggu</span></h1>
<div class="sub">Daftar gratis, hubungkan akun TikTok, Instagram, atau YouTube,<br>lalu ambil campaign pertamamu.</div>
<div style="margin:56px auto 0;display:inline-block;padding:30px 64px;border-radius:999px;font:700 40px IT;background:linear-gradient(160deg,#4FA0F4,#0C6ED7 60%,#0A57AD);box-shadow:0 20px 70px rgba(12,110,215,.6)">tappcreators.com</div>
<div class="sub" style="margin-top:34px;font-size:26px">Instagram &amp; TikTok: @tappcreators</div></div>''', swipe=False))

from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium'); pg = b.new_page(viewport={'width': 1080, 'height': 1350}, device_scale_factor=1)
    for i, h in enumerate(slides):
        f = OUT / f'_s{i}.html'; f.write_text(h); pg.goto(f.as_uri()); pg.wait_for_timeout(400)
        pg.screenshot(path=str(OUT / f'slide-{i+1:02d}.png')); f.unlink()
    b.close()
print('wrote', len(slides), 'slides to', OUT)
