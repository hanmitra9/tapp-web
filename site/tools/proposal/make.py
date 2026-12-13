#!/usr/bin/env python3
"""Formal brand proposal (A4 PDF, Indonesian letter style) for TAPP.

usage: make.py OUT_DIR [--for "Nama Brand"] [--nomor 001] [--penanda "Nama"] [--jabatan Founder] [--kota Kota]
No money amounts by design: rates are agreed at the meeting.
"""
import argparse, datetime, html, pathlib, base64, io

ROOT = pathlib.Path(__file__).resolve().parents[2]
A = ROOT / 'assets'
p = argparse.ArgumentParser()
p.add_argument('out')
p.add_argument('--for', dest='brand', default='')
p.add_argument('--nomor', default='001')
p.add_argument('--penanda', default='')
p.add_argument('--jabatan', default='Founder TAPP')
p.add_argument('--kota', default='')
a = p.parse_args()

E = html.escape
BLUE, NAVY = '#0C6ED7', '#0B2A55'
BULAN = 'Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember'.split()
ROMAWI = 'I II III IV V VI VII VIII IX X XI XII'.split()
d = datetime.date.today()
TGL = f'{d.day} {BULAN[d.month-1]} {d.year}'
TEMPAT_TGL = f'{a.kota}, {TGL}' if a.kota else TGL
NOMOR = f'{a.nomor}/TAPP/PRP/{ROMAWI[d.month-1]}/{d.year}'
BRAND = E(a.brand) if a.brand else '……………………………'
BR = E(a.brand) if a.brand else 'Brand'
SIGN = E(a.penanda) if a.penanda else '……………………………'

mark_w = (A / 'tapp-mark-white.svg').read_text()
def tile(px):
    b64 = base64.b64encode(mark_w.encode()).decode()
    return (f'<div style="width:{px}px;height:{px}px;border-radius:{px*.24:.0f}px;background:linear-gradient(160deg,#3D93F0,{BLUE} 60%,#0A57AD);'
            f'display:flex;align-items:center;justify-content:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">'
            f'<img src="data:image/svg+xml;base64,{b64}" style="width:{px*.58:.0f}px"></div>')

SERIF = "'Liberation Serif','Tinos','FreeSerif','Times New Roman',serif"
SANS = "'Inter','Liberation Sans',sans-serif"

# ---- running header / footer (Chromium header templates: inline styles only) ----
HEADER = f'''<div style="width:100%;margin:0 14mm;font-family:{SANS};-webkit-print-color-adjust:exact">
 <div style="display:flex;align-items:center;gap:14px;padding-bottom:7px">
  {tile(64)}
  <div style="flex:1;text-align:center">
   <div style="font:800 32px {SANS};letter-spacing:8px;color:{NAVY}">TAPP</div>
   <div style="font:600 13px {SANS};color:{NAVY};margin-top:1px">Platform Distribusi Clip Berbasis Creator</div>
   <div style="font:400 11px {SANS};color:#444;margin-top:2px">tappcreators.com &nbsp;·&nbsp; WhatsApp +62 823-2916-0953 &nbsp;·&nbsp; Instagram @tappcreators</div>
  </div>
  <div style="width:64px"></div>
 </div>
 <div style="height:3px;background:{NAVY}"></div><div style="height:1px;background:{NAVY};margin-top:2px"></div>
</div>'''
FOOTER = f'''<div style="width:100%;margin:0 14mm;font-family:{SERIF};font-size:11px;color:#555;display:flex;align-items:center;gap:10px">
 <div style="flex:1;height:1px;background:#999"></div><i>tappcreators.com</i><div style="flex:1;height:1px;background:#999"></div>
 <span style="width:40px;text-align:right">Hal. <span class="pageNumber"></span></span></div>'''

CSS = f'''
*{{box-sizing:border-box}}
body{{margin:0;font-family:{SERIF};font-size:12pt;line-height:1.6;color:#111}}
.pg{{page-break-after:always}} .pg:last-child{{page-break-after:auto}}
h2{{font-size:12.5pt;margin:18pt 0 6pt;display:flex;gap:14pt;page-break-after:avoid}}
h2 .n{{width:28pt;flex:none}}
h3{{font-size:12pt;margin:10pt 0 4pt 42pt;page-break-after:avoid}}
.in{{margin-left:42pt}} p{{margin:0 0 6pt;text-align:justify}} .ind{{text-indent:28pt}}
ul,ol{{margin:2pt 0 8pt 42pt;padding-left:18pt}} li{{margin:2pt 0;text-align:justify}}
table.t{{border-collapse:collapse;width:calc(100% - 42pt);margin:6pt 0 10pt 42pt;font-size:11pt;line-height:1.45;page-break-inside:avoid}}
table.t th,table.t td{{border:1px solid #333;padding:5pt 7pt;vertical-align:top;text-align:left}}
table.t th{{background:#E8EEF7;-webkit-print-color-adjust:exact;print-color-adjust:exact;text-align:center}}
.kv td{{padding:1pt 6pt 1pt 0;vertical-align:top}}
.title{{text-align:center;font-weight:700;font-size:13pt;line-height:1.5;margin:4pt 0 14pt}}
.sig{{display:flex;justify-content:space-around;text-align:center;margin-top:22pt;page-break-inside:avoid}}
.sig .b{{width:44%}} .sig .sp{{height:70pt}} .sig .nm{{font-weight:700;text-decoration:underline}}
.line{{display:inline-block;border-bottom:1px solid #222;flex:1;height:14pt}}
.f{{display:flex;gap:6pt;margin:5pt 0 5pt 0;align-items:flex-end}} .f .l{{width:150pt;flex:none}}
.box{{display:inline-block;width:10pt;height:10pt;border:1px solid #222;margin:0 4pt -1pt 0}}
.toc td{{padding:3pt 0}} .toc .dots{{border-bottom:1px dotted #555;width:100%}}
'''

def page(body): return f'<section class="pg">{body}</section>'

# ---------------- cover (separate PDF, no header) ----------------
COVER = f'''<!doctype html><meta charset="utf-8"><style>{CSS}
@page{{size:A4;margin:0}}
.cv{{height:297mm;padding:34mm 22mm 26mm;display:flex;flex-direction:column;align-items:center;text-align:center;position:relative}}
</style><div class="cv">
 <div style="position:absolute;left:0;right:0;top:0;height:9mm;background:{NAVY};-webkit-print-color-adjust:exact"></div>
 <div style="font:700 26pt {SERIF};letter-spacing:2pt">PROPOSAL</div>
 <div style="font:700 19pt {SERIF};margin-top:6pt">KERJA SAMA CAMPAIGN CLIPPING</div>
 <div style="font:400 13pt {SERIF};margin-top:6pt">Distribusi Konten Organik Berbasis Qualified Views</div>
 <div style="margin:52pt 0 18pt">{tile(190)}</div>
 <div style="font:800 34pt {SANS};letter-spacing:12pt;color:{NAVY};margin-left:12pt">TAPP</div>
 <div style="font:400 12pt {SERIF};margin-top:2pt">Platform Distribusi Clip Berbasis Creator</div>
 <div style="margin-top:auto">
  <div style="font:400 12pt {SERIF}">Diajukan kepada:</div>
  <div style="font:700 15pt {SERIF};margin:4pt 0 26pt">{BRAND}</div>
  <div style="font:700 12pt {SERIF}">CONTACT PERSON :</div>
  <div style="font:400 12pt {SERIF}">WhatsApp: +62 823-2916-0953</div>
  <div style="font:400 12pt {SERIF}">Website: tappcreators.com &nbsp;|&nbsp; Instagram: @tappcreators</div>
  <div style="font:700 12pt {SERIF};margin-top:16pt">{d.year}</div>
 </div>
 <div style="position:absolute;left:0;right:0;bottom:0;height:9mm;background:{NAVY};-webkit-print-color-adjust:exact"></div>
</div>'''

def sig(left_title, left_name, right_title, right_name, left_sub='', right_sub=''):
    return f'''<div class="sig"><div class="b">{left_title}<div class="sp"></div><div class="nm">{left_name}</div>{left_sub}</div>
<div class="b">{right_title}<div class="sp"></div><div class="nm">{right_name}</div>{right_sub}</div></div>'''

# ---------------- surat pengantar ----------------
SURAT = page(f'''
<p style="text-align:right;margin-top:4pt">{TEMPAT_TGL}</p>
<table class="kv" style="margin:14pt 0 18pt">
<tr><td style="width:70pt">Nomor</td><td>:</td><td>{NOMOR}</td></tr>
<tr><td>Lampiran</td><td>:</td><td>1 (satu) berkas proposal</td></tr>
<tr><td>Kepada</td><td>:</td><td>Yth. Pimpinan {BRAND}<br>di Tempat</td></tr>
<tr><td>Hal</td><td>:</td><td><b>Penawaran Kerja Sama Campaign Clipping</b></td></tr></table>
<p>Dengan hormat,</p>
<p class="ind">Seiring berubahnya cara masyarakat menemukan produk melalui video pendek di TikTok, Instagram, dan YouTube, kami dari <b>TAPP</b>, platform distribusi clip berbasis creator, bermaksud menawarkan kerja sama kepada {BR} dalam bentuk <b>campaign clipping</b>.</p>
<p class="ind">Melalui kerja sama ini, materi {BR} akan diolah menjadi banyak clip pendek oleh creator terverifikasi dan diposting dari akun mereka masing-masing. {BR} hanya membayar views yang lolos verifikasi, dengan budget yang dikunci sejak awal serta laporan yang dapat dipantau setiap hari.</p>
<p class="ind">Sebagai bahan pertimbangan, bersama surat ini kami lampirkan proposal kerja sama yang memuat mekanisme, lingkup kerja, model biaya, dan usulan campaign pilot. Kami berharap dapat menjadwalkan pertemuan untuk membahas penawaran ini lebih lanjut.</p>
<p class="ind">Demikian surat ini kami sampaikan. Atas perhatian dan kesempatan yang Bapak/Ibu berikan, kami ucapkan terima kasih.</p>
<div class="sig" style="justify-content:flex-end"><div class="b">Hormat kami,<br>TAPP<div class="sp"></div><div class="nm">{SIGN}</div>{E(a.jabatan)}</div></div>
''')

# ---------------- content sections ----------------
S = []
def sec(title, body): S.append((title, body))

sec('PENDAHULUAN', f'''
<h3>A. Latar Belakang</h3>
<p class="in ind">Video pendek telah menjadi salah satu cara utama masyarakat Indonesia menemukan produk, tempat, dan layanan baru. Konten yang terasa organik, dibuat oleh orang biasa dan tersebar lewat algoritma, cenderung lebih dipercaya dibandingkan iklan yang secara jelas ditandai sebagai iklan.</p>
<p class="in ind">Namun, cara distribusi yang umum digunakan brand masih memiliki keterbatasan. Iklan berbayar mudah dilewati dan budget tetap terpakai meskipun hasilnya kecil. Endorse influencer dikenakan biaya tetap per posting berapa pun views yang dihasilkan, dan hanya menjangkau satu atau beberapa akun. Di sisi lain, views palsu dan bot sulit diperiksa, sementara laporan sering kali hanya berupa tangkapan layar.</p>
<p class="in ind">TAPP hadir untuk menjawab tantangan tersebut dengan model distribusi melalui banyak creator sekaligus, dengan biaya yang mengikuti hasil yang terverifikasi.</p>
<h3>B. Tentang TAPP</h3>
<p class="in ind">TAPP adalah platform yang mempertemukan brand dengan creator terverifikasi untuk mendistribusikan materi brand dalam bentuk clip pendek di TikTok, Instagram, dan YouTube. Seluruh proses, mulai dari pembukaan campaign, pengumpulan clip, verifikasi views, hingga pelaporan, dijalankan melalui sistem TAPP dan dapat dipantau oleh brand secara langsung.</p>''')

sec('MAKSUD DAN TUJUAN', f'''
<h3>A. Maksud</h3>
<p class="in ind">Proposal ini dimaksudkan sebagai penawaran resmi kerja sama campaign clipping antara TAPP dan {BR}.</p>
<h3>B. Tujuan</h3>
<ul><li>Memperluas jangkauan materi {BR} melalui banyak akun creator secara bersamaan.</li>
<li>Menghadirkan konten yang terasa organik sehingga lebih mudah diterima audiens.</li>
<li>Memastikan biaya distribusi sebanding dengan hasil, yaitu hanya untuk views yang lolos verifikasi.</li>
<li>Memberikan transparansi penuh melalui dashboard dan laporan harian.</li></ul>''')

sec('LAYANAN DAN MEKANISME KERJA', f'''
<p class="in ind">Satu materi dari {BR} diolah menjadi banyak clip oleh banyak creator, kemudian diposting dari akun creator masing-masing. Mekanisme kerjanya adalah sebagai berikut:</p>
<ol><li><b>Brief dan materi.</b> Brand menyerahkan materi (video, podcast, atau foto), aturan konten, serta platform tujuan.</li>
<li><b>Pembukaan campaign.</b> Campaign dibuka di TAPP dan diambil oleh creator terverifikasi.</li>
<li><b>Pembuatan dan posting clip.</b> Creator membuat clip dari materi brand dan mempostingnya di TikTok, Instagram, atau YouTube.</li>
<li><b>Verifikasi views.</b> Sistem menyaring views yang tidak wajar, seperti bot, views palsu, dan akun yang tidak relevan. Hanya <i>qualified views</i> yang dihitung.</li>
<li><b>Penggunaan budget.</b> Budget terpakai sesuai jumlah qualified views. Ketika budget habis, campaign berhenti secara otomatis.</li></ol>
<table class="t"><tr><th style="width:26%">Aspek</th><th style="width:24%">Iklan Berbayar</th><th style="width:24%">Endorse Influencer</th><th>TAPP</th></tr>
<tr><td>Dasar pembayaran</td><td>Per tayang atau klik</td><td>Fee tetap per posting</td><td>Per 1.000 qualified views</td></tr>
<tr><td>Kesan di audiens</td><td>Ditandai sebagai iklan</td><td>Terasa organik</td><td>Terasa organik, dari akun creator</td></tr>
<tr><td>Jika views sedikit</td><td>Budget tetap terpakai</td><td>Fee tetap dibayar</td><td>Hanya membayar yang tercapai</td></tr>
<tr><td>Jumlah akun</td><td>Akun brand saja</td><td>Satu atau beberapa</td><td>Banyak creator sekaligus</td></tr>
<tr><td>Bot dan views palsu</td><td>Diatur platform</td><td>Sulit diperiksa</td><td>Disaring sebelum dibayar</td></tr>
<tr><td>Laporan</td><td>Dashboard iklan</td><td>Tangkapan layar creator</td><td>Dashboard dan laporan harian</td></tr></table>''')

sec('LINGKUP KERJA', f'''
<p class="in ind">Dalam kerja sama ini, TAPP menyediakan layanan sebagai berikut:</p>
<table class="t"><tr><th style="width:5%">No</th><th style="width:30%">Layanan</th><th>Keterangan</th></tr>
<tr><td>1</td><td>Penyusunan campaign</td><td>Brief, aturan konten, platform, dan durasi disusun bersama brand</td></tr>
<tr><td>2</td><td>Distribusi clip</td><td>Clip dibuat dan diposting oleh creator terverifikasi TAPP</td></tr>
<tr><td>3</td><td>Verifikasi views</td><td>Penyaringan bot dan views tidak wajar sebelum dibayar</td></tr>
<tr><td>4</td><td>Dashboard brand</td><td>Akses realtime ke jumlah clip, views, dan budget terpakai</td></tr>
<tr><td>5</td><td>Laporan harian</td><td>Ringkasan performa dikirim melalui email setiap hari</td></tr>
<tr><td>6</td><td>Laporan akhir</td><td>Rekapitulasi hasil campaign dan sisa budget</td></tr>
<tr><td>7</td><td>Account manager</td><td>Satu narahubung untuk koordinasi selama campaign</td></tr></table>''')

sec('MODEL BIAYA', f'''
<p class="in ind">Brand hanya membayar views yang lolos verifikasi. Biaya views dihitung dengan rumus:</p>
<p style="text-align:center;margin:10pt 0 12pt;font-weight:700">Biaya Views = (Qualified Views ÷ 1.000) × Tarif Campaign</p>
<table class="t"><tr><th style="width:5%">No</th><th style="width:26%">Komponen</th><th>Keterangan</th></tr>
<tr><td>1</td><td>Setoran budget</td><td>Brand menentukan besaran budget campaign dan menyetorkannya di awal</td></tr>
<tr><td>2</td><td>Biaya layanan</td><td>Sebagian kecil dari setoran untuk layanan TAPP: creator, verifikasi, anti-bot, dan account manager</td></tr>
<tr><td>3</td><td>Budget views</td><td>Sisa setoran yang digunakan hanya untuk qualified views</td></tr>
<tr><td>4</td><td>Pengembalian sisa</td><td>Budget views yang tidak terpakai saat campaign selesai dikembalikan kepada brand</td></tr></table>
<p class="in ind">Besaran tarif per 1.000 views dan biaya layanan disepakati dalam pertemuan, disesuaikan dengan platform, kategori konten, dan brief campaign.</p>''')

sec('USULAN CAMPAIGN PILOT', f'''
<p class="in ind">Sebagai langkah awal, kami mengusulkan pelaksanaan satu campaign pilot dengan risiko yang kecil bagi {BR}, dengan ketentuan sebagai berikut:</p>
<ol><li><b>Budget kecil terlebih dahulu.</b> Campaign dimulai dengan budget yang nyaman bagi brand, dan tetap hanya membayar views yang lolos verifikasi.</li>
<li><b>Satu materi, satu tujuan.</b> Fokus pada satu produk atau promo agar hasilnya mudah dievaluasi.</li>
<li><b>Pengukuran biaya per view.</b> Biaya per qualified view dibandingkan dengan channel yang telah digunakan brand.</li>
<li><b>Keputusan lanjutan.</b> Apabila hasilnya sesuai, budget dapat ditingkatkan. Apabila tidak, sisa budget dikembalikan.</li></ol>''')

sec('JADWAL PELAKSANAAN', f'''
<p class="in ind">Perkiraan jadwal pelaksanaan campaign pilot adalah sebagai berikut:</p>
<table class="t"><tr><th style="width:5%">No</th><th style="width:24%">Tahap</th><th style="width:20%">Waktu</th><th>Kegiatan</th></tr>
<tr><td>1</td><td>Pertemuan awal</td><td>Hari ke-1</td><td>Penyepakatan tujuan, audiens, platform, dan tarif</td></tr>
<tr><td>2</td><td>Brief dan budget</td><td>Hari ke-2 s.d. 3</td><td>Penyerahan materi, aturan konten, dan setoran budget</td></tr>
<tr><td>3</td><td>Campaign berjalan</td><td>Hari ke-3 s.d. 5</td><td>Creator mulai mengambil campaign dan memposting clip</td></tr>
<tr><td>4</td><td>Pelaporan</td><td>Setiap hari</td><td>Dashboard realtime dan laporan harian melalui email</td></tr>
<tr><td>5</td><td>Evaluasi</td><td>Akhir campaign</td><td>Laporan akhir dan pengembalian sisa budget</td></tr></table>
<p class="in ind"><i>Jadwal di atas merupakan perkiraan dan dapat menyesuaikan kesiapan materi dari brand.</i></p>''')

sec('HAK DAN KEWAJIBAN PARA PIHAK', f'''
<h3>A. Kewajiban TAPP</h3>
<ul><li>Menyiapkan campaign dan membukanya untuk creator terverifikasi.</li>
<li>Memastikan clip sesuai dengan aturan konten yang telah disepakati.</li>
<li>Menyaring views yang tidak wajar sebelum diperhitungkan sebagai biaya.</li>
<li>Menyediakan dashboard, laporan harian, dan laporan akhir.</li>
<li>Mengembalikan sisa budget views yang tidak terpakai.</li></ul>
<h3>B. Kewajiban {BR}</h3>
<ul><li>Menyerahkan materi dan brief sebelum campaign dimulai.</li>
<li>Menyetorkan budget campaign di awal sesuai kesepakatan.</li>
<li>Memberikan masukan atau persetujuan konten apabila diperlukan.</li>
<li>Menunjuk satu narahubung untuk koordinasi.</li></ul>
<h3>C. Hak Para Pihak</h3>
<ul><li>{BR} berhak memantau hasil campaign secara realtime dan meminta penurunan clip yang melanggar aturan konten.</li>
<li>TAPP berhak menghentikan campaign secara otomatis ketika budget views telah habis.</li></ul>''')

sec('KETENTUAN UMUM', '''
<ol><li>Budget yang tidak terpakai pada akhir campaign dikembalikan kepada brand.</li>
<li>Campaign berhenti secara otomatis ketika budget views habis.</li>
<li>Clip yang melanggar aturan konten tidak diperhitungkan dan dapat diminta untuk diturunkan.</li>
<li>Tarif, durasi, dan aturan konten dituangkan dalam kesepakatan tertulis sebelum campaign dimulai.</li>
<li>Hal-hal yang belum diatur dalam proposal ini akan ditentukan berdasarkan kesepakatan kedua belah pihak.</li></ol>''')

sec('PENUTUP', f'''
<p class="in ind">Demikian proposal ini kami sampaikan kepada Bapak/Ibu. Kami berharap proposal ini dapat menjadi bahan pertimbangan bagi {BR} untuk menjalin kerja sama dengan TAPP. Kami terbuka untuk berdiskusi lebih lanjut dan menyesuaikan penawaran ini dengan kebutuhan {BR}.</p>
<p class="in ind">Untuk menjadwalkan pertemuan, Bapak/Ibu dapat menghubungi kami melalui WhatsApp +62 823-2916-0953 atau melalui tappcreators.com/meeting.html. Atas perhatian dan kerja samanya, kami ucapkan terima kasih.</p>
<p style="text-align:right;margin-top:14pt">{TEMPAT_TGL}</p>
<div class="sig" style="justify-content:flex-end"><div class="b">Hormat kami,<br>TAPP<div class="sp"></div><div class="nm">{SIGN}</div>{E(a.jabatan)}</div></div>''')

toc = ''.join(f'<tr><td style="width:34pt">{ROMAWI[i]}.</td><td style="white-space:nowrap;padding-right:6pt">{' '.join(w if w in ('dan','para') else w.capitalize() for w in t.lower().split())}</td></tr>' for i, (t, _) in enumerate(S))
DAFTAR = page(f'''<div class="title">DAFTAR ISI</div>
<table class="toc" style="width:100%;border-collapse:collapse">
<tr><td></td><td style="padding-right:6pt">Surat Pengantar</td></tr>{toc}
<tr><td></td><td style="padding-right:6pt">Lampiran: Formulir Kesepakatan Kerja Sama</td></tr></table>''')

BODY = page('<div class="title">PROPOSAL KERJA SAMA<br>CAMPAIGN CLIPPING TAPP</div>' +
            ''.join(('<div style="page-break-inside:avoid">' if t == 'PENUTUP' else '<div>') + f'<h2><span class="n">{ROMAWI[i]}.</span>{t}</h2>{b}</div>' for i, (t, b) in enumerate(S)))

def f(label, val=''):
    return f'<div class="f"><span class="l">{label}</span>:<span class="line">{val}</span></div>'
FORM = page(f'''<div class="title">LAMPIRAN<br>FORMULIR KESEPAKATAN KERJA SAMA</div>
<p>Berdasarkan Proposal Kerja Sama Campaign Clipping TAPP Nomor {NOMOR}, kami yang bertanda tangan di bawah ini:</p>
{f('Nama Perusahaan / Brand', BRAND if a.brand else '')}{f('Alamat')}{f('Nama Penanggung Jawab')}{f('Jabatan')}{f('No. Telepon / WhatsApp')}{f('Email')}
<p style="margin-top:12pt">Menyatakan bersedia melaksanakan campaign clipping bersama TAPP dengan rincian:</p>
<div class="f"><span class="l">Jenis Kerja Sama</span>:<span style="flex:1"><span class="box"></span>Campaign Pilot &nbsp;&nbsp;&nbsp; <span class="box"></span>Campaign Reguler</span></div>
<div class="f"><span class="l">Platform</span>:<span style="flex:1"><span class="box"></span>TikTok &nbsp;&nbsp;&nbsp; <span class="box"></span>Instagram &nbsp;&nbsp;&nbsp; <span class="box"></span>YouTube</span></div>
{f('Produk / Materi')}{f('Periode Campaign')}{f('Tarif per 1.000 Views')}{f('Budget Campaign')}{f('Keterangan Lain')}
<p style="margin-top:12pt">Tarif dan budget diisi sesuai hasil pertemuan kedua belah pihak. Formulir ini menjadi dasar penyusunan kesepakatan tertulis sebelum campaign dimulai.</p>
<p style="text-align:right;margin-top:10pt">……………………, ………………………… {d.year}</p>
{sig('Pihak TAPP,', SIGN, 'Pihak Brand,', '……………………………', f'<div>{E(a.jabatan)}</div>', '<div>Nama, Jabatan, dan Cap Perusahaan</div>')}''')

DOC = f'<!doctype html><meta charset="utf-8"><style>{CSS}</style>{SURAT}{DAFTAR}{BODY}{FORM}'

out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
(out / 'cover.html').write_text(COVER); (out / 'body.html').write_text(DOC)
from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium')
    pg = b.new_page()
    pg.goto((out / 'cover.html').as_uri()); pg.wait_for_timeout(300)
    pg.pdf(path=str(out / '_cover.pdf'), format='A4', print_background=True)
    pg.goto((out / 'body.html').as_uri()); pg.wait_for_timeout(300)
    pg.pdf(path=str(out / '_body.pdf'), format='A4', print_background=True, display_header_footer=True,
           header_template=HEADER, footer_template=FOOTER,
           margin=dict(top='38mm', bottom='20mm', left='25mm', right='20mm'))
    b.close()
w = PdfWriter()
for part in ('_cover.pdf', '_body.pdf'):
    for pgx in PdfReader(str(out / part)).pages: w.add_page(pgx)
name = 'Proposal-TAPP' + (f'-{a.brand.replace(" ", "")}' if a.brand else '') + '.pdf'
w.add_metadata({'/Title': 'Proposal Kerja Sama Campaign Clipping TAPP', '/Author': 'TAPP'})
with open(out / name, 'wb') as fh: w.write(fh)
for x in ('_cover.pdf', '_body.pdf', 'cover.html', 'body.html'): (out / x).unlink()
print('wrote', out / name, len(w.pages), 'pages')
