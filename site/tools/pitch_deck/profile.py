"""TAPP company profile: the deck sent ahead when chatting a brand (no presenter needed).

Reuses the brand deck's visual system and slides (make.py) and adds About, Services and Quality slides.
Never any money amounts beyond the public per-1.000-views model.

  python3 site/tools/pitch_deck/profile.py <out_dir>
Writes <out_dir>/slides/NN.png and <out_dir>/TAPP-Company-Profile.pptx (needs python-pptx + playwright).
"""
import asyncio, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import make as m  # builds the brand deck slides into m.S on import
from make import I, TT, IG, YT, fi, btile, T, BG, HUD, headc

def frame(body, bg=None):
    return m.frame(0, body, bg)

# · About ----------------------------------------------------------------------------------------
facts = [(I['pin'], 'Berbasis Di Indonesia', 'Jaringan creator clipper dan UGC lokal yang paham selera audiens Indonesia.'),
         (f'<span style="display:flex;gap:6px">{"".join(f"<span style=\'width:30px;height:30px;display:block\'>{s}</span>" for s in (TT, IG, YT))}</span>', 'TikTok · Instagram · YouTube', 'Satu campaign, tersebar di tiga platform short-form terbesar.'),
         (I['tag'], 'Bayar Per 1.000 Qualified Views', 'Brand hanya membayar views yang lolos verifikasi, bukan fee di depan.')]
ABOUT = frame(f'''
<div class="z" style="position:absolute;left:120px;top:200px;width:860px">
  <div class="k">Tentang TAPP</div>
  <h1 style="font-size:92px;margin-top:18px">Platform Creator,<br><span>Distribusi Konten</span></h1>
  <p class="lead" style="margin-top:32px;width:820px">TAPP menghubungkan brand dengan creator clipper dan UGC. Brand menyiapkan materi dan budget, creator memproduksi dan memposting dari akun mereka sendiri, dan brand hanya membayar views yang lolos verifikasi.</p>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:24px;margin-top:52px">
    <div class="card" style="padding:30px 32px"><div class="k" style="font-size:17px">Visi</div><div class="ct" style="font-size:26px;margin-top:10px;line-height:1.25">Setiap creator bisa jadi kanal distribusi brand.</div></div>
    <div class="card" style="padding:30px 32px"><div class="k" style="font-size:17px">Misi</div><div class="ct" style="font-size:26px;margin-top:10px;line-height:1.25">Promosi yang terasa organik, terukur, dan adil untuk creator.</div></div>
  </div>
</div>
<div class="z" style="position:absolute;left:1080px;right:120px;top:230px;display:flex;flex-direction:column;gap:28px">
 {''.join(f"""<div class="card{' hi' if i == 2 else ''}" style="padding:40px 38px;display:flex;gap:28px;align-items:center">
    <div class="ic" style="width:76px;height:76px;border-radius:22px;flex:none">{ic if i != 1 else '<span style="width:40px;height:40px;display:block">' + I['layers'] + '</span>'}</div>
    <div><div class="ct" style="font-size:29px">{t}</div><p class="cb" style="font-size:19px;margin-top:8px">{b}</p>
    {('<div style="margin-top:14px;color:rgba(255,255,255,.75)">' + ic + '</div>') if i == 1 else ''}</div></div>""" for i, (ic, t, b) in enumerate(facts))}
</div>''', BG(21, (75, 40, 1400, 'rgba(20,100,240,.38)'), (0, 120, 1200, 'rgba(10,50,130,.3)')))

# · Services -------------------------------------------------------------------------------------
svc = [(fi('<circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M20 4 8.1 15.9M14.5 14.5 20 20M8.1 8.1 12 12"/>'), 'Clipping',
        'Creator memotong materi brand menjadi klip pendek, lalu memostingnya dari akun masing-masing.',
        'Materi dari brand', ['Podcast', 'Event & live', 'Video panjang']),
       (fi('<path d="M23 7l-7 5 7 5V7z"/><rect x="1" y="5" width="15" height="14" rx="2"/>'), 'UGC',
        'Creator membuat konten orisinal dari brief brand: review, tutorial, storytelling, sampai edit pakai audio brand.',
        'Brief dari brand', ['Produk', 'F&B', 'Aplikasi']),
       (fi('<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0V4z"/><path d="M17 5h3v2a3 3 0 0 1-3 3M7 5H4v2a3 3 0 0 0 3 3"/>'), 'Challenge',
        'Kompetisi konten terbuka. Karya dengan performa terbaik mendapat hadiah, mendorong partisipasi massal.',
        'Tema dari brand', ['Launching', 'Hashtag campaign'])]
SERVICES = frame(headc('Layanan', 'Tiga Cara Brand', 'Bergerak Bersama Creator', 92, 130) + f'''
<div class="z" style="position:absolute;left:130px;right:130px;top:470px;display:grid;grid-template-columns:repeat(3,1fr);gap:30px">
 {''.join(f"""<div class="card{' hi' if i == 0 else ''}" style="padding:40px 40px 44px;height:490px;display:flex;flex-direction:column">{HUD if i == 0 else ''}
    <div style="display:flex;align-items:center;justify-content:space-between">
      <div class="ic" style="width:84px;height:84px;border-radius:24px"><span style="width:40px;height:40px;display:block">{ic}</span></div>
      <span style="font:600 18px G;color:rgba(255,255,255,.35)">0{i+1}</span></div>
    <div style="font:600 46px IT;letter-spacing:-.03em;margin-top:34px">{t}</div>
    <p class="cb" style="font-size:20px;margin-top:14px">{b}</p>
    <div style="margin-top:auto">
      <div style="font:500 16px G;color:#75B2F4">{src}</div>
      <div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:14px">{''.join(f'<span class="chip">{c}</span>' for c in chips)}</div></div>
  </div>""" for i, (ic, t, b, src, chips) in enumerate(svc))}
</div>
<div class="z c" style="position:absolute;left:0;right:0;bottom:50px;font:500 22px G;color:#A4CCF8">Clipping dan UGC dibayar per 1.000 views yang lolos verifikasi. Challenge memakai hadiah untuk karya terbaik.</div>''')

# · Quality --------------------------------------------------------------------------------------
qa = [(fi('<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="m16 11 2 2 4-4"/>'), 'Akun Terverifikasi', 'Creator membuktikan kepemilikan akun dengan kode unik di bio.'),
      (fi('<path d="M9 11l3 3L22 4"/><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/>'), 'Cek Brief Otomatis', 'Setiap klip ditonton dan dicocokkan dengan brief sebelum dibayar.'),
      (fi('<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>'), 'Review Tim TAPP', 'Klip yang meragukan diperiksa manual oleh tim.'),
      (fi('<path d="M4 9h16M4 15h16M10 3 8 21M16 3l-2 18"/>'), 'Hashtag Wajib', 'Hashtag campaign wajib di caption dan dilacak di tiga platform.')]
items = [('Hashtag campaign di caption', True), ('Produk terlihat jelas', True), ('Sebut nama brand', True), ('Ajakan ke link / promo', True), ('Durasi sesuai brief', True)]
QUALITY = frame(f'''
<div class="z" style="position:absolute;left:120px;top:190px;width:900px">
  <div class="k">Kontrol Kualitas</div>
  <h1 style="font-size:92px;margin-top:18px">Setiap Clip Dicek<br><span>Sebelum Dibayar</span></h1>
  <div style="margin-top:56px;display:grid;grid-template-columns:1fr 1fr;gap:24px">
   {''.join(f"""<div class="card" style="padding:30px 30px 32px"><div class="ic" style="width:60px;height:60px;border-radius:18px"><span style="width:28px;height:28px;display:block">{ic}</span></div>
     <div class="ct" style="font-size:27px;margin-top:22px">{t}</div><p class="cb" style="font-size:18px;margin-top:8px">{b}</p></div>""" for ic, t, b in qa)}
  </div>
</div>
<div class="card hi" style="position:absolute;left:1150px;top:210px;width:640px;z-index:3;padding:40px 42px">{HUD}
  <div style="display:flex;justify-content:space-between;align-items:center">
    <span style="display:flex;align-items:center;gap:14px">{btile(44, 13, T(22))}<span class="ct" style="font-size:26px">Cek Brief</span></span>
    <span class="chip" style="color:#5BE39A;border-color:rgba(52,208,122,.45)">Sesuai brief</span></div>
  <div style="margin-top:30px;border-radius:20px;overflow:hidden;height:250px;background:#000 url({m.B['hal']}) center/cover;position:relative">
    <div style="position:absolute;inset:0;background:linear-gradient(180deg,transparent 40%,rgba(0,0,0,.8))"></div>
    <div style="position:absolute;left:20px;bottom:18px;display:flex;align-items:center;gap:10px;font:600 17px G"><span style="width:22px;height:22px;display:block">{TT}</span>@creator.clips · 0:32</div></div>
  <div style="margin-top:26px;display:flex;flex-direction:column;gap:12px">
   {''.join(f"""<div style="display:flex;align-items:center;gap:14px;padding:14px 18px;border-radius:14px;background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.07);font:500 19px G">
     <span style="width:26px;height:26px;border-radius:50%;background:rgba(52,208,122,.15);display:flex;align-items:center;justify-content:center;flex:none"><span style="width:16px;height:16px;display:block;color:#34D07A">{I['check']}</span></span>{t}</div>""" for t, _ in items)}
  </div>
</div>
<div style="position:absolute;right:130px;bottom:30px;font:italic 400 15px G;color:rgba(255,255,255,.3);z-index:4">Ilustrasi hasil cek brief</div>''',
  BG(23, (78, 45, 1300, 'rgba(20,100,240,.4)'), (0, 120, 1200, 'rgba(10,50,130,.3)')))

# · Track record: TAPP Talks (real data from the TAPP system; refresh before sending) ----------------
TR_ASOF = '22 Des 2026'
TR_DAYS = [('11/12', 497), ('12/12', 658), ('13/12', 731), ('14/12', 2212), ('15/12', 5490), ('16/12', 13013),
           ('17/12', 14881), ('18/12', 16273), ('19/12', 16792), ('20/12', 17294), ('21/12', 17722), ('22/12', 18465)]
TR_CPM = 3000                    # creator rate per 1.000 qualified views
TR_PAID, TR_HASHTAG_VIEWS = 24546, 18465  # paid to creators so far / all #tappcreators views (only the ratio is shown)
TR_ECPM = round(TR_PAID / TR_HASHTAG_VIEWS * 1000)
rp = lambda n: 'Rp' + f'{n:,}'.replace(',', '.')
TR_KPI = [('54', 'Video ber-#tappcreators'), ('18,5 rb', 'Views hashtag'), ('15', 'Creator bergabung'),
          ('7,7%', 'Engagement rate klip'), ('4,0 rb', 'Views klip teratas'), (rp(TR_ECPM), 'CPM efektif')]
TR_HI = 5
def tr_chart(w=1600, h=190):
    mx = max(v for _, v in TR_DAYS) * 1.08
    pts = [(i * w / (len(TR_DAYS) - 1), h - v / mx * h) for i, (_, v) in enumerate(TR_DAYS)]
    line = 'M' + ' L'.join(f'{x:.0f} {y:.0f}' for x, y in pts)
    grid = ''.join(f'<line x1="0" x2="{w}" y1="{y}" y2="{y}" stroke="rgba(255,255,255,.06)"/>' for y in (0, h / 2, h))
    dots = ''.join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="5" fill="#0A0B10" stroke="#6AAEFF" stroke-width="3"/>' for x, y in pts[:-1])
    lx, ly = pts[-1]
    labels = ''.join(f'<text x="{x:.0f}" y="{h + 34}" text-anchor="middle" fill="rgba(255,255,255,.4)" font-size="16" font-family="G">{d}</text>' for (d, _), (x, _) in zip(TR_DAYS, pts))
    return (f'<svg viewBox="0 -20 {w} {h + 60}" style="width:100%;height:{h + 60}px;overflow:visible">'
            f'<defs><linearGradient id="tra" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3C8DFF" stop-opacity=".45"/><stop offset="1" stop-color="#3C8DFF" stop-opacity="0"/></linearGradient></defs>'
            f'{grid}<path d="{line} L{w} {h} L0 {h} Z" fill="url(#tra)"/><path d="{line}" fill="none" stroke="#6AAEFF" stroke-width="4" stroke-linejoin="round"/>{dots}'
            f'<circle cx="{lx:.0f}" cy="{ly:.0f}" r="10" fill="#fff" stroke="#3C8DFF" stroke-width="5"/>{labels}</svg>')
TRACK = frame(f'''
<div class="z" style="position:absolute;left:120px;top:150px;width:980px">
  <div class="k">Track Record</div>
  <h1 style="font-size:84px;margin-top:16px">TAPP Talks,<br><span>Campaign Pertama Kami</span></h1>
  <p class="lead" style="margin-top:22px;width:920px;font-size:22px">Creator memotong 4 video podcast TAPP Talks jadi klip pendek dan memostingnya dengan hashtag #tappcreators.</p>
</div>
<div class="card" style="position:absolute;left:1200px;right:120px;top:150px;height:280px;z-index:3;overflow:hidden">
  <div style="height:120px;background:url({m.B['mega']}) 70% 50%/cover"></div>
  <div style="padding:20px 28px;display:grid;grid-template-columns:1fr 1fr;gap:14px 20px;font:500 17px G">
    {''.join(f'<div><div style="color:rgba(255,255,255,.45);font-size:14px">{k}</div><div style="margin-top:4px">{v}</div></div>' for k, v in [('Tipe', 'Clipping'), ('CPM', rp(TR_CPM) + ' / 1.000 qualified views'), ('Hashtag', '#tappcreators'), ('Klip diposting di', 'TikTok')])}
  </div></div>
<div class="z" style="position:absolute;left:120px;right:120px;top:470px;display:grid;grid-template-columns:repeat(6,1fr);gap:18px">
 {''.join(f"""<div class="card{' hi' if i == TR_HI else ''}" style="padding:24px 24px"><div style="font:600 46px IT;letter-spacing:-.04em;{'' if i == TR_HI else 'color:#F4F4F5'}"{' class="gr"' if i == TR_HI else ''}>{v}</div>
   <div style="font:500 17px G;color:rgba(255,255,255,.55);margin-top:6px">{l}</div></div>""" for i, (v, l) in enumerate(TR_KPI))}
</div>
<div class="card hi" style="position:absolute;left:120px;right:120px;top:640px;height:360px;z-index:3;padding:26px 40px">{HUD}
  <div style="display:flex;justify-content:space-between;align-items:center">
    <span class="ct" style="font-size:24px">Views hashtag #tappcreators per hari</span>
    <span class="chip" style="color:#A4CCF8;border-color:rgba(84,160,241,.4)">497 &rarr; 18.465 views dalam 12 hari</span></div>
  <div style="margin-top:18px">{tr_chart()}</div>
</div>
<div style="position:absolute;left:120px;right:120px;bottom:30px;font:italic 400 15px G;color:rgba(255,255,255,.35);z-index:4">Data sistem TAPP per {TR_ASOF}. Views hashtag mencakup semua video TikTok ber-#tappcreators; engagement rate dari 19 klip yang disubmit. CPM efektif = total dibayar ke creator ÷ seluruh views hashtag × 1.000; 15 klip masih direview.</div>''',
  BG(25, (50, 70, 1600, 'rgba(20,100,240,.35)'), (50, -10, 1400, 'rgba(10,50,130,.3)')))

# · Assemble -------------------------------------------------------------------------------------
base = dict(zip(['cover', 'problem', 'solution', 'compare', 'how', 'qualified', 'budget', 'fee', 'dash', 'report', 'uses', 'brands', 'pilot', 'next', 'cta'], m.S))
ORDER = [
  ('cover', 'TAPP: clip organik, bayar yang terbukti'),
  (ABOUT, 'Tentang TAPP'),
  ('problem', 'Perhatian audiens makin mahal'),
  ('solution', 'Satu materi, jadi banyak clip'),
  (SERVICES, 'Layanan: Clipping, UGC, Challenge'),
  ('how', 'Cara kerja'),
  ('qualified', 'Bayar hanya views yang lolos verifikasi'),
  (QUALITY, 'Setiap clip dicek sebelum dibayar'),
  ('budget', 'Kontrol budget'),
  ('fee', 'Model biaya'),
  ('dash', 'Dashboard brand'),
  ('report', 'Laporan otomatis'),
  ('uses', 'Cocok untuk'),
  (TRACK, 'Track record: TAPP Talks'),
  ('brands', 'Campaign di TAPP'),
  ('cta', 'Hubungi TAPP'),
]
SLIDES = []
for n, (src, title) in enumerate(ORDER, 1):
    html = base.get(src, src).replace('Brand Deck 2026', 'Company Profile 2026')
    html = re.sub(r'<div class="pg"><b>\d+</b>', f'<div class="pg"><b>{n:02d}</b>', html)
    SLIDES.append((html.replace('@@TOTAL@@', str(len(ORDER))), title))

async def render(out):
    from playwright.async_api import async_playwright
    (out / 'slides').mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        exe = '/opt/pw-browsers/chromium'
        b = await p.chromium.launch(executable_path=exe if pathlib.Path(exe).exists() else None)
        pg = await b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=2)
        for i, (html, _) in enumerate(SLIDES, 1):
            f = out / 'slides' / f'{i:02d}.html'; f.write_text(html)
            await pg.goto(f.as_uri()); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(300)
            await pg.screenshot(path=str(out / 'slides' / f'{i:02d}.png'))
        await b.close()

def pack(out):
    from pptx import Presentation
    from pptx.util import Emu
    from PIL import Image
    prs = Presentation(); prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)
    links = {len(SLIDES): [((0.40, 0.70, 0.20, 0.085), 'https://tappcreators.com/meeting.html')]}
    for i, (_, title) in enumerate(SLIDES, 1):
        png = out / 'slides' / f'{i:02d}.png'; jpg = out / 'slides' / f'{i:02d}.jpg'
        Image.open(png).convert('RGB').save(jpg, quality=90)
        s = prs.slides.add_slide(prs.slide_layouts[6])
        pic = s.shapes.add_picture(str(jpg), 0, 0, prs.slide_width, prs.slide_height)
        pic.name = title; pic._element.nvPicPr.cNvPr.set('descr', title)
        for (x, y, w, h), url in links.get(i, []):
            r = s.shapes.add_shape(1, int(prs.slide_width * x), int(prs.slide_height * y), int(prs.slide_width * w), int(prs.slide_height * h))
            r.fill.background(); r.line.fill.background(); r.click_action.hyperlink.address = url; r.name = 'Link'
    prs.core_properties.title = 'TAPP Creators — Company Profile'
    prs.save(out / 'TAPP-Company-Profile.pptx')

if __name__ == '__main__':
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'profile_out').resolve()
    asyncio.run(render(out)); pack(out); print('wrote', out / 'TAPP-Company-Profile.pptx')
