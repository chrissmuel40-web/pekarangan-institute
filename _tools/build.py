#!/usr/bin/env python3
"""Pekarangan: generator situs statis.

Membaca data/*.json lalu menulis ulang semua file .html di folder root.
Ini menggantikan logika PHP (include header/footer, loop database, helper e(), rp(), foto(), card()).
Hanya butuh Python 3 (diuji di 3.12, tanpa paket tambahan).   Jalankan:  python _tools/build.py
Situs TIDAK butuh Python untuk dibuka atau di-hosting; skrip ini hanya untuk memperbarui isi.
"""
import html, json, re, sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
DATA, IMG = ROOT / 'data', ROOT / 'assets' / 'img'
FOTO_RE = re.compile(r'^[a-f0-9]{24}\.(jpg|png|webp)$')          # sama dengan FOTO_RE di PHP


def load(name):
    with open(DATA / f'{name}.json', encoding='utf-8') as f:
        return json.load(f)


SITE, PRODUCTS, PROGRAMS = load('site'), load('products'), load('programs')
FAQ, TEAM, DONATIONS, ORDERS = load('faq'), load('team'), load('donations'), load('orders')
TEKS, WA = SITE['teks'], re.sub(r'\D', '', SITE.get('whatsapp', ''))


# ---------------------------------------------------------------- helper (padanan fungsi PHP)
def t(k):            return TEKS.get(k, '')
def e(s):            return html.escape(str(s if s is not None else ''), quote=True)          # e()
def rp(n):           return 'Rp ' + f'{int(round(float(n or 0))):,}'.replace(',', '.')        # rp()
def nl2br(s):        return s.replace('\r', '').replace('\n', '<br />\n')                     # nl2br()
def mask(n):                                                                                  # mask()
    n = (n or '').strip()
    return 'Anonim' if n in ('', 'Anonim') else ' '.join(w[0] + '***' for w in re.split(r'\s+', n))
def status_cls(s):   return 'ok' if s in ('Selesai', 'Tersalurkan') else ('bad' if s in ('Dibatalkan', 'Tertunda') else 'wait')
def kategori():      return [x.strip() for x in t('kategori').split('\n') if x.strip()]
def foto_ada(f):     return bool(FOTO_RE.match(f or '')) and (IMG / f).is_file()              # foto_ada()


def foto(f, alt, thumb=True, eager=False):                                                    # foto()
    if not foto_ada(f):
        return ''
    u = 't_' + f if thumb and (IMG / ('t_' + f)).is_file() else f
    attr = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img src="assets/img/{u}" alt="{e(alt)}" {attr} decoding="async">'


def kumpul(p):       # dana terkumpul = awal + donasi berstatus Diproses/Tersalurkan
    return p['awal'] + sum(d['jumlah'] for d in DONATIONS
                           if d['program_id'] == p['id'] and d['status'] in ('Diproses', 'Tersalurkan'))


def programs(all_=False):
    return [dict(p, kumpul=kumpul(p)) for p in sorted(PROGRAMS, key=lambda x: x['id']) if all_ or p.get('aktif', 1)]


def card(p):                                                                                  # card()
    img = foto(p['foto'], p['nama']) or f"[Foto {e(p['nama'].lower())}]"
    return (f'<article class="card" data-kat="{e(p["kat"])}" data-nama="{e(p["nama"].lower())}" data-harga="{int(p["harga"])}">'
            f'<a href="produk-{int(p["id"])}.html" class="ph">{img}</a><div class="cb"><small>{e(p["kat"])}</small>'
            f'<h3>{e(p["nama"])}</h3><p class="muted">{e(p["pembuat"])}</p><div class="row"><b>{rp(p["harga"])}</b>'
            f'<a class="lnk" href="produk-{int(p["id"])}.html">Detail →</a></div></div></article>')


def pcard(p):                                                                                 # pcard()
    pct = min(100, int(p['kumpul'] / p['target'] * 100 + 0.5)) if p['target'] > 0 else 0   # round() ala PHP
    img = foto(p.get('foto', ''), p['nama']) or '[Foto kegiatan program]'
    return (f'<article class="card pg" data-fokus="{e(p["fokus"])}"><div class="ph">{img}</div><div class="cb">'
            f'<small>{e(p["fokus"])}</small><h3>{e(p["nama"])}</h3><p class="muted">{e(p["deskripsi"])}</p>'
            f'<div class="meter" role="progressbar" aria-valuenow="{pct}" aria-valuemin="0" aria-valuemax="100"><i style="width:{pct}%"></i></div>'
            f'<p class="mono">{rp(p["kumpul"])} dari {rp(p["target"])} · sisa {int(p["sisa_hari"])} hari</p>'
            f'<div class="row"><a class="lnk" href="program.html#faq">Tentang program →</a>'
            f'<a class="btn o sm" href="donasi.html?program={int(p["id"])}">Donasi</a></div></div></article>')


# ---------------------------------------------------------------- kerangka halaman (header.php + footer.php)
NAV = [('index', 'Beranda'), ('katalog', 'Katalog'), ('program', 'Program'), ('transparansi', 'Transparansi'), ('tentang', 'Tentang kami')]
CSP = ("default-src 'self'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; "
       "img-src 'self' data: blob:; script-src 'self'; form-action 'self'; base-uri 'self'")
FAVICON = 'data:image/svg+xml,' + quote("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect width='100' height='100' rx='22' fill='#0b4ea2'/>"
                                         "<text x='50' y='74' font-size='72' text-anchor='middle' fill='#fff'>⌂</text></svg>")
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400..800&amp;display=swap">')


def page(title, key, body, desc=''):
    on = ' class="on" aria-current="page"'
    nav = ''.join('<a href="%s.html"%s>%s</a>' % (f, on if key == f else '', l) for f, l in NAV)
    meta = f'<meta name="description" content="{e(desc)}">' if desc else ''
    mail = e(t('contact_email'))
    return f'''<!DOCTYPE html>
<html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
{meta}
<title>{e(title)} | Pekarangan</title>
<link rel="icon" href="{FAVICON}">
{FONTS}
<link rel="stylesheet" href="assets/css/style.css"></head>
<body>
<header class="top"><div class="wrap bar">
<a class="logo" href="index.html"><span class="lg">⌂</span><span>pekarangan<small>Berbagi</small></span></a>
<button class="burger" aria-label="Buka menu" aria-expanded="false">☰</button>
<nav id="nav">{nav}<a class="btn o sm" href="donasi.html">Donasi</a></nav>
</div></header><main>
{body}
</main>
<footer class="foot"><div class="wrap fgrid">
<div><a class="logo" href="index.html"><span class="lg">⌂</span><span>pekarangan<small>Berbagi</small></span></a><p class="accent">{e(t('footer_tag'))}</p><p class="muted">{e(t('footer_desc'))}</p></div>
<div><h4>Jelajahi</h4><a href="katalog.html">Katalog</a><a href="program.html">Program</a><a href="transparansi.html">Transparansi</a><a href="tentang.html">Tentang kami</a></div>
<div><h4>Kontak</h4><a href="mailto:{mail}">{mail}</a></div>
<p class="muted small full">© <span id="yr">2026</span> Pekarangan. Transaksi komersial dan donasi dicatat terpisah.</p></div></footer>
<script src="assets/js/app.js"></script></body></html>
'''


def write(name, content):
    (ROOT / name).write_text(content, encoding='utf-8')
    return name


# ---------------------------------------------------------------- halaman
def sum_where(rows, field, *statuses):
    return sum(r[field] for r in rows if r['status'] in statuses)


def build_index():
    prod = [p for p in sorted(PRODUCTS, key=lambda x: x['id']) if p['aktif']][:3]
    prog = programs()[:2]
    ks, kn = sum_where(ORDERS, 'total', 'Selesai'), sum(1 for o in ORDERS if o['status'] != 'Dibatalkan')
    ds, dn = sum_where(DONATIONS, 'jumlah', 'Diproses', 'Tersalurkan'), sum(1 for d in DONATIONS if d['status'] in ('Diproses', 'Tersalurkan'))
    img = foto(t('home_img'), t('home_img_alt'), False, True) or '[Foto kegiatan warga]'
    three = ''.join(f'<div><h3>{e(t(f"p{i}t"))}</h3><p class="muted">{e(t(f"p{i}d"))}</p></div>' for i in (1, 2, 3))
    progs = ''.join(pcard(p) for p in prog) or '<p class="muted">Belum ada program aktif.</p>'
    body = f'''<section class="wrap hero"><div><p class="kicker">Usaha lokal, ruang bersama</p><h1>{nl2br(e(t('home_title')))}</h1><p class="lead">{e(t('home_lead'))}</p><p class="muted">{e(t('home_body'))}</p><p><a class="btn b" href="katalog.html">Jelajahi karya →</a> <a class="btn o" href="donasi.html">Donasi</a></p></div><div class="ph tall">{img}</div></section>
<section class="wrap three">{three}</section>
<section class="wrap"><div class="shead"><h2>{e(t('home_prod_h'))}</h2><a class="lnk" href="katalog.html">Semua karya →</a></div><div class="grid g3">{''.join(card(p) for p in prod)}</div></section>
<section class="wrap"><div class="shead"><h2>{e(t('home_prog_h'))}</h2><a class="lnk" href="program.html">Lihat semua program →</a></div><div class="grid g2">{progs}</div></section>
<section class="wrap split"><div><h2>{e(t('home_trust_h'))}</h2><p class="muted">{e(t('home_trust_b'))}</p><a class="btn ghost" href="transparansi.html">Baca laporan</a></div><div><div class="note"><h3 class="accent">Transaksi komersial</h3><p class="mono">{rp(ks)} · {kn} pesanan</p></div><div class="note"><h3 class="accent">Donasi</h3><p class="mono">{rp(ds)} · {dn} donasi</p></div></div></section>
<section class="wrap cta"><p class="accent big">{nl2br(e(t('home_cta')))}</p><a class="btn b" href="donasi.html">Ikut berkontribusi →</a></section>'''
    return write('index.html', page('Beranda', 'index', body, t('home_lead') + ' ' + t('home_body')))


def build_katalog():
    items = [p for p in sorted(PRODUCTS, key=lambda x: x['id']) if p['aktif']]
    radios = ''.join(f'<label><input type="radio" name="kat" value="{e(k)}"> {e(k)}</label>' for k in kategori())
    body = f'''<section class="wrap phead"><h1>{e(t('katalog_title'))}</h1><p class="muted">{e(t('katalog_intro'))}</p></section>
<section class="wrap side"><aside class="filters"><h4>Kategori</h4>
<label><input type="radio" name="kat" value="" checked> Semua produk</label>
{radios}</aside>
<div><div class="tools"><input id="q" type="search" placeholder="Cari produk…" aria-label="Cari produk"><select id="sort" aria-label="Urutkan"><option value="">Urutkan</option><option value="asc">Harga terendah</option><option value="desc">Harga tertinggi</option></select></div>
<p class="muted small" id="count"></p><div class="grid g3" id="list">{''.join(card(p) for p in items)}</div><p id="empty" class="muted" hidden>Belum ada produk yang cocok. Coba kata kunci atau kategori lain.</p></div></section>
<section class="wrap note2"><h2>Belanja adalah transaksi komersial, bukan donasi.</h2><p class="muted">{e(t('katalog_note'))} <a class="lnk" href="program.html">Lihat program</a></p></section>'''
    return write('katalog.html', page('Katalog', 'katalog', body, t('katalog_intro')))


ORDER_OK = '''<div class="alert ok" id="ord-ok" role="status" hidden><h2>Pesanan disiapkan.</h2>
<p>Kode pesanan <b class="ok-kode"></b>. <b>Satu langkah lagi:</b> kirim pesan yang terbuka di aplikasi emailmu agar pengelola dapat memproses pesanan ini. Jika tidak terbuka, salin rincian di bawah dan kirim ke <a class="lnk" href="mailto:{mail}">{mail}</a>.</p>
<textarea class="ok-text" readonly rows="8" aria-label="Rincian pesanan"></textarea>
<p><a class="btn b ok-mail" href="#">Buka email</a> <button type="button" class="btn ghost ok-copy">Salin rincian</button></p></div>'''


def build_produk(p):
    fotos = [f for f in (p['foto'], p['foto2'], p['foto3'], p['foto4']) if foto_ada(f)]
    rel = sorted((r for r in PRODUCTS if r['aktif'] and r['id'] != p['id']), key=lambda r: (r['kat'] == p['kat'], r['id']))[:2]   # ORDER BY (kat=?) ASC, id
    main = foto(fotos[0], p['nama'], False, True) if fotos else f"[Foto utama {e(p['nama'].lower())}]"
    thumbs = ''
    if len(fotos) > 1:
        thumbs = '<div class="grid g4 thumbs">' + ''.join(
            f'<button type="button" class="thumb{"" if i else " on"}" data-full="assets/img/{e(f)}" data-alt="{e(p["nama"])}" aria-label="Lihat foto {i + 1}">{foto(f, f"Foto {i + 1}")}</button>'
            for i, f in enumerate(fotos)) + '</div>'
    cerita = nl2br(e(p['cerita'])) if p['cerita'] != '' else f"Karya ini dibuat oleh {e(p['pembuat'])}. Hasil penjualan kembali ke pembuatnya."
    relhtml = (f'<div class="shead"><h2>Masih dari etalase lokal.</h2></div><div class="grid g2">{"".join(card(r) for r in rel)}</div>') if rel else ''
    mail = e(t('contact_email'))
    body = f'''<section class="wrap"><p class="crumb"><a href="index.html">Beranda</a> / <a href="katalog.html">Katalog</a> / {e(p['nama'])}</p>
<div class="detail"><div><div class="ph tall">{main}</div>{thumbs}</div>
<div><small>{e(p['kat'])}</small><h1>{e(p['nama'])}</h1><p class="muted">Dibuat oleh {e(p['pembuat'])}</p><p class="price">{rp(p['harga'])}</p><p>{e(p['deskripsi'])}</p>
{ORDER_OK.format(mail=mail)}
<form class="dform1" novalidate data-produk="{e(p['nama'])}" data-harga="{int(p['harga'])}" data-email="{mail}" data-wa="{WA}">
<p class="err gen"></p>
<label>Nama<input name="nama" maxlength="100"><span class="err"></span></label>
<label>Telepon atau email<input name="kontak" maxlength="60"><span class="err"></span></label>
<label>Jumlah<input name="jumlah" type="number" min="1" max="50" value="1"><span class="err"></span></label>
<button class="btn b full">Pesan sekarang</button><noscript><p class="err">Formulir pesanan membutuhkan JavaScript. Kirim pesanan langsung ke {mail}.</p></noscript></form>
<p class="muted small">Pembelian ini tercatat sebagai transaksi komersial.</p></div></div>
<div class="split"><div><h2>Bahan, proses, perawatan.</h2><dl><dt>Bahan</dt><dd>{e(p['bahan'])}</dd><dt>Proses</dt><dd>{e(p['proses'])}</dd><dt>Perawatan</dt><dd>{e(p['rawat'])}</dd></dl></div><div><h2 class="accent">Mengenal proses, bukan sekadar hasil.</h2><p class="muted">{cerita}</p></div></div>
{relhtml}</section>'''
    return write(f'produk-{p["id"]}.html', page(p['nama'], 'katalog', body, p['deskripsi'][:155]))


def build_program():
    lst = programs()
    fokus = list(dict.fromkeys(p['fokus'] for p in lst))
    opts = ''.join(f'<option>{e(f)}</option>' for f in fokus)
    faq = ''.join(f'<details><summary>{e(f["tanya"])}</summary><p class="muted">{e(f["jawab"])}</p></details>' for f in sorted(FAQ, key=lambda x: (x['urut'], x['id'])))
    body = f'''<section class="wrap phead"><h1>{e(t('program_title'))}</h1><p class="muted">{e(t('program_intro'))}</p></section>
<section class="wrap"><div class="tools"><select id="fokus" aria-label="Fokus program"><option value="">Semua fokus</option>{opts}</select></div>
<div class="grid g3" id="plist">{''.join(pcard(p) for p in lst)}</div>{'' if lst else '<p class="muted">Belum ada program aktif.</p>'}</section>
<section class="wrap three"><div><h3>Pilihan sadar</h3><p class="muted">Kamu memilih sendiri program yang didukung.</p></div><div><h3>Proses terbuka</h3><p class="muted">Penyaluran dicatat di halaman transparansi.</p></div><div><h3>Tanpa paksaan</h3><p class="muted">Nominal bebas, tanpa batas minimum tinggi.</p></div></section>
<section class="wrap" id="faq"><h2>Sebelum kamu berbagi.</h2>{faq}</section>'''
    return write('program.html', page('Program', 'program', body, t('program_intro')))


def build_donasi():
    progs = programs()
    mn = max(1000, int(re.sub(r'\D', '', t('don_min')) or 0))
    presets = [int(x) for x in (s.strip() for s in t('don_presets').split(',')) if x.isdigit() and int(x) > 0]
    mail = e(t('contact_email'))
    head = f'''<section class="wrap phead"><a class="lnk" href="program.html">← Kembali ke program</a><h1>{e(t('don_title'))}</h1><p class="muted">{e(t('don_intro'))}</p></section>'''
    if not progs:   # data asli: tabel programs kosong, sehingga form lama selalu gagal validasi. Tampilkan keadaan yang jujur.
        body = head + f'''
<section class="wrap"><div class="alert wait" role="status"><h2>Belum ada program yang dibuka.</h2><p class="muted">Donasi dibuka setelah ada program aktif. Untuk berdonasi lebih awal, hubungi pengelola di <a class="lnk" href="mailto:{mail}">{mail}</a>.</p><a class="btn b" href="program.html">Lihat halaman program</a></div></section>'''
        return write('donasi.html', page('Donasi', 'donasi', body, t('don_intro')))
    options = ''.join(f'<option value="{int(p["id"])}"{" selected" if i == 0 else ""}>{e(p["nama"])}</option>' for i, p in enumerate(progs))
    chips = ''.join(f'<button type="button" class="amt" data-v="{a}">{rp(a)}</button>' for a in presets)
    body = head + f'''
<section class="wrap">
<div class="alert ok" id="don-ok" role="status" hidden><h2>Terima kasih.</h2><p>Donasi <b class="ok-nom"></b> untuk <b class="ok-prog"></b> disiapkan dengan kode <b class="ok-kode"></b>.</p>
<p><b>Satu langkah lagi:</b> kirim pesan yang terbuka di aplikasi emailmu agar pengelola dapat mencatat donasi ini. Jika tidak terbuka, salin rincian di bawah dan kirim ke <a class="lnk" href="mailto:{mail}">{mail}</a>.</p>
<p class="muted">{e(t('don_pay'))}</p><textarea class="ok-text" readonly rows="9" aria-label="Rincian donasi"></textarea>
<p><a class="btn o ok-mail" href="#">Buka email</a> <button type="button" class="btn ghost ok-copy">Salin rincian</button> <a class="btn b" href="transparansi.html">Lihat laporan</a></p></div>
<form class="dform" id="dform" novalidate data-min="{mn}" data-email="{mail}" data-wa="{WA}"><div>
<p class="err gen"></p>
<h3>01 Kontribusimu</h3>
<div class="chips" role="group" aria-label="Frekuensi"><label><input type="radio" name="freq" value="Sekali" checked> Sekali</label><label><input type="radio" name="freq" value="Bulanan"> Bulanan</label></div>
<label>Program<select name="program" id="prog">{options}</select><span class="err"></span></label>
<div class="chips">{chips}</div>
<label>Nominal<input name="nominal" id="nominal" inputmode="numeric" placeholder="Rp 0"><span class="err"></span></label>
<h3>02 Data donatur</h3>
<label>Nama<input name="nama" maxlength="100"><span class="err"></span></label>
<label>Email<input name="email" type="email" maxlength="120"><span class="err"></span></label>
<label class="chk"><input type="checkbox" name="anon"> Donasi sebagai anonim</label>
<label>Pesan (opsional)<textarea name="pesan" rows="3" maxlength="500"></textarea><span class="err"></span></label>
<h3>03 Metode pembayaran</h3>
<label class="chk"><input type="radio" name="metode" value="Transfer bank" checked> Transfer bank</label><label class="chk"><input type="radio" name="metode" value="QRIS"> QRIS</label>
</div>
<aside class="sum"><h3 class="accent">Ringkasan</h3><dl><dt>Program</dt><dd id="s-prog"></dd><dt>Nominal</dt><dd id="s-nom">Rp 0</dd><dt>Biaya layanan</dt><dd>Rp 0</dd><dt><b>Total</b></dt><dd><b id="s-tot">Rp 0</b></dd></dl><button class="btn o full">Berbagi sekarang</button><p class="muted small">Donasi minimal {rp(mn)}. Dana disalurkan penuh ke program terpilih.</p><noscript><p class="err">Formulir donasi membutuhkan JavaScript. Hubungi {mail}.</p></noscript></aside></form></section>'''
    return write('donasi.html', page('Donasi', 'donasi', body, t('don_intro')))


def build_tentang():
    pil = ''.join(f'<div class="note"><h3>{e(t(f"ab{i}t"))}</h3><p class="muted">{e(t(f"ab{i}d"))}</p></div>' for i in (1, 2, 3))
    team = ''
    if TEAM:
        cells = ''.join(
            f'<div class="note"><div class="ph sq">{foto(m.get("foto", ""), m["nama"]) or "[Foto]"}</div><h3>{e(m["nama"])}</h3><p class="muted">{e(m["peran"])}</p>'
            + (f'<p class="small">{e(m["bio"])}</p>' if m.get('bio', '') != '' else '') + '</div>'
            for m in sorted(TEAM, key=lambda x: (x['urut'], x['id'])))
        team = f'<section class="wrap"><h2>Tim</h2><div class="grid g3">{cells}</div></section>\n'
    img = foto(t('about_img'), t('about_img_alt'), False, True) or '[Foto pendiri dan pengrajin]'
    body = f'''<section class="wrap hero"><div><h1>{e(t('about_title'))}</h1><p class="accent big">{e(t('about_tag'))}</p><p class="muted">{e(t('about_body'))}</p></div><div class="ph tall">{img}</div></section>
<section class="wrap"><h2>{e(t('about_h2'))}</h2><div class="grid g3">{pil}</div></section>
<section class="wrap"><h2>{e(t('about_src_h'))}</h2><div class="grid g2"><div class="note"><h3>{e(t('srcA_t'))}</h3><p class="muted">{e(t('srcA_d'))}</p></div><div class="note"><h3>{e(t('srcB_t'))}</h3><p class="muted">{e(t('srcB_d'))}</p></div></div></section>
{team}<section class="wrap cta"><p class="accent big">{e(t('about_cta'))}</p><a class="btn b" href="donasi.html">Ayo berkontribusi →</a></section>'''
    return write('tentang.html', page('Tentang kami', 'tentang', body, t('about_body')))


def build_transparansi():
    pname = {p['id']: p['nama'] for p in PROGRAMS}
    don = sorted(DONATIONS, key=lambda x: (x['tanggal'], x['id']), reverse=True)
    ordr = sorted(ORDERS, key=lambda x: (x['tanggal'], x['id']), reverse=True)
    empty = lambda n: f'<tr class="empty-row"{" hidden" if n else ""}><td colspan="6">Belum ada catatan pada rentang ini.</td></tr>'
    drows = ''.join(
        f'<tr data-d="{e(x["tanggal"])}" data-v="{int(x["jumlah"])}" data-s="{e(x["status"])}"><td>{e(x["kode"])}</td><td>{e(x["tanggal"])}</td><td>{e(mask(x["donatur"]))}</td>'
        f'<td>{e(pname.get(x["program_id"], "—"))}</td><td>{rp(x["jumlah"])}</td><td class="{status_cls(x["status"])}">{e(x["status"])}</td></tr>' for x in don)
    orows = ''.join(
        f'<tr data-d="{e(x["tanggal"])}" data-v="{int(x["total"])}" data-s="{e(x["status"])}"><td>{e(x["kode"])}</td><td>{e(x["tanggal"])}</td><td>{e(mask(x["pembeli"]))}</td>'
        f'<td>{e(x["produk"])} ×{int(x["jumlah"])}</td><td>{rp(x["total"])}</td><td class="{status_cls(x["status"])}">{e(x["status"])}</td></tr>' for x in ordr)
    masuk, salur, proses = sum_where(don, 'jumlah', 'Diproses', 'Tersalurkan'), sum_where(don, 'jumlah', 'Tersalurkan'), sum_where(don, 'jumlah', 'Diproses')
    sel, pro, n = sum_where(ordr, 'total', 'Selesai'), sum_where(ordr, 'total', 'Diproses'), sum(1 for o in ordr if o['status'] != 'Dibatalkan')
    note = lambda lbl, i, v: f'<div class="note"><small>{lbl}</small><p class="mono big2" id="{i}">{v}</p></div>'
    body = f'''<section class="wrap phead"><h1>{e(t('trans_title'))}</h1><p class="muted">{e(t('trans_intro'))}</p>
<form class="tools" id="tf"><input type="date" name="dari" aria-label="Dari tanggal"><input type="date" name="sampai" aria-label="Sampai tanggal"><button class="btn ghost sm">Terapkan</button><button type="button" class="btn b sm" data-csv="t-don">Unduh laporan donasi (CSV)</button></form></section>
<section class="wrap"><div class="shead"><h2>Dana donasi</h2></div><div class="grid g3">{note('Dana masuk', 's-masuk', rp(masuk))}{note('Tersalurkan', 's-salur', rp(salur))}{note('Menunggu penyaluran', 's-proses', rp(proses))}</div>
<div class="tw"><table id="t-don"><thead><tr><th>Kode</th><th>Tanggal</th><th>Donatur</th><th>Program</th><th>Jumlah</th><th>Status</th></tr></thead><tbody>{drows}{empty(len(don))}</tbody></table></div></section>
<section class="wrap"><div class="shead"><h2>Transaksi komersial</h2></div><div class="grid g3">{note('Pesanan selesai', 'c-selesai', rp(sel))}{note('Dalam proses', 'c-proses', rp(pro))}{note('Jumlah pesanan', 'c-n', n)}</div>
<div class="tw"><table id="t-ord"><thead><tr><th>Kode</th><th>Tanggal</th><th>Pembeli</th><th>Produk</th><th>Jumlah</th><th>Status</th></tr></thead><tbody>{orows}{empty(len(ordr))}</tbody></table></div></section>
<section class="wrap split"><div><h2 class="accent">{e(t('trans_note_h'))}</h2></div><div><p class="muted">{e(t('trans_note'))}</p><a class="lnk" href="program.html">Lihat program →</a></div></section>'''
    return write('transparansi.html', page('Transparansi', 'transparansi', body, t('trans_intro')))


def build_404():
    body = '<section class="wrap phead"><h1>Halaman tidak ditemukan.</h1><p class="muted">Alamat yang kamu buka tidak ada atau produknya sudah tidak dijual.</p><a class="btn b" href="katalog.html">Kembali ke katalog</a></section>'
    return write('404.html', page('Tidak ditemukan', '', body))


def main():
    for old in ROOT.glob('produk-*.html'):      # bersihkan halaman produk yang sudah dihapus dari JSON
        old.unlink()
    made = [build_index(), build_katalog(), build_program(), build_donasi(), build_tentang(), build_transparansi(), build_404()]
    made += [build_produk(p) for p in sorted(PRODUCTS, key=lambda x: x['id']) if p['aktif']]
    bad = [n for n in made if '<?php' in (ROOT / n).read_text(encoding='utf-8')]
    if bad:
        sys.exit(f'GAGAL: tag PHP tersisa di {bad}')
    print(f'OK: {len(made)} halaman HTML dibuat.')


if __name__ == '__main__':
    main()
