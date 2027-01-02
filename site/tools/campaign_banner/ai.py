"""Key art for campaign banners from the campaign's own material, via gpt-image edits.

  python3 site/tools/campaign_banner/ai.py [slug ...]     # writes assets/<slug>-art.jpg (1600x800)

The art has no text or logos and keeps the centre calm; make.py lays the real logo and title on top, so brand marks
stay exact. Each campaign gets its own visual style.
"""
import base64, io, os, pathlib, sys
import requests
from PIL import Image, ImageOps

HERE = pathlib.Path(__file__).resolve().parent
IGA = HERE.parents[0] / 'ig_post' / 'assets'
CA = HERE / 'assets'
COMMON = ('Wide 3:2 landscape key art for a short-video clipping campaign banner. Absolutely no text, letters, numbers, logos or watermarks anywhere. High detail, vivid, alive.')

ART = {
  'ncs': ([IGA / 'ncs-bg.jpg'],
          'Style: dramatic fight-night event poster. A packed sports arena seen from ringside, an empty boxing ring lit by strong spotlights '
          'cutting through haze, red and steel tones, the crowd in the stands cheering with phone lights. No people in the foreground and '
          'nobody standing in the ring. Use the reference photo for the venue.'),
  'tapp-talks': ([CA / 'talks-bg.jpg'],
          'Style: warm cinematic podcast still. The young Indonesian man from the reference sits on the right third in a cozy night podcast '
          'studio, talking and smiling into a broadcast microphone on a boom arm, soft blue rim light and warm practical lamps, bokeh behind. '
          'Keep his face and look faithful to the reference.'),
  'punya-siapa': ([CA / 'trailer-cinema.jpg'],
          'Style: moody black-and-white film noir, high contrast with a faint blue tint. A dark near-empty cinema seen from the back rows, one '
          'person with sneakers up on the seat in front, the big screen glowing blank white, dust floating in the projector beam. '
          'Based on the reference frame, widened to landscape.'),
  'remix-atensi': ([CA / 'remix-bg.jpg'],
          'Style: bold graphic collage with electric blue duotone. An extreme close-up of a human eye from the reference, its iris reflecting '
          'glowing audio waveforms and equalizer bars, halftone texture, torn paper edges, streaks of blue light like a music visualizer.'),
  'paradium': ([IGA / 'paradium-bg.jpg'],
          'Style: clean bright architectural photography with a calm premium feel. The modern clinic corridor from the reference, polished floor, '
          'soft daylight, subtle blue accents and a gentle lens glow, people blurred in motion walking through.'),
  'halte-kopi': ([CA / 'halte-ig-1.jpg', CA / 'halte-ig-2.jpg', IGA / 'halte-bg.jpg'],
          'Style: lively festival night photography with warm golden light. The Halte Kopi coffee stand from the references at an outdoor '
          'Bali festival: thatched bamboo roof, red counter, coffee cups stacked, string lights overhead, young Indonesian friends laughing '
          'and holding iced coffees on the grass in front, food stalls glowing in the background, a cheerful crowded evening.'),

  'halte-kopi-yt': ([CA / 'halte-ig-1.jpg', CA / 'halte-ig-4.jpg', CA / 'halte-ig-6.jpg', CA / 'halte-ig-2.jpg'],
          'Style: bright, punchy YouTube-thumbnail collage. Three young Indonesian people inspired by the references, cut out with a thick '
          'white sticker outline: one on the left smiling at the camera holding an iced coffee cup up close, one in the center grinning and '
          'hugging several iced coffee cups, one on the right excited with a thumbs up. Big expressive faces, they fill the lower two thirds. '
          'Behind them a warm blurred coffee stand at a Bali festival with string lights. Small doodle sparkles and coffee bean stickers '
          'around. Leave the top-center area empty for a big logo and the bottom-right corner empty for a sticker.'),
}

def gen(slug):
    refs, prompt = ART[slug]
    if not slug.endswith('-yt'):   # key art: leave a calm centre for the logo and title
        prompt += ' Keep the middle third calmer and darker so a logo and a title can sit on top.'
    files = []
    for p in refs:
        im = Image.open(p).convert('RGB'); im.thumbnail((1536, 1536)); b = io.BytesIO(); im.save(b, 'PNG')
        files.append(('image[]', (p.stem + '.png', b.getvalue(), 'image/png')))
    r = requests.post('https://api.openai.com/v1/images/edits', timeout=600,
                      headers={'Authorization': f'Bearer {os.environ.get("OPENAI_API_KEY", "proxy-injected")}'},
                      data={'model': os.environ.get('IMG_MODEL', 'gpt-image-2.6-flare'), 'prompt': f'{prompt} {COMMON}',
                            'size': '1536x1024', 'quality': 'high'}, files=files)
    if r.status_code != 200: raise RuntimeError(f'{slug}: {r.status_code} {r.text[:300]}')
    im = Image.open(io.BytesIO(base64.b64decode(r.json()['data'][0]['b64_json']))).convert('RGB')
    ImageOps.fit(im, (1600, 800), Image.LANCZOS).save(CA / f'{slug}-art.jpg', quality=88)
    print('wrote', slug, flush=True)

if __name__ == '__main__':
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as ex:
        for f in [ex.submit(gen, s) for s in (sys.argv[1:] or ART)]:
            try: f.result()
            except Exception as e: print('fail', e)
