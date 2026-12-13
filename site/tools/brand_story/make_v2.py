#!/usr/bin/env python3
"""Brand Story set v2 (9:16, 1080x1920): TAPP's own editorial look, not a copy of anyone's template.
Paper background, Instrument Serif headlines, Geist body, one accent blue, line drawings. No money amounts.
  python3 site/tools/brand_story/make_v2.py OUT
Slide 4: put Instagram's link sticker (wa.me/6282329160953) over the WhatsApp box."""
import pathlib, sys
H = pathlib.Path(__file__).resolve().parent
R = H.parents[1]
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'brand-story-v2').resolve()
MARK = (R / 'assets/tapp-mark-white.svg').read_text().replace('fill="#FFFFFF"', 'fill="#1E6FD9"').replace('<svg', '<svg class="mk"', 1)
N = 4

CSS = f'''
@font-face{{font-family:S;src:url('{(H / "InstrumentSerif-Regular.woff2").as_uri()}')}}
@font-face{{font-family:S;font-style:italic;src:url('{(H / "InstrumentSerif-Italic.woff2").as_uri()}')}}
@font-face{{font-family:G;src:url('{R.as_uri()}/assets/fonts/Geist-Variable.woff2')}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;position:relative;background:#F2F0EA;color:#141414;font-family:G}}
.top,.bot{{position:absolute;left:84px;right:84px;display:flex;justify-content:space-between;align-items:center;font:400 26px G;color:#6d6b66;letter-spacing:.5px}}
.top{{top:190px}} .bot{{bottom:190px;border-top:1.5px solid #d6d3ca;padding-top:26px}}
.brand{{display:flex;align-items:center;gap:14px;color:#141414;font-weight:500}} .mk{{width:34px;height:32px}}
.label{{font:500 24px G;letter-spacing:4px;text-transform:uppercase;color:#1E6FD9}}
h1{{font:400 124px/1.0 S;letter-spacing:-1.5px}} h1 i{{color:#1E6FD9}}
.p{{font:400 34px/1.5 G;color:#4a4945}}
'''

def page(i, body):
    return (f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><body>'
            f'<div class="top"><span class="brand">{MARK}TAPP untuk Brand</span><span>{i:02d} / {N:02d}</span></div>'
            f'{body}<div class="bot"><span>tappcreators.com</span><span>Distribusi video pendek lewat kreator</span></div></body>')

# 1. One video in, many clips out: a line drawing, no stock art.
tiles = ''.join(
    f'<rect x="{560 + (k % 3) * 118}" y="{40 + (k // 3) * 196}" width="96" height="170" rx="12" fill="{"#1E6FD9" if k in (1, 5) else "none"}" '
    f'stroke="#141414" stroke-width="2"/>' for k in range(9))
lines = ''.join(f'<path d="M330 330 C 440 330, 460 {125 + r * 196}, 556 {125 + r * 196}" fill="none" stroke="#141414" stroke-width="1.5" stroke-dasharray="4 7"/>' for r in range(3))
diagram = f'''<svg width="912" height="640" viewBox="0 0 912 640" style="position:absolute;left:84px;top:1000px">
  <rect x="40" y="150" width="290" height="360" rx="18" fill="#141414"/><path d="M165 290 l52 40 -52 40z" fill="#F2F0EA"/>
  <text x="40" y="560" font-family="G" font-size="24" fill="#6d6b66">1 video brand</text>
  {lines}{tiles}<text x="892" y="636" text-anchor="end" font-family="G" font-size="24" fill="#6d6b66">klip kreator: TikTok · Reels · Shorts</text></svg>'''
s1 = page(1, f'''<div style="position:absolute;left:84px;right:84px;top:400px">
  <div class="label">Untuk brand &amp; bisnis</div>
  <h1 style="margin-top:36px">Satu video brand,<br>jadi <i>banyak klip</i><br>di banyak akun.</h1></div>{diagram}''')

# 2. How it works.
STEPS = [('Kirim brief &amp; video sumber', 'Tentukan pesan, platform, dan aturan kontennya. Kami bantu menyusun brief.'),
         ('Kreator membuat klip', 'Kreator TAPP memotong, mengedit, lalu memposting klip dari akun mereka sendiri.'),
         ('Bayar per views terverifikasi', 'Setiap klip direview. Hanya views yang lolos verifikasi yang dihitung.')]
rows = ''.join(f'''<div style="display:flex;gap:44px;padding:46px 0;border-top:1.5px solid #d6d3ca">
  <div style="font:400 120px/0.8 S;color:#1E6FD9;width:70px">{n}</div>
  <div><div style="font:500 42px/1.2 G">{t}</div><div class="p" style="margin-top:14px;font-size:31px">{d}</div></div></div>''' for n, (t, d) in enumerate(STEPS, 1))
s2 = page(2, f'''<div style="position:absolute;left:84px;right:84px;top:400px">
  <div class="label">Cara kerjanya</div><h1 style="margin:36px 0 70px">Tiga langkah,<br><i>tanpa ribet.</i></h1>{rows}</div>''')

# 3. Why: what the brand actually pays for.
FACTS = [('Dicek tiap 6 jam', 'Views setiap klip dipantau otomatis selama campaign berjalan.'),
         ('Direview sebelum dihitung', 'Klip yang tidak sesuai brief tidak masuk hitungan.'),
         ('Views palsu disaring', 'Bot dan views tidak wajar tidak dihitung, jadi tidak ditagihkan.')]
facts = ''.join(f'''<div style="display:flex;gap:30px;align-items:flex-start;padding:38px 0;border-top:1.5px solid #d6d3ca">
  <svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="#1E6FD9" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="flex:none;margin-top:4px"><circle cx="12" cy="12" r="10"/><path d="m8 12 3 3 5-6"/></svg>
  <div><div style="font:500 40px/1.2 G">{t}</div><div class="p" style="margin-top:10px;font-size:31px">{d}</div></div></div>''' for t, d in FACTS)
s3 = page(3, f'''<div style="position:absolute;left:84px;right:84px;top:400px">
  <div class="label">Kenapa TAPP</div><h1 style="margin:36px 0 70px">Bayar untuk <i>hasil,</i><br>bukan janji.</h1>{facts}</div>''')

# 4. CTA.
s4 = page(4, f'''<div style="position:absolute;left:84px;right:84px;top:400px">
  <div class="label">Mulai dari obrolan</div><h1 style="margin:36px 0 44px;font-size:150px">Ngobrol dulu,<br><i>gratis.</i></h1>
  <p class="p" style="max-width:820px">Ceritakan brand dan targetmu. Tim TAPP bantu menyusun campaign yang pas, termasuk brief dan platformnya.</p>
  <div style="margin-top:90px;border:2px solid #141414;border-radius:24px;padding:40px 46px;display:flex;justify-content:space-between;align-items:center">
    <div><div style="font:500 24px G;letter-spacing:4px;text-transform:uppercase;color:#6d6b66">WhatsApp</div>
      <div style="font:400 64px S;margin-top:8px">+62 823-2916-0953</div></div>
    <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="#1E6FD9" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg></div>
  <p style="margin-top:30px;font:400 28px G;color:#6d6b66">Atau email: tappcreators@gmail.com</p></div>''')

OUT.mkdir(parents=True, exist_ok=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium')
    pg = br.new_page(viewport={'width': 1080, 'height': 1920})
    for i, h in enumerate([s1, s2, s3, s4], 1):
        f = OUT / '_b.html'; f.write_text(h); pg.goto(f.as_uri()); pg.wait_for_timeout(500)
        pg.screenshot(path=str(OUT / f'brand-v2-{i}.png')); f.unlink()
    br.close()
print(OUT)
