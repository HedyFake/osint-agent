#!/usr/bin/env python3
"""
Buat laporan HTML dari hasil skrip lain di folder osint/<nama>/.

  python3 buat_laporan.py osint/<nama>

  tokoh.json                                -> laporan tokoh publik
  audit.json + profil.json + metadata.json  -> laporan audit diri sendiri / klien

Hasil: osint/<nama>/biodata.html (dan salinan foto di osint/<nama>/foto/)
"""
import argparse
import hashlib
import pathlib
import re
import shutil
import sys
from html import escape

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _umum import POLA_EMAIL, POLA_HP, baca_json, domain, log  # noqa: E402

# Laporan tokoh publik hanya boleh memuat kolom ini.
KOLOM_TOKOH = (
    "Nama Lengkap", "Nama Panggilan", "Gelar", "Tempat Lahir", "Tanggal Lahir",
    "Tanggal Wafat", "Jenis Kelamin", "Agama", "Kewarganegaraan", "Pekerjaan", "Jabatan",
    "Partai", "Pendidikan Terakhir", "Ayah (tokoh publik)", "Ibu (tokoh publik)",
    "Pasangan (tokoh publik)", "Situs Resmi")

CSS = """
:root{--kertas:#f6f7f5;--kartu:#fff;--tinta:#1c2321;--redup:#5d6965;--garis:#dbe0dd;
--aksen:#0f5c4d;--tinggi:#a3271d;--sedang:#8a5a00;--rendah:#3f6212}
@media(prefers-color-scheme:dark){:root{--kertas:#131817;--kartu:#1b2220;--tinta:#e8ecea;
--redup:#9aa8a3;--garis:#2e3835;--aksen:#6cc5b0;--tinggi:#ff9b8f;--sedang:#efc069;--rendah:#acd07a}}
*{box-sizing:border-box}
body{margin:0;background:var(--kertas);color:var(--tinta);
font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:960px;margin:0 auto;padding:40px 20px 64px}
a{color:var(--aksen);overflow-wrap:anywhere}
header{display:flex;gap:28px;align-items:flex-end;flex-wrap:wrap;
border-bottom:2px solid var(--tinta);padding-bottom:24px}
header img{width:168px;height:208px;object-fit:cover;object-position:top;border-radius:4px}
header div{flex:1;min-width:240px}
h1{font-size:clamp(2rem,6vw,3rem);line-height:1.1;margin:0 0 8px;text-wrap:balance}
h2{font-size:1.3rem;margin:44px 0 14px}
h3{font-size:1rem;margin:22px 0 4px}
.redup{color:var(--redup);font-size:.9rem}
p{max-width:70ch;margin:6px 0 12px}
dl{display:grid;grid-template-columns:minmax(130px,220px) 1fr;margin:0;
border-top:1px solid var(--garis)}
dt,dd{padding:9px 0;margin:0;border-bottom:1px solid var(--garis)}
dt{color:var(--redup)}
ol.waktu,ul.polos{list-style:none;margin:0;padding:0}
ol.waktu li{display:grid;grid-template-columns:130px 1fr;gap:12px;padding:9px 0;
border-bottom:1px solid var(--garis)}
ul.polos li{padding:11px 0;border-bottom:1px solid var(--garis)}
.angka{font-variant-numeric:tabular-nums;color:var(--redup)}
.galeri{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:18px}
figure{margin:0;background:var(--kartu);border:1px solid var(--garis);border-radius:4px;overflow:hidden}
figure img{width:100%;height:190px;object-fit:cover;display:block}
figcaption{padding:10px 12px;font-size:.82rem;line-height:1.45;color:var(--redup)}
.geser{overflow-x:auto}
table{border-collapse:collapse;width:100%;min-width:620px;font-size:.93rem}
th,td{text-align:left;vertical-align:top;padding:10px 14px 10px 0;border-bottom:1px solid var(--garis)}
.TINGGI,.SEDANG,.RENDAH{font-weight:650;white-space:nowrap}
.TINGGI{color:var(--tinggi)}.SEDANG{color:var(--sedang)}.RENDAH{color:var(--rendah)}
details{margin:8px 0}summary{cursor:pointer}
.url{font-size:.82rem;color:var(--redup);overflow-wrap:anywhere}
.isi{border:1px solid var(--garis);border-radius:4px;background:var(--kartu);padding:10px 14px}
.isi>div{scroll-margin-top:16px}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;font-size:.93rem;margin:12px 0 4px;
padding-top:12px;border-top:1px solid var(--garis)}
.contoh{max-width:none;margin:0 0 24px;padding:10px 14px;border:1px solid var(--sedang);
color:var(--sedang);font-weight:650;border-radius:4px}
footer{margin-top:52px;padding-top:16px;border-top:1px solid var(--garis)}
@media(max-width:560px){dl,ol.waktu li{grid-template-columns:1fr;gap:0}
dt{border:0;padding-bottom:0}dd{padding-top:0}}
@media print{body{background:#fff}main{padding:0}figure,li,tr{break-inside:avoid}}
"""


def e(x):
    return escape(str(x or ""), quote=True)


def tautan(url, teks=None):
    if not re.match(r"https?://", str(url or "")):
        return e(teks or url)
    return f'<a href="{e(url)}" rel="noopener noreferrer">{e(teks or url)}</a>'


def bagian(judul, isi):
    return f"<section><h2>{e(judul)}</h2>\n{isi}</section>\n" if isi else ""


def biodata(d):
    return "<dl>" + "".join(
        f"<dt>{e(k)}</dt><dd>{tautan(v) if str(v).startswith('http') else e(v)}</dd>"
        for k, v in d.items() if v) + "</dl>" if any(d.values()) else ""


def riwayat(daftar):
    return '<ol class="waktu">' + "".join(
        f'<li><span class="angka">{e(x.get("periode") or "-")}</span><span>{e(x["teks"])} '
        f'<span class="redup">{tautan(x.get("sumber"), "sumber")}</span></span></li>'
        for x in daftar) + "</ol>" if daftar else ""


def galeri(daftar):
    kartu = []
    for f in daftar:
        kaki = "<br>".join(x for x in (
            e(f.get("keterangan")), e(f.get("tanggal")),
            e(" / ".join(x for x in (f.get("pembuat"), f.get("lisensi")) if x)),
            tautan(f["sumber"], "Sumber foto") if f.get("sumber") else "") if x)
        kartu.append(f'<figure><a href="{e(f["file"])}"><img src="{e(f["file"])}" loading="lazy" '
                     f'alt="{e(f.get("keterangan") or "Foto")}"></a>'
                     f"<figcaption>{kaki}</figcaption></figure>")
    return f'<div class="galeri">{"".join(kartu)}</div>' if kartu else ""


def halaman(judul, kepala, isi, kaki):
    return (f'<!DOCTYPE html>\n<html lang="id"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="robots" content="noindex"><title>{e(judul)}</title>'
            f"<style>{CSS}</style></head>\n<body><main>\n{kepala}\n{isi}"
            f'<footer class="redup">{kaki}</footer></main></body></html>\n')


# ───────────── tokoh publik ─────────────

def sensor(x):
    """Jaring pengaman: nomor HP dan email pribadi tidak ikut terbit."""
    if isinstance(x, str):
        if x.startswith("http"):
            return x
        return POLA_EMAIL.sub("[email disembunyikan]", POLA_HP.sub("[nomor disembunyikan]", x))
    if isinstance(x, list):
        return [sensor(i) for i in x]
    if isinstance(x, dict):
        return {k: sensor(v) for k, v in x.items()}
    return x


def laporan_tokoh(d):
    d = sensor(d)
    pribadi = {k: d["data_pribadi"][k] for k in KOLOM_TOKOH if d["data_pribadi"].get(k)}
    for k in d["data_pribadi"].keys() - set(KOLOM_TOKOH):
        log(f"[!] Kolom '{k}' tidak boleh ada di laporan tokoh publik, dibuang.")

    def bersumber(nama):
        hasil = []
        for x in d.get(nama, []):
            if re.match(r"https?://", str(x.get("sumber", ""))):
                hasil.append(x)
            else:
                log(f"[!] {nama}: '{str(x.get('teks') or x.get('judul'))[:50]}' "
                    "tanpa sumber, dibuang.")
        return hasil

    foto = d.get("foto", [])
    potret = f'<img src="{e(foto[0]["file"])}" alt="Foto {e(d["nama"])}">' if foto else ""
    kepala = (f"<header>{potret}<div><h1>{e(d['nama'])}</h1><p>{e(d.get('deskripsi'))}</p>"
              f'<p class="redup">Biografi tokoh publik. Dibuat {e(d["dibuat"])}</p></div></header>')
    ringkas = "".join(
        f"<h3>{e(r['judul'])}</h3>" + "".join(f"<p>{e(p)}</p>" for p in r["teks"].split("\n")
                                              if p.strip())
        + f'<p class="redup">{tautan(r["sumber"], "sumber")}</p>' for r in bersumber("ringkasan"))
    berita = "".join(
        f"<li>{tautan(b['url'], b['judul'])}<br><span class='redup'>{e(b['media'])}"
        f"{', ' + e(b['tanggal']) if b.get('tanggal') else ''}</span>"
        f"{'<p>' + e(b['ringkasan']) + '</p>' if b.get('ringkasan') else ''}</li>"
        for b in d.get("berita", []) if b.get("lolos") is True)
    akun = "".join(f"<li>{e(x['platform'])}: {tautan(x['url'], x['nama'])}</li>"
                   for x in d.get("akun_resmi", []))
    isi = (bagian("Data pribadi", biodata(pribadi))
           + bagian("Riwayat pendidikan", riwayat(bersumber("pendidikan")))
           + bagian("Riwayat karier", riwayat(bersumber("karier")))
           + bagian("Penghargaan", riwayat(bersumber("penghargaan")))
           + bagian("Rangkuman", ringkas)
           + bagian("Berita terkait", f'<ul class="polos">{berita}</ul>' if berita else
                    "<p>Belum ada berita yang lolos pemeriksaan tautan.</p>")
           + bagian("Akun yang tercatat di Wikidata",
                    f'<ul class="polos">{akun}</ul>' if akun else "")
           + bagian("Foto", galeri(foto)))
    kaki = ("Sumber: " + ", ".join(tautan(s["url"], s["nama"]) for s in d.get("sumber", []))
            + ". Alamat, kontak pribadi, data anak, dan lokasi foto sengaja tidak dicantumkan.")
    return halaman(f"Biodata {d['nama']}", kepala, isi, kaki)


# ───────────── diri sendiri ─────────────

def tabel(kolom, baris):
    return ('<div class="geser"><table><thead><tr>' + "".join(f"<th>{e(k)}</th>" for k in kolom)
            + "</tr></thead><tbody>" + "".join(
                "<tr>" + "".join(f"<td>{s}</td>" for s in b) + "</tr>" for b in baris)
            + "</tbody></table></div>") if baris else ""


MAKS_ISI = 30_000  # huruf per halaman di laporan, selengkapnya di folder isi/


def anker(url):
    return "isi-" + hashlib.sha256(url.encode()).hexdigest()[:12]


def daftar_pencarian(kueri, halaman_semua):
    """Tiap kueri beserta tautan yang dicek dan hasilnya."""
    def butir(u):
        t = halaman_semua.get(u, {"judul": u, "paparan": [], "status": "belum dicek"})
        if t["paparan"]:
            ket = f"<strong>Memuat {e(', '.join(t['paparan']))}.</strong>"
            if t.get("isi"):
                ket += f' <a href="#{anker(u)}">Lihat isi halaman</a>'
            if t["status"]:
                ket += f"<br><span class='redup'>Halamannya belum terbaca penuh: {e(t['status'])}.</span>"
        else:
            ket = e(t["status"] or "Terbuka, tidak memuat data klien.")
        des = f"<br><span class='redup'>{e(t['deskripsi'][:200])}</span>" if t.get("deskripsi") else ""
        return (f"<li>{tautan(u, t['judul'])}<br><span class='url'>{e(u)}</span>{des}<br>{ket}</li>")
    hasil = ""
    for q, daftar in kueri.items():
        hasil += f"<h3>{e(q)}</h3>" + (
            f'<ul class="polos">{"".join(map(butir, daftar))}</ul>' if daftar
            else '<p class="redup">Tidak ada hasil.</p>')
    dari_kueri = {u for v in kueri.values() for u in v}
    lain = [u for u in halaman_semua if u not in dari_kueri]
    if lain:
        hasil += f'<h3>Halaman lain yang dicek</h3><ul class="polos">{"".join(map(butir, lain))}</ul>'
    return hasil


def isi_halaman(temuan, folder):
    """Teks hasil scrape tiap halaman yang memuat data klien."""
    hasil = ""
    for t in temuan:
        f = folder / t["isi"] if t.get("isi") else None
        if not f or not f.is_file():
            continue
        teks = f.read_text(encoding="utf-8").strip()
        meta = ", ".join(filter(None, (t.get("penulis"), t.get("tanggal"), domain(t["url"]))))
        sisa = (f"<p>Terpotong, {len(teks) - MAKS_ISI} huruf lagi di "
                f'<a href="{e(t["isi"])}">file teks lengkapnya</a>.</p>' if len(teks) > MAKS_ISI else "")
        hasil += (f'<details class="isi"><summary>{e(t["judul"])} '
                  f'<span class="redup">({len(teks)} huruf)</span></summary>'
                  f'<div id="{anker(t["url"])}"><p>{tautan(t["url"])}<br><span class="redup">{e(meta)}. '
                  f'Memuat {e(", ".join(t["paparan"]))}.'
                  f'{" Baru dari cuplikan: " + e(t["status"]) + "." if t["status"] else ""}</span></p><pre>{e(teks[:MAKS_ISI])}</pre>'
                  f"{sisa}</div></details>")
    return hasil


def cap(r):
    return f'<span class="{e(r)}">{e(r)}</span>' if r else "-"


# Baris biodata sesuai template. Nilai kedua: jenis paparan yang dicocokkan.
BIODATA = (
    ("Nama Lengkap", "nama"), ("Nama Panggilan", ""), ("Tempat Lahir", ""),
    ("Tanggal Lahir", "tanggal lahir"), ("Jenis Kelamin", ""), ("Agama", ""),
    ("Kewarganegaraan", ""), ("Status Perkawinan", ""), ("Golongan Darah", ""),
    ("Tinggi Badan", ""), ("Berat Badan", ""), ("Pekerjaan", "pekerjaan"),
    ("Pendidikan Terakhir", "pendidikan"), ("Nama Ayah", "nama ayah"),
    ("Nama Ibu", "nama ibu"), ("Nama Pasangan", "nama pasangan"),
    ("Nama Anak", "nama anak"), ("NIK", "NIK"), ("Alamat Lengkap", "alamat"),
    ("Nomor HP", "nomor HP"), ("Email", "email"), ("Username", "username"))


def samarkan_nik(n):
    n = re.sub(r"\D", "", str(n or ""))
    return n[:4] + "*" * 8 + n[-4:] if len(n) == 16 else ""


def isi_biodata(s):
    """Data yang ditulis pemiliknya, disusun mengikuti urutan template."""
    daftar = {
        "Nama Lengkap": s["full_name"], "Tanggal Lahir": (s.get("birthdates") or [""])[0],
        "NIK": samarkan_nik(s.get("nik")), "Alamat Lengkap": "; ".join(s.get("addresses", [])),
        "Nomor HP": ", ".join(s.get("phones", [])), "Email": ", ".join(s.get("emails", [])),
        "Username": ", ".join(s.get("usernames", []))}
    return s.get("biodata", {}) | {k: v for k, v in daftar.items() if v}


def laporan_diri(a, profil, meta, folder):
    s = a["subjek"]
    halaman_ini = list(a.get("temuan", [])) + [
        {"url": p["url"], "judul": p["judul"] or p["situs"], "paparan": p["paparan"],
         "risiko": p["risiko"], "cara_tutup": p["cara_tutup"]}
        for p in profil if p["paparan"]]
    urut = ("TINGGI", "SEDANG", "RENDAH")
    halaman_ini.sort(key=lambda t: urut.index(t["risiko"]))
    # Halaman yang hanya memuat nama/username bisa jadi milik orang lain.
    temuan = [t for t in halaman_ini if set(t["paparan"]) - {"nama", "username"}]
    sebutan = [t for t in halaman_ini if t not in temuan]
    gps = [m for m in meta if m["gps"]]
    bocor = a.get("kebocoran", {})
    n_bocor = sum(len(v) for v in bocor.values() if isinstance(v, list))
    izin = a.get("izin", {})
    klien = str(izin.get("dasar", "")).startswith("izin")

    contoh = ('<p class="contoh">CONTOH. Semua nama, nomor, dan tautan di laporan ini '
              "karangan.</p>" if a.get("contoh") else "")
    dasar = (f"Dasar: {izin['dasar']} ({izin.get('pemeriksaan')})" if klien
             else "Dasar: data milik sendiri")
    kepala = (f"{contoh}<header><div><h1>{e(a['nama'])}</h1>"
              f"<p>Audit jejak digital{' klien' if klien else ''}</p>"
              f'<p class="redup">Dibuat {e(a["dibuat"])}. {e(dasar)}. Berisi data pribadi, '
              "jangan dibagikan.</p></div></header>")

    cari, belum = a.get("pencarian", {}), a.get("pencarian_manual", [])
    ringkas = {
        "Pencarian di internet": f"{len(cari)} kueri dijalankan, {len(belum)} belum",
        "Halaman yang membuka data": str(len(temuan)),
        "Berisiko tinggi": str(sum(t["risiko"] == "TINGGI" for t in temuan)),
        "Akun yang sudah dipastikan": str(len(profil)),
        "Akun lain dengan username sama": str(len(
            {x for v in a.get("akun_username", {}).values() for x in v}
            - {p["url"] for p in profil})),
        "Kebocoran email": "tidak dijalankan" if any(
            isinstance(v, str) for v in bocor.values()) else str(n_bocor),
        "Foto berisi lokasi GPS": f"{len(gps)} dari {len(meta)}" if meta else "belum dicek",
    }

    def terbuka(jenis):
        situs = {domain(t["url"]) or t["url"]: t["url"] for t in halaman_ini if jenis in t["paparan"]}
        return ", ".join(tautan(u, d) for d, u in situs.items())

    isi_bio = isi_biodata(s)
    bio = tabel(("Data", "Isi", "Terbuka di"), [
        (e(k), e(isi_bio.get(k) or "-"), (terbuka(j) if j and isi_bio.get(k) else "") or "-")
        for k, j in BIODATA])

    def riwayat_diri(kunci):
        return tabel(("Periode", "Keterangan"), [
            (e(x.get("periode") or "-"), e(x["teks"])) for x in s.get(kunci, []) if x.get("teks")])

    langkah = []
    for t in temuan:
        if t["risiko"] == "TINGGI":
            langkah.append(f"Hapus {e(', '.join(t['paparan']))} di "
                           f"{tautan(t['url'], domain(t['url']))}. {e(t['cara_tutup'])}")
    langkah += [f"Ganti kata sandi {e(b['nama'])} untuk {e(m)} dan aktifkan verifikasi dua langkah."
                for m, v in bocor.items() if isinstance(v, list) for b in v]
    if gps:
        langkah.append(f"Bersihkan metadata {len(gps)} foto sebelum dibagikan lagi.")
    if any(p["data_lain"] for p in profil):
        langkah.append("Periksa kontak tambahan yang terlihat di bio (bagian Akun).")
    if belum or a.get("belum_terbuka"):
        langkah.append("Lanjutkan pengecekan di bagian akhir laporan.")

    def kolom_judul(t):
        dok = f"<br>{tautan_lokal(t['dokumen'])}" if t.get("dokumen") else ""
        kutipan = "".join(f"<br><span class='redup'>{e(k)}</span>" for k in t.get("kutipan", []))
        asal = f"<br><span class='redup'>({e(t['status'])})</span>" if t.get("status") else ""
        return tautan(t["url"], t["judul"]) + kutipan + asal + dok

    t1 = tabel(("Risiko", "Data terbuka", "Halaman", "Cara menutup"), [
        (cap(t["risiko"]), e(", ".join(t["paparan"])), kolom_judul(t), e(t["cara_tutup"]))
        for t in temuan])
    t2 = tabel(("Email", "Kebocoran", "Tanggal", "Data yang bocor"), [
        (e(m), e(b["nama"]), e(b["tanggal"]), e(", ".join(b["data"])))
        for m, v in bocor.items() if isinstance(v, list) for b in v])
    t2 += "".join(f"<p>{e(m)}: {e(v) if v else 'tidak ada kebocoran yang diketahui.'}</p>"
                  for m, v in bocor.items() if not isinstance(v, list) or not v)
    t3 = tabel(("Situs", "Judul dan bio", "Data terbuka", "Kontak lain di bio", "Status"), [
        (tautan(p["url"], p["situs"]), f"{e(p['judul'])}<br><span class='redup'>{e(p['bio'])}</span>",
         e(", ".join(p["paparan"]) or "-"), e(", ".join(p["data_lain"]) or "-"),
         e(p["status"])) for p in profil])
    t4 = "".join(f"<li>{kolom_judul(t)}<br><span class='redup'>{e(domain(t['url']))}, memuat "
                 f"{e(', '.join(t['paparan']))}</span></li>" for t in sebutan)
    if t4:
        t4 = ("<p>Hanya memuat nama atau username, jadi bisa saja orang lain yang bernama "
              f'sama.</p><ul class="polos">{t4}</ul>')
    milik = {p["url"] for p in profil}
    lain = "".join(
        f"<details><summary>{e(u)}: {len(sisa)} situs</summary><ul>"
        + "".join(f"<li>{tautan(x)}</li>" for x in sisa) + "</ul></details>"
        for u, v in a.get("akun_username", {}).items() if (sisa := [x for x in v if x not in milik]))
    if lain:
        lain = ("<p>Belum dipastikan pemiliknya. Laporkan yang meniru, dan hapus akun lama yang "
                "tidak dipakai.</p>" + lain)

    semua = {t["url"]: t for k in ("temuan", "tidak_cocok", "belum_terbuka") for t in a.get(k, [])}
    isi_teks = isi_halaman(a.get("temuan", []), folder)

    daftar_email = tabel(("Email", "Terdaftar di", "Tidak bisa dicek"), [
        (e(m), e(", ".join(v["situs"]) or "tidak ditemukan"), f"{v['gagal']} situs")
        for m, v in a.get("email_terdaftar", {}).items()])

    foto_meta = []
    for i, m in enumerate(meta, 1):
        asal = pathlib.Path(m["file"])
        kecil = ""
        if asal.is_file() and asal.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
            (folder / "foto").mkdir(exist_ok=True)
            nama = f"foto/saya-{i:03d}{asal.suffix.lower()}"
            shutil.copyfile(asal, folder / nama)
            kecil = f'<img src="{e(nama)}" alt="" loading="lazy" width="120"><br>'
        rinci = "".join(f"<li>{e(k)}: {e(v)}</li>" for k, v in m["rinci"].items())
        foto_meta.append((
            f"{kecil}{e(asal.name)}", cap(m["risiko"]),
            (tautan(m["peta"], "Buka di Google Maps") + "<br>" if m["peta"] else "")
            + e(" ".join(m["penjelasan"])),
            f"<details><summary>{len(m['rinci'])} data</summary><ul>{rinci}</ul></details>"))
    manual = "".join(f"<li>{tautan(x['url'], x['kueri'])}</li>"
                     for x in belum)
    manual += "".join(f"<li>{tautan(x['url'])}<br><span class='redup'>{e(x['status'])}</span></li>"
                      for x in a.get("belum_terbuka", []))
    isi = (bagian("Ringkasan", biodata(ringkas))
           + bagian("Yang perlu dilakukan",
                    "<ol>" + "".join(f"<li>{x}</li>" for x in langkah) + "</ol>" if langkah else "")
           + bagian("Data pribadi", bio)
           + bagian("Riwayat pendidikan", riwayat_diri("pendidikan"))
           + bagian("Riwayat karier", riwayat_diri("karier"))
           + bagian("Data yang terbuka di internet", t1 or (
               "<p>Pencarian belum dijalankan, jadi bagian ini belum lengkap.</p>"
               if not cari and belum else "<p>Tidak ada yang terdeteksi.</p>"))
           + bagian("Akun", t3)
           + bagian("Akun lain dengan username yang sama", lain)
           + bagian("Berita dan tautan terkait", t4)
           + bagian("Situs tempat email terdaftar", daftar_email and
                    "<p>Tutup akun yang sudah tidak dipakai. Hasil ini bisa keliru, jadi pastikan ke "
                    f"pemiliknya.</p>{daftar_email}")
           + bagian("Kebocoran email", t2)
           + bagian("Foto dan metadata",
                    tabel(("Foto", "Risiko", "Penjelasan", "Rincian"), foto_meta))
           + bagian("Gambar dari akun", galeri(
               [{"file": f, "keterangan": p["situs"], "sumber": p["url"]}
                for p in profil for f in p["foto"]]))
           + bagian("Pencarian dan tautan yang dicek", daftar_pencarian(cari, semua))
           + bagian("Isi halaman yang memuat data klien" if klien else
                    "Isi halaman yang memuat data Anda", isi_teks and
                    "<p>Teks hasil pengambilan otomatis. NIK, serta nomor dan email milik orang lain, "
                    f"ditutup.</p>{isi_teks}")
           + bagian("Belum selesai dicek", f'<ul class="polos">{manual}</ul>' if manual else ""))
    return halaman(f"Audit {a['nama']}", kepala, isi,
                   "Kolom berisi tanda - berarti tidak diisi pemiliknya atau tidak ditemukan "
                   "terbuka. Ulangi audit ini 1 sampai 2 bulan sekali.")


def tautan_lokal(f):
    return f'<a href="{e(f)}">Salinan dokumen</a>'


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", help="osint/<nama>")
    a = ap.parse_args()
    f = pathlib.Path(a.folder)
    tokoh, audit = baca_json(f / "tokoh.json"), baca_json(f / "audit.json")
    if tokoh and audit:
        sys.exit("[x] Folder ini berisi dua mode. Pisahkan tokoh.json dan audit.json.")
    if tokoh:
        html = laporan_tokoh(tokoh)
    elif audit:
        html = laporan_diri(audit, baca_json(f / "profil.json", []),
                            baca_json(f / "metadata.json", []), f)
    else:
        sys.exit(f"[x] {f} tidak berisi tokoh.json atau audit.json.")
    (f / "biodata.html").write_text(html, encoding="utf-8")
    print(f"[+] {(f / 'biodata.html').resolve()}")


if __name__ == "__main__":
    main()
