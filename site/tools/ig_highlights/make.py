#!/usr/bin/env python3
"""IG highlight covers (1080x1920; Instagram shows the centre circle). Blue TAPP icons on a dark glow.
  python3 site/tools/ig_highlights/make.py OUT
Icons: Lucide (ISC licence) paths, drawn with a TAPP-blue gradient stroke."""
import pathlib, re, sys
R = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'ig-highlights').resolve()
MARK = re.sub(r'<svg', '<svg class="mk"', (R / 'assets/tapp-mark-white.svg').read_text(), count=1)

ICONS = {  # name -> (label under the circle in the preview, inner svg or None for mark+word)
  'tutorial': ('Cara Clipping', '<rect x="2.5" y="4" width="19" height="16" rx="4"/><path d="M10 9l5 3-5 3z" fill="url(#g)"/>'),
  'campaign': ('Campaign', '<path d="M13 2 3 14h9l-1 8 10-12h-9l1-8z"/>'),
  'kreator': ('Creators', 'Creators'),
  'brand': ('Untuk Brand', 'Brand'),
  'partners': ('Partners', 'EMOJI:🤝'),   # emoji glyph, re-coloured blue below
  'hasil': ('Hasil Campaign', '<path d="m12 14 4-4"/><path d="M3.34 19a10 10 0 1 1 17.32 0"/>'),
  'faq': ('FAQ', '<circle cx="12" cy="12" r="10"/><path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3"/><circle cx="12" cy="17.2" r="1.3" fill="url(#g)" stroke="none"/>'),
}
CSS = f'''@font-face{{font-family:IT;src:url('{R.as_uri()}/assets/fonts/InterTight-Variable.woff2')}}
*{{margin:0;padding:0}} body{{width:1080px;height:1920px;overflow:hidden;display:grid;place-items:center;
 background:radial-gradient(circle at 50% 50%,#0d2a5c 0,#071530 300px,#03060d 620px)}}
.ring{{width:1000px;height:1000px;border-radius:50%;display:grid;place-items:center;
 background:radial-gradient(circle,rgba(40,130,255,.28),transparent 65%)}}
svg.ic{{width:600px;height:600px;filter:drop-shadow(0 0 30px rgba(60,150,255,.8))}}
.word{{display:flex;align-items:center;gap:30px;font:800 146px IT;letter-spacing:-5px;color:#fff;filter:drop-shadow(0 0 30px rgba(60,150,255,.7))}}
.mk{{width:150px;height:150px}}
.tile{{width:600px;height:600px;border-radius:150px;display:grid;place-items:center;position:relative;transform:rotate(-6deg);
 background:linear-gradient(155deg,rgba(120,180,255,.55),rgba(30,100,220,.55) 40%,rgba(8,30,80,.85));
 box-shadow:inset 0 2px 0 rgba(255,255,255,.45),inset 0 0 0 2px rgba(170,210,255,.28),inset 0 -30px 60px rgba(0,10,40,.45),0 40px 90px rgba(0,20,80,.7),0 0 120px rgba(40,130,255,.45)}}
.tile:before{{content:'';position:absolute;inset:0;border-radius:inherit;background:linear-gradient(180deg,rgba(255,255,255,.22),transparent 45%)}} .word span{{background:linear-gradient(96deg,#E2EFFD,#A4CCF8 30%,#54A0F1 70%);-webkit-background-clip:text;color:transparent}}'''
GRAD = '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#CFE4FD"/><stop offset=".45" stop-color="#5AA6F5"/><stop offset="1" stop-color="#1268D0"/></linearGradient></defs>'

def tint_emoji(ch, pg):
    # Render the colour emoji large, then map its brightness onto TAPP blues (keeps the shading, drops skin tones).
    import base64, io
    from PIL import Image
    pg.set_content(f'<body style="margin:0;background:transparent"><div style="font:600px/1 \'Noto Color Emoji\';width:700px;height:700px;display:grid;place-items:center">{ch}</div></body>')
    im = Image.open(io.BytesIO(pg.screenshot(omit_background=True, clip={'x': 0, 'y': 0, 'width': 700, 'height': 700}))).convert('RGBA')
    from PIL import ImageChops, ImageFilter
    # White glyph that keeps the emoji's fold lines as pale-blue strokes, like the logo on TAPP's glass tile.
    A = im.getchannel('A')
    lum = im.convert("L").point(lambda v: int(208 + 47 * (v / 255) ** 0.7))
    tint = Image.merge('RGB', [lum.point(lambda v: int(v * f)) for f in (0.93, 0.97, 1.0)])
    rgb = tint; rgb.putalpha(A)
    buf = io.BytesIO(); rgb.save(buf, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()

def html(inner, pg=None):
    if inner.startswith('EMOJI:'):
        src = tint_emoji(inner[6:], pg)
        return f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><body><div class="ring"><div class="tile"><img src="{src}" style="width:470px;filter:drop-shadow(0 6px 18px rgba(0,20,70,.55))"></div></div></body>'
    small = ' style="font-size:104px;letter-spacing:-3px;gap:22px"' if len(inner) > 8 else ''   # long words stay inside the circle
    body = (f'<div class="word"{small}>{MARK.replace("class=\"mk\"", "class=\"mk\" style=\"width:108px;height:108px\"") if small else MARK}<span>{inner}</span></div>' if '<' not in inner else
            f'<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="url(#g)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{GRAD}{inner}</svg>')
    return f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><body><div class="ring">{body}</div></body>'

OUT.mkdir(parents=True, exist_ok=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium')
    pg = br.new_page(viewport={'width': 1080, 'height': 1920})
    for i, (k, (_, inner)) in enumerate(ICONS.items(), 1):
        f = OUT / '_h.html'; f.write_text(html(inner, pg)); pg.goto(f.as_uri()); pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT / f'highlight-{i}-{k}.png')); f.unlink()
    br.close()

# Preview: how the covers sit in the profile's highlight row.
from PIL import Image, ImageDraw, ImageFont
n = len(ICONS); W = 220 * n + 40
pv = Image.new('RGB', (W, 300), '#0c0f16'); d = ImageDraw.Draw(pv)
font = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf', 22)
for i, (k, (label, _)) in enumerate(ICONS.items()):
    im = Image.open(OUT / f'highlight-{i+1}-{k}.png').crop((0, 420, 1080, 1500)).resize((170, 170))
    m = Image.new('L', (170, 170), 0); ImageDraw.Draw(m).ellipse((0, 0, 169, 169), fill=255)
    x = 40 + i * 220; d.ellipse((x - 8, 32, x + 178, 218), outline='#3a3f4b', width=3); pv.paste(im, (x, 40), m)
    d.text((x + 85, 250), label, fill='white', font=font, anchor='mm')
pv.save(OUT / 'preview.png')
print(OUT)
