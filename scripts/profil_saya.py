#!/usr/bin/env python3
"""
MODE A: buka profil milik Anda (atau klien yang memberi izin), lihat data apa
yang terbaca orang lain, dan unduh gambar yang tampil di halaman itu.

  python3 profil_saya.py --config subject.json --akun akun_saya.txt --saya-subjek
  python3 profil_saya.py --config klien.json --akun akun_klien.txt --izin-lisan "klien datang ke kantor"

File akun berisi satu URL per baris, hanya akun yang sudah dipastikan oleh
pemiliknya. Username yang sama belum tentu orang yang sama.

Hasil: osint/<nama>/profil.json dan osint/<nama>/foto/
"""
import argparse
import pathlib
import re
import sys
import time
from urllib.parse import urljoin

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _umum import (POLA_EMAIL, POLA_HP, TANPA_FETCH, ambil, domain, folder_hasil, log,  # noqa: E402
                   robots_ok, slug, sup, teks_html, termasuk, tulis_json,
                   unduh_gambar)
from audit_diri import (cara_tutup, cari_paparan, cek_gerbang, inti_hp,  # noqa: E402
                        muat_subjek, tambah_gerbang, tingkat)
from cek_tautan import _meta  # noqa: E402

BUKAN_FOTO = re.compile(r"sprite|logo|icon|favicon|pixel|badge|emoji|\.svg", re.I)


def buka(url, subjek, folder, maks_foto):
    h = {"url": url, "situs": domain(url), "judul": "", "bio": "", "paparan": [],
         "risiko": "", "cara_tutup": "", "foto": [], "data_lain": [], "status": "ok"}
    if termasuk(h["situs"], TANPA_FETCH):
        return h | {"status": "Cek manual dari jendela penyamaran, dan pakai fitur "
                              "unduh data akun untuk mengambil semua foto."}
    if not robots_ok(url):
        return h | {"status": "robots.txt melarang, cek manual"}
    try:
        r, isi = ambil(url, coba=2)
    except Exception as e:
        return h | {"status": f"tidak bisa dibuka ({type(e).__name__})"}
    if "html" not in r.headers.get("Content-Type", ""):
        return h | {"status": "bukan halaman web"}
    s = sup(isi)
    h["judul"] = _meta(s, "og:title") or (s.title.get_text(strip=True) if s.title else "")
    h["bio"] = _meta(s, "og:description", "description")[:600]
    gambar = [_meta(s, "og:image", "twitter:image")]
    gambar += [i.get("src") or i.get("data-src") for i in s.find_all("img")]
    gambar = list(dict.fromkeys(urljoin(r.url, g) for g in gambar
                                if g and not g.startswith("data:") and not BUKAN_FOTO.search(g)))
    h["paparan"] = cari_paparan(" ".join((h["judul"], h["bio"], teks_html(s))), subjek)
    # kontak di bio yang lupa ditulis pemiliknya di subject.json
    bio = h["judul"] + " " + h["bio"]
    kenal = {e.lower() for e in subjek.get("emails", [])}
    hp = {inti_hp(p) for p in subjek.get("phones", [])}
    h["data_lain"] = sorted({m for m in POLA_EMAIL.findall(bio) if m.lower() not in kenal}
                            | {m for m in POLA_HP.findall(bio) if inti_hp(m) not in hp})
    if h["paparan"]:
        h["risiko"], h["cara_tutup"] = tingkat(h["paparan"]), cara_tutup(url)
    for g in gambar:
        if len(h["foto"]) >= maks_foto:
            break
        try:
            if robots_ok(g) and (f := unduh_gambar(
                    g, folder / "foto", f"{slug(h['situs'])}-{len(h['foto']) + 1:02d}")):
                h["foto"].append(f"foto/{f}")
        except Exception as e:
            log(f"    gambar dilewati ({type(e).__name__})")
    return h


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True)
    ap.add_argument("--akun", required=True, help="file berisi URL akun milik Anda")
    ap.add_argument("--out", default="osint")
    ap.add_argument("--maks-foto", type=int, default=12, help="per halaman")
    tambah_gerbang(ap)
    a = ap.parse_args()
    subjek = muat_subjek(a.config)
    cek_gerbang(a, subjek)
    folder = folder_hasil(a.out, subjek["full_name"])
    url = [b.strip() for b in pathlib.Path(a.akun).read_text(encoding="utf-8").splitlines()
           if b.strip().startswith("http")]
    hasil = []
    for u in dict.fromkeys(url):
        h = buka(u, subjek, folder, a.maks_foto)
        log(f"[{'+' if h['status'] == 'ok' else '-'}] {u}: "
            f"{', '.join(h['paparan']) or h['status']}")
        hasil.append(h)
        time.sleep(1)
    tulis_json(folder / "profil.json", hasil)
    print(f"[+] {folder / 'profil.json'}: {len(hasil)} akun, "
          f"{sum(len(h['foto']) for h in hasil)} gambar")


if __name__ == "__main__":
    main()
