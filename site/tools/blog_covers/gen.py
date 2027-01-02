"""AI photo covers for the blog (gpt-image), written to site/assets/blog/<id>.webp (1600x900) and <id>-800.webp.

  OPENAI_API_KEY=... python3 site/tools/blog_covers/gen.py [id ...]     # all covers when no id is given

Bump ART_V in site/tools/build_pages.py after regenerating, then rebuild the pages.
"""
import base64, io, json, os, pathlib, sys, urllib.request
from PIL import Image, ImageOps

OUT = pathlib.Path(__file__).resolve().parents[2] / 'assets' / 'blog'
STYLE = ('Photorealistic editorial photo, cinematic lighting, shallow depth of field, rich color, shot on a full-frame camera, '
         'Indonesian setting and people. No text, no letters, no logos, no watermarks, no app UI text. Wide 16:9 composition, subject centered.')

PROMPTS = {
  'wizard':  'A young Indonesian creator sitting on a bed in a small warm bedroom at night, scrolling a phone that glows, choosing something, a laptop and ring light nearby.',
  'verify':  'Close-up of hands holding a smartphone showing a blurred social profile page, a small glowing green check seal floating above the screen, dark moody desk.',
  'views':   'A smartphone standing upright on a dark table, its screen showing a blurred vertical video, a soft translucent stream of tiny glowing eye-shaped particles rising from it, some particles dim and falling away.',
  'level':   'Four glowing steps of a minimalist staircase made of smartphones lying flat, each higher and brighter than the last, a young Indonesian creator walking up, dramatic blue rim light.',
  'payout':  'A smartphone on a wooden cafe table next to an iced coffee, a neat stack of Indonesian rupiah banknotes beside it, warm afternoon light through a window.',
  'brand':   'An Indonesian marketing manager in a modern office looking at a large monitor with blurred charts and many vertical video thumbnails, evening city lights outside.',
  'assets':  'An editing desk with a laptop showing a blurred video timeline, a camera, headphones and a hard drive, long podcast footage on a second monitor, cozy studio lighting.',
  'mega':    'A small podcast studio with two microphones on boom arms, soft blue accent lights, empty chairs, a camera on a tripod recording, cinematic and inviting.',
  'fee':     'A smartphone lying on a dark surface with golden coins spilling out of its screen, a crowd of cheering people visible inside the screen, dramatic spotlight.',
  'tips':    'A young Indonesian creator filming a vertical video with a phone on a tripod and a ring light in a colorful room, energetic and focused.',
  'review':  'A magnifying glass held over a row of smartphones standing on a dark table, one phone lit up with a blurred video, warm dramatic light.',
  'compare': 'A balance scale on a clean white desk, one side holding a single expensive studio camera, the other side holding many small smartphones, bright minimal office.',
  'start':   'An excited young Indonesian woman holding her phone at a bright cafe, about to post her first video, friends blurred in the background, morning light.',
  'shield':  'A glowing translucent blue shield in front of a wall of many smartphone screens, some screens glitching red and fading, dark high-tech room.',
}

def gen(cid):
    body = json.dumps({'model': os.environ.get('IMG_MODEL', 'gpt-image-2.6-flare'), 'prompt': f'{PROMPTS[cid]} {STYLE}', 'size': '1536x1024', 'quality': 'high', 'n': 1}).encode()
    req = urllib.request.Request('https://api.openai.com/v1/images/generations', body, {
        'Content-Type': 'application/json', 'Authorization': f'Bearer {os.environ.get("OPENAI_API_KEY", "proxy-injected")}'})
    with urllib.request.urlopen(req, timeout=300) as r:
        data = json.load(r)
    im = Image.open(io.BytesIO(base64.b64decode(data['data'][0]['b64_json']))).convert('RGB')
    im = ImageOps.fit(im, (1600, 900), Image.LANCZOS)
    im.save(OUT / f'{cid}.webp', quality=82)
    im.resize((800, 450), Image.LANCZOS).save(OUT / f'{cid}-800.webp', quality=80)
    print('wrote', cid, flush=True)

if __name__ == '__main__':
    ids = sys.argv[1:] or list(PROMPTS)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex:
        for f in [ex.submit(gen, i) for i in ids]:
            try: f.result()
            except Exception as e: print('fail', e, getattr(e, 'read', lambda: b'')()[:300])
