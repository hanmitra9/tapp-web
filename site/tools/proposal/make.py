#!/usr/bin/env python3
"""Formal brand proposal (A4 PDF) following Indonesian proposal / official-letter conventions.

usage: make.py OUT_DIR [--for "Nama Mitra"] [--nomor 001] [--penanda "Nama"] [--jabatan "CEO"] [--kota Denpasar] [--ringkas]

--pengajuan: classic 'proposal pengajuan kerja sama' (kata pengantar, profil, visi-misi, keuntungan kedua pihak).
--ringkas: short official version (letter + 2-page summary + statement of interest, no cover/TOC).

Layout: cover, surat pengantar (unnumbered), daftar isi (roman), BAB I-V each on a new page (arabic),
lampiran. Margins 4-4-3-3 cm, Times 12 pt, 1.5 spacing. No money amounts by design.
"""
import argparse, base64, datetime, html, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
A = ROOT / 'assets'
ap = argparse.ArgumentParser()
ap.add_argument('out')
ap.add_argument('--for', dest='brand', default='')
ap.add_argument('--nomor', default='001')
ap.add_argument('--penanda', default='Rehan Emerald Fariel Mitra')
ap.add_argument('--jabatan', default='CEO')
ap.add_argument('--kota', default='Denpasar')
ap.add_argument('--ringkas', action='store_true')
ap.add_argument('--pengajuan', action='store_true')
a = ap.parse_args()

E = html.escape
BLUE, NAVY = '#0C6ED7', '#0B2A55'
BULAN = 'Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember'.split()
ROMAWI = 'I II III IV V VI VII VIII IX X'.split()
d = datetime.date.today()
TGL = f'{d.day} {BULAN[d.month-1]} {d.year}'
KOTA = E(a.kota)
TEMPAT_TGL = f'{KOTA}, {TGL}'
NOMOR = f'{a.nomor}/TAPP/PRP/{ROMAWI[d.month-1] if d.month <= 10 else ("XI", "XII")[d.month-11]}/{d.year}'
DOTS = '…………………………………………'
MITRA = E(a.brand) if a.brand else DOTS
SIGN = E(a.penanda) if a.penanda else DOTS
JAB = E(a.jabatan)
EMAIL, WA, WEB = 'tappcreators@gmail.com', '+62 823-2916-0953', 'tappcreators.com'

mark_w = (A / 'tapp-mark-white.svg').read_text()
def logo(px):
    b64 = base64.b64encode(mark_w.encode()).decode()
    return (f'<div style="width:{px}px;height:{px}px;border-radius:{px*.22:.0f}px;background:{BLUE};flex:none;'
            f'display:flex;align-items:center;justify-content:center;-webkit-print-color-adjust:exact;print-color-adjust:exact">'
            f'<img src="data:image/svg+xml;base64,{b64}" style="width:{px*.58:.0f}px"></div>')

SERIF = "'Liberation Serif','Tinos','Times New Roman',serif"

FOREIGN = ['qualified views', 'bot', 'brief', 'pilot', 'realtime', 'endorsement', 'influencer']
def italic(htm):
    pat = re.compile(r'(?<![\w-])(' + '|'.join(map(re.escape, FOREIGN)) + r')(?![\w-])', re.I)
    out, depth = [], 0
    for seg in re.split(r'(<[^>]+>)', htm):
        if seg.startswith('<'):
            depth += 1 if seg.lower() == '<i>' else -1 if seg.lower() == '</i>' else 0
            out.append(seg)
        else:
            out.append(seg if depth else pat.sub(r'<i>\1</i>', seg))
    return ''.join(out)

# ---- kop surat (running header) and page-number footers ----
KOP = f'''<div style="width:100%;margin:0 30mm 0 40mm;font-family:{SERIF};color:#000;-webkit-print-color-adjust:exact">
 <div style="display:flex;align-items:center;gap:14px;padding-bottom:6px">
  {logo(58)}
  <div style="flex:1;text-align:center;line-height:1.3">
   <div style="font-weight:700;font-size:24px;letter-spacing:6px;color:{NAVY}">TAPP</div>
   <div style="font-weight:700;font-size:10.5px;white-space:nowrap">PLATFORM DISTRIBUSI KONTEN VIDEO PENDEK BERBASIS KREATOR</div>
   <div style="font-size:9.5px;white-space:nowrap">Laman: {WEB} &nbsp;|&nbsp; Surel: {EMAIL} &nbsp;|&nbsp; WhatsApp: {WA}</div>
  </div>
  <div style="width:30px;flex:none"></div>
 </div>
 <div style="height:3px;background:#000"></div><div style="height:1px;background:#000;margin-top:2px"></div>
</div>'''
def footer(content): return f'<div style="width:100%;text-align:center;font-family:{SERIF};font-size:12px;color:#000">{content}</div>'
NO_FOOT = '<div></div>'
MARGIN = dict(top='42mm', bottom='26mm', left='40mm', right='30mm')

CSS = f'''
*{{box-sizing:border-box}}
body{{margin:0;font-family:{SERIF};font-size:12pt;line-height:1.5;color:#000}}
.np{{break-before:page}}
.bab{{text-align:center;font-weight:700;font-size:12pt;line-height:1.5;margin:0 0 18pt}}
h3{{font-size:12pt;font-weight:700;margin:10pt 0 3pt;display:flex;break-after:avoid}} h3 .n{{width:22pt;flex:none}}
p{{margin:0 0 4pt;text-align:justify}} .ind{{text-indent:1.25cm}} .sub{{padding-left:22pt}}
ol{{margin:2pt 0 8pt 22pt;padding-left:22pt}} li{{margin:1pt 0;text-align:justify;padding-left:2pt}}
p:has(+ol){{break-after:avoid}}
.cap{{text-align:center;font-weight:700;margin:12pt 0 4pt;break-after:avoid}}
table.t{{border-collapse:collapse;width:100%;margin:0 0 6pt;font-size:11pt;line-height:1.35}} table.t tr{{break-inside:avoid}}
table.t th,table.t td{{border:1px solid #000;padding:4pt 6pt;vertical-align:top;text-align:left}}
table.t th{{text-align:center;font-weight:700;background:#EDEDED;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
table.t td.c{{text-align:center}}
.src{{font-size:10.5pt;margin:0 0 10pt}}
.formula{{text-align:center;margin:8pt 0 10pt;font-weight:700}}
.kv{{border-collapse:collapse}} .kv td{{padding:0 6pt 0 0;vertical-align:top}}
.ttd{{display:flex;justify-content:flex-end;margin-top:18pt;break-inside:avoid}}
.ttd .b{{width:62mm;text-align:left}} .ttd .sp{{height:60pt}} .nm{{font-weight:700;text-decoration:underline}}
.ttd2{{display:flex;justify-content:space-between;margin-top:16pt;break-inside:avoid;text-align:center}}
.ttd2 .b{{width:46%}} .ttd2 .sp{{height:56pt}}
.f{{display:flex;margin:1pt 0}} .f .l{{width:160pt;flex:none}} .f .c{{width:12pt;flex:none}} .f .v{{flex:1;border-bottom:1px dotted #000}}
.box{{display:inline-block;width:10pt;height:10pt;border:1px solid #000;margin:0 4pt -1pt 0}}
.tr{{display:flex;align-items:baseline;margin:3pt 0}} .tr .lead{{flex:1;border-bottom:1.2px dotted #000;margin:0 6pt;transform:translateY(-3pt)}} .tr .pn{{width:22pt;text-align:right}}
'''
def html_doc(body, extra=''): return f'<!doctype html><meta charset="utf-8"><style>{CSS}{extra}</style>{italic(body)}'

def ttd(top=''):
    return (f'<div class="ttd"><div class="b">{top}Hormat kami,<br>TAPP<div class="sp"></div>'
            f'<div class="nm">{SIGN}</div>{JAB}</div></div>')

# ---------------- halaman sampul ----------------
COVER = html_doc(f'''<div style="height:297mm;padding:40mm 30mm 32mm 40mm;display:flex;flex-direction:column;align-items:center;text-align:center">
 <div style="font-weight:700;font-size:16pt;line-height:1.6">PROPOSAL<br>PENAWARAN KERJA SAMA<br>PROGRAM DISTRIBUSI KONTEN MELALUI KREATOR</div>
 <div style="margin:64pt 0 14pt">{logo(170)}</div>
 <div style="font-weight:700;font-size:22pt;letter-spacing:8pt;color:{NAVY};margin-left:8pt">TAPP</div>
 <div style="margin-top:56pt;line-height:1.6">Diajukan kepada:<br><b>Yth. Pimpinan {MITRA}</b></div>
 <div style="margin-top:auto;font-weight:700;line-height:1.6">TAPP<br>{KOTA.upper()}<br>{d.year}</div>
</div>''', '@page{size:A4;margin:0}')

# ---------------- surat pengantar ----------------
SURAT = html_doc(f'''
<p style="text-align:right;margin:0 0 12pt">{TEMPAT_TGL}</p>
<table class="kv">
<tr><td style="width:58pt">Nomor</td><td>:</td><td>{NOMOR}</td></tr>
<tr><td>Sifat</td><td>:</td><td>Biasa</td></tr>
<tr><td>Lampiran</td><td>:</td><td>1 (satu) berkas</td></tr>
<tr><td>Hal</td><td>:</td><td>Penawaran Kerja Sama Program Distribusi Konten</td></tr></table>
<p style="margin:18pt 0;text-align:left">Yth. Pimpinan {MITRA}<br>di Tempat</p>
<p class="ind">Dengan hormat, seiring meningkatnya peran video pendek dalam keputusan konsumen, TAPP selaku penyedia platform distribusi konten video pendek berbasis kreator bermaksud mengajukan penawaran kerja sama kepada {MITRA} (selanjutnya disebut “Mitra”) dalam bentuk program distribusi konten melalui kreator.</p>
<p class="ind">Melalui program ini, materi Mitra akan diolah menjadi klip video pendek oleh kreator terverifikasi dan dipublikasikan melalui akun TikTok, Instagram, dan YouTube milik para kreator. Biaya yang dibebankan kepada Mitra hanya didasarkan pada tayangan yang telah lolos verifikasi, dengan anggaran yang ditetapkan sejak awal serta laporan yang dapat dipantau setiap hari.</p>
<p class="ind">Sebagai bahan pertimbangan, bersama surat ini kami lampirkan proposal yang memuat ruang lingkup, mekanisme, skema biaya, serta usulan program uji coba. Kami berharap dapat diberikan kesempatan untuk memaparkan penawaran ini secara langsung pada waktu yang Bapak/Ibu tentukan.</p>
<p class="ind">Demikian surat ini kami sampaikan. Atas perhatian dan kesempatan yang Bapak/Ibu berikan, kami ucapkan terima kasih.</p>
{ttd()}''')

# ---------------- BAB ----------------
BABS = []   # (title, [subsection titles], html)
def bab(title, body):
    subs = re.findall(r'<h3><span class="n">([A-Z])\.</span>([^<]+)</h3>', body)
    BABS.append((title, subs, body))
def h(letter, t): return f'<h3><span class="n">{letter}.</span>{t}</h3>'

bab('PENDAHULUAN', f'''
{h('A', 'Latar Belakang')}
<p class="ind">Video pendek telah menjadi salah satu sarana utama masyarakat Indonesia dalam menemukan produk, tempat, dan layanan baru. Konten yang dibuat oleh individu dan tersebar secara alami melalui algoritma platform cenderung memperoleh kepercayaan yang lebih tinggi dibandingkan iklan yang secara jelas ditandai sebagai iklan.</p>
<p class="ind">Namun demikian, metode distribusi yang umum digunakan oleh perusahaan masih memiliki sejumlah keterbatasan. Iklan berbayar mudah dilewati oleh audiens dan anggarannya tetap terpakai meskipun hasilnya belum optimal. Kerja sama endorsement dengan influencer umumnya dikenakan biaya tetap per unggahan tanpa memperhatikan jumlah tayangan yang dihasilkan, serta hanya menjangkau satu atau beberapa akun. Selain itu, tayangan palsu dan bot sulit diperiksa, sementara pelaporan sering kali hanya berupa tangkapan layar. Berdasarkan kondisi tersebut, TAPP menawarkan model distribusi konten melalui banyak kreator secara bersamaan, dengan biaya yang mengikuti hasil yang telah terverifikasi.</p>
{h('B', 'Profil TAPP')}
<p class="ind">TAPP merupakan platform yang mempertemukan perusahaan dengan kreator terverifikasi untuk mendistribusikan materi perusahaan dalam bentuk klip video pendek di TikTok, Instagram, dan YouTube. Seluruh proses, mulai dari pembukaan kampanye, pengumpulan klip, verifikasi tayangan, hingga pelaporan, dijalankan melalui sistem TAPP dan dapat dipantau langsung oleh perusahaan.</p>
{h('C', 'Maksud dan Tujuan')}
<p class="ind">Proposal ini dimaksudkan sebagai penawaran resmi kerja sama program distribusi konten melalui kreator antara TAPP dan Mitra. Adapun tujuan kerja sama ini adalah sebagai berikut.</p>
<ol><li>Memperluas jangkauan materi Mitra melalui banyak akun kreator secara bersamaan.</li>
<li>Menghadirkan konten yang bersifat alami sehingga lebih mudah diterima oleh audiens.</li>
<li>Memastikan biaya distribusi sebanding dengan hasil serta memberikan keterbukaan informasi melalui dasbor dan laporan harian.</li></ol>''')

bab('RUANG LINGKUP KERJA SAMA', f'''
{h('A', 'Bentuk Layanan')}
<p class="ind">TAPP menyelenggarakan kampanye distribusi konten, yaitu kegiatan pengolahan satu materi Mitra menjadi banyak klip video pendek oleh banyak kreator, yang kemudian dipublikasikan melalui akun media sosial milik kreator masing-masing.</p>
{h('B', 'Mekanisme Pelaksanaan')}
<p class="ind">Pelaksanaan kampanye dilakukan melalui tahapan sebagai berikut.</p>
<ol><li>Mitra menyerahkan materi berupa video, siniar, atau foto, beserta arahan (brief), aturan konten, dan platform tujuan.</li>
<li>TAPP membuka kampanye bagi kreator terverifikasi sesuai arahan yang telah disepakati.</li>
<li>Kreator membuat klip dari materi Mitra dan memublikasikannya di TikTok, Instagram, atau YouTube.</li>
<li>Sistem TAPP menyaring tayangan yang tidak wajar, antara lain yang berasal dari bot, akun palsu, atau akun yang tidak relevan. Hanya tayangan terverifikasi (qualified views) yang diperhitungkan.</li>
<li>Anggaran terpakai sesuai jumlah tayangan terverifikasi. Apabila anggaran telah habis, kampanye berhenti secara otomatis.</li></ol>
{h('C', 'Keluaran Layanan')}
<p class="ind">Keluaran yang diterima Mitra disajikan pada Tabel 1.</p>
<div class="cap">Tabel 1. Keluaran Layanan TAPP</div>
<table class="t"><thead><tr><th style="width:9%">No.</th><th style="width:30%">Keluaran</th><th>Uraian</th></tr></thead>
<tr><td class="c">1.</td><td>Penyusunan kampanye</td><td>Arahan, aturan konten, platform, dan durasi disusun bersama Mitra</td></tr>
<tr><td class="c">2.</td><td>Distribusi klip</td><td>Klip dibuat dan dipublikasikan oleh kreator terverifikasi TAPP</td></tr>
<tr><td class="c">3.</td><td>Verifikasi tayangan</td><td>Penyaringan bot dan tayangan tidak wajar sebelum diperhitungkan</td></tr>
<tr><td class="c">4.</td><td>Dasbor Mitra</td><td>Akses realtime terhadap jumlah klip, tayangan, dan anggaran terpakai</td></tr>
<tr><td class="c">5.</td><td>Laporan harian</td><td>Ringkasan kinerja kampanye yang dikirim melalui surel setiap hari</td></tr>
<tr><td class="c">6.</td><td>Laporan akhir</td><td>Rekapitulasi hasil kampanye dan sisa anggaran</td></tr>
<tr><td class="c">7.</td><td>Manajer akun</td><td>Satu narahubung khusus untuk koordinasi selama kampanye berlangsung</td></tr></table>
{h('D', 'Keunggulan Layanan')}
<p class="ind">Perbandingan layanan TAPP dengan metode distribusi yang umum digunakan disajikan pada Tabel 2.</p>
<div class="cap">Tabel 2. Perbandingan Metode Distribusi Konten</div>
<table class="t"><thead><tr><th style="width:25%">Aspek</th><th style="width:24%">Iklan Berbayar</th><th style="width:24%">Endorsement</th><th>TAPP</th></tr></thead>
<tr><td>Dasar pembayaran</td><td>Per tayang atau klik</td><td>Biaya tetap per unggahan</td><td>Per 1.000 tayangan terverifikasi</td></tr>
<tr><td>Kesan bagi audiens</td><td>Ditandai sebagai iklan</td><td>Bersifat alami</td><td>Bersifat alami, dari akun kreator</td></tr>
<tr><td>Apabila tayangan rendah</td><td>Anggaran tetap terpakai</td><td>Biaya tetap dibayarkan</td><td>Hanya membayar yang tercapai</td></tr>
<tr><td>Jumlah akun</td><td>Akun perusahaan</td><td>Satu atau beberapa akun</td><td>Banyak kreator sekaligus</td></tr>
<tr><td>Penanganan bot</td><td>Diatur oleh platform</td><td>Sulit diperiksa</td><td>Disaring sebelum dibayar</td></tr>
<tr><td>Pelaporan</td><td>Dasbor iklan</td><td>Tangkapan layar kreator</td><td>Dasbor dan laporan harian</td></tr></table>''')

bab('SKEMA BIAYA DAN PELAKSANAAN', f'''
{h('A', 'Skema Biaya')}
<p class="ind">Mitra hanya dikenakan biaya atas tayangan yang lolos verifikasi. Biaya tayangan dihitung dengan rumus sebagai berikut.</p>
<p class="formula">Biaya Tayangan = (Jumlah Tayangan Terverifikasi ÷ 1.000) × Tarif per 1.000 Tayangan</p>
<p class="ind">Komponen biaya kampanye disajikan pada Tabel 3. Besaran tarif per 1.000 tayangan dan biaya layanan disepakati dalam pertemuan kedua belah pihak dengan menyesuaikan platform, kategori konten, dan arahan kampanye.</p>
<div class="cap">Tabel 3. Komponen Biaya Kampanye</div>
<table class="t"><thead><tr><th style="width:9%">No.</th><th style="width:28%">Komponen</th><th>Uraian</th></tr></thead>
<tr><td class="c">1.</td><td>Setoran anggaran</td><td>Besaran anggaran kampanye ditentukan oleh Mitra dan disetorkan di awal</td></tr>
<tr><td class="c">2.</td><td>Biaya layanan</td><td>Bagian dari setoran untuk layanan TAPP, meliputi kreator, verifikasi, penyaringan bot, dan manajer akun</td></tr>
<tr><td class="c">3.</td><td>Anggaran tayangan</td><td>Sisa setoran yang hanya digunakan untuk tayangan terverifikasi</td></tr>
<tr><td class="c">4.</td><td>Pengembalian sisa</td><td>Anggaran tayangan yang tidak terpakai pada akhir kampanye dikembalikan kepada Mitra</td></tr></table>
{h('B', 'Program Uji Coba')}
<p class="ind">Sebagai langkah awal, TAPP mengusulkan pelaksanaan satu kampanye uji coba (pilot) dengan ketentuan sebagai berikut.</p>
<ol><li>Kampanye dimulai dengan anggaran terbatas yang disesuaikan dengan kebutuhan Mitra dan tetap hanya membayar tayangan yang lolos verifikasi.</li>
<li>Kampanye difokuskan pada satu produk atau promosi agar hasilnya mudah dievaluasi.</li>
<li>Biaya per tayangan terverifikasi dibandingkan dengan saluran pemasaran yang telah digunakan Mitra.</li>
<li>Apabila hasilnya sesuai dengan harapan, anggaran dapat ditingkatkan. Apabila tidak, sisa anggaran dikembalikan kepada Mitra.</li></ol>
{h('C', 'Jadwal Pelaksanaan')}
<p class="ind">Perkiraan jadwal pelaksanaan kampanye uji coba disajikan pada Tabel 4.</p>
<div class="cap">Tabel 4. Jadwal Pelaksanaan Kampanye Uji Coba</div>
<table class="t"><thead><tr><th style="width:9%">No.</th><th style="width:22%">Tahapan</th><th style="width:22%">Waktu</th><th>Kegiatan</th></tr></thead>
<tr><td class="c">1.</td><td>Pertemuan awal</td><td>Hari ke-1</td><td>Penyepakatan tujuan, audiens, platform, dan tarif</td></tr>
<tr><td class="c">2.</td><td>Persiapan</td><td>Hari ke-2 s.d. ke-3</td><td>Penyerahan materi dan arahan serta penyetoran anggaran</td></tr>
<tr><td class="c">3.</td><td>Pelaksanaan</td><td>Hari ke-3 s.d. ke-5</td><td>Kreator mulai mengambil kampanye dan memublikasikan klip</td></tr>
<tr><td class="c">4.</td><td>Pelaporan</td><td>Setiap hari</td><td>Pemantauan melalui dasbor dan laporan harian melalui surel</td></tr>
<tr><td class="c">5.</td><td>Evaluasi</td><td>Akhir kampanye</td><td>Penyampaian laporan akhir dan pengembalian sisa anggaran</td></tr></table>
<p class="src">Keterangan: waktu bersifat perkiraan dan menyesuaikan kesiapan materi dari Mitra.</p>''')

bab('HAK, KEWAJIBAN, DAN KETENTUAN UMUM', f'''
{h('A', 'Kewajiban TAPP')}
<ol><li>Menyiapkan kampanye dan membukanya bagi kreator terverifikasi.</li>
<li>Memastikan klip yang dipublikasikan sesuai dengan aturan konten yang telah disepakati.</li>
<li>Menyaring tayangan yang tidak wajar sebelum diperhitungkan sebagai biaya.</li>
<li>Menyediakan akses dasbor, laporan harian, dan laporan akhir.</li>
<li>Mengembalikan sisa anggaran tayangan yang tidak terpakai.</li></ol>
{h('B', 'Kewajiban Mitra')}
<ol><li>Menyerahkan materi dan arahan sebelum kampanye dimulai.</li>
<li>Menyetorkan anggaran kampanye di awal sesuai kesepakatan.</li>
<li>Memberikan masukan atau persetujuan konten apabila diperlukan.</li>
<li>Menunjuk satu narahubung untuk keperluan koordinasi.</li>
<li>Menjamin bahwa materi yang diserahkan tidak melanggar hak kekayaan intelektual pihak lain.</li></ol>
{h('C', 'Hak Para Pihak')}
<ol><li>Mitra berhak memantau hasil kampanye secara realtime serta meminta penurunan klip yang melanggar aturan konten.</li>
<li>TAPP berhak menghentikan kampanye secara otomatis apabila anggaran tayangan telah habis.</li></ol>
{h('D', 'Ketentuan Umum')}
<ol><li>Klip yang melanggar aturan konten tidak diperhitungkan dan dapat diminta untuk diturunkan.</li>
<li>Para pihak wajib menjaga kerahasiaan data dan informasi yang diperoleh selama kerja sama berlangsung.</li>
<li>Tarif, durasi, dan aturan konten dituangkan dalam perjanjian kerja sama tertulis sebelum kampanye dimulai.</li>
<li>Hal-hal yang belum diatur dalam proposal ini akan ditetapkan kemudian berdasarkan kesepakatan kedua belah pihak.</li></ol>''')

bab('PENUTUP', f'''
<p class="ind">Demikian proposal penawaran kerja sama ini kami sampaikan. Kami berharap proposal ini dapat menjadi bahan pertimbangan bagi Bapak/Ibu dalam menjalin kerja sama dengan TAPP. Kami terbuka untuk berdiskusi lebih lanjut serta menyesuaikan penawaran ini dengan kebutuhan Mitra.</p>
<p class="ind">Untuk keperluan penjadwalan pertemuan, Bapak/Ibu dapat menghubungi kami melalui WhatsApp {WA}, surel {EMAIL}, atau laman {WEB}/meeting.html. Atas perhatian dan kerja sama Bapak/Ibu, kami ucapkan terima kasih.</p>
{ttd(f'{TEMPAT_TGL}<br>')}''')

def f(label, val=''): return f'<div class="f"><span class="l">{label}</span><span class="c">:</span><span class="v">{val}</span></div>'
LAMPIRAN = f'''<div class="np"></div><div style="line-height:1.35">
<table class="kv" style="margin-left:auto;font-size:11pt;line-height:1.35"><tr><td>Lampiran</td><td>:</td><td>Proposal Nomor {NOMOR}</td></tr>
<tr><td>Tanggal</td><td>:</td><td>{TGL}</td></tr></table>
<div class="bab" style="margin-top:18pt">SURAT PERNYATAAN MINAT KERJA SAMA</div>
<p>Yang bertanda tangan di bawah ini:</p>
{f('Nama')}{f('Jabatan')}{f('Nama Perusahaan', MITRA if a.brand else '')}{f('Alamat Perusahaan')}{f('Nomor Telepon')}{f('Surel')}
<p class="ind" style="margin-top:10pt">dengan ini menyatakan berminat untuk melaksanakan kerja sama program distribusi konten melalui kreator bersama TAPP sebagaimana tercantum dalam proposal tersebut di atas, dengan rincian sebagai berikut.</p>
<div class="f"><span class="l">Jenis Kerja Sama</span><span class="c">:</span><span style="flex:1"><span class="box"></span>Kampanye Uji Coba &nbsp;&nbsp; <span class="box"></span>Kampanye Reguler</span></div>
<div class="f"><span class="l">Platform</span><span class="c">:</span><span style="flex:1"><span class="box"></span>TikTok &nbsp;&nbsp; <span class="box"></span>Instagram &nbsp;&nbsp; <span class="box"></span>YouTube</span></div>
{f('Produk/Materi')}{f('Periode Kampanye')}{f('Tarif per 1.000 Tayangan')}{f('Anggaran Kampanye')}
<p class="ind" style="margin-top:10pt">Tarif dan anggaran diisi sesuai hasil pertemuan kedua belah pihak. Surat pernyataan ini menjadi dasar penyusunan perjanjian kerja sama tertulis dan belum menimbulkan kewajiban pembayaran.</p>
<p style="text-align:right;margin-top:6pt">………………………, ………………………… {d.year}</p>
<div class="ttd2"><div class="b">Pihak Pertama,<br>TAPP<div class="sp"></div><div class="nm">{SIGN}</div>{JAB}</div>
<div class="b">Pihak Kedua,<br>Mitra<div class="sp"></div><div class="nm">{DOTS}</div>Nama, Jabatan, dan Cap Perusahaan</div></div></div>'''


# ---------------- proposal pengajuan kerja sama ----------------
PRE = 'SURAT PENGANTAR'
if a.pengajuan:
    PRE = 'KATA PENGANTAR'
    BABS.clear()
    COVER = html_doc(f"""<div style="height:297mm;padding:40mm 30mm 32mm 40mm;display:flex;flex-direction:column;align-items:center;text-align:center">
 <div style="font-weight:700;font-size:16pt;line-height:1.6">PROPOSAL PENGAJUAN KERJA SAMA<br>ANTARA TAPP DAN {MITRA.upper()}</div>
 <div style="margin-top:10pt;line-height:1.6">Program Distribusi Konten Video Pendek melalui Kreator</div>
 <div style="margin:60pt 0 14pt">{logo(170)}</div>
 <div style="font-weight:700;font-size:22pt;letter-spacing:8pt;color:{NAVY};margin-left:8pt">TAPP</div>
 <div style="margin-top:52pt;line-height:1.6">Diajukan kepada:<br><b>Yth. Pimpinan {MITRA}</b></div>
 <div style="margin-top:auto;font-weight:700;line-height:1.6">TAPP<br>{KOTA.upper()}<br>{d.year}</div>
</div>""", '@page{size:A4;margin:0}')
    SURAT = html_doc(f"""<div class="bab">KATA PENGANTAR</div>
<p class="ind">Puji syukur kami panjatkan ke hadirat Tuhan Yang Maha Esa sehingga proposal pengajuan kerja sama ini dapat tersusun dengan baik. Proposal ini disusun sebagai bentuk pengajuan kerja sama antara TAPP dan {MITRA} (selanjutnya disebut “Mitra”) dalam program distribusi konten video pendek melalui kreator.</p>
<p class="ind">Melalui kerja sama ini, kami berharap dapat membantu Mitra menjangkau lebih banyak audiens melalui konten yang bersifat alami, dengan biaya yang hanya didasarkan pada tayangan yang telah lolos verifikasi serta laporan yang dapat dipantau setiap hari.</p>
<p class="ind">Kami menyadari bahwa proposal ini masih dapat disempurnakan. Oleh karena itu, kami terbuka terhadap masukan dan penyesuaian sesuai kebutuhan Mitra. Atas perhatian dan kesempatan yang diberikan, kami ucapkan terima kasih.</p>
{ttd(f'{TEMPAT_TGL}<br>')}""")
    bab('PENDAHULUAN', f"""
{h('A', 'Latar Belakang')}
<p class="ind">Video pendek di TikTok, Instagram, dan YouTube telah menjadi salah satu sarana utama masyarakat dalam menemukan produk, tempat, dan layanan baru. Konten yang dibuat oleh individu dan tersebar secara alami cenderung lebih dipercaya dibandingkan iklan yang jelas ditandai sebagai iklan.</p>
<p class="ind">Di sisi lain, iklan berbayar mudah dilewati dan anggarannya tetap terpakai meskipun hasilnya belum optimal, sedangkan endorsement umumnya dibayar tetap per unggahan tanpa memperhatikan jumlah tayangan. Atas dasar itu, TAPP mengajukan kerja sama distribusi konten melalui banyak kreator sekaligus dengan biaya yang mengikuti hasil terverifikasi.</p>
{h('B', 'Maksud dan Tujuan')}
<p class="ind">Proposal ini dimaksudkan sebagai pengajuan resmi kerja sama antara TAPP dan Mitra, dengan tujuan sebagai berikut.</p>
<ol><li>Memperluas jangkauan materi dan produk Mitra melalui banyak akun kreator.</li>
<li>Menghadirkan konten yang alami sehingga lebih mudah diterima audiens.</li>
<li>Memastikan biaya pemasaran sebanding dengan hasil yang dapat diukur.</li></ol>""")
    bab('PROFIL TAPP', f"""
{h('A', 'Tentang TAPP')}
<p class="ind">TAPP adalah platform yang mempertemukan perusahaan dengan kreator terverifikasi untuk mendistribusikan materi perusahaan dalam bentuk klip video pendek di TikTok, Instagram, dan YouTube. Seluruh proses, mulai dari pembukaan kampanye, pengumpulan klip, verifikasi tayangan, hingga pelaporan, dijalankan melalui sistem TAPP.</p>
{h('B', 'Visi dan Misi')}
<p><b>Visi:</b> menjadi platform distribusi konten video pendek berbasis kreator yang terpercaya di Indonesia.</p>
<p style="margin-top:4pt"><b>Misi:</b></p>
<ol><li>Membantu perusahaan menjangkau audiens melalui konten yang alami dan terukur.</li>
<li>Membuka peluang penghasilan bagi kreator dari konten yang mereka buat.</li>
<li>Menjaga keterbukaan melalui verifikasi tayangan dan pelaporan harian.</li></ol>
{h('C', 'Identitas dan Kontak')}
<table class="kv" style="margin-left:22pt"><tr><td style="width:110pt">Nama</td><td>:</td><td>TAPP</td></tr>
<tr><td>Bidang</td><td>:</td><td>Platform distribusi konten video pendek</td></tr>
<tr><td>Penanggung jawab</td><td>:</td><td>{SIGN} ({JAB})</td></tr>
<tr><td>Laman</td><td>:</td><td>{WEB}</td></tr><tr><td>Surel</td><td>:</td><td>{EMAIL}</td></tr><tr><td>WhatsApp</td><td>:</td><td>{WA}</td></tr></table>""")
    bab('BENTUK KERJA SAMA', f"""
{h('A', 'Bentuk Kerja Sama')}
<p class="ind">Kerja sama berupa kampanye distribusi konten, yaitu pengolahan materi Mitra menjadi banyak klip video pendek oleh kreator terverifikasi TAPP yang dipublikasikan melalui akun media sosial masing-masing kreator.</p>
{h('B', 'Mekanisme Pelaksanaan')}
<ol><li>Mitra menyerahkan materi, arahan (brief), aturan konten, dan platform tujuan.</li>
<li>TAPP membuka kampanye bagi kreator terverifikasi.</li>
<li>Kreator membuat dan memublikasikan klip di TikTok, Instagram, atau YouTube.</li>
<li>Sistem TAPP menyaring tayangan tidak wajar, seperti bot dan akun palsu, sebelum diperhitungkan.</li>
<li>Anggaran terpakai sesuai tayangan terverifikasi dan kampanye berhenti otomatis saat anggaran habis.</li></ol>
{h('C', 'Skema Biaya')}
<p class="formula">Biaya Tayangan = (Tayangan Terverifikasi ÷ 1.000) × Tarif per 1.000 Tayangan</p>
<p class="ind">Besaran tarif dan biaya layanan disepakati bersama dalam pertemuan kedua belah pihak. Anggaran tayangan yang tidak terpakai dikembalikan kepada Mitra.</p>
{h('D', 'Jangka Waktu')}
<p class="ind">Kerja sama diawali dengan satu kampanye uji coba (pilot) untuk satu produk atau promosi. Apabila hasilnya sesuai harapan, kerja sama dapat dilanjutkan menjadi kampanye reguler dengan jangka waktu yang dituangkan dalam perjanjian tertulis.</p>""")
    bab('KEUNTUNGAN KERJA SAMA', f"""
{h('A', 'Keuntungan bagi Mitra')}
<ol><li>Materi tersebar melalui banyak kreator secara bersamaan.</li>
<li>Hanya membayar tayangan yang lolos verifikasi.</li>
<li>Hasil dapat dipantau melalui dasbor realtime dan laporan harian.</li>
<li>Didampingi satu manajer akun selama kampanye.</li></ol>
{h('B', 'Keuntungan bagi TAPP')}
<ol><li>Memperoleh mitra dan materi kampanye bagi jaringan kreator TAPP.</li>
<li>Membangun portofolio dan rekam jejak kampanye.</li></ol>
{h('C', 'Hak dan Kewajiban')}
<table class="t"><thead><tr><th style="width:50%">TAPP</th><th>Mitra</th></tr></thead>
<tr><td>Menyiapkan dan membuka kampanye bagi kreator terverifikasi</td><td>Menyerahkan materi dan arahan sebelum kampanye dimulai</td></tr>
<tr><td>Menyaring tayangan tidak wajar sebelum diperhitungkan</td><td>Menyetorkan anggaran kampanye di awal sesuai kesepakatan</td></tr>
<tr><td>Menyediakan dasbor, laporan harian, dan laporan akhir</td><td>Menunjuk satu narahubung untuk koordinasi</td></tr>
<tr><td>Mengembalikan sisa anggaran tayangan yang tidak terpakai</td><td>Menjamin materi tidak melanggar hak kekayaan intelektual pihak lain</td></tr></table>""")
    bab('PENUTUP', f"""
<p class="ind">Demikian proposal pengajuan kerja sama ini kami sampaikan. Besar harapan kami agar Bapak/Ibu berkenan menerima pengajuan ini sehingga kerja sama antara TAPP dan {MITRA} dapat terjalin dan memberikan manfaat bagi kedua belah pihak.</p>
<p class="ind">Untuk penjadwalan pertemuan, Bapak/Ibu dapat menghubungi kami melalui WhatsApp {WA} atau surel {EMAIL}. Atas perhatian dan kerja sama Bapak/Ibu, kami ucapkan terima kasih.</p>
{ttd(f'{TEMPAT_TGL}<br>')}""")

# ---------------- versi ringkas ----------------
RINGKAS = html_doc(f"""
<p style="text-align:right;margin:0 0 10pt">{TEMPAT_TGL}</p>
<table class="kv">
<tr><td style="width:58pt">Nomor</td><td>:</td><td>{NOMOR}</td></tr>
<tr><td>Sifat</td><td>:</td><td>Biasa</td></tr>
<tr><td>Lampiran</td><td>:</td><td>1 (satu) lembar</td></tr>
<tr><td>Hal</td><td>:</td><td>Penawaran Kerja Sama Program Distribusi Konten</td></tr></table>
<p style="margin:14pt 0;text-align:left">Yth. Pimpinan {MITRA}<br>di Tempat</p>
<p class="ind">Dengan hormat, TAPP selaku platform distribusi konten video pendek berbasis kreator bermaksud mengajukan penawaran kerja sama kepada {MITRA} (selanjutnya disebut “Mitra”) dalam bentuk program distribusi konten melalui kreator, dengan uraian singkat sebagai berikut.</p>
{h('A', 'Bentuk Kerja Sama')}
<p class="ind">Materi Mitra diolah menjadi banyak klip video pendek oleh kreator terverifikasi TAPP dan dipublikasikan melalui akun TikTok, Instagram, dan YouTube milik para kreator. Mitra hanya membayar tayangan yang lolos verifikasi (qualified views), dengan anggaran yang ditetapkan sejak awal.</p>
{h('B', 'Mekanisme')}
<ol><li>Mitra menyerahkan materi, arahan (brief), aturan konten, dan platform tujuan.</li>
<li>TAPP membuka kampanye bagi kreator terverifikasi; kreator membuat dan memublikasikan klip.</li>
<li>Sistem TAPP menyaring tayangan tidak wajar (bot, akun palsu, akun tidak relevan) sebelum diperhitungkan.</li>
<li>Anggaran terpakai sesuai tayangan terverifikasi dan kampanye berhenti otomatis saat anggaran habis.</li></ol>
{h('C', 'Keluaran bagi Mitra')}
<ol><li>Distribusi klip oleh banyak kreator secara bersamaan.</li>
<li>Dasbor realtime serta laporan harian melalui surel.</li>
<li>Laporan akhir kampanye dan pengembalian sisa anggaran tayangan.</li>
<li>Satu manajer akun sebagai narahubung selama kampanye.</li></ol>
{h('D', 'Skema Biaya')}
<p class="formula" style="font-weight:400">Biaya Tayangan = (Tayangan Terverifikasi ÷ 1.000) × Tarif per 1.000 Tayangan</p>
<p class="ind">Besaran tarif dan biaya layanan disepakati dalam pertemuan kedua belah pihak, menyesuaikan platform, kategori konten, dan arahan kampanye. Anggaran tayangan yang tidak terpakai dikembalikan kepada Mitra.</p>
{h('E', 'Usulan Langkah Awal')}
<p class="ind">TAPP mengusulkan satu kampanye uji coba (pilot) dengan anggaran terbatas untuk satu produk atau promosi. Hasilnya dapat dibandingkan dengan saluran pemasaran yang telah digunakan Mitra sebelum anggaran ditingkatkan. Perkiraan waktu dari pertemuan awal hingga klip pertama terbit adalah 3 sampai 5 hari kerja.</p>
<p class="ind" style="margin-top:8pt">Demikian penawaran ini kami sampaikan. Untuk penjadwalan pertemuan, Bapak/Ibu dapat menghubungi kami melalui WhatsApp {WA} atau surel {EMAIL}. Atas perhatian Bapak/Ibu, kami ucapkan terima kasih.</p>
{ttd()}
{LAMPIRAN.replace('1 (satu) berkas', '')}""")

def body_html():
    parts = []
    for i, (t, _, b) in enumerate(BABS):
        parts.append(f'<div class="{"np" if i else ""}"><div class="bab">BAB {ROMAWI[i]}<br>{t}</div>{b}</div>')
    return html_doc(''.join(parts) + LAMPIRAN)

def toc_html(pages):
    def row(t, n, ind=0, bold=False):
        return (f'<div class="tr" style="padding-left:{ind}pt;{"font-weight:700" if bold else ""}"><span>{t}</span>'
                f'<span class="lead"></span><span class="pn">{n}</span></div>')
    r = [row('HALAMAN SAMPUL', '', 0, True), row(PRE, '', 0, True), row('DAFTAR ISI', 'i', 0, True)]
    for i, (t, subs, _) in enumerate(BABS):
        r.append(row(f'BAB {ROMAWI[i]} {t}', pages.get(('bab', i), ''), 0, True))
        r += [row(f'{l}. {s}', pages.get(('sub', i, l), ''), 22) for l, s in subs]
    r.append(row('LAMPIRAN', pages.get('lamp', ''), 0, True))
    r.append(row('Surat Pernyataan Minat Kerja Sama', pages.get('lamp', ''), 22))
    return html_doc('<div class="bab">DAFTAR ISI</div>' + ''.join(r))

out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter

def render(pg, htm, path, foot=None):
    tmp = out / '_tmp.html'; tmp.write_text(htm); pg.goto(tmp.as_uri()); pg.wait_for_timeout(300)
    kw = {} if foot is None else dict(display_header_footer=True, header_template=KOP, footer_template=foot, margin=MARGIN)
    pg.pdf(path=str(path), format='A4', print_background=True, **kw); tmp.unlink()

if a.ringkas:
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium'); pg = br.new_page()
        name = 'Proposal-TAPP-Ringkas' + (f'-{re.sub(r"[^A-Za-z0-9]", "", a.brand)}' if a.brand else '') + '.pdf'
        render(pg, RINGKAS, out / name, footer('<span class="pageNumber"></span>')); br.close()
    w = PdfWriter(clone_from=str(out / name)); w.add_metadata({'/Title': 'Penawaran Kerja Sama TAPP', '/Author': 'TAPP'})
    with open(out / name, 'wb') as fh: w.write(fh)
    print('wrote', out / name, len(w.pages), 'pages'); raise SystemExit
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path='/opt/pw-browsers/chromium'); pg = br.new_page()
    render(pg, COVER, out / '_1.pdf')
    render(pg, SURAT, out / '_2.pdf', NO_FOOT)
    render(pg, body_html(), out / '_4.pdf', footer('<span class="pageNumber"></span>'))
    texts = [re.sub(r'\s+', ' ', x.extract_text() or '') for x in PdfReader(str(out / '_4.pdf')).pages]
    pages, start = {}, 0
    for i, (t, subs, _) in enumerate(BABS):
        for n in range(start, len(texts)):
            if f'BAB {ROMAWI[i]} ' in texts[n] and t.split()[0].rstrip(',') in texts[n]:
                start = n; break
        pages[('bab', i)] = start + 1
        for l, s in subs:
            for n in range(start, len(texts)):
                if f'{l}.{s}' in texts[n].replace(f'{l}. ', f'{l}.'): pages[('sub', i, l)] = n + 1; break
    pages['lamp'] = len(texts)
    render(pg, toc_html(pages), out / '_3.pdf', footer('i'))
    br.close()

w = PdfWriter()
for part in ('_1', '_2', '_3', '_4'):
    for x in PdfReader(str(out / f'{part}.pdf')).pages: w.add_page(x)
    (out / f'{part}.pdf').unlink()
w.add_metadata({'/Title': 'Proposal ' + ('Pengajuan' if a.pengajuan else 'Penawaran') + ' Kerja Sama TAPP', '/Author': 'TAPP'})
name = ('Proposal-Pengajuan-TAPP' if a.pengajuan else 'Proposal-TAPP') + (f'-{re.sub(r"[^A-Za-z0-9]", "", a.brand)}' if a.brand else '') + '.pdf'
with open(out / name, 'wb') as fh: w.write(fh)
print('wrote', out / name, len(w.pages), 'pages', pages)
