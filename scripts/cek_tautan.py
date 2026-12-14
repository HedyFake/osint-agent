#!/usr/bin/env python3
"""
Periksa apakah tautan berita benar-benar ada dan memang membahas tokohnya.
Tautan yang tidak lolos tidak boleh masuk laporan.

  python3 cek_tautan.py --nama "Nama Tokoh" URL [URL ...]
  python3 cek_tautan.py --nama "Nama Tokoh" --file tautan.txt --out berita.json

Format baris tautan.txt:  URL            atau   URL | Judul yang diklaim
"""
import argparse
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _umum import (TANPA_FETCH, ambil, domain, robots_ok, sup, termasuk,  # noqa: E402
                   teks_html, tulis_json)


def _meta(soup, *nama):
    for n in nama:
        t = soup.find("meta", attrs={"property": n}) or soup.find("meta", attrs={"name": n})
        if t and t.get("content"):
            return t["content"].strip()
    return ""


def _tanggal(soup):
    t = _meta(soup, "article:published_time", "publishdate", "pubdate", "date",
              "dtk:publishdate", "content_PublishedDate")
    if not t:
        for s in soup.find_all("script", type="application/ld+json"):
            m = re.search(r'"datePublished"\s*:\s*"([^"]+)"', s.string or "")
            if m:
                t = m.group(1)
                break
    m = re.search(r"\d{4}[-/]\d{2}[-/]\d{2}", t or "")
    return m.group(0).replace("/", "-") if m else ""


def _kata(s):
    return set(re.findall(r"[a-z0-9]{3,}", (s or "").lower()))


def judul_mirip(klaim: str, asli: str) -> bool:
    a, b = _kata(klaim), _kata(asli)
    return bool(a) and len(a & b) / len(a) >= 0.6


def periksa(url: str, nama: str, judul: str = "") -> dict:
    h = {"url": url, "media": domain(url), "judul": "", "tanggal": "",
         "ringkasan": "", "lolos": False, "alasan": ""}
    if termasuk(h["media"], TANPA_FETCH):
        return h | {"alasan": "media sosial, bukan berita"}
    if not robots_ok(url):
        return h | {"alasan": "robots.txt melarang; periksa manual"}
    try:
        r, isi = ambil(url, coba=2)
    except Exception as e:  # jaringan, 404, file terlalu besar
        return h | {"alasan": f"tidak bisa dibuka: {type(e).__name__} {str(e)[:100]}"}
    if "html" not in r.headers.get("Content-Type", ""):
        return h | {"alasan": "bukan halaman web"}
    s = sup(isi)
    h["url"] = r.url
    h["media"] = domain(r.url)
    h["judul"] = _meta(s, "og:title") or (s.title.get_text(strip=True) if s.title else "")
    h["tanggal"] = _tanggal(s)
    h["ringkasan"] = _meta(s, "og:description", "description")[:400]
    if not h["judul"]:
        return h | {"alasan": "halaman tanpa judul"}
    if judul and not judul_mirip(judul, h["judul"]):
        return h | {"alasan": f"judul asli berbeda dari yang diklaim ({judul[:80]})"}
    # Nama harus ada di judul/ringkasan, atau berulang di isi: satu sebutan di
    # menu "berita terkait" bukan berarti artikelnya membahas tokoh ini.
    n = nama.lower()
    isi_teks = teks_html(s).lower()
    if n not in (h["judul"] + " " + h["ringkasan"]).lower() and isi_teks.count(n) < 3:
        return h | {"alasan": "halaman tidak membahas tokoh ini"}
    return h | {"lolos": True, "alasan": "terverifikasi"}


def baca_daftar(path):
    hasil = []
    for b in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        b = b.strip()
        if b and not b.startswith("#"):
            url, _, judul = b.partition("|")
            hasil.append((url.strip(), judul.strip()))
    return hasil


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--nama", required=True)
    ap.add_argument("url", nargs="*")
    ap.add_argument("--file")
    ap.add_argument("--out")
    a = ap.parse_args()
    daftar = [(u, "") for u in a.url] + (baca_daftar(a.file) if a.file else [])
    if not daftar:
        ap.error("beri URL atau --file")
    hasil = [periksa(u, a.nama, j) for u, j in daftar]
    for h in hasil:
        print(f"[{'OK' if h['lolos'] else 'X '}] {h['url']}\n     {h['judul'] or '-'}"
              f" ({h['tanggal'] or 'tanpa tanggal'}): {h['alasan']}", file=sys.stderr)
    if a.out:
        tulis_json(a.out, hasil)
    else:
        print(json.dumps(hasil, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
