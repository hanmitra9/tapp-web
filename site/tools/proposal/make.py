#!/usr/bin/env python3
"""Formal brand proposal (A4 PDF, Indonesian official-letter style) for TAPP.

usage: make.py OUT_DIR [--for "Nama Mitra"] [--nomor 001] [--penanda "Nama"] [--jabatan "Founder"] [--kota Kota]
No money amounts by design: rates are agreed at the meeting.
"""
import argparse, datetime, html, pathlib, base64, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
A = ROOT / 'assets'
ap = argparse.ArgumentParser()
ap.add_argument('out')
ap.add_argument('--for', dest='brand', default='')
ap.add_argument('--nomor', default='001')
ap.add_argument('--penanda', default='')
ap.add_argument('--jabatan', default='Founder')
ap.add_argument('--kota', default='')
a = ap.parse_args()

E = html.escape
BLUE, NAVY = '#0C6ED7', '#0B2A55'
BULAN = 'Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember'.split()
ROMAWI = 'I II III IV V VI VII VIII IX X XI XII'.split()
d = datetime.date.today()
TGL = f'{d.day} {BULAN[d.month-1]} {d.year}'
TEMPAT_TGL = f'{E(a.kota)}, {TGL}' if a.kota else f'……………………, {TGL}'
NOMOR = f'{a.nomor}/TAPP/PRP/{ROMAWI[d.month-1]}/{d.year}'
DOTS = '……………………………………'
MITRA = E(a.brand) if a.brand else DOTS        # where a name is written out
SIGN = E(a.penanda) if a.penanda else DOTS
JAB = E(a.jabatan)

mark_w = (A / 'tapp-mark-white.svg').read_text()
def tile(px):
    b64 = base64.b64encode(mark_w.encode()).decode()
    return (f'<div style="width:{px}px;height:{px}px;border-radius:{px*.24:.0f}px;background:linear-gradient(160deg,#3D93F0,{BLUE} 60%,#0A57AD);'
            f'display:flex;align-items:center;justify-content:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">'
            f'<img src="data:image/svg+xml;base64,{b64}" style="width:{px*.58:.0f}px"></div>')

SERIF = "'Liberation Serif','Tinos','FreeSerif','Times New Roman',serif"
SANS = "'Inter','Liberation Sans',sans-serif"
TAG = 'Platform Distribusi Konten Video Pendek Berbasis Kreator'

# Foreign terms are italicised (PUEBI). Applied to text outside tags only.
FOREIGN = ['qualified views', 'bot', 'brief', 'pilot', 'realtime', 'e-mail', 'endorsement', 'influencer', 'online']
def italic(htm):
    pat = re.compile(r'(?<![\w-])(' + '|'.join(map(re.escape, FOREIGN)) + r')(?![\w-])', re.I)
    return ''.join(seg if seg.startswith('<') else pat.sub(r'<i>\1</i>', seg) for seg in re.split(r'(<[^>]+>)', htm))

# ---- running header / footer (Chromium header templates: inline styles only) ----
HEADER = f'''<div style="width:100%;margin:0 16mm 0 22mm;font-family:{SANS};-webkit-print-color-adjust:exact">
 <div style="display:flex;align-items:center;gap:14px;padding-bottom:7px">
  {tile(62)}
  <div style="flex:1;text-align:center">
   <div style="font:800 30px {SANS};letter-spacing:8px;color:{NAVY}">TAPP</div>
   <div style="font:600 12px {SANS};color:{NAVY};margin-top:1px">{TAG}</div>
   <div style="font:400 10.5px {SANS};color:#444;margin-top:2px">Situs: tappcreators.com &nbsp;·&nbsp; WhatsApp: +62 823-2916-0953 &nbsp;·&nbsp; Instagram: @tappcreators</div>
  </div>
  <div style="width:62px"></div>
 </div>
 <div style="height:3px;background:{NAVY}"></div><div style="height:1px;background:{NAVY};margin-top:2px"></div>
</div>'''
FOOTER = f'''<div style="width:100%;margin:0 16mm 0 22mm;font-family:{SERIF};font-size:10.5px;color:#444;border-top:1px solid #999;padding-top:5px;display:flex">
 <i style="flex:1">Proposal Penawaran Kerja Sama TAPP · Nomor {NOMOR}</i>
 <span>Halaman <span class="pageNumber"></span> dari <span class="totalPages"></span></span></div>'''

CSS = f'''
*{{box-sizing:border-box}}
body{{margin:0;font-family:{SERIF};font-size:12pt;line-height:1.5;color:#000}}
.pg{{page-break-after:always}} .pg:last-child{{page-break-after:auto}}
h2{{font-size:12pt;margin:16pt 0 6pt;display:flex;page-break-after:avoid;text-transform:uppercase}}
h2 .n{{width:34pt;flex:none}}
h3{{font-size:12pt;margin:8pt 0 4pt 34pt;page-break-after:avoid;display:flex}} h3 .n{{width:18pt;flex:none}}
.in{{margin-left:34pt}} .in2{{margin-left:52pt}} p{{margin:0 0 6pt;text-align:justify}} .ind{{text-indent:1.25cm}}
ol,ul{{margin:2pt 0 8pt 52pt;padding-left:20pt}} li{{margin:2pt 0;text-align:justify;padding-left:2pt}}
ol.a{{list-style:lower-alpha}}
table.t{{border-collapse:collapse;width:calc(100% - 52pt);margin:6pt 0 4pt 52pt;font-size:11pt;line-height:1.4;page-break-inside:avoid}}
table.t th,table.t td{{border:1px solid #000;padding:4pt 6pt;vertical-align:top;text-align:left}}
table.t th{{background:#E6ECF5;-webkit-print-color-adjust:exact;print-color-adjust:exact;text-align:center;font-weight:700}}
table.t td.c{{text-align:center}}
.cap{{margin:0 0 10pt 52pt;font-size:10.5pt;font-style:italic}}
.kv td{{padding:1pt 6pt 1pt 0;vertical-align:top}}
.title{{text-align:center;font-weight:700;font-size:13pt;line-height:1.5;margin:0 0 16pt}}
.sig{{display:flex;justify-content:space-between;text-align:center;margin-top:18pt;page-break-inside:avoid}}
.sig .b{{width:46%}} .sig .sp{{height:72pt}} .sig .nm{{font-weight:700;text-decoration:underline}}
.line{{display:inline-block;border-bottom:1px dotted #000;flex:1;height:14pt}}
.f{{display:flex;gap:6pt;margin:4pt 0 4pt 22pt;align-items:flex-end}} .f .l{{width:170pt;flex:none}}
.box{{display:inline-block;width:10pt;height:10pt;border:1px solid #000;margin:0 4pt -1pt 0}}
.tr{{display:flex;align-items:baseline;margin:4pt 0}} .tr .no{{width:34pt;flex:none}} .tr .lead{{flex:1;border-bottom:1.2px dotted #000;margin:0 6pt;transform:translateY(-3pt)}} .tr .pn{{width:20pt;text-align:right}}
p:has(+ol){{break-after:avoid}}
.stamp{{width:80pt;height:44pt;border:1px dashed #777;margin:6pt auto 0;font-size:9pt;color:#555;display:flex;align-items:center;justify-content:center}}
'''

def page(body): return f'<section class="pg">{italic(body)}</section>'
def sig(lt, ln, ls, rt, rn, rs):
    return (f'<div class="sig"><div class="b">{lt}<div class="sp"></div><div class="nm">{ln}</div>{ls}</div>'
            f'<div class="b">{rt}<div class="sp"></div><div class="nm">{rn}</div>{rs}</div></div>')
def sign_right(top=''):
    return (f'<div class="sig" style="justify-content:flex-end"><div class="b">{top}Hormat kami,<br>TAPP'
            f'<div class="sp"></div><div class="nm">{SIGN}</div>{JAB}</div></div>')

# ---------------- cover (separate PDF, no header) ----------------
COVER = f'''<!doctype html><meta charset="utf-8"><style>{CSS}
@page{{size:A4;margin:0}}
.cv{{height:297mm;padding:36mm 24mm 28mm;display:flex;flex-direction:column;align-items:center;text-align:center;position:relative}}
.bar{{position:absolute;left:0;right:0;height:8mm;background:{NAVY};-webkit-print-color-adjust:exact;print-color-adjust:exact}}
</style><div class="cv"><div class="bar" style="top:0"></div>
 <div style="font:700 24pt {SERIF};letter-spacing:3pt">PROPOSAL</div>
 <div style="font:700 17pt {SERIF};margin-top:6pt;line-height:1.35">PENAWARAN KERJA SAMA<br>PROGRAM DISTRIBUSI KONTEN MELALUI KREATOR</div>
 <div style="width:70mm;height:1.5pt;background:#000;margin:14pt 0 0"></div>
 <div style="margin:48pt 0 16pt">{tile(180)}</div>
 <div style="font:800 32pt {SANS};letter-spacing:12pt;color:{NAVY};margin-left:12pt">TAPP</div>
 <div style="font:400 12pt {SERIF};margin-top:2pt">{TAG}</div>
 <div style="margin-top:auto;line-height:1.55">
  <div style="font:400 12pt {SERIF}">Diajukan kepada:</div>
  <div style="font:700 14pt {SERIF};margin:2pt 0 22pt">Yth. Pimpinan {MITRA}</div>
  <div style="font:400 12pt {SERIF}">Disusun oleh:</div>
  <div style="font:700 14pt {SERIF};margin:2pt 0 22pt">TAPP</div>
  <div style="font:400 11pt {SERIF}">Narahubung: WhatsApp +62 823-2916-0953 &nbsp;|&nbsp; tappcreators.com</div>
  <div style="font:700 12pt {SERIF};margin-top:12pt">{d.year}</div>
 </div><div class="bar" style="bottom:0"></div></div>'''

# ---------------- surat pengantar ----------------
SURAT = page(f'''
<p style="text-align:right;margin:0 0 10pt">{TEMPAT_TGL}</p>
<table class="kv">
<tr><td style="width:62pt">Nomor</td><td>:</td><td>{NOMOR}</td></tr>
<tr><td>Lampiran</td><td>:</td><td>1 (satu) berkas</td></tr>
<tr><td>Perihal</td><td>:</td><td><b>Penawaran Kerja Sama Program Distribusi Konten</b></td></tr></table>
<p style="margin:16pt 0 16pt;text-align:left">Kepada Yth.<br><b>Pimpinan {MITRA}</b><br>di Tempat</p>
<p>Dengan hormat,</p>
<p class="ind">Seiring meningkatnya peran video pendek dalam keputusan konsumen, TAPP selaku penyedia platform distribusi konten video pendek berbasis kreator bermaksud mengajukan penawaran kerja sama kepada {MITRA} (selanjutnya disebut “Mitra”) dalam bentuk program distribusi konten melalui kreator.</p>
<p class="ind">Melalui program ini, materi Mitra akan diolah menjadi klip video pendek oleh kreator terverifikasi dan dipublikasikan melalui akun TikTok, Instagram, dan YouTube milik para kreator. Biaya yang dibebankan kepada Mitra hanya didasarkan pada tayangan yang telah lolos verifikasi, dengan anggaran yang ditetapkan sejak awal dan laporan yang dapat dipantau setiap hari.</p>
<p class="ind">Sebagai bahan pertimbangan, bersama surat ini kami lampirkan proposal yang memuat ruang lingkup, mekanisme, skema biaya, serta usulan program uji coba. Kami berharap dapat diberikan kesempatan untuk memaparkan penawaran ini secara langsung pada waktu yang Bapak/Ibu tentukan.</p>
<p class="ind">Demikian surat penawaran ini kami sampaikan. Atas perhatian dan kesempatan yang Bapak/Ibu berikan, kami ucapkan terima kasih.</p>
{sign_right()}''')

# ---------------- content (BAB) ----------------
S = []
def bab(title, body): S.append((title, body))

bab('Pendahuluan', '''
<h3><span class="n">A.</span>Latar Belakang</h3>
<p class="in ind">Video pendek telah menjadi salah satu sarana utama masyarakat Indonesia dalam menemukan produk, tempat, dan layanan baru. Konten yang dibuat oleh individu dan tersebar secara alami melalui algoritma platform cenderung memperoleh kepercayaan yang lebih tinggi dibandingkan iklan yang secara jelas ditandai sebagai iklan.</p>
<p class="in ind">Namun demikian, metode distribusi yang umum digunakan oleh perusahaan masih memiliki sejumlah keterbatasan. Iklan berbayar mudah dilewati oleh audiens dan anggarannya tetap terpakai meskipun hasilnya belum optimal. Kerja sama <i>endorsement</i> dengan <i>influencer</i> umumnya dikenakan biaya tetap per unggahan tanpa memperhatikan jumlah tayangan yang dihasilkan, serta hanya menjangkau satu atau beberapa akun. Selain itu, tayangan palsu dan <i>bot</i> sulit untuk diperiksa, sementara pelaporan sering kali hanya berupa tangkapan layar.</p>
<p class="in ind">Berdasarkan kondisi tersebut, TAPP menawarkan model distribusi konten melalui banyak kreator secara bersamaan, dengan biaya yang mengikuti hasil yang telah terverifikasi.</p>
<h3><span class="n">B.</span>Profil TAPP</h3>
<p class="in ind">TAPP merupakan platform yang mempertemukan perusahaan dengan kreator terverifikasi untuk mendistribusikan materi perusahaan dalam bentuk klip video pendek di TikTok, Instagram, dan YouTube. Seluruh proses, mulai dari pembukaan kampanye, pengumpulan klip, verifikasi tayangan, hingga pelaporan, dijalankan melalui sistem TAPP dan dapat dipantau langsung oleh perusahaan.</p>''')

bab('Maksud dan Tujuan', '''
<h3><span class="n">A.</span>Maksud</h3>
<p class="in ind">Proposal ini dimaksudkan sebagai penawaran resmi kerja sama program distribusi konten melalui kreator antara TAPP dan Mitra.</p>
<h3><span class="n">B.</span>Tujuan</h3>
<p class="in">Kerja sama ini bertujuan untuk:</p>
<ol><li>memperluas jangkauan materi Mitra melalui banyak akun kreator secara bersamaan;</li>
<li>menghadirkan konten yang bersifat alami sehingga lebih mudah diterima oleh audiens;</li>
<li>memastikan biaya distribusi sebanding dengan hasil, yaitu hanya untuk tayangan yang lolos verifikasi; dan</li>
<li>memberikan keterbukaan informasi melalui dasbor dan laporan harian.</li></ol>''')

bab('Ruang Lingkup Kerja Sama', '''
<h3><span class="n">A.</span>Bentuk Layanan</h3>
<p class="in ind">TAPP menyelenggarakan kampanye distribusi konten, yaitu kegiatan pengolahan satu materi Mitra menjadi banyak klip video pendek oleh banyak kreator, yang kemudian dipublikasikan melalui akun media sosial milik kreator masing-masing.</p>
<h3><span class="n">B.</span>Mekanisme Pelaksanaan</h3>
<ol><li><b>Penyerahan materi.</b> Mitra menyerahkan materi (video, siniar, atau foto), arahan (<i>brief</i>) dan aturan konten, serta platform tujuan.</li>
<li><b>Pembukaan kampanye.</b> TAPP membuka kampanye bagi kreator terverifikasi sesuai arahan yang telah disepakati.</li>
<li><b>Pembuatan dan publikasi klip.</b> Kreator membuat klip dari materi Mitra dan memublikasikannya di TikTok, Instagram, atau YouTube.</li>
<li><b>Verifikasi tayangan.</b> Sistem TAPP menyaring tayangan yang tidak wajar, antara lain yang berasal dari <i>bot</i>, akun palsu, atau akun yang tidak relevan. Hanya tayangan terverifikasi (<i>qualified views</i>) yang diperhitungkan.</li>
<li><b>Penggunaan anggaran.</b> Anggaran terpakai sesuai jumlah tayangan terverifikasi. Apabila anggaran telah habis, kampanye berhenti secara otomatis.</li></ol>
<h3><span class="n">C.</span>Keluaran</h3>
<table class="t"><tr><th style="width:7%">No.</th><th style="width:30%">Keluaran</th><th>Uraian</th></tr>
<tr><td class="c">1.</td><td>Penyusunan kampanye</td><td>Arahan, aturan konten, platform, dan durasi disusun bersama Mitra</td></tr>
<tr><td class="c">2.</td><td>Distribusi klip</td><td>Klip dibuat dan dipublikasikan oleh kreator terverifikasi TAPP</td></tr>
<tr><td class="c">3.</td><td>Verifikasi tayangan</td><td>Penyaringan <i>bot</i> dan tayangan tidak wajar sebelum diperhitungkan</td></tr>
<tr><td class="c">4.</td><td>Dasbor Mitra</td><td>Akses <i>realtime</i> terhadap jumlah klip, tayangan, dan anggaran terpakai</td></tr>
<tr><td class="c">5.</td><td>Laporan harian</td><td>Ringkasan kinerja kampanye yang dikirim melalui surel setiap hari</td></tr>
<tr><td class="c">6.</td><td>Laporan akhir</td><td>Rekapitulasi hasil kampanye dan sisa anggaran</td></tr>
<tr><td class="c">7.</td><td>Manajer akun</td><td>Satu narahubung khusus untuk koordinasi selama kampanye berlangsung</td></tr></table>
<p class="cap">Tabel 1. Keluaran layanan TAPP</p>''')

bab('Keunggulan Layanan', '''
<p class="in ind">Perbandingan layanan TAPP dengan metode distribusi yang umum digunakan disajikan pada tabel berikut.</p>
<table class="t"><tr><th style="width:24%">Aspek</th><th style="width:24%">Iklan Berbayar</th><th style="width:24%"><i>Endorsement</i></th><th>TAPP</th></tr>
<tr><td>Dasar pembayaran</td><td>Per tayang atau klik</td><td>Biaya tetap per unggahan</td><td>Per 1.000 tayangan terverifikasi</td></tr>
<tr><td>Kesan bagi audiens</td><td>Ditandai sebagai iklan</td><td>Bersifat alami</td><td>Bersifat alami, dari akun kreator</td></tr>
<tr><td>Apabila tayangan rendah</td><td>Anggaran tetap terpakai</td><td>Biaya tetap dibayarkan</td><td>Hanya membayar yang tercapai</td></tr>
<tr><td>Jumlah akun</td><td>Akun perusahaan</td><td>Satu atau beberapa akun</td><td>Banyak kreator sekaligus</td></tr>
<tr><td>Penanganan <i>bot</i></td><td>Diatur oleh platform</td><td>Sulit diperiksa</td><td>Disaring sebelum dibayar</td></tr>
<tr><td>Pelaporan</td><td>Dasbor iklan</td><td>Tangkapan layar kreator</td><td>Dasbor dan laporan harian</td></tr></table>
<p class="cap">Tabel 2. Perbandingan metode distribusi konten</p>''')

bab('Skema Biaya', '''
<p class="in ind">Mitra hanya dikenakan biaya atas tayangan yang lolos verifikasi. Biaya tayangan dihitung dengan rumus sebagai berikut:</p>
<p style="text-align:center;margin:8pt 0 10pt 34pt;font-weight:700">Biaya Tayangan = (Jumlah Tayangan Terverifikasi ÷ 1.000) × Tarif per 1.000 Tayangan</p>
<table class="t"><tr><th style="width:7%">No.</th><th style="width:28%">Komponen</th><th>Uraian</th></tr>
<tr><td class="c">1.</td><td>Setoran anggaran</td><td>Besaran anggaran kampanye ditentukan oleh Mitra dan disetorkan di awal</td></tr>
<tr><td class="c">2.</td><td>Biaya layanan</td><td>Bagian dari setoran untuk layanan TAPP, meliputi kreator, verifikasi, penyaringan <i>bot</i>, dan manajer akun</td></tr>
<tr><td class="c">3.</td><td>Anggaran tayangan</td><td>Sisa setoran yang hanya digunakan untuk tayangan terverifikasi</td></tr>
<tr><td class="c">4.</td><td>Pengembalian sisa</td><td>Anggaran tayangan yang tidak terpakai pada akhir kampanye dikembalikan kepada Mitra</td></tr></table>
<p class="cap">Tabel 3. Komponen biaya kampanye</p>
<p class="in ind">Besaran tarif per 1.000 tayangan dan biaya layanan akan disepakati dalam pertemuan kedua belah pihak, dengan menyesuaikan platform, kategori konten, dan arahan kampanye.</p>''')

bab('Program Uji Coba', '''
<p class="in ind">Sebagai langkah awal, TAPP mengusulkan pelaksanaan satu kampanye uji coba (<i>pilot</i>) dengan ketentuan sebagai berikut:</p>
<ol><li><b>Anggaran terbatas.</b> Kampanye dimulai dengan anggaran yang disesuaikan dengan kebutuhan Mitra, dan tetap hanya membayar tayangan yang lolos verifikasi.</li>
<li><b>Satu materi dan satu tujuan.</b> Kampanye difokuskan pada satu produk atau promosi agar hasilnya mudah dievaluasi.</li>
<li><b>Pengukuran biaya per tayangan.</b> Biaya per tayangan terverifikasi dibandingkan dengan saluran pemasaran yang telah digunakan Mitra.</li>
<li><b>Keputusan lanjutan.</b> Apabila hasilnya sesuai dengan harapan, anggaran dapat ditingkatkan. Apabila tidak, sisa anggaran dikembalikan kepada Mitra.</li></ol>''')

bab('Jadwal Pelaksanaan', '''
<p class="in ind">Perkiraan jadwal pelaksanaan kampanye uji coba adalah sebagai berikut:</p>
<table class="t"><tr><th style="width:7%">No.</th><th style="width:24%">Tahapan</th><th style="width:21%">Waktu</th><th>Kegiatan</th></tr>
<tr><td class="c">1.</td><td>Pertemuan awal</td><td>Hari ke-1</td><td>Penyepakatan tujuan, audiens, platform, dan tarif</td></tr>
<tr><td class="c">2.</td><td>Persiapan</td><td>Hari ke-2 s.d. ke-3</td><td>Penyerahan materi dan arahan, serta penyetoran anggaran</td></tr>
<tr><td class="c">3.</td><td>Pelaksanaan</td><td>Hari ke-3 s.d. ke-5</td><td>Kreator mulai mengambil kampanye dan memublikasikan klip</td></tr>
<tr><td class="c">4.</td><td>Pelaporan</td><td>Setiap hari</td><td>Pemantauan melalui dasbor dan laporan harian melalui surel</td></tr>
<tr><td class="c">5.</td><td>Evaluasi</td><td>Akhir kampanye</td><td>Penyampaian laporan akhir dan pengembalian sisa anggaran</td></tr></table>
<p class="cap">Tabel 4. Jadwal pelaksanaan. Waktu bersifat perkiraan dan menyesuaikan kesiapan materi dari Mitra.</p>''')

bab('Hak dan Kewajiban Para Pihak', '''
<h3><span class="n">A.</span>Kewajiban TAPP</h3>
<ol><li>Menyiapkan kampanye dan membukanya bagi kreator terverifikasi.</li>
<li>Memastikan klip yang dipublikasikan sesuai dengan aturan konten yang telah disepakati.</li>
<li>Menyaring tayangan yang tidak wajar sebelum diperhitungkan sebagai biaya.</li>
<li>Menyediakan akses dasbor, laporan harian, dan laporan akhir.</li>
<li>Mengembalikan sisa anggaran tayangan yang tidak terpakai.</li></ol>
<h3><span class="n">B.</span>Kewajiban Mitra</h3>
<ol><li>Menyerahkan materi dan arahan sebelum kampanye dimulai.</li>
<li>Menyetorkan anggaran kampanye di awal sesuai kesepakatan.</li>
<li>Memberikan masukan atau persetujuan konten apabila diperlukan.</li>
<li>Menunjuk satu narahubung untuk keperluan koordinasi.</li>
<li>Menjamin bahwa materi yang diserahkan tidak melanggar hak kekayaan intelektual pihak lain.</li></ol>
<h3><span class="n">C.</span>Hak Para Pihak</h3>
<ol><li>Mitra berhak memantau hasil kampanye secara <i>realtime</i> serta meminta penurunan klip yang melanggar aturan konten.</li>
<li>TAPP berhak menghentikan kampanye secara otomatis apabila anggaran tayangan telah habis.</li></ol>''')

bab('Ketentuan Umum', '''
<ol><li>Sisa anggaran yang tidak terpakai pada akhir kampanye dikembalikan kepada Mitra.</li>
<li>Klip yang melanggar aturan konten tidak diperhitungkan dan dapat diminta untuk diturunkan.</li>
<li>Para pihak wajib menjaga kerahasiaan data dan informasi yang diperoleh selama kerja sama berlangsung.</li>
<li>Tarif, durasi, dan aturan konten dituangkan dalam perjanjian kerja sama tertulis sebelum kampanye dimulai.</li>
<li>Hal-hal yang belum diatur dalam proposal ini akan ditetapkan kemudian berdasarkan kesepakatan kedua belah pihak.</li></ol>''')

bab('Penutup', f'''
<p class="in ind">Demikian proposal penawaran kerja sama ini kami sampaikan. Kami berharap proposal ini dapat menjadi bahan pertimbangan bagi Bapak/Ibu dalam menjalin kerja sama dengan TAPP. Kami terbuka untuk berdiskusi lebih lanjut serta menyesuaikan penawaran ini dengan kebutuhan Mitra.</p>
<p class="in ind">Untuk keperluan penjadwalan pertemuan, Bapak/Ibu dapat menghubungi kami melalui WhatsApp +62 823-2916-0953 atau melalui laman tappcreators.com/meeting.html. Atas perhatian dan kerja sama Bapak/Ibu, kami ucapkan terima kasih.</p>
{sign_right(f'{TEMPAT_TGL}<br><br>')}''')

def f(label, val=''):
    return f'<div class="f"><span class="l">{label}</span>:<span class="line">{val}</span></div>'
FORM = page(f'''<div class="title">LAMPIRAN<br>SURAT PERNYATAAN MINAT KERJA SAMA</div>
<p>Yang bertanda tangan di bawah ini:</p>
{f('Nama', '')}{f('Jabatan')}{f('Nama Perusahaan / Merek', MITRA if a.brand else '')}{f('Alamat Perusahaan')}{f('Nomor Telepon / WhatsApp')}{f('Surel')}
<p style="margin-top:10pt" class="ind">Dengan ini menyatakan berminat untuk melaksanakan kerja sama program distribusi konten melalui kreator bersama TAPP, sebagaimana tercantum dalam Proposal Nomor {NOMOR}, dengan rincian sebagai berikut:</p>
<div class="f"><span class="l">Jenis Kerja Sama</span>:<span style="flex:1"><span class="box"></span>Kampanye Uji Coba &nbsp;&nbsp;&nbsp; <span class="box"></span>Kampanye Reguler</span></div>
<div class="f"><span class="l">Platform</span>:<span style="flex:1"><span class="box"></span>TikTok &nbsp;&nbsp;&nbsp; <span class="box"></span>Instagram &nbsp;&nbsp;&nbsp; <span class="box"></span>YouTube</span></div>
{f('Produk / Materi')}{f('Periode Kampanye')}{f('Tarif per 1.000 Tayangan')}{f('Anggaran Kampanye')}
<p style="margin-top:10pt" class="ind">Tarif dan anggaran diisi sesuai hasil pertemuan kedua belah pihak. Surat pernyataan ini menjadi dasar penyusunan perjanjian kerja sama tertulis dan belum menimbulkan kewajiban pembayaran.</p>
<p style="text-align:right;margin-top:8pt">……………………, …………………… {d.year}</p>
{sig('Pihak Pertama,<br>TAPP', SIGN, f'<div>{JAB}</div>', 'Pihak Kedua,<br>Mitra', DOTS, '<div>Nama, Jabatan, dan Cap Perusahaan</div>')}''')

def doc(toc_pages):
    def row(no, t, n): return f'<div class="tr"><span class="no">{no}</span><span>{t}</span><span class="lead"></span><span class="pn">{n}</span></div>'
    rows = ''.join(row(f'{ROMAWI[i]}.', t.upper(), toc_pages.get(t, '')) for i, (t, _) in enumerate(S))
    daftar = page('<div class="title">DAFTAR ISI</div>' + row('', 'SURAT PENGANTAR', 1) + row('', 'DAFTAR ISI', 2) + rows
                  + row('', 'LAMPIRAN: SURAT PERNYATAAN MINAT KERJA SAMA', toc_pages.get('LAMPIRAN', '')))
    body = page('<div class="title">PROPOSAL PENAWARAN KERJA SAMA<br>PROGRAM DISTRIBUSI KONTEN MELALUI KREATOR</div>' +
                ''.join(('<div style="page-break-inside:avoid">' if t == 'Penutup' else '<div>') +
                        f'<h2><span class="n">{ROMAWI[i]}.</span>{t}</h2>{b}</div>' for i, (t, b) in enumerate(S)))
    return f'<!doctype html><meta charset="utf-8"><style>{CSS}</style>{SURAT}{daftar}{body}{FORM}'

out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter
def render(pg, htm, path, header):
    f_ = out / '_tmp.html'; f_.write_text(htm); pg.goto(f_.as_uri()); pg.wait_for_timeout(300)
    kw = dict(display_header_footer=True, header_template=HEADER, footer_template=FOOTER,
              margin=dict(top='40mm', bottom='24mm', left='30mm', right='22mm')) if header else {}
    pg.pdf(path=str(path), format='A4', print_background=True, **kw); f_.unlink()

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium'); pg = b.new_page()
    render(pg, COVER, out / '_cover.pdf', False)
    render(pg, doc({}), out / '_body.pdf', True)
    # second pass: find the page each chapter starts on for the table of contents
    texts = [re.sub(r'\s+', ' ', x.extract_text() or '') for x in PdfReader(str(out / '_body.pdf')).pages]
    found = {}
    for i, (t, _) in enumerate(S):
        key = f'{ROMAWI[i]}. {t.upper()}'
        for n, tx in enumerate(texts[2:], start=3):
            if key in tx or f'{ROMAWI[i]}.{t.upper()}' in tx: found[t] = n; break
    found['LAMPIRAN'] = len(texts)
    render(pg, doc(found), out / '_body.pdf', True)
    b.close()
w = PdfWriter()
for part in ('_cover.pdf', '_body.pdf'):
    for x in PdfReader(str(out / part)).pages: w.add_page(x)
w.add_metadata({'/Title': 'Proposal Penawaran Kerja Sama TAPP', '/Author': 'TAPP'})
name = 'Proposal-TAPP' + (f'-{re.sub(r"[^A-Za-z0-9]", "", a.brand)}' if a.brand else '') + '.pdf'
with open(out / name, 'wb') as fh: w.write(fh)
for x in ('_cover.pdf', '_body.pdf'): (out / x).unlink()
print('wrote', out / name, len(w.pages), 'pages; toc', found)
