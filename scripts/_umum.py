"""Fungsi bersama untuk semua skrip osint-agent."""
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unicodedata
import urllib.robotparser
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

UA = "osint-agent/2.0"
MAKS_BYTE = 15 * 1024 * 1024

# Situs yang tidak dibuka otomatis: butuh login / ketentuannya melarang scraping.
# Untuk akun sendiri pakai fitur "unduh data Anda" (lihat references/mode-diri-sendiri.md).
TANPA_FETCH = ("facebook.com", "instagram.com", "linkedin.com", "tiktok.com",
               "x.com", "twitter.com", "threads.net", "threads.com")


def log(pesan):
    print(pesan, file=sys.stderr)


def slug(nama: str) -> str:
    s = unicodedata.normalize("NFKD", nama).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s or "tanpa-nama"


def folder_hasil(dasar: str, nama: str) -> pathlib.Path:
    p = pathlib.Path(dasar) / slug(nama)
    p.mkdir(parents=True, exist_ok=True)
    return p


def baca_json(path, bawaan=None):
    p = pathlib.Path(path)
    if not p.is_file():
        return bawaan
    return json.loads(p.read_text(encoding="utf-8"))


def tulis_json(path, data):
    pathlib.Path(path).write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def domain(url: str) -> str:
    return (urlparse(url).hostname or "").lower().removeprefix("www.")


def termasuk(host: str, daftar) -> bool:
    """True jika host sama dengan / subdomain dari salah satu domain di daftar."""
    return any(host == d or host.endswith("." + d) for d in daftar)


POLA_HP = re.compile(r"(?<![\w/.-])\(?(?:\+?62|0)[\s.\-()]{0,3}8\d{1,2}(?:[\s.\-()]{0,2}\d{3,4}){2}(?!\w)")
POLA_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]*\w")

_robots = {}


def robots_ok(url: str) -> bool:
    p = urlparse(url)
    if p.scheme not in ("http", "https"):
        return False
    dasar = f"{p.scheme}://{p.netloc}"
    if dasar not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            r = requests.get(dasar + "/robots.txt", headers={"User-Agent": UA},
                             timeout=10)
            if r.status_code in (401, 403):
                rp.disallow_all = True
            elif r.status_code >= 400:
                rp.allow_all = True
            else:
                rp.parse(r.text.splitlines())
        except requests.RequestException:
            rp.allow_all = True
        _robots[dasar] = rp
    return _robots[dasar].can_fetch(UA, url)


def ambil(url: str, params=None, coba=3, maks=MAKS_BYTE):
    """GET dengan batas ukuran dan coba ulang saat dibatasi (429/5xx).

    Mengembalikan (response, isi_bytes)."""
    for ke in range(coba):
        r = requests.get(url, params=params, headers={"User-Agent": UA},
                         timeout=25, stream=True)
        if r.status_code in (429, 500, 502, 503) and ke < coba - 1:
            tunggu = r.headers.get("Retry-After", "")
            r.close()
            time.sleep(min(int(tunggu), 60) if tunggu.isdigit() else 6 * (ke + 1))
            continue
        break
    r.raise_for_status()
    isi = bytearray()
    for potong in r.iter_content(65536):
        isi += potong
        if len(isi) > maks:
            r.close()
            raise ValueError(f"file lebih besar dari {maks // 1024 // 1024} MB")
    return r, bytes(isi)


def ambil_json(url: str, params=None):
    _, isi = ambil(url, params)
    return json.loads(isi)


def sup(isi: bytes) -> BeautifulSoup:
    return BeautifulSoup(isi, "html.parser")


def teks_html(soup: BeautifulSoup) -> str:
    for t in soup(["script", "style", "noscript", "template"]):
        t.decompose()
    return soup.get_text(" ")


BLOK = ("p", "div", "li", "tr", "br", "h1", "h2", "h3", "h4", "h5", "h6", "section", "article",
        "table", "ul", "ol", "dl", "dt", "dd", "blockquote", "pre", "figcaption", "option")


def rapikan(teks: str) -> str:
    """Satu baris per paragraf, tanpa baris kosong dan baris kembar berurutan."""
    hasil = []
    for b in teks.splitlines():
        b = re.sub(r"\s+", " ", b).strip(" |")
        if b and (not hasil or hasil[-1] != b):
            hasil.append(b)
    return "\n".join(hasil)


def baca_halaman(isi: bytes) -> dict:
    """Ambil judul, keterangan, seluruh teks, dan isi utama satu halaman HTML."""
    s = sup(isi)

    def meta(*nama):
        for n in nama:
            t = s.find("meta", attrs={"property": n}) or s.find("meta", attrs={"name": n})
            if t and (t.get("content") or "").strip():
                return re.sub(r"\s+", " ", t["content"]).strip()
        return ""
    h = {"judul": s.title.get_text(" ", strip=True) if s.title else meta("og:title"),
         "deskripsi": meta("og:description", "description"),
         "penulis": meta("author", "article:author"),
         "tanggal": meta("article:published_time", "date", "pubdate")[:10]}
    h["teks"] = " ".join((h["judul"], h["deskripsi"], teks_html(s)))
    for t in s(["nav", "footer", "aside", "svg", "button", "select"]):
        t.decompose()
    for t in s(["td", "th"]):
        t.append(" | ")
    for t in s(BLOK):
        t.insert_before("\n")
        t.append("\n")
    h["isi"] = rapikan((s.body or s).get_text())
    return h


def teks_pdf(isi: bytes) -> str:
    if not shutil.which("pdftotext"):
        return ""
    with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
        f.write(isi)
        f.flush()
        r = subprocess.run(["pdftotext", "-q", f.name, "-"],
                           capture_output=True, timeout=60)
    return r.stdout.decode("utf-8", "replace")


EKSTENSI = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp",
            "image/gif": ".gif"}


def unduh_gambar(url: str, folder: pathlib.Path, nama: str):
    """Unduh satu gambar. Mengembalikan nama file, atau None bila bukan gambar."""
    r, isi = ambil(url)
    ext = EKSTENSI.get(r.headers.get("Content-Type", "").split(";")[0].strip())
    if not ext:
        return None
    folder.mkdir(parents=True, exist_ok=True)
    f = folder / f"{nama}{ext}"
    f.write_bytes(isi)
    return f.name
