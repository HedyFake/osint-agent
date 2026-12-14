#!/usr/bin/env python3
"""
MODE TOKOH PUBLIK: susun biografi dari Wikidata, Wikipedia, Wikimedia Commons,
dan berita yang tautannya sudah diperiksa.

  python3 tokoh_publik.py "Nama Tokoh"
  python3 tokoh_publik.py "Nama Tokoh" --qid Q12345 --tautan tautan.txt

Skrip berhenti bila orangnya tidak punya artikel Wikipedia, tidak punya
pekerjaan/jabatan publik yang tercatat, atau masih di bawah 18 tahun.
Alamat, nomor HP, email pribadi, anak, dan lokasi foto memang tidak diambil.

Hasil: osint/<nama>/tokoh.json dan osint/<nama>/foto/
"""
import argparse
import datetime
import pathlib
import re
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _umum import (ambil_json, folder_hasil, log, sup, tulis_json,  # noqa: E402
                   unduh_gambar)
from cek_tautan import baca_daftar, periksa  # noqa: E402

WD = "https://www.wikidata.org/w/api.php"
COMMONS = "https://commons.wikimedia.org/w/api.php"
GDELT = "https://api.gdeltproject.org/api/v2/doc/doc"
BULAN = ("Januari Februari Maret April Mei Juni Juli Agustus September Oktober "
         "November Desember").split()

AKUN = {  # properti Wikidata -> (nama platform, pola URL)
    "P2003": ("Instagram", "https://www.instagram.com/{}"),
    "P2002": ("X (Twitter)", "https://x.com/{}"),
    "P2013": ("Facebook", "https://www.facebook.com/{}"),
    "P7085": ("TikTok", "https://www.tiktok.com/@{}"),
    "P11892": ("Threads", "https://www.threads.net/@{}"),
    "P2397": ("YouTube", "https://www.youtube.com/channel/{}"),
}
BAGIAN_WIKI = re.compile(
    r"pendidikan|karier|karir|politik|jabatan|penghargaan|karya|"
    r"education|career|political|awards", re.I)
BAGIAN_TOLAK = re.compile(r"keluarga|pribadi|personal|family|rumah|kediaman", re.I)


# ───────────── pembaca Wikidata ─────────────

class Entitas:
    def __init__(self, data):
        self.id = data["id"]
        self.klaim = data.get("claims", {})
        self.label = data.get("labels", {})
        self.deskripsi = data.get("descriptions", {})
        self.situs = data.get("sitelinks", {})

    def pernyataan(self, p):
        semua = [c for c in self.klaim.get(p, []) if c.get("rank") != "deprecated"]
        utama = [c for c in semua if c.get("rank") == "preferred"]
        return utama if utama and p in ("P569", "P570", "P19", "P18") else semua

    def nilai(self, p):
        return [v for c in self.pernyataan(p)
                if (v := c["mainsnak"].get("datavalue", {}).get("value")) is not None]

    def qid(self, p):
        return [v["id"] for v in self.nilai(p) if isinstance(v, dict) and "id" in v]


def ambil_entitas(ids, props="labels|descriptions|claims|sitelinks"):
    hasil = {}
    ids = list(dict.fromkeys(ids))
    for i in range(0, len(ids), 50):
        d = ambil_json(WD, {"action": "wbgetentities", "ids": "|".join(ids[i:i + 50]),
                            "props": props, "languages": "id|en", "format": "json"})
        hasil |= {k: v for k, v in d.get("entities", {}).items() if "missing" not in v}
    return hasil


def label(d, q):
    lb = d.get(q, {}).get("labels", {})
    return (lb.get("id") or lb.get("en") or {}).get("value", "")


def tanggal(v):
    """Nilai waktu Wikidata -> '1 Juni 1971' sesuai presisinya."""
    m = re.match(r"\+(\d{4})-(\d\d)-(\d\d)", (v or {}).get("time", ""))
    if not m:
        return ""
    th, bl, hr = m.group(1), int(m.group(2)), int(m.group(3))
    if v.get("precision", 9) >= 11:
        return f"{hr} {BULAN[bl - 1]} {th}"
    return f"{BULAN[bl - 1]} {th}" if v.get("precision") == 10 else th


def kualifikasi(c, p):
    for q in c.get("qualifiers", {}).get(p, []):
        v = q.get("datavalue", {}).get("value")
        if v is not None:
            return v
    return None


def periode(c):
    a, b = kualifikasi(c, "P580"), kualifikasi(c, "P582")
    a = a and a["time"][1:5]
    b = b and b["time"][1:5]
    if a and b:
        return f"{a}–{b}"
    return f"{a}–sekarang" if a else (f"sampai {b}" if b else "")


# ───────────── gerbang ─────────────

def punya_artikel(e):
    return any(re.fullmatch(r"[a-z_]+wiki", s) and s not in ("commonswiki", "specieswiki")
               for s in e.situs)


def pilih_tokoh(nama, qid):
    if not qid:
        d = ambil_json(WD, {"action": "wbsearchentities", "search": nama,
                            "language": "id", "uselang": "id", "limit": 10,
                            "format": "json"})
        calon = ambil_entitas([x["id"] for x in d.get("search", [])])
        orang = {k: v for k, v in calon.items()
                 if "Q5" in Entitas(v).qid("P31") and punya_artikel(Entitas(v))}
        if not orang:
            sys.exit(f"[x] '{nama}' bukan tokoh publik yang punya artikel Wikipedia. "
                     "Mode ini tidak dipakai untuk orang pribadi.")
        if len(orang) > 1:
            log("[?] Ada beberapa orang bernama mirip. Ulangi dengan --qid:")
            for k, v in orang.items():
                ds = v.get("descriptions", {})
                log(f"    {k}  {label(orang, k)}: "
                    f"{(ds.get('id') or ds.get('en') or {}).get('value', '-')}")
            sys.exit(2)
        return Entitas(next(iter(orang.values())))
    d = ambil_entitas([qid])
    if qid not in d:
        sys.exit(f"[x] {qid} tidak ada di Wikidata.")
    return Entitas(d[qid])


def umur(e):
    lahir = e.nilai("P569")
    m = re.match(r"\+(\d{4})-(\d\d)-(\d\d)", lahir[0].get("time", "")) if lahir else None
    if not m:
        return None
    t = datetime.date.today()
    th, bl, hr = (int(x) for x in m.groups())
    return t.year - th - ((t.month, t.day) < (bl or 1, hr or 1))


def gerbang(e):
    if "Q5" not in e.qid("P31"):
        sys.exit("[x] Entri ini bukan manusia.")
    if not punya_artikel(e):
        sys.exit("[x] Tidak punya artikel Wikipedia, jadi tidak dianggap tokoh publik.")
    if not (e.nilai("P39") or e.nilai("P106")):
        sys.exit("[x] Tidak ada jabatan/pekerjaan publik yang tercatat.")
    u = umur(e)
    if u is not None and u < 18:
        sys.exit("[x] Orang ini di bawah 18 tahun. Dihentikan.")


# ───────────── isi laporan ─────────────

def susun_data(e):
    sumber = f"https://www.wikidata.org/wiki/{e.id}"
    perlu = []
    for p in ("P19", "P21", "P27", "P106", "P39", "P69", "P102", "P140", "P166",
              "P22", "P25", "P26"):
        perlu += e.qid(p)
    for p in ("P39", "P69"):
        for c in e.pernyataan(p):
            for k in ("P512", "P812", "P642", "P768"):
                v = kualifikasi(c, k)
                if isinstance(v, dict) and "id" in v:
                    perlu.append(v["id"])
    lb = ambil_entitas(perlu, "labels|sitelinks")

    def gabung(p):
        if p == "P102":  # partai: hanya keanggotaan yang belum berakhir
            q_aktif = [c["mainsnak"]["datavalue"]["value"]["id"] for c in e.pernyataan(p)
                       if "datavalue" in c["mainsnak"] and not kualifikasi(c, "P582")]
            return ", ".join(dict.fromkeys(x for q in q_aktif if (x := label(lb, q))))
        return ", ".join(dict.fromkeys(x for q in e.qid(p) if (x := label(lb, q))))

    def berujukan(p):
        return any(c.get("references") for c in e.pernyataan(p))

    def keluarga(p):  # hanya bila orangnya sendiri punya artikel Wikipedia
        return ", ".join(x for q in e.qid(p) if (x := label(lb, q)) and any(
            s.endswith("wiki") and s != "commonswiki"
            for s in lb.get(q, {}).get("sitelinks", {})))

    nama = (e.label.get("id") or e.label.get("en") or {}).get("value", e.id)
    lahir, wafat = e.nilai("P569"), e.nilai("P570")
    jk = {"Q6581097": "Laki-laki", "Q6581072": "Perempuan"}
    pribadi = {
        "Nama Lengkap": nama,
        "Tempat Lahir": gabung("P19"),
        "Tanggal Lahir": tanggal(lahir[0]) if lahir else "",
        "Tanggal Wafat": tanggal(wafat[0]) if wafat else "",
        "Jenis Kelamin": next((jk[q] for q in e.qid("P21") if q in jk), gabung("P21")),
        "Agama": gabung("P140") if berujukan("P140") else "",
        "Kewarganegaraan": gabung("P27"),
        "Pekerjaan": gabung("P106"),
        "Partai": gabung("P102"),
        "Ayah (tokoh publik)": keluarga("P22"),
        "Ibu (tokoh publik)": keluarga("P25"),
        "Pasangan (tokoh publik)": keluarga("P26"),
        "Situs Resmi": next(iter(e.nilai("P856")), ""),
    }

    def label_kual(c, k):
        v = kualifikasi(c, k)
        if isinstance(v, dict):
            return label(lb, v.get("id", "")) or v.get("text", "")
        return v or ""

    def daftar(p, tambahan):
        hasil = []
        for c in e.pernyataan(p):
            v = c["mainsnak"].get("datavalue", {}).get("value") or {}
            # nilai "tidak diketahui" sering menyimpan nama aslinya di kualifikasi
            teks = label(lb, v.get("id", "")) or label_kual(c, "P1810") \
                or label_kual(c, "P1932") or label_kual(c, "P5168")
            if not teks:
                continue
            ket = [x for k in tambahan if (x := label_kual(c, k))]
            hasil.append({"teks": teks + (f" ({', '.join(ket)})" if ket else ""),
                          "periode": periode(c), "sumber": sumber})
        hasil.sort(key=lambda x: re.sub(r"\D", "", x["periode"])[:4] or "9999")
        return hasil

    akun = [{"platform": n, "nama": v, "url": u.format(v)}
            for p, (n, u) in AKUN.items() for v in e.nilai(p) if isinstance(v, str)]
    return {
        "mode": "tokoh-publik",
        "nama": nama,
        "qid": e.id,
        "deskripsi": (e.deskripsi.get("id") or e.deskripsi.get("en") or {}).get("value", ""),
        "dibuat": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "data_pribadi": {k: v for k, v in pribadi.items() if v},
        "pendidikan": daftar("P69", ("P512", "P812")),
        "karier": daftar("P39", ("P642", "P768")),
        "penghargaan": [{"teks": label(lb, q), "periode": "", "sumber": sumber}
                        for q in e.qid("P166") if label(lb, q)],
        "akun_resmi": akun,
        "ringkasan": [], "berita": [], "berita_ditolak": [], "foto": [],
        "sumber": [{"nama": "Wikidata (CC0)", "url": sumber}],
    }


def wikipedia(e, data):
    for bhs in ("id", "en"):
        s = e.situs.get(bhs + "wiki")
        if s:
            break
    else:
        return
    d = ambil_json(f"https://{bhs}.wikipedia.org/w/api.php", {
        "action": "query", "prop": "extracts|info", "inprop": "url", "explaintext": 1,
        "exsectionformat": "wiki", "titles": s["title"], "redirects": 1, "format": "json"})
    hal = next(iter(d["query"]["pages"].values()))
    url = hal.get("fullurl", "")
    data["sumber"].append({"nama": f"Wikipedia {bhs} (CC BY-SA 4.0)", "url": url})
    potong = re.split(r"^(==+) *(.+?) *\1 *$", hal.get("extract", ""), flags=re.M)
    data["ringkasan"].append({"judul": "Tentang", "teks": potong[0].strip()[:3000],
                              "sumber": url})
    ikut = False
    for i in range(1, len(potong), 3):
        tingkat, judul, isi = len(potong[i]), potong[i + 1], potong[i + 2].strip()
        if tingkat == 2:
            ikut = bool(BAGIAN_WIKI.search(judul))
        if BAGIAN_TOLAK.search(judul) or not isi or not (ikut or BAGIAN_WIKI.search(judul)):
            continue
        data["ringkasan"].append({"judul": judul, "teks": isi[:2500], "sumber": url})


def berita(nama, data, maks, file_tautan):
    calon = baca_daftar(file_tautan) if file_tautan else []
    if len(calon) < maks:
        try:
            d = ambil_json(GDELT, {"query": f'"{nama}"',
                                   "mode": "artlist", "format": "json",
                                   "maxrecords": 75, "timespan": "3m",
                                   "sort": "datedesc"})
            art = d.get("articles", [])
            if not art:
                log("[!] GDELT tidak menemukan berita. Cari lewat web_search lalu "
                    "beri --tautan.")
            # dahulukan yang menyebut nama di judul, lalu berita berbahasa Indonesia
            art.sort(key=lambda a: (nama.lower() not in a["title"].lower(),
                                    a.get("language") != "Indonesian"))
            calon += [(a["url"], "") for a in art]
        except Exception as ex:
            log(f"[!] Pencarian berita GDELT gagal ({type(ex).__name__}). "
                "Cari lewat web_search lalu beri --tautan.")
    lihat, judul_ada, gagal = set(), set(), 0
    for url, judul in calon:
        if len(data["berita"]) >= maks or gagal >= maks * 2:
            break
        if url in lihat:
            continue
        lihat.add(url)
        h = periksa(url, nama, judul)
        kunci = h["judul"].lower()
        if h["lolos"] and kunci not in judul_ada:
            judul_ada.add(kunci)
            data["berita"].append(h)
        elif not h["lolos"]:
            gagal += 1
            data["berita_ditolak"].append({k: h[k] for k in ("url", "judul", "alasan")})
        log(f"[{'OK' if h['lolos'] else 'X '}] {h['alasan'][:60]:60} {url[:90]}")
    data["berita"].sort(key=lambda h: h["tanggal"], reverse=True)


def foto(e, data, folder, maks):
    """Foto berlisensi bebas dari Commons. Koordinat foto sengaja tidak disimpan."""
    dasar = {"action": "query", "prop": "imageinfo", "iiprop": "url|mime|extmetadata",
             "iiurlwidth": 1280, "format": "json",
             "iiextmetadatafilter": "ImageDescription|DateTimeOriginal|Artist|LicenseShortName"}
    hal = []
    if utama := e.nilai("P18"):
        d = ambil_json(COMMONS, dasar | {"titles": "File:" + utama[0]})
        hal += d.get("query", {}).get("pages", {}).values()
    if kat := e.nilai("P373"):
        d = ambil_json(COMMONS, dasar | {
            "generator": "categorymembers", "gcmtitle": "Category:" + kat[0],
            "gcmtype": "file", "gcmlimit": min(maks * 2, 50)})
        hal += d.get("query", {}).get("pages", {}).values()
    lihat = set()
    for h in hal:
        if len(data["foto"]) >= maks:
            break
        info = (h.get("imageinfo") or [{}])[0]
        if h.get("title") in lihat or info.get("mime") not in ("image/jpeg", "image/png"):
            continue
        lihat.add(h["title"])
        m = info.get("extmetadata", {})

        def isi(k):
            return re.sub(r"\s+", " ", sup(m.get(k, {}).get("value", "").encode())
                          .get_text(" ")).strip()
        try:
            f = unduh_gambar(info.get("thumburl") or info["url"], folder / "foto",
                             f"{len(data['foto']) + 1:02d}")
        except Exception as ex:
            log(f"[!] foto gagal: {h['title']} ({type(ex).__name__})")
            continue
        if f:
            data["foto"].append({
                "file": f"foto/{f}", "keterangan": isi("ImageDescription")[:300],
                "tanggal": isi("DateTimeOriginal")[:40], "pembuat": isi("Artist")[:120],
                "lisensi": isi("LicenseShortName"), "sumber": info.get("descriptionurl", "")})
        time.sleep(0.5)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("nama")
    ap.add_argument("--qid", help="ID Wikidata, bila namanya sama dengan orang lain")
    ap.add_argument("--out", default="osint")
    ap.add_argument("--tautan", help="file tautan berita untuk diperiksa")
    ap.add_argument("--maks-berita", type=int, default=10)
    ap.add_argument("--maks-foto", type=int, default=20)
    a = ap.parse_args()

    e = pilih_tokoh(a.nama, a.qid)
    gerbang(e)
    data = susun_data(e)
    log(f"[+] {data['nama']} ({e.id}): {data['deskripsi']}")
    folder = folder_hasil(a.out, data["nama"])
    for langkah, f in (("Wikipedia", lambda: wikipedia(e, data)),
                       ("foto", lambda: foto(e, data, folder, a.maks_foto)),
                       ("berita", lambda: berita(data["nama"], data, a.maks_berita, a.tautan))):
        try:
            f()
        except Exception as ex:
            log(f"[!] Langkah {langkah} gagal: {type(ex).__name__}: {str(ex)[:120]}")
    tulis_json(folder / "tokoh.json", data)
    print(f"[+] {folder / 'tokoh.json'}: {len(data['berita'])} berita lolos, "
          f"{len(data['berita_ditolak'])} ditolak, {len(data['foto'])} foto")


if __name__ == "__main__":
    main()
