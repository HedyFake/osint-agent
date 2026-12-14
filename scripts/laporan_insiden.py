#!/usr/bin/env python3
"""
MODE C: laporan insiden untuk korban teror pinjol, penipuan, pemerasan, phishing,
atau pembajakan akun. Yang diperiksa adalah nomor, username, rekening, aplikasi,
dan situs yang dipakai pelaku. Skrip tidak mencari identitas orang di baliknya.

  python3 laporan_insiden.py --config insiden.json --bukti folder_bukti
  python3 laporan_insiden.py --config insiden.json --bukti folder_bukti --tautan keluhan.txt

--tautan berisi halaman keluhan hasil web_search (satu URL per baris). Skrip hanya
memasukkan halaman yang benar menyebut indikator pelaku dan berisi keluhan.

Hasil: osint/<nama>/insiden.html, insiden.json, naskah-laporan.txt, bukti/
"""
import argparse
import datetime
import hashlib
import ipaddress
import pathlib
import re
import shutil
import socket
import sys
import time
from urllib.parse import quote_plus, urlparse

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _umum import (TANPA_FETCH, ambil, ambil_json, baca_json, domain,  # noqa: E402
                   folder_hasil, log, robots_ok, sup, teks_html, termasuk, tulis_json)
from audit_diri import inti_hp, pola_nomor  # noqa: E402
from buat_laporan import bagian, biodata, e, halaman, tabel, tautan  # noqa: E402
from cek_tautan import baca_daftar  # noqa: E402

KUNCI = {"nomor": "Nomor HP", "username": "Username", "rekening": "Rekening",
         "aplikasi": "Aplikasi", "situs": "Situs", "email": "Email", "dompet": "Dompet kripto"}
KOLOM = {"nilai", "keterangan", "platform", "bank", "atas_nama"}
OPERATOR = {
    "Telkomsel": "811 812 813 821 822 823 851 852 853", "Indosat": "814 815 816 855 856 857 858",
    "Tri (Indosat)": "895 896 897 898 899", "XL (XLSmart)": "817 818 819 859 877 878 879",
    "AXIS (XLSmart)": "831 832 833 838",
    "Smartfren (XLSmart)": "881 882 883 884 885 886 887 888 889"}
KELUHAN = re.compile(r"pinjol|penipu|tipu|scam|teror|ancam|peras|phishing|debt ?collector|"
                     r"pinjaman online|sebar data|hati-hati|waspada", re.I)

KANAL = {  # kode: (nama, url, untuk apa)
    "polisi": ("Patroli Siber Polri", "https://patrolisiber.id",
               "laporan pidana. Bisa juga datang ke Polres/Polda dengan membawa laporan ini"),
    "nomor": ("AduanNomor.id (Komdigi)", "https://aduannomor.id", "memblokir nomor HP pelaku"),
    "rekening": ("CekRekening.id (Komdigi)", "https://cekrekening.id",
                 "mengecek dan melaporkan rekening"),
    "iasc": ("IASC (OJK)", "https://iasc.ojk.go.id",
             "penipuan transaksi keuangan. Secepatnya setelah transfer, agar dana bisa diblokir"),
    "pasti": ("SIPASTI (Satgas PASTI)", "https://sipasti.ojk.go.id",
              "pinjol atau investasi ilegal"),
    "ojk": ("Kontak 157 (OJK)", "https://kontak157.ojk.go.id",
            "pelanggaran pinjol berizin. Telepon 157 atau konsumen@ojk.go.id"),
    "konten": ("Aduan Konten (Komdigi)", "https://aduankonten.id",
               "memblokir situs atau unggahan yang menyebarkan data korban"),
}
JENIS = {  # judul, kanal, langkah segera, aturan yang mungkin berkaitan
    "pinjol": ("Teror pinjol", ("pasti", "ojk", "nomor", "polisi", "konten"), (
        "Jangan membayar ke rekening pribadi penagih, dan jangan meminjam lagi untuk menutupnya.",
        "Cek izin aplikasinya di OJK (telepon 157). Bila berizin, lapor ke Kontak 157. Bila tidak, "
        "lapor ke SIPASTI.",
        "Cabut izin kontak, galeri, dan SMS aplikasi itu, simpan buktinya, lalu hapus aplikasinya.",
        "Kirim pesan pemberitahuan ke kontak Anda (contoh ada di laporan ini)."), (
        "POJK 22/2023 dan SEOJK 19/2023: penagihan tidak boleh mengancam atau mempermalukan, dan "
        "kontak darurat tidak boleh ditagih.",
        "UU ITE (UU 1/2024) Pasal 27B tentang pemerasan dan ancaman pencemaran.",
        "UU ITE Pasal 29 tentang ancaman kekerasan atau menakut-nakuti.",
        "UU PDP (UU 27/2022) Pasal 65 ayat (2) tentang pengungkapan data pribadi orang lain.")),
    "teror": ("Teror dan ancaman", ("polisi", "nomor", "konten"), (
        "Jangan membalas atau memancing pelaku. Simpan bukti dulu, baru blokir.",
        "Bila ada ancaman akan didatangi atau dilukai, hubungi 110 dan jangan sendirian.",
        "Catat setiap kejadian baru dengan tanggal dan jam. Pola berulang menguatkan laporan.",
        "Minta polisi menelusuri pemilik nomor. Operator dan platform hanya membuka data itu "
        "ke penyidik.",
        "Korban perempuan dan anak bisa meminta pendampingan ke SAPA, telepon 129."), (
        "UU ITE Pasal 29 tentang ancaman kekerasan atau menakut-nakuti.",
        "UU ITE (UU 1/2024) Pasal 27B tentang pemerasan dan pengancaman.")),
    "penipuan": ("Penipuan", ("iasc", "rekening", "polisi", "nomor"), (
        "Hubungi bank Anda sekarang dan minta pemblokiran rekening tujuan.",
        "Lapor ke IASC secepatnya.", "Simpan bukti transfer dan seluruh percakapan."), (
        "UU ITE Pasal 28 ayat (1) tentang informasi bohong yang merugikan konsumen.",)),
    "pemerasan": ("Pemerasan", ("polisi", "nomor", "konten"), (
        "Jangan mengirim uang. Pembayaran biasanya diikuti permintaan berikutnya.",
        "Jangan menghapus percakapan. Simpan bukti dulu, baru blokir.",
        "Laporkan akun pelaku di platformnya."), (
        "UU ITE (UU 1/2024) Pasal 27B tentang pemerasan dan pengancaman.",
        "UU ITE Pasal 29 tentang ancaman kekerasan atau menakut-nakuti.")),
    "phishing": ("Phishing", ("polisi", "iasc", "konten"), (
        "Ganti kata sandi akun yang datanya terlanjur diisi, lalu aktifkan verifikasi dua langkah.",
        "Bila data bank atau OTP ikut terkirim, minta bank memblokir kartu dan m-banking.",
        "Jangan membuka tautannya lagi."), (
        "UU ITE Pasal 30 tentang akses ilegal.", "UU ITE Pasal 35 tentang manipulasi data "
        "elektronik agar dianggap asli.")),
    "akun-dibajak": ("Akun dibajak", ("polisi", "konten"), (
        "Pulihkan akun lewat fitur resmi platformnya, lalu keluarkan semua perangkat lain.",
        "Amankan email utama lebih dulu, karena dipakai untuk memulihkan akun lain.",
        "Beri tahu kontak Anda agar tidak menanggapi pesan dari akun itu."), (
        "UU ITE Pasal 30 tentang akses ilegal.",)),
}
JENIS["lainnya"] = ("Kejahatan siber", ("polisi", "nomor", "konten"),
                    ("Simpan semua bukti sebelum memblokir pelaku.",), ())


# ───────────── indikator ─────────────

def bersihkan_indikator(mentah):
    hasil = {}
    for k, daftar in mentah.items():
        if k not in KUNCI:
            log(f"[!] Bagian '{k}' dilewati. Mode ini tidak mencatat identitas pelaku.")
            continue
        for x in daftar:
            if buang := x.keys() - KOLOM:
                log(f"[!] {k}: kolom {', '.join(sorted(buang))} dilewati.")
            if str(x.get("nilai") or "").strip():
                hasil.setdefault(k, []).append(
                    {a: str(b).strip() for a, b in x.items() if a in KOLOM and b})
    return hasil


def luar_negeri(n):
    return n.strip().startswith("+") and not re.sub(r"\D", "", n).startswith("62")


def info_nomor(n):
    if luar_negeri(n):
        return "Nomor luar negeri. Laporkan lewat WhatsApp/platformnya dan polisi."
    awal = inti_hp(n)[:3]
    op = next((o for o, p in OPERATOR.items() if awal in p.split()), "")
    return (f"Awalan milik {op}." if op else "Awalan tidak dikenal, periksa lagi nomornya.")


def _abuse(entitas):
    for x in entitas or []:
        if "abuse" in (x.get("roles") or []):
            for v in (x.get("vcardArray") or [None, []])[1]:
                if v[0] == "email" and v[3]:
                    return v[3]
        if a := _abuse(x.get("entities")):
            return a
    return ""


def info_situs(nilai):
    """Data pendaftaran domain dan hosting. Situs pelaku tidak dibuka, dan data
    pribadi pendaftar domain tidak dicatat."""
    host = (urlparse(nilai if "://" in nilai else "http://" + nilai).hostname or "").lower()
    h = {"host": host, "terdaftar": "", "umur_hari": None, "registrar": "", "lapor_registrar": "",
         "ip": "", "hosting": "", "negara": "", "lapor_hosting": "", "pindai": 0}
    if not host:
        return h
    try:
        ipaddress.ip_address(host)
        h["ip"] = host
    except ValueError:
        label = host.split(".")
        for i in range(len(label) - 1):
            try:
                d = ambil_json("https://rdap.org/domain/" + ".".join(label[i:]))
            except Exception:
                continue
            tgl = next((x["eventDate"][:10] for x in d.get("events", [])
                        if x.get("eventAction") == "registration"), "")
            if tgl:
                h["terdaftar"] = tgl
                h["umur_hari"] = (datetime.date.today() - datetime.date.fromisoformat(tgl)).days
            for x in d.get("entities", []):
                if "registrar" in (x.get("roles") or []):
                    h["registrar"] = next((v[3] for v in (x.get("vcardArray") or [0, []])[1]
                                           if v[0] == "fn"), "")
                    h["lapor_registrar"] = _abuse([x])
            break
        try:
            h["ip"] = socket.gethostbyname(host)
        except OSError:
            pass
        try:
            h["pindai"] = ambil_json("https://urlscan.io/api/v1/search/",
                                     {"q": f"page.domain:{host}", "size": 1}).get("total", 0)
        except Exception:
            pass
    if h["ip"]:
        try:
            d = ambil_json("https://rdap.org/ip/" + h["ip"])
            h["hosting"], h["negara"] = d.get("name", ""), d.get("country", "")
            h["lapor_hosting"] = _abuse(d.get("entities"))
        except Exception:
            pass
    return h


def kunci_nilai(jenis, nilai):
    """Bentuk seragam, agar 0812-... dan +62 812 ... dianggap sama."""
    n = nilai.strip().lower().lstrip("@")
    if jenis == "nomor":
        return "+" + re.sub(r"\D", "", n) if luar_negeri(nilai) else inti_hp(n)
    if jenis == "rekening":
        return re.sub(r"\D", "", n)
    return (domain(n) or n) if jenis == "situs" else n


def jinak(url):
    """hxxps://situs[.]com, supaya tautan pelaku tidak terklik dari laporan."""
    return re.sub(r"^http", "hxxp", url).replace(".", "[.]")


def kueri_keluhan(ind):
    q = []
    for x in ind.get("nomor", []):
        if luar_negeri(x["nilai"]):
            d = re.sub(r"\D", "", x["nilai"])
            q.append(f'("+{d}" OR "{x["nilai"]}") (penipuan OR scam OR pinjol OR teror)')
            continue
        k = inti_hp(x["nilai"])
        q.append(f'("0{k}" OR "+62{k}" OR "0{k[:3]}-{k[3:7]}-{k[7:]}") (penipuan OR pinjol OR teror)')
    q += [f'"{x["nilai"].lstrip("@")}" (penipu OR pinjol OR teror OR scam)'
          for x in ind.get("username", [])]
    q += [f'"{x["nilai"]}" (pinjol ilegal OR teror OR OJK OR keluhan)' for x in ind.get("aplikasi", [])]
    q += [f'"{x["nilai"]}" (penipuan OR penipu)' for x in ind.get("rekening", []) + ind.get("email", [])]
    q += [f'"{domain(x["nilai"]) or x["nilai"]}" (penipuan OR phishing)' for x in ind.get("situs", [])]
    return q


def disebut(teks, ind):
    low, ada = teks.lower(), []
    for k, daftar in ind.items():
        for x in daftar:
            n = x["nilai"].lower().lstrip("@")
            if k in ("nomor", "rekening"):
                cocok = len(re.sub(r"\D", "", n)) >= 8 and bool(pola_nomor(n).search(teks))
            else:
                n = (domain(n) or n) if k == "situs" else n
                cocok = bool(re.search(rf"(?<![\w.]){re.escape(n)}(?![\w])", low))
            if cocok and len(n) > 3:
                ada.append(f"{KUNCI[k]} {x['nilai']}")
    return ada


def cek_keluhan(file, ind):
    hasil = []
    for url in dict(baca_daftar(file)):
        if not url.startswith("http"):
            continue
        if termasuk(domain(url), TANPA_FETCH) or not robots_ok(url):
            log(f"[-] {url[:90]}: buka manual")
            continue
        try:
            _, isi = ambil(url, coba=2)
        except Exception as x:
            log(f"[-] {url[:90]}: tidak bisa dibuka ({type(x).__name__})")
            continue
        s = sup(isi)
        judul = s.title.get_text(strip=True) if s.title else url
        teks = teks_html(s)
        ada = disebut(teks, ind)
        ok = bool(ada and KELUHAN.search(teks))
        log(f"[{'+' if ok else '-'}] {url[:90]}: {', '.join(ada) or 'indikator tidak disebut'}")
        if ok:
            hasil.append({"url": url, "judul": judul[:200], "menyebut": ada})
        time.sleep(0.5)
    return hasil


# ───────────── bukti ─────────────

def kumpulkan_bukti(sumber, folder):
    hasil = []
    if not sumber:
        return hasil
    src = pathlib.Path(sumber)
    if not src.is_dir():
        sys.exit(f"[x] Folder bukti {src} tidak ada.")
    (folder / "bukti").mkdir(exist_ok=True)
    for i, f in enumerate(sorted(x for x in src.rglob("*") if x.is_file()), 1):
        nama = f"B{i:02d}{f.suffix.lower()}"
        shutil.copy2(f, folder / "bukti" / nama)  # file asli tidak diubah
        hasil.append({"kode": f"B{i:02d}", "asli": f.name, "file": f"bukti/{nama}",
                      "ukuran_kb": round(f.stat().st_size / 1024, 1),
                      "diubah": datetime.datetime.fromtimestamp(f.stat().st_mtime)
                      .strftime("%Y-%m-%d %H:%M"),
                      "sha256": hashlib.sha256(f.read_bytes()).hexdigest()})
    return hasil


def naskah(d):
    jd = JENIS[d["jenis"]][0]
    kode = {b["asli"]: b["kode"] for b in d["bukti"]}
    b = [f"LAPORAN {jd.upper()}", "", f"Pelapor: {d['korban'].get('nama') or '(isi nama)'}"]
    if d["korban"].get("pendamping"):
        b.append(f"Pendamping: {d['korban']['pendamping']}")
    b += [f"Kerugian: {d['kerugian'] or '-'}", "", "KRONOLOGI"]
    for k in d["kronologi"]:
        bk = ", ".join(kode.get(x, x) for x in k.get("bukti", []))
        b.append(f"- {k['waktu']}: {k['kejadian']}" + (f" (bukti {bk})" if bk else ""))
    b += ["", "NOMOR, AKUN, DAN SITUS YANG DIPAKAI PELAKU"]
    for k, daftar in d["indikator"].items():
        for x in daftar:
            ket = " ".join(filter(None, (x.get("platform"), x.get("bank"), x["nilai"],
                           f"a.n. {x['atas_nama']}" if x.get("atas_nama") else "")))
            b.append(f"- {KUNCI[k]}: {ket}" + (f" ({x['keterangan']})" if x.get("keterangan") else ""))
    if d["data_tersebar"]:
        b += ["", "DATA SAYA YANG DISEBARKAN: " + ", ".join(d["data_tersebar"])]
    b += ["", "BUKTI"] + [f"- {x['kode']} {x['asli']}, SHA-256 {x['sha256']}" for x in d["bukti"]]
    b += ["", "PERMOHONAN",
          "1. Memblokir nomor, akun, rekening, dan situs di atas.",
          "2. Meminta data pendaftar nomor, akun, dan rekening tersebut ke operator, platform, "
          "dan bank untuk menemukan pelakunya.",
          "3. Memproses pelakunya sesuai hukum."]
    return "\n".join(b) + "\n"


PESAN_KONTAK = ("Halo, nomor saya sedang disalahgunakan oleh pihak yang mengaku penagih pinjaman. "
                "Kalau Anda menerima pesan, foto, atau tagihan atas nama saya, mohon jangan ditanggapi "
                "dan jangan mengirim uang. Tolong simpan tangkapan layarnya dan kirimkan ke saya "
                "sebagai bukti laporan. Terima kasih.")


def html(d):
    jd, kanal, langkah, aturan = JENIS[d["jenis"]]
    kode = {b["asli"]: b for b in d["bukti"]}
    contoh = ('<p class="contoh">CONTOH. Semua nama, nomor, dan kejadian di laporan ini karangan.</p>'
              if d.get("contoh") else "")
    kepala = (f"{contoh}<header><div><h1>{e(d['judul'])}</h1><p>Laporan insiden: {e(jd)}</p>"
              f'<p class="redup">Dibuat {e(d["dibuat"])}. Berisi data pribadi korban, serahkan hanya '
              "ke pihak yang menangani.</p></div></header>")
    ringkas = {"Korban": d["korban"].get("nama"), "Kontak": d["korban"].get("kontak"),
               "Pendamping": d["korban"].get("pendamping"), "Kerugian": d["kerugian"],
               "Data yang disebarkan": ", ".join(d["data_tersebar"]),
               "Bukti": f"{len(d['bukti'])} file", "Keluhan korban lain": f"{len(d['keluhan'])} halaman"}
    krono = tabel(("Waktu", "Kejadian", "Bukti"), [
        (e(k["waktu"]), e(k["kejadian"]), ", ".join(
            f'<a href="{e(kode[b]["file"])}">{kode[b]["kode"]}</a>' if b in kode
            else f"{e(b)} (tidak ada)" for b in k.get("bukti", [])) or "-") for k in d["kronologi"]])
    baris = []
    for k, daftar in d["indikator"].items():
        for x in daftar:
            nilai = " ".join(filter(None, (x.get("platform"), x.get("bank"),
                                           jinak(x["nilai"]) if k == "situs" else x["nilai"])))
            cat = x.get("catatan", "")
            if x.get("atas_nama"):
                cat += (f" Atas nama {x['atas_nama']}. Pemilik rekening belum tentu pelaku, karena "
                        "rekening sering dipinjam atau dibeli.")
            baris.append((e(KUNCI[k]), f"<strong>{e(nilai)}</strong>", e(x.get("keterangan") or "-"),
                          e(cat.strip() or "-")))
    ind = tabel(("Jenis", "Nilai", "Dipakai untuk", "Catatan"), baris)
    situs = ""
    for x in d["indikator"].get("situs", []):
        t = x.get("teknis") or {}
        umur = t.get("umur_hari")
        situs += f"<h3>{e(jinak(t.get('host') or x['nilai']))}</h3>" + (biodata({
            "Domain terdaftar": t.get("terdaftar") and f"{t['terdaftar']} ({umur} hari lalu"
                                f"{', baru dibuat dan patut dicurigai' if umur < 180 else ''})",
            "Registrar": t.get("registrar"), "Lapor ke registrar": t.get("lapor_registrar"),
            "Alamat IP": t.get("ip"),
            "Hosting": " ".join(filter(None, (t.get("hosting"), t.get("negara")))),
            "Lapor ke hosting": t.get("lapor_hosting"),
            "Pernah dipindai di urlscan.io": t.get("pindai") and f"{t['pindai']} kali"})
            or "<p>Data domain tidak ditemukan.</p>")
    keluhan = "".join(f"<li>{tautan(k['url'], k['judul'])}<br><span class='redup'>{e(domain(k['url']))}, "
                      f"menyebut {e(', '.join(k['menyebut']))}</span></li>" for k in d["keluhan"])
    cari = "".join(f"<li>{tautan('https://www.google.com/search?q=' + quote_plus(q), q)}</li>"
                   for q in d["kueri"])
    bukti = tabel(("Kode", "File", "Waktu file", "SHA-256"), [
        ((f'<a href="{e(b["file"])}"><img src="{e(b["file"])}" alt="" width="110"></a><br>'
          if re.search(r"\.(jpe?g|png|webp)$", b["file"]) else "") + e(b["kode"]),
         f'<a href="{e(b["file"])}">{e(b["asli"])}</a><br><span class="redup">{b["ukuran_kb"]} KB</span>',
         e(b["diubah"]), f'<code style="overflow-wrap:anywhere">{e(b["sha256"])}</code>')
        for b in d["bukti"]])
    lapor = tabel(("Ke mana", "Untuk apa"), [
        (tautan(KANAL[k][1], KANAL[k][0]), e(KANAL[k][2])) for k in kanal])
    isi = (bagian("Ringkasan", biodata(ringkas))
           + bagian("Lakukan sekarang", "<ol>" + "".join(f"<li>{e(x)}</li>" for x in langkah) + "</ol>")
           + bagian("Ke mana melapor", lapor + "<p>Bila ada ancaman fisik, hubungi polisi di 110. "
                    "Bila korban merasa tertekan berat, layanan krisis ada di 119 atau "
                    + tautan("https://healing119.id", "healing119.id") + ".</p>")
           + bagian("Kronologi", krono)
           + bagian("Nomor, akun, dan situs pelaku", ind)
           + bagian("Hasil pemeriksaan situs", situs)
           + bagian("Keluhan korban lain", f'<ul class="polos">{keluhan}</ul>' if keluhan else
                    "<p>Belum ada halaman keluhan yang diperiksa atau cocok.</p>")
           + bagian("Bukti", bukti)
           + bagian("Aturan yang mungkin berkaitan", ("<ul>" + "".join(
               f"<li>{e(x)}</li>" for x in aturan) + "</ul><p>Pasal yang dipakai ditentukan penyidik. "
               "Ini bukan nasihat hukum.</p>") if aturan else "")
           + (bagian("Pesan untuk kontak korban", f"<p>{e(PESAN_KONTAK)}</p>")
              if d["jenis"] == "pinjol" else "")
           + bagian("Naskah laporan siap salin",
                    f'<pre style="white-space:pre-wrap;overflow-wrap:anywhere">{e(naskah(d))}</pre>')
           + bagian("Cari keluhan lain", f'<ul class="polos">{cari}</ul>' if cari else ""))
    return halaman(d["judul"], kepala, isi,
                   "Nomor, akun, dan rekening di laporan ini bisa hasil curian atau memakai nama orang "
                   "lain. Jangan menyebarkannya sebagai tuduhan. Identitas pelaku ditelusuri polisi.")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True)
    ap.add_argument("--bukti", help="folder tangkapan layar, rekaman, bukti transfer")
    ap.add_argument("--tautan", help="file URL halaman keluhan untuk diperiksa")
    ap.add_argument("--out", default="osint")
    a = ap.parse_args()
    m = baca_json(a.config)
    if m is None:
        sys.exit(f"[x] {a.config} tidak ada. Salin templates/insiden.example.json dulu.")
    if m.get("jenis") not in JENIS:
        sys.exit(f"[x] jenis harus salah satu dari: {', '.join(JENIS)}")
    ind = bersihkan_indikator(m.get("indikator", {}))
    if not ind:
        sys.exit("[x] Isi minimal satu indikator pelaku (nomor, username, rekening, situs, ...).")
    korban = m.get("korban", {})
    folder = folder_hasil(a.out, korban.get("nama") or m.get("judul", "insiden"))
    for x in ind.get("nomor", []):
        x["catatan"] = info_nomor(x["nilai"])
    for x in ind.get("aplikasi", []):
        x["catatan"] = "Cek izinnya di OJK: telepon 157 atau ojk.go.id."
    for x in ind.get("username", []):
        x["catatan"] = "Laporkan lewat fitur Laporkan di platformnya."
    for x in ind.get("situs", []):
        log(f"[*] memeriksa domain {domain(x['nilai']) or x['nilai']}")
        x["teknis"] = info_situs(x["nilai"])
    d = {"mode": "insiden", "contoh": bool(m.get("contoh")), "jenis": m["jenis"],
         "judul": m.get("judul") or JENIS[m["jenis"]][0],
         "dibuat": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "korban": korban,
         "kerugian": m.get("kerugian", ""), "data_tersebar": m.get("data_tersebar", []),
         "kronologi": sorted(m.get("kronologi", []), key=lambda k: k["waktu"]),
         "indikator": ind, "bukti": kumpulkan_bukti(a.bukti, folder),
         "keluhan": cek_keluhan(a.tautan, ind) if a.tautan else [], "kueri": kueri_keluhan(ind)}
    tulis_json(folder / "insiden.json", d)
    (folder / "naskah-laporan.txt").write_text(naskah(d), encoding="utf-8")
    (folder / "insiden.html").write_text(html(d), encoding="utf-8")
    print(f"[+] {(folder / 'insiden.html').resolve()}")


if __name__ == "__main__":
    main()
