#!/usr/bin/env python3
"""
Kelola banyak klien sekaligus.

KLIEN DITEROR ATAU DITIPU: satu perintah, laporan langsung jadi. Jalankan lagi
dengan nama yang sama setiap ada kejadian baru, laporannya bertambah.
  python3 klien.py teror "Nama Klien" --jenis teror --nomor 0812xxx \\
      --username telegram:@akun --cerita "Mengancam lewat WA" --bukti chat1.jpg chat2.jpg
  python3 klien.py pola                  nomor/akun yang menyerang lebih dari satu klien

DATA KLIEN YANG TERBUKA DI INTERNET:
  python3 klien.py baru "Nama Klien" --klien-hadir --keperluan "diteror pinjol"
                                         siapkan folder klien/<nama>/ dan catat izin lisan
  python3 klien.py izin nama-klien --klien-hadir --keperluan "..."
                                         catat izin belakangan
  python3 klien.py cek nama-klien        langkah mana yang belum selesai, dan perintahnya
  python3 klien.py status                lihat klien mana yang siap diproses
  python3 klien.py cari nama-klien       tulis daftar kueri untuk dijalankan agent di browser
  python3 klien.py proses nama-klien     buat laporan satu klien
  python3 klien.py proses --semua        buat laporan semua klien yang siap

--klien-hadir berarti: klien datang atau menghubungi sendiri, dan meminta datanya
SENDIRI dicek. Jangan dipakai untuk orang yang dicari oleh klien.

Isi folder klien/<nama>/:
  data.json       data yang diberikan klien
  izin.json       catatan izin lisan, dibuat otomatis
  halaman/        halaman yang disimpan dari browser (otomatis, atau Ctrl+S)
  tautan.txt      halaman hasil web_search untuk diperiksa (opsional)
  akun.txt        akun yang sudah dipastikan milik klien (opsional)
  foto/           foto milik klien (opsional)
  insiden.json    isi bila klien diteror, ditipu, atau diperas (opsional)
  bukti/          tangkapan layar dan bukti lain (opsional)
"""
import argparse
import datetime
import json
import pathlib
import shutil
import subprocess
import sys

SKRIP = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SKRIP))
from _umum import baca_json, slug, tulis_json  # noqa: E402
from buat_laporan import bagian, e, halaman, tabel  # noqa: E402
from laporan_insiden import JENIS, KUNCI, kunci_nilai  # noqa: E402

TEMPLATE = SKRIP.parent / "templates"
AWAL_TAUTAN = "# Satu URL per baris\n"


def izin(f):
    """Argumen izin untuk skrip audit, atau None bila belum ada."""
    d = baca_json(f / "izin.json")
    return ["--izin-lisan", f"{d['cara']}, {d['waktu']}, keperluan: {d['keperluan']}"] if d else None


def catat_izin(f, a):
    if not a.klien_hadir:
        return False
    if len((a.keperluan or "").strip()) < 4:
        sys.exit('[x] Tulis --keperluan, misalnya --keperluan "diteror pinjol".')
    tulis_json(f / "izin.json", {
        "cara": "diminta klien sendiri", "keperluan": a.keperluan.strip(),
        "waktu": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")})
    return True


def berisi(f):
    return f.is_file() and any(b.strip() and not b.startswith("#")
                               for b in f.read_text(encoding="utf-8").splitlines())


def ada_insiden(f):
    d = baca_json(f / "insiden.json")
    return bool(d) and d.get("indikator") != baca_json(
        TEMPLATE / "insiden.example.json")["indikator"]


def ada_data(f):
    d = baca_json(f / "data.json", {})
    return any(d.get(k) for k in ("usernames", "emails", "phones", "addresses"))


def siapkan(f, nama):
    for s in ("foto", "bukti", "halaman"):
        (f / s).mkdir(parents=True)
    d = baca_json(TEMPLATE / "subject.example.json")
    d |= {"full_name": nama, "city": "", "pendidikan": [], "karier": []}
    d |= {k: [] for k in ("usernames", "emails", "phones", "addresses", "birthdates")}
    tulis_json(f / "data.json", d)
    i = baca_json(TEMPLATE / "insiden.example.json")
    i["korban"]["nama"] = nama
    tulis_json(f / "insiden.json", i)
    for x in ("tautan.txt", "akun.txt", "keluhan.txt"):
        (f / x).write_text(AWAL_TAUTAN, encoding="utf-8")


def baru(dasar, a):
    f = dasar / slug(a.nama)
    if f.exists():
        sys.exit(f"[x] {f} sudah ada.")
    if a.klien_hadir and len((a.keperluan or "").strip()) < 4:
        sys.exit('[x] Tulis --keperluan, misalnya --keperluan "diteror pinjol".')
    siapkan(f, a.nama)
    ada = catat_izin(f, a)
    print(f"[+] {f} ({'izin lisan dicatat' if ada else 'izin BELUM dicatat'})\n"
          "    1. Isi data.json dengan data yang diberikan klien\n"
          "    2. Bila klien diteror atau ditipu, isi insiden.json dan folder bukti/\n"
          f"    3. python3 {SKRIP / 'klien.py'} proses {f.name}")


def jalan(nama, *arg):
    r = subprocess.run([sys.executable, str(SKRIP / nama), *map(str, arg)])
    if r.returncode:
        print(f"[!] {nama} gagal, langkah ini dilewati.", file=sys.stderr)
    return r.returncode == 0


def pecah(jenis, teks):
    """'telegram:@akun' dan 'BCA:123456:Nama Pemilik' menjadi kolom indikator."""
    if jenis == "username" and ":" in teks and "//" not in teks:
        p, n = teks.split(":", 1)
        return {"platform": p.strip().title(), "nilai": n.strip()}
    if jenis == "rekening" and ":" in teks:
        b, n, *an = (x.strip() for x in teks.split(":", 2))
        return {"bank": b, "nilai": n, "atas_nama": an[0] if an else ""}
    return {"nilai": teks.strip()}


def salin_bukti(sumber, tujuan):
    """Salin bukti dengan awalan waktu, supaya kode B01, B02, ... tidak bergeser."""
    cap, nama = datetime.datetime.now().strftime("%Y%m%d-%H%M%S"), []
    for s in map(pathlib.Path, sumber):
        if not s.exists():
            sys.exit(f"[x] Bukti {s} tidak ada.")
        for x in sorted(s.rglob("*")) if s.is_dir() else [s]:
            if x.is_file():
                n = f"{cap}-{len(nama) + 1:02d}-{x.name}"
                shutil.copy2(x, tujuan / n)
                nama.append(n)
    return nama


def laporan(f, out):
    arg = ["--config", f / "insiden.json", "--bukti", f / "bukti", "--out", out]
    return jalan("laporan_insiden.py", *arg, *(["--tautan", f / "keluhan.txt"]
                                              if berisi(f / "keluhan.txt") else []))


def teror(dasar, a):
    f = dasar / slug(a.nama)
    masuk = {k: [pecah(k, x) for x in getattr(a, k) or []] for k in KUNCI}
    lama = ada_insiden(f)
    if not lama and not any(masuk.values()):
        sys.exit("[x] Beri minimal satu --nomor, --username, --rekening, --aplikasi, --situs, "
                 "--email, atau --dompet milik peneror.")
    if not f.exists():
        siapkan(f, a.nama)
    d = baca_json(f / "insiden.json")
    if not lama:
        d |= {"judul": "", "indikator": {}, "kronologi": [], "data_tersebar": []}
    if a.jenis or not lama:
        d["jenis"] = a.jenis or "teror"
    if not lama or a.jenis:
        d["judul"] = f"{JENIS[d['jenis']][0]}: {a.nama}"
    for k, daftar in masuk.items():
        ada = {kunci_nilai(k, x["nilai"]) for x in d["indikator"].get(k, [])}
        for x in daftar:
            if (n := kunci_nilai(k, x["nilai"])) and n not in ada:
                d["indikator"].setdefault(k, []).append(x)
                ada.add(n)
    bukti = salin_bukti(a.bukti or [], f / "bukti")
    if a.cerita or bukti:
        d["kronologi"].append({
            "waktu": a.waktu or datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "kejadian": a.cerita or "Bukti baru disimpan.", "bukti": bukti})
    d["kerugian"] = a.kerugian or d.get("kerugian", "")
    d["data_tersebar"] += [x for x in a.tersebar or [] if x not in d["data_tersebar"]]
    tulis_json(f / "insiden.json", d)
    if not laporan(f, a.out):
        sys.exit(1)
    pola(dasar, a.out, diam=True)


def pola(dasar, out, diam=False):
    """Nomor, akun, atau rekening yang menyerang lebih dari satu klien."""
    peta = {}
    for f in sorted(x for x in dasar.glob("*") if ada_insiden(x)):
        for k, daftar in baca_json(f / "insiden.json")["indikator"].items():
            for x in daftar if k in KUNCI else []:
                if n := kunci_nilai(k, x.get("nilai", "")):
                    peta.setdefault((k, n), {"nilai": x["nilai"], "klien": []})["klien"].append(f.name)
    sama = sorted(((k, v["nilai"], sorted(set(v["klien"]))) for (k, _), v in peta.items()
                   if len(set(v["klien"])) > 1), key=lambda x: -len(x[2]))
    if not sama:
        return None if diam else print("Belum ada nomor atau akun yang menyerang dua klien.")
    print("\nPeneror yang sama menyerang beberapa klien:")
    for k, n, kl in sama:
        print(f"  {KUNCI[k]} {n}: {', '.join(kl)}")
    p = pathlib.Path(out) / "pola-peneror.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(halaman(
        "Pola peneror", "<header><div><h1>Pola peneror</h1><p class='redup'>Berisi nama beberapa "
        "klien. Untuk Anda dan penyidik, jangan diberikan ke klien lain.</p></div></header>",
        bagian("Dipakai terhadap lebih dari satu klien", tabel(("Jenis", "Nilai", "Klien"), [
            (e(KUNCI[k]), f"<strong>{e(n)}</strong>", e(", ".join(kl))) for k, n, kl in sama])),
        "Nomor dan rekening bisa hasil curian. Identitas pelaku ditelusuri polisi."),
        encoding="utf-8")
    print(f"[+] {p.resolve()}")


def cari(f):
    if not ada_data(f) or not izin(f):
        sys.exit("[x] Isi data.json dan catat izin klien dulu (klien.py status).")
    if jalan("audit_diri.py", "--config", f / "data.json", *izin(f), "--halaman", f / "halaman",
             "--hanya-kueri"):
        print(f"""
Jalankan lewat browser_exec (ulangi sampai semua kueri selesai, timeout_s 900):
  exec(open("{SKRIP / 'browser_hermes.py'}").read())
  cari_semua("{(f / 'halaman').resolve()}")
Lalu: python3 {SKRIP / 'klien.py'} proses {f.name}""")


def cek(f, out):
    """Daftar periksa, supaya laporan tidak diserahkan setengah jadi."""
    d = baca_json(f / "data.json", {})
    audit = baca_json(pathlib.Path(out) / slug(d.get("full_name", f.name)) / "audit.json", {})
    skrip, kurang = f"python3 {SKRIP / 'klien.py'}", 0

    def baris(ok, nama, ket=""):
        nonlocal kurang
        kurang += not ok
        print(f"[{'ok    ' if ok else 'KURANG'}] {nama}" + (f"\n{'':9}-> {ket}" if not ok and ket else ""))
    baris(izin(f), "1. Izin klien", f'{skrip} izin {f.name} --klien-hadir --keperluan "..."')
    wajib = {"city": "kota", "usernames": "username", "emails": "email", "phones": "nomor HP",
             "addresses": "alamat", "birthdates": "tanggal lahir"}
    kosong = [v for k, v in wajib.items() if not d.get(k)]
    baris(not kosong, "2. Data untuk pencarian", f"tanyakan ke klien: {', '.join(kosong)}")
    kosong = [k for k, v in d.get("biodata", {}).items() if not v]
    kosong += [n for k, n in (("nik", "NIK"), ("pendidikan", "riwayat pendidikan"),
                              ("karier", "riwayat karier")) if not d.get(k)]
    if kosong:
        print(f"[info  ]    Tampil '-' di laporan bila klien tidak mengisinya: {', '.join(kosong)}")
    tool = [t for t in ("sherlock", "maigret", "holehe", "pdftotext") if not shutil.which(t)]
    baris(not tool, "3. Tool", f"belum terpasang: {', '.join(tool)} (lihat cek_tools.py)")
    daftar = f / "halaman" / "kueri.txt"
    baris(daftar.is_file(), "4. Daftar kueri", f"{skrip} cari {f.name}")
    baris(audit, "5. Proses pertama", f"{skrip} proses {f.name}")
    if audit:
        n = len(audit.get("pencarian_manual", []))
        baris(not n, f"6. Pencarian di internet ({len(audit.get('pencarian', {}))} kueri selesai)",
              f"{n} kueri belum, jalankan browser_hermes.py lalu proses lagi")
        n = len(audit.get("belum_terbuka", []))
        baris(not n, "7. Halaman yang belum terbuka", f"{n} halaman, buka lewat browser lalu proses lagi")
    baris(berisi(f / "akun.txt"), "8. Akun milik klien",
          "tunjukkan akun_ditemukan.txt, simpan pilihan klien ke akun.txt, lalu proses lagi")
    baris(any((f / "foto").glob("*")), "9. Foto klien", "minta beberapa foto asli, simpan ke foto/")
    print(f"\n{kurang} langkah belum selesai." if kurang else "\nSemua langkah selesai.")


def proses(f, out):
    print(f"\n=== {f.name} ===", flush=True)
    arg_izin, data, selesai = izin(f), f / "data.json", []
    nama = baca_json(data, {}).get("full_name", f.name)
    if not ada_data(f):
        print("[!] data.json belum diisi. Audit data klien dilewati.", flush=True)
    elif not arg_izin:
        print(f"[!] Izin belum dicatat, audit data klien dilewati. Jalankan: klien.py izin "
              f'{f.name} --klien-hadir --keperluan "..."', flush=True)
    else:
        arg = ["--config", data, *arg_izin, "--out", out]
        if jalan("audit_diri.py", *arg, "--halaman", f / "halaman", *(["--tautan", f / "tautan.txt"]
                                          if berisi(f / "tautan.txt") else [])):
            if berisi(f / "akun.txt"):
                jalan("profil_saya.py", *arg, "--akun", f / "akun.txt")
            if any((f / "foto").glob("*")):
                jalan("metadata_foto.py", f / "foto", "--nama", nama, "--out", out)
            if jalan("buat_laporan.py", pathlib.Path(out) / slug(nama)):
                selesai.append("biodata.html")
    if ada_insiden(f):
        if laporan(f, out):
            selesai.append("insiden.html")
    return selesai


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--folder", default="klien", help="folder semua klien")
    ap.add_argument("--out", default="osint")
    sub = ap.add_subparsers(dest="aksi", required=True)
    for n in ("baru", "izin"):
        p = sub.add_parser(n)
        p.add_argument("nama")
        p.add_argument("--klien-hadir", action="store_true",
                       help="klien sendiri yang meminta datanya dicek")
        p.add_argument("--keperluan", help='misalnya "diteror pinjol"')
    p = sub.add_parser("teror", help="catat kejadian dan langsung buat laporan")
    p.add_argument("nama")
    p.add_argument("--jenis", choices=list(JENIS), help="bawaan: teror")
    for k in KUNCI:
        p.add_argument(f"--{k}", action="append", help=f"{KUNCI[k]} peneror, boleh berulang")
    p.add_argument("--cerita", help="apa yang terjadi")
    p.add_argument("--waktu", help="waktu kejadian, misalnya \"2026-12-14 08:30\"")
    p.add_argument("--bukti", nargs="+", help="file atau folder bukti")
    p.add_argument("--kerugian")
    p.add_argument("--tersebar", action="append", help="data klien yang disebarkan")
    sub.add_parser("pola")
    sub.add_parser("status")
    sub.add_parser("cari").add_argument("nama")
    sub.add_parser("cek").add_argument("nama")
    p = sub.add_parser("proses")
    p.add_argument("nama", nargs="?")
    p.add_argument("--semua", action="store_true")
    a = ap.parse_args()
    dasar = pathlib.Path(a.folder)
    if a.aksi == "baru":
        return baru(dasar, a)
    if a.aksi == "teror":
        return teror(dasar, a)
    if a.aksi == "pola":
        return pola(dasar, a.out)
    if a.aksi == "izin":
        f = dasar / slug(a.nama)
        if not (f / "data.json").is_file():
            sys.exit("[x] Klien tidak ditemukan. Lihat: klien.py status")
        if not catat_izin(f, a):
            sys.exit("[x] Tambahkan --klien-hadir bila klien sendiri yang meminta.")
        return print(f"[+] Izin {f.name} dicatat.")
    semua = sorted(x for x in dasar.glob("*") if (x / "data.json").is_file())
    if a.aksi == "status":
        for f in semua:
            print(f"{f.name:28} izin: {'ada  ' if izin(f) else 'BELUM'}  "
                  f"data: {'ada  ' if ada_data(f) else 'BELUM'}  "
                  f"insiden: {'ada' if ada_insiden(f) else '-'}")
        return print(f"{len(semua)} klien") if semua else print("Belum ada klien.")
    if a.aksi in ("cari", "cek"):
        f = dasar / slug(a.nama)
        if not f.is_dir():
            sys.exit("[x] Klien tidak ditemukan.")
        return cari(f) if a.aksi == "cari" else cek(f, a.out)
    if not a.semua and not a.nama:
        ap.error("beri nama klien atau --semua")
    pilih = semua if a.semua else [f for f in semua if f.name == slug(a.nama)]
    if not pilih:
        sys.exit("[x] Klien tidak ditemukan. Lihat: klien.py status")
    hasil = {}
    for f in pilih:
        try:
            hasil[f.name] = proses(f, a.out)
        except (json.JSONDecodeError, KeyError) as x:
            print(f"[!] {f.name}: file JSON salah tulis ({x})", file=sys.stderr)
            hasil[f.name] = []
    print("\nRingkasan")
    for n, h in hasil.items():
        print(f"  {n:28} {', '.join(h) if h else 'belum ada laporan, lihat pesan di atas'}")


if __name__ == "__main__":
    main()
