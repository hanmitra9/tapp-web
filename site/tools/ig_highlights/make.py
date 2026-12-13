#!/usr/bin/env python3
"""IG highlight covers (1080x1920; Instagram shows the centre circle). Blue TAPP icons on a dark glow.
  python3 site/tools/ig_highlights/make.py OUT [--only=webinar,partners,brand,kreator]
Icons: Lucide (ISC licence) paths, drawn with a TAPP-blue gradient stroke."""
import pathlib, re, sys
R = pathlib.Path(__file__).resolve().parents[2]
args = [a for a in sys.argv[1:] if not a.startswith('--only=')]
ONLY = next((a[7:].split(',') for a in sys.argv[1:] if a.startswith('--only=')), None)
OUT = pathlib.Path(args[0] if args else 'ig-highlights').resolve()
MARK = re.sub(r'<svg', '<svg class="mk"', (R / 'assets/tapp-mark-white.svg').read_text(), count=1)

ICONS = {  # name -> (label under the circle in the preview, inner svg or None for mark+word)
  'tutorial': ('Cara Clipping', '<rect x="2.5" y="4" width="19" height="16" rx="4"/><path d="M10 9l5 3-5 3z" fill="url(#g)"/>'),
  'campaign': ('Campaign', '<path d="M13 2 3 14h9l-1 8 10-12h-9l1-8z"/>'),
  'kreator': ('For Creators', '<path d="M20.2 6 3 11l-.9-2.4c-.3-1.1.3-2.2 1.3-2.5l13.5-4c1.1-.3 2.2.3 2.5 1.3Z"/><path d="m6.2 5.3 3.1 3.9"/><path d="m12.4 3.4 3.1 4"/><path d="M3 11h18v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z"/>'),
  'brand': ('For Brand', '<path d="M16 20V4a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/><rect width="20" height="14" x="2" y="6" rx="2"/>'),
  'partners': ('Partners', '<path d="m11 17 2 2a1 1 0 1 0 3-3"/><path d="m14 14 2.5 2.5a1 1 0 1 0 3-3l-3.88-3.88a3 3 0 0 0-4.24 0l-.88.88a1 1 0 1 1-3-3l2.81-2.81a5.79 5.79 0 0 1 7.06-.87l.47.28a2 2 0 0 0 1.42.25L21 4"/><path d="m21 3 1 11h-2"/><path d="M3 3 2 14l6.5 6.5a1 1 0 1 0 3-3"/><path d="M3 4h8"/>'),
  'hasil': ('Hasil Campaign', '<path d="m12 14 4-4"/><path d="M3.34 19a10 10 0 1 1 17.32 0"/>'),
  'webinar': ('Webinar', '<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><path d="M12 19v3"/>'),
  'faq': ('FAQ', '<circle cx="12" cy="12" r="10"/><path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3"/><circle cx="12" cy="17.2" r="1.3" fill="url(#g)" stroke="none"/>'),
}
if ONLY: ICONS = {k: ICONS[k] for k in ONLY}
CSS = f'''@font-face{{font-family:IT;src:url('{R.as_uri()}/assets/fonts/InterTight-Variable.woff2')}}
*{{margin:0;padding:0}} body{{width:1080px;height:1920px;overflow:hidden;display:grid;place-items:center;
 background:radial-gradient(circle at 50% 50%,#0d2a5c 0,#071530 300px,#03060d 620px)}}
.ring{{width:1000px;height:1000px;border-radius:50%;display:grid;place-items:center;
 background:radial-gradient(circle,rgba(40,130,255,.28),transparent 65%)}}
svg.ic{{width:600px;height:600px;filter:drop-shadow(0 0 30px rgba(60,150,255,.8))}}
.word{{display:flex;align-items:center;gap:30px;font:800 146px IT;letter-spacing:-5px;color:#fff;filter:drop-shadow(0 0 30px rgba(60,150,255,.7))}}
.mk{{width:150px;height:150px}} .word span{{background:linear-gradient(96deg,#E2EFFD,#A4CCF8 30%,#54A0F1 70%);-webkit-background-clip:text;color:transparent}}'''
GRAD = '<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="2" y1="2" x2="22" y2="22"><stop offset="0" stop-color="#CFE4FD"/><stop offset=".45" stop-color="#5AA6F5"/><stop offset="1" stop-color="#1268D0"/></linearGradient></defs>'

def tint_emoji(ch, pg):
    # Render the colour emoji large, then map its brightness onto TAPP blues (keeps the shading, drops skin tones).
    import base64, io
    from PIL import Image
    pg.set_content(f'<body style="margin:0;background:transparent"><div style="font:600px/1 \'Noto Color Emoji\';width:700px;height:700px;display:grid;place-items:center">{ch}</div></body>')
    im = Image.open(io.BytesIO(pg.screenshot(omit_background=True, clip={'x': 0, 'y': 0, 'width': 700, 'height': 700}))).convert('RGBA')
    stops = [(0, (6, 36, 100)), (150, (30, 110, 225)), (215, (90, 165, 245)), (255, (215, 232, 253))]
    def ramp(v):
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if v <= b: t = (v - a) / (b - a); return tuple(int(ca[c] + (cb[c] - ca[c]) * t) for c in range(3))
    l = im.convert('L')
    px = [ramp(v) for v in range(256)]
    rgb = Image.merge('RGB', [l.point([px[v][c] for v in range(256)]) for c in range(3)])
    rgb.putalpha(im.getchannel('A'))
    buf = io.BytesIO(); rgb.save(buf, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()

def html(inner, pg=None):
    if inner.startswith('EMOJI:'):
        src = tint_emoji(inner[6:], pg)
        return f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><body><div class="ring"><img src="{src}" style="width:620px;filter:drop-shadow(0 0 40px rgba(60,150,255,.7))"></div></body>'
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
