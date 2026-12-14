"""
Dipakai DI DALAM tool `browser_exec` milik Hermes, bukan dijalankan dari terminal.

  exec(open("<folder skill>/scripts/browser_hermes.py").read())
  cari_semua("klien/<nama>/halaman")            # jalankan kueri.txt, simpan hasilnya
  simpan(["https://..."], "klien/<nama>/halaman")  # simpan halaman tertentu

Memakai helper browser_exec: new_tab, goto_url, wait_for_load, js. Kueri yang sudah
selesai dicatat di pencarian.json, jadi perintah yang sama bisa diulang untuk
melanjutkan. Bila Google meminta verifikasi, skrip berhenti dan user yang
menyelesaikannya di jendela browser. Verifikasi tidak diakali.
"""
import hashlib
import json
import pathlib
import re
import time
from urllib.parse import quote_plus, urlparse

_JEDA = 4  # detik antarhalaman, jangan diperkecil
_GOOGLE = "https://www.google.com/search?hl=id&num=10&q="
_JS_HASIL = """[...document.querySelectorAll('a[href^="http"]')].filter(a => a.querySelector('h3'))
  .map(a => ({url: a.href, judul: a.querySelector('h3').textContent.trim(),
              cuplikan: ((a.closest('[data-hveid]') || a.parentElement).innerText || '').slice(0, 600)}))"""
_VERIFIKASI = re.compile(r"/sorry/|captcha|unusual traffic|lalu lintas yang tidak biasa|"
                         r"traffic tidak wajar|bukan robot", re.I)


def _js(x):
    for _ in range(5):  # sebagian situs memuat ulang dirinya sendiri setelah dibuka
        try:
            return js(x)  # noqa: F821
        except Exception:
            time.sleep(2)
            wait_for_load()  # noqa: F821
    return None


def _buka(url):
    if not globals().get("_tab_siap"):
        new_tab(url)  # noqa: F821
        globals()["_tab_siap"] = True
    else:
        goto_url(url)  # noqa: F821
    wait_for_load()  # noqa: F821
    time.sleep(_JEDA)


def _perlu_verifikasi():
    return bool(_VERIFIKASI.search(str(_js("location.href + ' ' + document.title + ' ' + "
                                           "(document.body ? document.body.innerText.slice(0, 1500) : '')"))))


def simpan(daftar_url, folder):
    """Simpan halaman sebagai HTML. Formatnya sama dengan Ctrl+S di Chrome."""
    folder = pathlib.Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    n = 0
    for url in daftar_url:
        f = folder / f"{hashlib.sha256(url.encode()).hexdigest()[:12]}.html"
        if f.exists():
            continue
        try:
            _buka(url)
            isi = _js("document.documentElement.outerHTML")
        except Exception as x:
            print(f"[-] {url[:90]}: {type(x).__name__}")
            continue
        if isi:
            f.write_text(f"<!-- saved from url=({len(url):04d}){url} -->\n{isi}", encoding="utf-8")
            n += 1
            print(f"[+] {url[:90]}")
    return n


def cari_semua(folder, maks_kueri=5, per_kueri=5):
    """Jalankan kueri yang belum selesai, lalu simpan halaman hasilnya."""
    folder = pathlib.Path(folder)
    catatan = folder / "pencarian.json"
    sudah = json.loads(catatan.read_text(encoding="utf-8")) if catatan.is_file() else {}
    kueri = [b.strip() for b in (folder / "kueri.txt").read_text(encoding="utf-8").splitlines()
             if b.strip() and not b.startswith("#")]
    sisa = [q for q in kueri if q not in sudah]
    for q in sisa[:maks_kueri]:
        print(f"[*] {q}")
        _buka(_GOOGLE + quote_plus(q))
        if _perlu_verifikasi():
            print("[!] Google meminta verifikasi. Minta user menyelesaikannya di jendela browser, "
                  "lalu jalankan lagi perintah ini. Jangan menyelesaikannya sendiri.")
            return
        hasil, lihat = [], set()
        for h in _js(_JS_HASIL) or []:
            host = urlparse(h["url"]).hostname or ""
            if h["url"] not in lihat and not re.search(r"(^|\.)google\.[a-z.]+$", host):
                lihat.add(h["url"])
                hasil.append(h)
        hasil = hasil[:per_kueri]
        simpan([h["url"] for h in hasil if not urlparse(h["url"]).path.lower().endswith(".pdf")], folder)
        sudah[q] = hasil  # PDF dan cuplikan diperiksa oleh audit_diri.py
        catatan.write_text(json.dumps(sudah, indent=2, ensure_ascii=False), encoding="utf-8")
    sisa = [q for q in kueri if q not in sudah]
    print(f"[=] {len(kueri) - len(sisa)} dari {len(kueri)} kueri selesai."
          + (" Jalankan lagi untuk melanjutkan." if sisa else ""))
