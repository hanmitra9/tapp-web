"""Campaign banners (1600x800) with real clip frames fanned behind the brand, like a film key art.

  python3 site/tools/campaign_banner/make.py [slug ...]      # writes site/assets/banners/<slug>-v5.jpg
  python3 site/tools/campaign_banner/make.py --list

Add a campaign to BANNERS below. `frames` are clip covers creators posted for the campaign (saved in ./assets);
a brand with no clips yet gets brand-colored phone cards with its mark instead. Keep faces of TAPP Talks out.
"""
import asyncio, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
SITE = HERE.parents[1]; A = SITE / 'assets'; IGA = SITE / 'tools' / 'ig_post' / 'assets'
U = lambda p: pathlib.Path(p).as_uri()
F = lambda k, n: [HERE / 'assets' / f'{k}-{i}.jpg' for i in range(1, n + 1)]

TAPP = dict(mark=A / 'tapp-mark-white.svg', card=('#0B48A8', '#3F8EF5'))   # blue TAPP tile above the title

ART = lambda k: HERE / 'assets' / f'{k}-art.jpg'   # key art from ai.py

BANNERS = {
  'ncs': dict(accent='#D21F3C', bg=ART('ncs-ig'), dim=0, plain=True),   # NCS 2 key visual from @official_noname
  'tapp-talks': dict(accent='#1F7BF2', bg=ART('tapp-talks-collage'), dim=0, plain=True, valign='top', title='TAPP TALKS'),
  'punya-siapa': dict(accent='#1F7BF2', bg=ART('punya-siapa'), dim=0, plain=True, title='PUNYA SIAPA?', title_y=100, title_px=112,
                      title_w=600, title_ls='.14em', ink='#15161C', title_shadow='0 0 1px rgba(0,0,0,.35),0 0 24px rgba(255,255,255,.35)'),
  'remix-atensi': dict(accent='#1F7BF2', bg=ART('remix-atensi'), dim=0, plain=True),
  'paradium': dict(accent='#2A6CFF', bg=ART('paradium-web'), dim=0, plain=True),   # paradium.id key visual + logo
  'halte-kopi': dict(accent='#F4B400', bg=ART('halte-kopi-ig'), dim=0, plain=True,
                     logo_top=A / 'brands' / 'halte-kopi-logo.png', sticker='Christmas Promo!'),
}

# fan of 7 cards across the banner: (x center, y top, width, rotation, z, dim)
FAN = [(150, 250, 250, -14, 1, .45), (400, 170, 280, -8, 2, .3), (620, 120, 300, -3, 3, .2), (800, 100, 320, 0, 4, .1),
       (980, 120, 300, 3, 3, .2), (1200, 170, 280, 8, 2, .3), (1450, 250, 250, 14, 1, .45)]

def card(i, spec, b):
    x, y, w, rot, z, dim = spec
    h = int(w * 16 / 9)
    if b.get('title'): dim = min(.75, dim + .25)      # keep the title readable over busy frames
    blur = 'filter:blur(1.5px);' if z == 1 else ''
    if b.get('frames'):
        fr = b['frames'][i % len(b['frames'])]
        inner = f'background:#000 url({U(fr)}) center/cover'
    else:
        c1, c2 = b['card']
        inner = (f'background:url({U(b["mark"])}) center 22%/40% no-repeat,radial-gradient(120% 80% at 30% 20%,{c2},{c1})')
    return (f'<div style="position:absolute;left:{x - w // 2}px;top:{y}px;width:{w}px;height:{h}px;transform:rotate({rot}deg);z-index:{z};'
            f'{blur}border-radius:{w * .12:.0f}px;padding:{w * .03:.0f}px;background:#15161c;box-shadow:0 40px 80px -20px rgba(0,0,0,.9),0 0 0 1px rgba(255,255,255,.08)">'
            f'<div style="position:relative;width:100%;height:100%;border-radius:{w * .1:.0f}px;overflow:hidden;{inner}">'
            f'<div style="position:absolute;inset:0;background:rgba(5,6,10,{dim})"></div></div></div>')

def cutout(slug, b):
    """People in the key art, cut out (rembg) and laid over the title so it sits behind them. Cached as assets/<slug>-fg.png."""
    out = HERE / 'assets' / f'{slug}-fg.png'
    if not out.exists():
        from rembg import remove, new_session
        from PIL import Image, ImageOps
        im = ImageOps.fit(Image.open(b['bg']).convert('RGB'), (1600, 800))
        remove(im, session=new_session('u2net_human_seg')).save(out)
    return out

def html(slug, b):
    ac = b['accent']
    centre = ''
    if b.get('logo'):
        centre += f'<img src="{U(b["logo"])}" style="height:{b.get("logo_h", 200)}px;filter:drop-shadow(0 20px 40px rgba(0,0,0,.8))">'
    if b.get('mark'):
        c1, c2 = b['card']
        centre += (f'<div style="width:150px;height:150px;border-radius:40px;margin-bottom:22px;background:url({U(b["mark"])}) center/62% no-repeat,linear-gradient(150deg,{c2},{c1});'
                   f'box-shadow:0 30px 60px -10px rgba(0,0,0,.9),0 0 90px -10px {b["accent"]},inset 0 2px 0 rgba(255,255,255,.35)"></div>')
    if b.get('title'):
        centre += (f'<div style="font:700 {150 if len(b["title"]) <= 11 else 128}px/0.95 IT;letter-spacing:-.045em;color:{b.get("ink", "#fff")};margin-top:{14 if b.get("logo") else 0}px;'
                   f'{"" if b.get("ink") else "text-shadow:0 10px 50px rgba(0,0,0,.85),0 2px 0 rgba(0,0,0,.4)"}">{b["title"]}</div>')
    if b.get('sub'):
        centre += f'<div style="margin-top:18px;font:500 30px G;color:rgba(255,255,255,.85);text-shadow:0 4px 20px rgba(0,0,0,.9)">{b["sub"]}</div>'
    if b.get('title_y'):
        mark = ''
        if b.get('mark'):
            c1, c2 = b['card']
            mark = (f'<div style="position:absolute;left:50%;top:28px;transform:translateX(-50%);z-index:8;width:96px;height:96px;border-radius:26px;'
                    f'background:url({U(b["mark"])}) center/62% no-repeat,linear-gradient(150deg,{c2},{c1});box-shadow:0 30px 60px -10px rgba(0,0,0,.9),0 0 90px -10px {b["accent"]}"></div>')
        centre = ''
        free = (mark + f'<div style="position:absolute;left:0;right:0;top:{b["title_y"]}px;z-index:8;text-align:center;font:{b.get("title_w", 800)} {b.get("title_px", 200)}px/0.9 IT;'
                f'letter-spacing:{b.get("title_ls", "-.05em")};color:{b.get("ink", "#fff")};text-shadow:{b.get("title_shadow", "0 10px 60px rgba(0,0,0,.6)")}">{b["title"]}</div>')
    else:
        free = ''
    if b.get('logo_top'):   # thumbnail style: brand logo big at the top centre, sticker bottom right
        free += (f'<img src="{U(b["logo_top"])}" style="position:absolute;left:50%;top:6px;transform:translateX(-50%);height:190px;z-index:9;'
                 f'filter:drop-shadow(4px 0 0 #fff) drop-shadow(-4px 0 0 #fff) drop-shadow(0 4px 0 #fff) drop-shadow(0 -4px 0 #fff) drop-shadow(0 12px 24px rgba(0,0,0,.4))">')
    if b.get('sticker'):
        free += (f'<div style="position:absolute;right:46px;bottom:34px;z-index:9;transform:rotate(-5deg);padding:14px 30px 16px;border-radius:18px;'
                 f'background:#FFD21F;border:6px solid #fff;box-shadow:0 14px 30px rgba(0,0,0,.35);font:800 54px/1 IT;letter-spacing:-.03em;color:#1A1205">{b["sticker"]}</div>')
    fg = f'<img src="{U(cutout(slug, b))}" style="position:absolute;inset:0;width:1600px;height:800px;z-index:9">' if b.get('fg') else ''
    wave = ''
    if b.get('wave'):
        import random; r = random.Random(4)
        bars = ''.join(f'<i style="display:block;width:6px;border-radius:3px;height:{r.randint(12, 90)}px;background:{ac if k % 5 else "#fff"}"></i>' for k in range(70))
        wave = f'<div style="position:absolute;left:0;right:0;bottom:70px;display:flex;gap:7px;align-items:center;justify-content:center;z-index:9;opacity:.9">{bars}</div>'
    tab = (f'''<div style="position:absolute;left:50%;top:0;transform:translateX(-50%);z-index:9;padding:14px 34px 16px;border-radius:0 0 22px 22px;background:rgba(8,9,13,.88);
  border:1px solid rgba(255,255,255,.12);border-top:none;font:600 22px G;letter-spacing:.14em;color:#fff"><span style="color:{ac}">{b['tab'].split(' · ')[0]}</span> {b['tab'].split(' · ')[1]}</div>''' if b.get('tab') else '')
    if b.get('side'):     # portrait video frame: blurred fill + the frame itself on the right, text on the left
        cards = (f'<div style="position:absolute;inset:-40px;background:url({U(b["bg"])}) center/cover;filter:blur(40px) brightness(.45)"></div>'
                 f'<div style="position:absolute;right:120px;top:0;width:450px;height:800px;background:url({U(b["bg"])}) center 20%/cover;'
                 f'-webkit-mask:linear-gradient(90deg,transparent,#000 18%,#000 82%,transparent)"></div>')
    elif b.get('bg'):
        cards = (f'<div style="position:absolute;inset:0;background:url({U(b["bg"])}) {b.get("bg_pos", "center")}/cover"></div>'
                 f'<div style="position:absolute;inset:0;background:rgba(4,5,8,{b.get("dim", .35)})"></div>')
    else:
        cards = ''.join(card(i, s, b) for i, s in enumerate(FAN))
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:IT;src:url('{U(A / "fonts/InterTight-Variable.woff2")}')}}
@font-face{{font-family:G;src:url('{U(A / "fonts/Geist-Variable.woff2")}')}}
*{{margin:0;padding:0;box-sizing:border-box}} body{{width:1600px;height:800px;overflow:hidden;position:relative;background:#07080c}}
</style></head><body>
<div style="position:absolute;inset:0;background:radial-gradient(70% 90% at 50% 40%,{ac}55,transparent 70%),radial-gradient(40% 60% at 50% 100%,{ac}40,transparent 70%)"></div>
{cards}
<div style="position:absolute;inset:0;z-index:7;{"display:none;" if b.get("plain") else ""}background:{"linear-gradient(90deg,rgba(4,5,8,.75),transparent 55%)," if b.get("side") or b.get("left") else "radial-gradient(44% 56% at 50% 52%,rgba(4,5,8,.62),rgba(4,5,8,.12) 70%,transparent),"}linear-gradient(180deg,rgba(4,5,8,.2),transparent 30%,transparent 62%,rgba(4,5,8,.92))"></div>
{tab}
<div style="position:absolute;inset:0;z-index:8;display:flex;flex-direction:column;justify-content:{'flex-start' if b.get('valign') == 'top' else 'center'};padding:{'120px 0 0' if b.get('valign') == 'top' else '0 0 20px'};{'align-items:flex-start;text-align:left;padding-left:120px' if b.get('side') or b.get('left') else 'align-items:center;text-align:center'}">{centre}</div>
{free}{fg}
{wave}
</body></html>'''

async def render(slugs):
    from playwright.async_api import async_playwright
    out = A / 'banners'; tmp = HERE / '.render'; tmp.mkdir(exist_ok=True)
    async with async_playwright() as p:
        exe = '/opt/pw-browsers/chromium'
        br = await p.chromium.launch(executable_path=exe if pathlib.Path(exe).exists() else None)
        pg = await br.new_page(viewport={'width': 1600, 'height': 800})
        for s in slugs:
            f = tmp / f'{s}.html'; f.write_text(html(s, BANNERS[s]))
            await pg.goto(f.as_uri()); await pg.wait_for_timeout(500)
            png = tmp / f'{s}.png'; await pg.screenshot(path=str(png))
            from PIL import Image
            Image.open(png).convert('RGB').save(out / f'{s}-v5.jpg', quality=88)
            print('wrote', out / f'{s}-v5.jpg')
        await br.close()

if __name__ == '__main__':
    args = sys.argv[1:]
    if args == ['--list']: print('\n'.join(BANNERS)); sys.exit()
    asyncio.run(render(args or list(BANNERS)))
