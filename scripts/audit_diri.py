#!/usr/bin/env python3
"""
MODE A: cek apakah data Anda, atau klien yang meminta datanya dicek, terbuka di
internet. Datanya ditulis oleh pemiliknya sendiri di subject.json.

  python3 audit_diri.py --config subject.json --saya-subjek
  python3 audit_diri.py --config klien.json --izin-lisan "klien datang ke kantor, diteror pinjol"
  python3 audit_diri.py --config subject.json --saya-subjek --tautan tautan.txt

Skrip ini tidak mencari di Google sendiri. Pencariannya dijalankan agent:
  --hanya-kueri   tulis daftar kueri ke <halaman>/kueri.txt, lalu selesai
  --halaman DIR   halaman yang disimpan lewat browser (browser_hermes.py atau Ctrl+S)
  --tautan FILE   URL hasil web_search, satu per baris: "URL | judul dan cuplikan".
                  Tulis "# kueri: <kueri>" di atas hasilnya.

Env opsional: HIBP_API_KEY untuk cek kebocoran email.

Hasil: osint/<nama>/audit.json, akun_ditemukan.txt, isi/ (teks halaman yang memuat
data pemilik), dan dokumen/ (salinan PDF-nya)
"""
import argparse
import datetime
import hashlib
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
from urllib.parse import quote, quote_plus

import requests

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _umum import (TANPA_FETCH, UA, POLA_EMAIL, ambil, baca_json, domain,  # noqa: E402
                   baca_halaman, folder_hasil, log, rapikan, robots_ok, sup,
                   teks_pdf, termasuk, tulis_json)
from cek_tautan import baca_daftar  # noqa: E402

HIBP = "https://haveibeenpwned.com/api/v3/breachedaccount/{}"
RISIKO = {"NIK": "TINGGI", "nomor HP": "TINGGI", "alamat": "TINGGI",
          "tanggal lahir": "TINGGI", "nama ibu": "TINGGI", "email": "SEDANG",
          "nama ayah": "SEDANG", "nama pasangan": "SEDANG", "nama anak": "SEDANG",
          "pendidikan": "RENDAH", "pekerjaan": "RENDAH", "username": "RENDAH",
          "nama": "RENDAH"}
KELUARGA = {"Nama Ayah": "nama ayah", "Nama Ibu": "nama ibu",
            "Nama Pasangan": "nama pasangan", "Nama Anak": "nama anak"}
URUT = {"TINGGI": 0, "SEDANG": 1, "RENDAH": 2}
# 16 angka berurutan, atau dikelompokkan seperti 3578-0101-0100-0001 dan 357801 010100 0001
POLA_NIK = re.compile(r"(?<!\d)(?:\d{16}|\d{4}(?:[ .-]\d{4}){3}|\d{6}[ .-]\d{6}[ .-]\d{4})(?!\d)")
# Lebih longgar dari POLA_HP, karena dipakai untuk menutup nomor orang lain.
HP_LAIN = re.compile(r"(?<!\d)\(?(?:\+?62|0)[\s.\-()]{0,3}8\d{1,2}(?:[\s.\-()]{0,2}\d{3,5}){2}(?!\d)")
POLA_NIP = re.compile(r"(?<!\d)(?:\d{18}|\d{8} \d{6} \d \d{3})(?!\d)")  # memuat tanggal lahir
TERTAHAN = re.compile(r"client challenge|just a moment|captcha|access denied|log ?in|masuk ke|"
                      r"verify you are", re.I)

CARA_TUTUP = {
    "facebook.com": "Facebook: Pengaturan > Pusat Privasi. Ubah siapa yang bisa melihat "
                    "info kontak dan daftar teman menjadi Hanya saya, dan matikan tautan "
                    "profil dari mesin pencari. Bila diunggah orang lain, pakai Laporkan "
                    "unggahan dan pilih pelanggaran privasi.",
    "instagram.com": "Instagram: Pengaturan > Privasi akun > Akun privat. Hapus nomor HP "
                     "dan email dari bio serta tombol kontak. Bila diunggah orang lain, "
                     "pakai Laporkan.",
    "linkedin.com": "LinkedIn: Pengaturan > Visibilitas > Edit profil publik.",
    "scribd.com": "Scribd: hapus dokumen bila Anda pengunggahnya. Bila bukan, ajukan "
                  "permintaan penghapusan lewat pusat bantuan Scribd.",
}
CARA_UMUM = ("Minta admin situs menghapusnya. Untuk hasil Google, pakai "
             "myactivity.google.com/results-about-you, lalu "
             "search.google.com/search-console/remove-outdated-content setelah "
             "halaman aslinya dihapus.")


# ───────────── pencocokan data ─────────────

def inti_hp(s: str) -> str:
    """Nomor tanpa awalan 0 atau 62, agar 0812..., +62 812... dianggap sama."""
    d = re.sub(r"\D", "", s)
    return d[2:] if d.startswith("62") else d[1:] if d.startswith("0") else d


def pola_nomor(nomor: str):
    """Regex untuk satu nomor, dengan pemisah apa pun. Angka lain di sebelahnya
    (NIK, tanggal, jumlah komentar) tidak ikut terbaca."""
    return re.compile(r"(?<!\d)(?:\+?62|0)?[\s.\-()]{0,2}"
                      + r"[\s.\-()]{0,2}".join(inti_hp(nomor)) + r"(?!\d)")


def rapi(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def cari_paparan(teks: str, subjek: dict) -> list:
    """Jenis data subjek (dari subject.json) yang muncul di teks."""
    low, ada = rapi(teks), []
    if subjek.get("full_name") and rapi(subjek["full_name"]) in low:
        ada.append("nama")
    if any(e.lower() in low for e in subjek.get("emails", []) if e):
        ada.append("email")
    if any(pola_nomor(p).search(teks) for p in subjek.get("phones", [])
           if len(inti_hp(p)) >= 8):
        ada.append("nomor HP")
    if any(rapi(a) in low for a in subjek.get("addresses", []) if a):
        ada.append("alamat")
    if any(rapi(b) in low for b in subjek.get("birthdates", []) if b):
        ada.append("tanggal lahir")
    if any(re.search(rf"(?<![\w.]){re.escape(u.lower())}(?!\w)", low)
           for u in subjek.get("usernames", []) if u):
        ada.append("username")
    nik = re.sub(r"\D", "", str(subjek.get("nik") or ""))
    if len(nik) == 16 and nik in re.sub(r"(?<=\d)[\s.-](?=\d)", "", teks):
        ada.append("NIK")
    # Nama keluarga, sekolah, dan kantor terlalu umum untuk dihitung sendirian:
    # baru berarti bila nama lengkap pemiliknya ada di halaman yang sama.
    if "nama" in ada:
        bio = subjek.get("biodata", {})
        ada += [jenis for k, jenis in KELUARGA.items()
                if len(bio.get(k) or "") > 3 and rapi(bio[k]) in low]
        for kunci, jenis in (("pendidikan", "pendidikan"), ("karier", "pekerjaan")):
            if any(len(i) > 3 and rapi(i) in low for x in subjek.get(kunci, [])
                   if (i := x.get("institusi") or x.get("teks") or "")):
                ada.append(jenis)
    return ada


def tingkat(paparan: list) -> str:
    return min((RISIKO[p] for p in paparan), key=URUT.get)


def cara_tutup(url: str) -> str:
    h = domain(url)
    return next((v for d, v in CARA_TUTUP.items() if termasuk(h, [d])), CARA_UMUM)


def muat_subjek(path) -> dict:
    s = baca_json(path)
    if s is None:
        sys.exit(f"[x] {path} tidak ada. Salin templates/subject.example.json dulu.")
    if not s.get("full_name"):
        sys.exit("[x] full_name di subject.json masih kosong.")
    if s["full_name"] == "Nama Lengkap Anda":
        sys.exit("[x] subject.json masih berisi contoh. Isi dengan data Anda sendiri.")
    return s


def tambah_gerbang(ap):
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--saya-subjek", action="store_true",
                   help="data di subject.json adalah data saya sendiri")
    g.add_argument("--izin-lisan", metavar="CATATAN",
                   help="klien meminta sendiri agar datanya dicek; tulis kapan/di mana "
                        "dan keperluannya")


def cek_gerbang(a, subjek) -> dict:
    """Dasar pemeriksaan ini, dicatat di laporan."""
    if a.saya_subjek:
        return {"dasar": "data milik sendiri"}
    if len(a.izin_lisan.strip()) < 10:
        sys.exit("[x] Catatan --izin-lisan terlalu pendek. Contoh: \"klien datang ke "
                 "kantor 14 Des 2026, diteror pinjol\".")
    return {"dasar": "izin lisan", "pemeriksaan": a.izin_lisan.strip()}


# ───────────── langkah ─────────────

def cek_username(username: list, folder) -> dict:
    """Jalankan Sherlock, Maigret, dan tookie-osint yang terpasang."""
    hasil = {}
    for u in username:
        url = set()
        with tempfile.TemporaryDirectory() as tmp:
            if exe := shutil.which("sherlock"):
                log(f"[*] sherlock {u}")
                f = pathlib.Path(tmp) / "sherlock.txt"
                jalankan([exe, u, "--print-found", "--no-color", "--txt", "--timeout", "20",
                          "--output", str(f)], tmp)
                if f.is_file():
                    url |= {b.strip() for b in f.read_text(errors="replace").splitlines()
                            if b.startswith("http")}
            if exe := shutil.which("maigret"):
                log(f"[*] maigret {u}")
                jalankan([exe, u, "--json", "simple", "--folderoutput", tmp,
                          "--no-recursion", "--no-color", "--timeout", "20"], tmp)
                for f in pathlib.Path(tmp).glob("report_*simple.json"):
                    for s in (baca_json(f) or {}).values():
                        if isinstance(s, dict) and str(s.get("url_user", "")).startswith("http"):
                            url.add(s["url_user"])
            if exe := shutil.which("tookie-osint"):
                log(f"[*] tookie-osint {u}")
                jalankan([exe, "-u", u, "-sC", "-sr", "-t", "10", "-o", "json"], tmp)
                for f in pathlib.Path(tmp).glob("*.json"):
                    d = baca_json(f)
                    if isinstance(d, list):
                        url |= {x["url"] for x in d if isinstance(x, dict) and x.get("found")
                                and str(x.get("url", "")).startswith("http")}
        hasil[u] = sorted(url)
    if not any(map(shutil.which, ("sherlock", "maigret", "tookie-osint"))):
        log("[!] Sherlock, Maigret, dan tookie-osint belum terpasang, cek username "
            "dilewati (lihat cek_tools.py).")
    semua = sorted({x for v in hasil.values() for x in v})
    if semua:
        (folder / "akun_ditemukan.txt").write_text(
            "# Hapus baris yang BUKAN akun Anda, lalu simpan sebagai akun_saya.txt\n"
            + "\n".join(semua) + "\n", encoding="utf-8")
    return hasil


def jalankan(cmd, cwd):
    try:
        subprocess.run(cmd, cwd=cwd, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, timeout=900)
    except subprocess.TimeoutExpired:
        log(f"[!] {pathlib.Path(cmd[0]).name} melewati 15 menit, dihentikan.")


def susun_kueri(s):
    q, n = [], s["full_name"]
    q.append(f'"{n}"')
    if s.get("city"):
        q.append(f'"{n}" "{s["city"]}"')
    for situs in ("facebook.com", "instagram.com", "linkedin.com"):
        q.append(f'"{n}" site:{situs}')
    q.append(f'"{n}" (filetype:pdf OR filetype:docx OR filetype:xlsx)')
    q += [f'intext:"{x}" site:scribd.com'
          for x in [n] + s.get("usernames", []) + s.get("emails", []) if x]
    q += [f'"{e}"' for e in s.get("emails", []) if e]
    for p in s.get("phones", []):
        k = inti_hp(p)
        if len(k) >= 8:
            q.append(f'"0{k}" OR "+62{k}" OR "0{k[:3]}-{k[3:7]}-{k[7:]}"')
    q += [f'"{a}"' for a in s.get("addresses", []) if a]
    q += [f'"{u}"' for u in s.get("usernames", []) if u]
    return q


def kutip(teks, s):
    """Potongan kalimat di sekitar data pemilik. Kontak orang lain ditutup."""
    t = re.sub(r"\s+", " ", teks)
    low, posisi = t.lower(), []
    posisi += [m.start() for p in s.get("phones", []) if len(inti_hp(p)) >= 8
               and (m := pola_nomor(p).search(t))][:1]
    for k in ("emails", "addresses", "birthdates", "usernames"):
        posisi += [i for x in s.get(k, []) if x and (i := low.find(rapi(x))) >= 0][:1]
    if (i := low.find(rapi(s["full_name"]))) >= 0:
        posisi.append(i)
    pilih = []
    for i in posisi:
        if all(abs(i - j) > 160 for j in pilih):
            pilih.append(i)
    # Ditutup sebelum dipotong, supaya nomor yang terpotong tidak lolos.
    return [f"…{tutup(t[max(0, i - 300):i], s)[-80:]}{tutup(t[i:i + 400], s)[:140]}…"
            for i in pilih[:2]]


def tutup(teks, s):
    """Tutup semua NIK dan NIP, serta nomor HP dan email yang bukan milik klien."""
    hp = {inti_hp(p) for p in s.get("phones", []) if p}
    email = {x.lower() for x in s.get("emails", [])}
    teks = POLA_NIP.sub("[NIP]", POLA_NIK.sub("[NIK]", teks))
    teks = HP_LAIN.sub(lambda m: m.group() if inti_hp(m.group()) in hp else "[nomor lain]", teks)
    return POLA_EMAIL.sub(lambda m: m.group() if m.group().lower() in email else "[email lain]", teks)


def nilai(url, h, s, folder, status=""):
    """Cocokkan satu halaman dengan data pemilik. h: judul, teks (untuk dicocokkan),
    isi (untuk ditampilkan), deskripsi, penulis, tanggal."""
    judul, teks = h.get("judul") or "", h["teks"]
    p = cari_paparan(teks, s)
    pendek = len(rapi(teks)) < 1500  # halaman biasa juga punya menu "Login"
    if not p and not status and (TERTAHAN.search(judul) or pendek and TERTAHAN.search(teks)):
        status = "situs meminta login atau verifikasi"
    log(f"[{'+' if p else '-'}] {url[:90]}: {', '.join(p) or status or 'tidak ada data'}")
    t = {"url": url, "judul": tutup(judul, s) or url, "paparan": p, "status": status}
    t |= {k: tutup(h[k], s) for k in ("deskripsi", "penulis", "tanggal") if h.get(k)}
    if not p:
        return t
    # Bagian yang dibuang dari isi (menu, kaki halaman) bisa memuat data pemilik.
    isi = h.get("isi") or ""
    if set(p) - set(cari_paparan(isi, s)):
        isi = rapikan(teks)
    (folder / "isi").mkdir(exist_ok=True)
    nama = f"isi/{hashlib.sha256(url.encode()).hexdigest()[:12]}.txt"
    (folder / nama).write_text(tutup(isi, s) + "\n", encoding="utf-8")
    return t | {"risiko": tingkat(p), "cara_tutup": cara_tutup(url), "kutipan": kutip(teks, s),
                "isi": nama}


def dari_pdf(isi, judul=""):
    t = teks_pdf(isi)
    return {"judul": judul, "teks": f"{judul} {t}", "isi": rapikan(t)}


def periksa_halaman(url, judul, cuplikan, s, folder):
    """Buka satu halaman/PDF, ambil isinya, lalu cocokkan dengan data pemilik."""
    awal, pdf, status = f"{judul}\n{cuplikan}", None, ""
    h = {"judul": judul, "teks": awal, "isi": rapikan(awal)}
    if termasuk(domain(url), TANPA_FETCH):
        status = "media sosial, baru dicek dari cuplikan"
    elif not robots_ok(url):
        status = "situs melarang robot, buka lewat browser"
    else:
        try:
            r, isi = ambil(url, coba=2)
            jenis = r.headers.get("Content-Type", "")
            if "pdf" in jenis:
                pdf, h = isi, dari_pdf(isi, judul)
            elif "html" in jenis:
                h = baca_halaman(isi)
                h["judul"] = h["judul"] or judul
            else:
                status = f"jenis file {jenis.split(';')[0] or 'tidak dikenal'} belum bisa dibaca"
        except Exception as e:
            status = f"tidak bisa dibuka ({type(e).__name__})"
    t = nilai(url, h, s, folder, status)
    if not t["paparan"] and not status and cari_paparan(awal, s):
        t = nilai(url, {"judul": judul, "teks": awal, "isi": rapikan(awal)}, s, folder,
                  "hanya terlihat di cuplikan pencarian")
    if pdf and t["paparan"]:
        t["dokumen"] = simpan_pdf(pdf, folder)
    return t


def simpan_pdf(isi, folder):
    (folder / "dokumen").mkdir(exist_ok=True)
    nama = f"dokumen/{hashlib.sha256(isi).hexdigest()[:12]}.pdf"
    (folder / nama).write_bytes(isi)
    return nama


def cek_simpanan(sumber, s, folder):
    """Halaman yang disimpan lewat browser (browser_hermes.py atau Ctrl+S)."""
    hasil = []
    for f in sorted(x for x in pathlib.Path(sumber).glob("*") if x.is_file()):
        ext, isi = f.suffix.lower(), f.read_bytes()
        if ext == ".pdf":
            t = nilai(f.name, dari_pdf(isi, f.stem), s, folder)
            if t["paparan"]:
                t["dokumen"] = simpan_pdf(isi, folder)
            hasil.append(t)
        elif ext in (".html", ".htm"):
            asal = re.search(rb"saved from url=\(\d+\)(\S+)", isi[:4000])
            if asal:
                url = asal.group(1).decode("utf-8", "replace")
            else:
                soup = sup(isi)
                k = soup.find("link", rel="canonical") or soup.find("meta", property="og:url")
                url = (k.get("href") or k.get("content") if k else "") or f.name
            hasil.append(nilai(url, baca_halaman(isi), s, folder))
    return hasil


def cek_tautan(file_tautan, sudah, s, folder):
    """Baca tautan.txt. Baris '# kueri: ...' mencatat pencarian yang sudah dijalankan."""
    hasil, kueri, kini = [], {}, None
    for b in pathlib.Path(file_tautan).read_text(encoding="utf-8").splitlines():
        if m := re.match(r"#\s*kueri:\s*(.+)", b.strip(), re.I):
            kini = m.group(1).strip()
            kueri.setdefault(kini, [])
        elif b.strip().startswith("http") and kini:
            kueri[kini].append(b.partition("|")[0].strip())
    for url, judul in dict(baca_daftar(file_tautan)).items():
        if url.startswith(("http://", "https://")) and url not in sudah:
            hasil.append(periksa_halaman(url, judul, "", s, folder))
            time.sleep(0.5)
    return hasil, kueri


def kumpulkan(a, s, folder):
    """Gabungkan halaman simpanan, cuplikan Google, dan tautan.txt.

    Mengembalikan (daftar halaman, {kueri: [url, ...]})."""
    semua, kueri = {}, {}

    def catat(t):  # satu catatan per URL, utamakan yang memuat data, lalu yang terbuka
        lama = semua.get(t["url"])
        if not lama or (bool(t["paparan"]), not t["status"]) > (bool(lama["paparan"]), not lama["status"]):
            semua[t["url"]] = t
    if a.halaman and pathlib.Path(a.halaman).is_dir():
        for t in cek_simpanan(a.halaman, s, folder):
            catat(t)
        catatan = baca_json(pathlib.Path(a.halaman) / "pencarian.json", {})
        kueri |= {q: [h["url"] for h in v] for q, v in catatan.items()}
        for h in {h["url"]: h for v in catatan.values() for h in v}.values():
            if h["url"] not in semua:
                catat(periksa_halaman(h["url"], h["judul"], h["cuplikan"], s, folder))
                continue
            awal = f"{h['judul']}\n{h['cuplikan']}"
            if not semua[h["url"]]["paparan"] and cari_paparan(awal, s):
                catat(nilai(h["url"], {"judul": h["judul"], "teks": awal, "isi": rapikan(awal)}, s,
                            folder, "hanya terlihat di cuplikan pencarian"))
    if a.tautan:
        hasil, k = cek_tautan(a.tautan, {u for u, t in semua.items() if not t["status"]}, s, folder)
        for t in hasil:
            catat(t)
        kueri = k | kueri
    return list(semua.values()), kueri


def cek_email_terdaftar(email):
    """Situs tempat email klien terdaftar, lewat Holehe. Tanpa fitur lupa kata sandi (-NP),
    jadi tidak ada email pemulihan yang terkirim ke klien."""
    exe, hasil = shutil.which("holehe"), {}
    if not exe:
        log("[!] holehe belum terpasang, cek situs tempat email terdaftar dilewati.")
        return hasil
    for e in email:
        log(f"[*] holehe {e}")
        try:
            t = subprocess.run([exe, "--no-color", "--no-clear", "-NP", e], capture_output=True,
                               text=True, errors="replace", timeout=300).stdout
        except subprocess.TimeoutExpired:
            log("[!] holehe melewati 5 menit, dihentikan.")
            continue
        baris = re.findall(r"^\s*\[([+x])\] ([\w-]+(?:\.[\w-]+)+)", t, re.M)
        if "websites checked" not in t:
            log("[!] holehe tidak selesai, hasilnya tidak dipakai.")
            continue
        hasil[e] = {"situs": sorted({d for k, d in baris if k == "+"}),
                    "gagal": len({d for k, d in baris if k == "x"})}
    return hasil


def cek_bocor(email):
    key = os.getenv("HIBP_API_KEY")
    hasil = {}
    for i, e in enumerate(email):
        if not key:
            hasil[e] = "Belum dicek. Buka https://haveibeenpwned.com (HIBP_API_KEY belum diatur)."
            continue
        if i:
            time.sleep(7)  # batas laju HIBP
        try:
            r = requests.get(HIBP.format(quote(e)), params={"truncateResponse": "false"},
                             headers={"hibp-api-key": key, "user-agent": UA}, timeout=15)
            if r.status_code == 404:
                hasil[e] = []
                continue
            r.raise_for_status()
            hasil[e] = [{"nama": b["Name"], "tanggal": b.get("BreachDate", ""),
                         "data": b.get("DataClasses", [])} for b in r.json()]
        except requests.RequestException as ex:
            hasil[e] = f"Gagal dicek: {type(ex).__name__}"
    return hasil


def akun_lama(folder, s):
    """Hasil cek username hari ini, supaya tidak mengulang pemindaian belasan menit."""
    d = baca_json(folder / "audit.json", {})
    if (d.get("akun_username") and d.get("dibuat", "")[:10] == str(datetime.date.today())
            and d["subjek"].get("usernames") == s.get("usernames")):
        log("[*] memakai hasil cek username hari ini (--ulang-username untuk memindai lagi)")
        return d["akun_username"]
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", default="osint")
    ap.add_argument("--halaman", help="folder halaman yang disimpan lewat browser")
    ap.add_argument("--tautan", help="file URL hasil web_search untuk diperiksa")
    ap.add_argument("--hanya-kueri", action="store_true", help="tulis kueri.txt ke folder --halaman")
    ap.add_argument("--lewati-username", action="store_true")
    ap.add_argument("--ulang-username", action="store_true")
    tambah_gerbang(ap)
    a = ap.parse_args()
    s = muat_subjek(a.config)
    izin = cek_gerbang(a, s)
    daftar = susun_kueri(s)
    if a.hanya_kueri:
        if not a.halaman:
            ap.error("--hanya-kueri butuh --halaman")
        d = pathlib.Path(a.halaman)
        d.mkdir(parents=True, exist_ok=True)
        (d / "kueri.txt").write_text("\n".join(daftar) + "\n", encoding="utf-8")
        return print("\n".join(daftar) + f"\n[+] {d / 'kueri.txt'}")
    folder = folder_hasil(a.out, s["full_name"])
    akun = {} if a.lewati_username else (not a.ulang_username and akun_lama(folder, s)) or \
        cek_username([u for u in s.get("usernames", []) if u], folder)
    shutil.rmtree(folder / "isi", ignore_errors=True)  # teks dari pemeriksaan sebelumnya
    temuan, kueri = kumpulkan(a, s, folder)
    belum = [q for q in daftar if q not in kueri]
    if belum:
        log(f"[!] {len(belum)} dari {len(daftar)} kueri belum dijalankan (lihat akhir laporan).")
    cocok = sorted((t for t in temuan if t["paparan"]), key=lambda t: URUT[t["risiko"]])
    tulis_json(folder / "audit.json", {
        "mode": "diri-sendiri", "nama": s["full_name"], "izin": izin, "subjek": s,
        "dibuat": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "akun_username": akun, "temuan": cocok,
        "pencarian": kueri,
        "pencarian_manual": [{"kueri": q, "url": "https://www.google.com/search?q=" + quote_plus(q)}
                             for q in belum],
        "tidak_cocok": [t for t in temuan if not t["paparan"] and not t["status"]],
        "belum_terbuka": [t for t in temuan if not t["paparan"] and t["status"]],
        "email_terdaftar": cek_email_terdaftar([e for e in s.get("emails", []) if e]),
        "kebocoran": cek_bocor([e for e in s.get("emails", []) if e])})
    print(f"[+] {folder / 'audit.json'}")


if __name__ == "__main__":
    main()
