#!/usr/bin/env python3
"""IG Story tutorial (9:16, 1080x1920): "Cara Clipping di TAPP", one step per slide, real app screens in an iPhone frame.

Screenshots come from capture_story.cjs (signed-in app against a mocked Supabase, local dist build):
  python3 site/tools/build_all.py https://tappcreators.com --skip-landing
  node app/e2e/serve.mjs &
  NODE_PATH=$(npm root -g) node site/tools/campaign_tutorial/capture_story.cjs OUT/shots THUMBS_DIR
  python3 site/tools/campaign_tutorial/story.py OUT
Any Rp figure on screen is blurred by the capture script: public material shows no money amounts.
"""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'campaign-story').resolve()
SH = OUT / 'shots'
MARK = (R / 'assets/tapp-mark-white.svg').read_text()

# (shot, title line 1, title line 2 (gradient), subtitle). Steps follow the real web flow; the floating
# highlight is cropped from the same screenshot (box from boxes.json), so nothing on the phone is redrawn.
STEPS = [
  ('1-feed', 'Pilih', 'Campaign', 'Buka menu <b>Campaign</b>, pilih yang cocok, lalu tekan <b>Ikut campaign</b>.'),
  ('2-detail', 'Cek Brief', '&amp; Ambil', 'Lihat platform dan aturannya, lalu tekan <b>Ambil Campaign</b>.'),
  ('3-akun', 'Pilih', 'Akun Sosmed', 'Pilih akun untuk posting. Belum ada? Tekan <b>Hubungkan akun</b>.'),
  ('4-verif', 'Verifikasi', 'Akun Kamu', 'Tempel kode unik di bio, lalu tekan <b>Cek bio</b>. Cukup sekali per akun.'),
  ('5-workspace', 'Download', 'Konten Sumber', 'Buka <b>Workspace</b>, baca panduannya, edit klip 9:16, lalu posting di akunmu.'),
  ('6-video', 'Submit', 'Klip Kamu', 'Tekan <b>Submit Klip</b>, pilih videonya. TikTok: cukup tempel link video.'),
  ('7-done', 'Klip', 'Terkirim!', 'TAPP langsung cek link-nya: akun cocok dan views terbaca.'),
  ('8-status', 'Pantau', 'Status Klip', 'Views dicek berkala. Dibayar per <b>qualified views</b> setelah disetujui.'),
]
BTN = lambda t: f'<div class="btn">{t}</div>'
BOX = json.loads((SH / 'boxes.json').read_text())
PH_TOP, SCR_TOP, K = 640, 640 + 16 + 72, 728 / 390   # phone top, screenshot top, CSS px -> slide px

def floating(shot):
    b = BOX[shot]; z = min(2.5, 900 / b['width'], 440 / b['height'])   # ~2.5x the CSS size, at most 900x440
    w, h = b['width'] * z, b['height'] * z
    cy = SCR_TOP + (b['y'] + b['height'] / 2) * K
    cy = min(max(cy, PH_TOP + h / 2 + 60), 1920 - h / 2 - 110)
    img = (SH / (shot + '.png')).as_uri()
    return (f'<div class="float" style="top:{cy - h / 2:.0f}px;width:{w:.0f}px;height:{h:.0f}px;border-radius:{14 * z:.0f}px;'
            f'background:url({img}) {-b["x"] * z:.0f}px {-b["y"] * z:.0f}px/{390 * z:.0f}px auto no-repeat"></div>')

CSS = f'''
@font-face{{font-family:IT;src:url('{R.as_uri()}/assets/fonts/InterTight-Variable.woff2')}}
@font-face{{font-family:G;src:url('{R.as_uri()}/assets/fonts/Geist-Variable.woff2')}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;position:relative;color:#fff;font-family:G;
  background:radial-gradient(70% 38% at 50% 72%,rgba(24,110,240,.42),transparent 70%),radial-gradient(60% 25% at 85% 8%,rgba(40,120,230,.22),transparent 70%),#04070f}}
.lines{{position:absolute;inset:0;background:repeating-linear-gradient(-58deg,rgba(120,170,255,.07) 0 2px,transparent 2px 120px);
  mask-image:linear-gradient(180deg,#000 0%,rgba(0,0,0,.6) 45%,transparent 75%)}}
.brand{{position:absolute;top:92px;left:0;right:0;display:flex;justify-content:center;align-items:center;gap:16px;font:800 46px IT;letter-spacing:-1px}}
.brand .mk{{width:54px;height:54px}} .brand svg{{width:100%;height:100%}}
.grad{{background:linear-gradient(96deg,#E2EFFD,#A4CCF8 30%,#54A0F1 65%,#1572DA);-webkit-background-clip:text;color:transparent}}
.head{{position:absolute;top:250px;left:80px;right:70px;display:flex;align-items:center;gap:40px}}
.num{{font:900 400px/0.8 IT;letter-spacing:-20px;margin-left:-14px;
  background:linear-gradient(180deg,#CFE4FD 0%,#6FB0F6 40%,#1268D0 85%);-webkit-background-clip:text;color:transparent;
  filter:drop-shadow(0 0 40px rgba(40,130,255,.45))}}
h1{{font:800 96px/0.98 IT;letter-spacing:-3px}}
.sub{{margin-top:22px;font:400 32px/1.4 G;color:rgba(255,255,255,.72);text-wrap:balance}} .sub b{{color:#fff;font-weight:600}}
/* iPhone */
.phone{{position:absolute;left:50%;top:640px;width:760px;height:1620px;margin-left:-380px;border-radius:118px;padding:16px;
  background:linear-gradient(145deg,#4a4f5a,#1b1d22 30%,#0c0d10 60%,#3a3e47);box-shadow:0 0 0 2px #5d636e,0 40px 120px rgba(0,60,200,.45),0 0 160px rgba(30,110,255,.25)}}
.phone:before,.phone:after{{content:'';position:absolute;width:7px;background:#2a2d33;border-radius:4px}}
.phone:before{{left:-7px;top:260px;height:110px;box-shadow:0 150px 0 #2a2d33}}
.phone:after{{right:-7px;top:330px;height:170px}}
.scr{{width:100%;height:100%;border-radius:104px;overflow:hidden;background:#0a0d14;position:relative}}
.sb{{height:72px;display:flex;align-items:center;justify-content:space-between;padding:10px 64px 0 78px;font:600 27px G;background:#0a0e16}}
.sb .r{{display:flex;gap:10px;align-items:center}}
.bars{{display:flex;gap:4px;align-items:flex-end}} .bars i{{width:6px;background:#fff;border-radius:2px}}
.bat{{width:44px;height:21px;border:2px solid rgba(255,255,255,.5);border-radius:7px;padding:2px;position:relative}}
.bat:before{{content:'';display:block;height:100%;width:78%;background:#fff;border-radius:3px}}
.island{{position:absolute;top:24px;left:50%;margin-left:-102px;width:204px;height:60px;background:#000;border-radius:40px;z-index:3}}
.scr img{{width:100%;display:block}}
/* floating highlight */
.float{{position:absolute;left:50%;transform:translateX(-50%) rotate(-3deg);z-index:5;outline:3px solid rgba(120,180,255,.75);outline-offset:6px;
  box-shadow:0 0 0 14px rgba(40,120,240,.12),0 0 110px rgba(40,140,255,.7),0 40px 80px rgba(0,0,0,.6)}}
.btn{{width:780px;padding:40px 0;text-align:center;border-radius:28px;font:600 46px G;color:#fff;
  background:linear-gradient(180deg,#3d8ff0,#1462c8);border:2px solid rgba(160,205,255,.55);
  box-shadow:0 0 0 10px rgba(40,120,240,.14),0 0 90px rgba(40,140,255,.75),0 30px 60px rgba(0,0,0,.5)}}
.code{{width:800px;display:flex;justify-content:space-between;align-items:center;padding:40px 54px;border-radius:30px;background:#0d2a52;
  border:3px solid #3d8ff0;box-shadow:0 0 0 10px rgba(40,120,240,.14),0 0 90px rgba(40,140,255,.7),0 30px 60px rgba(0,0,0,.5)}}
.code span{{font:700 66px G;letter-spacing:6px}} .code i{{font:600 40px G;color:#8fc0ff;font-style:normal}}
.ok{{width:820px;display:flex;gap:30px;align-items:center;padding:38px 46px;border-radius:30px;background:#0b1a14;border:3px solid #34d27b;
  box-shadow:0 0 90px rgba(52,210,123,.45),0 30px 60px rgba(0,0,0,.5)}}
.ok b{{width:84px;height:84px;border-radius:50%;background:#22b765;display:grid;place-items:center;font:800 46px G}}
.ok strong{{display:block;font:700 44px G}} .ok small{{font:400 30px G;color:rgba(255,255,255,.7)}}
.chips{{display:flex;gap:18px}} .chips span{{padding:26px 34px;border-radius:999px;font:600 38px G;background:#101521;border:2px solid;box-shadow:0 0 50px -10px currentColor,0 24px 50px rgba(0,0,0,.5)}}
.c1{{color:#c9d2e0;border-color:#5a6478!important}} .c2{{color:#6fb0f6;border-color:#3d8ff0!important}} .c3{{color:#ff7a7a;border-color:#e05555!important}}
/* cover / end */
.cover{{position:absolute;top:300px;left:0;right:0;text-align:center}}
.cover h1{{font-size:150px;letter-spacing:-5px;line-height:.95}}
.cover .sub{{max-width:820px;margin:34px auto 0;font-size:36px}}
.pill{{display:inline-block;margin-bottom:34px;padding:14px 30px;border-radius:999px;border:2px solid rgba(117,178,244,.5);font:600 28px G;color:#9cc8f7;letter-spacing:3px}}
.swipe{{position:absolute;bottom:0;left:0;right:0;padding:160px 0 70px;text-align:center;font:600 32px G;color:rgba(255,255,255,.85);z-index:6;background:linear-gradient(transparent,#04070f 70%)}}
'''

def statusbar():
    return ('<div class="sb"><span>9:41</span><span class="r"><span class="bars">' +
            ''.join(f'<i style="height:{h}px"></i>' for h in (8, 12, 16, 20)) + '</span>'
            '<svg width="30" height="22" viewBox="0 0 30 22"><path d="M15 20l4-5a6 6 0 0 0-8 0zM6 11a13 13 0 0 1 18 0l3-3.5a18 18 0 0 0-24 0z" fill="#fff"/></svg>'
            '<span class="bat"></span></span></div>')

def phone(shot, style=''):
    return (f'<div class="phone" style="{style}"><div class="scr"><div class="island"></div>{statusbar()}'
            f'<img src="{(SH / (shot + ".png")).as_uri()}"></div></div>')

def page(body):
    return f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><body><div class="lines"></div>' \
           f'<div class="brand"><span class="mk">{MARK}</span>TAPP</div>{body}</body>'

slides = [page(
    '<div class="cover"><div class="pill">TUTORIAL · 8 LANGKAH</div><h1>Cara Clipping<br><span class="grad">Di TAPP</span></h1>'
    '<p class="sub">Ikut campaign brand, posting klip, dibayar dari views.</p></div>'
    + phone('6-video', 'top:900px;transform:rotate(-4deg)') + '<div class="swipe">Tap untuk lanjut →</div>')]
for i, (shot, a, b, sub) in enumerate(STEPS, 1):
    slides.append(page(
        f'<div class="head"><div class="num">{i}</div><div><h1>{a}<br><span class="grad">{b}</span></h1><p class="sub">{sub}</p></div></div>'
        + phone(shot) + floating(shot)))
slides.append(page(
    '<div class="cover" style="top:340px"><div class="pill">SIAP MULAI?</div><h1>Mulai Clipping<br><span class="grad">Sekarang</span></h1>'
    '<p class="sub">Daftar gratis dan ambil campaign pertamamu di</p>'
    '<div class="float" style="position:relative;left:auto;transform:rotate(-2deg);margin:50px auto 0;width:max-content">' + BTN('tappcreators.com') + '</div></div>'
    + phone('8-status', 'top:1080px;transform:rotate(3deg)')))

OUT.mkdir(parents=True, exist_ok=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium')
    pg = br.new_page(viewport={'width': 1080, 'height': 1920})
    for i, h in enumerate(slides):
        f = OUT / f'_s{i}.html'; f.write_text(h); pg.goto(f.as_uri()); pg.wait_for_timeout(400)
        pg.screenshot(path=str(OUT / f'story-{i+1:02d}.png')); f.unlink()
    br.close()
print(OUT)
