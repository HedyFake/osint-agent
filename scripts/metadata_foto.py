#!/usr/bin/env python3
"""
Baca metadata foto MILIK ANDA dan jelaskan dalam bahasa Indonesia: lokasi GPS,
waktu, kamera/HP, dan aplikasi. Bisa juga membuat salinan tanpa metadata.

  python3 metadata_foto.py FOLDER_FOTO --nama "Nama Anda"
  python3 metadata_foto.py foto.jpg --bersihkan foto_bersih/

Memakai ExifTool bila terpasang (paling lengkap), kalau tidak memakai Pillow.
Media sosial biasanya sudah menghapus metadata, jadi pakai foto asli dari HP.

Hasil: osint/<nama>/metadata.json
"""
import argparse
import json
import pathlib
import re
import shutil
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _umum import folder_hasil, log, tulis_json  # noqa: E402

FORMAT = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".heic", ".heif"}
ARTI = {
    "Make": "Merek perangkat", "Model": "Model perangkat", "LensModel": "Lensa",
    "Software": "Aplikasi / versi sistem", "DateTimeOriginal": "Waktu foto diambil",
    "CreateDate": "Waktu file dibuat", "ModifyDate": "Waktu terakhir diubah",
    "DateTime": "Waktu terakhir diubah", "OffsetTimeOriginal": "Zona waktu",
    "ExposureTime": "Lama pencahayaan (detik)", "FNumber": "Bukaan lensa (f)",
    "ISO": "Kepekaan sensor (ISO)", "ISOSpeedRatings": "Kepekaan sensor (ISO)",
    "PhotographicSensitivity": "Kepekaan sensor (ISO)",
    "FocalLength": "Panjang fokus (mm)",
    "FocalLengthIn35mmFormat": "Panjang fokus setara 35 mm",
    "FocalLengthIn35mmFilm": "Panjang fokus setara 35 mm", "Flash": "Lampu kilat",
    "Orientation": "Arah putaran foto", "ImageWidth": "Lebar (piksel)",
    "ImageHeight": "Tinggi (piksel)", "GPSLatitude": "Garis lintang",
    "GPSLongitude": "Garis bujur", "GPSAltitude": "Ketinggian (meter)",
    "GPSImgDirection": "Arah kamera (derajat)", "GPSDateStamp": "Tanggal GPS",
    "GPSDateTime": "Waktu GPS (UTC)", "Artist": "Nama pembuat",
    "Copyright": "Hak cipta", "OwnerName": "Nama pemilik kamera",
    "CameraOwnerName": "Nama pemilik kamera", "SerialNumber": "Nomor seri kamera",
    "BodySerialNumber": "Nomor seri kamera", "LensSerialNumber": "Nomor seri lensa",
    "ImageDescription": "Keterangan", "UserComment": "Komentar",
}
IDENTITAS = ("Artist", "OwnerName", "CameraOwnerName", "SerialNumber",
             "BodySerialNumber", "LensSerialNumber")


def lewat_exiftool(f):
    r = subprocess.run(["exiftool", "-json", "-n", "-charset", "filename=utf8",
                        *[f"-{k}" for k in ARTI], "--", str(f)],
                       capture_output=True, text=True, timeout=60)
    d = json.loads(r.stdout or "[{}]")[0]
    d.pop("SourceFile", None)
    return d


def lewat_pillow(f):
    from PIL import ExifTags, Image
    with Image.open(f) as im:
        ex = im.getexif()
        d = {"ImageWidth": im.width, "ImageHeight": im.height}
        for ifd in (ex, ex.get_ifd(0x8769)):
            d |= {ExifTags.TAGS.get(k, str(k)): v for k, v in ifd.items()}
        g = {ExifTags.GPSTAGS.get(k, str(k)): v for k, v in ex.get_ifd(0x8825).items()}
    for k, neg in (("GPSLatitude", "S"), ("GPSLongitude", "W")):
        try:
            a, b, c = (float(x) for x in g[k])
            d[k] = round((a + b / 60 + c / 3600) * (-1 if g.get(k + "Ref") == neg else 1), 6)
        except (KeyError, TypeError, ValueError, ZeroDivisionError):
            pass
    for k in ("GPSAltitude", "GPSImgDirection", "GPSDateStamp"):
        if k in g:
            d[k] = g[k]
    return d


def baca(f):
    d = lewat_exiftool(f) if shutil.which("exiftool") else lewat_pillow(f)
    rinci = {}
    for k, v in d.items():
        if k not in ARTI or v in (None, ""):
            continue
        if isinstance(v, bytes):
            v = v.decode("utf-8", "replace")
        v = re.sub(r"[\x00-\x1f]+", " ", str(v)).strip()
        if v:
            rinci[ARTI[k]] = v[:300]
    lat, lon = d.get("GPSLatitude"), d.get("GPSLongitude")
    h = {"file": str(f), "rinci": rinci, "gps": None, "peta": "", "risiko": "RENDAH",
         "penjelasan": []}
    if isinstance(lat, (int, float)) and isinstance(lon, (int, float)) and (lat or lon):
        h["gps"] = [lat, lon]
        h["peta"] = f"https://www.google.com/maps/search/?api=1&query={lat},{lon}"
        h["risiko"] = "TINGGI"
        h["penjelasan"].append("Siapa pun yang menerima file ini bisa tahu lokasi "
                               "foto diambil. Bersihkan sebelum dibagikan.")
    if any(d.get(k) for k in IDENTITAS):
        h["risiko"] = "TINGGI" if h["gps"] else "SEDANG"
        h["penjelasan"].append("Ada nama pemilik atau nomor seri kamera.")
    if not rinci.keys() - {"Lebar (piksel)", "Tinggi (piksel)", "Arah putaran foto"}:
        h["penjelasan"].append("Tidak ada metadata. Wajar untuk foto dari media sosial.")
    return h


def bersihkan(f, tujuan):
    from PIL import Image, ImageOps
    tujuan.mkdir(parents=True, exist_ok=True)
    out = tujuan / f.name
    if out.resolve() == f.resolve():
        sys.exit("[x] Folder --bersihkan harus berbeda dari folder foto asli.")
    if shutil.which("exiftool"):
        if out.exists():
            out.unlink()
        subprocess.run(["exiftool", "-q", "-all=", "-tagsfromfile", "@", "-Orientation",
                        "-ICC_Profile", "-o", str(out), "--", str(f)], check=True, timeout=60)
    else:
        with Image.open(f) as im:
            fmt, icc = im.format, im.info.get("icc_profile")
            bersih = ImageOps.exif_transpose(im)
            salin = Image.new(bersih.mode, bersih.size)
            if bersih.mode == "P":
                salin.putpalette(bersih.getpalette())
            salin.paste(bersih)
            opsi = {"quality": 95} if fmt in ("JPEG", "WEBP") else {}
            salin.save(out, fmt, **opsi, **({"icc_profile": icc} if icc else {}))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("foto", nargs="+", help="file atau folder foto milik Anda")
    ap.add_argument("--nama", help="nama Anda, untuk menyimpan ke osint/<nama>/")
    ap.add_argument("--out", default="osint")
    ap.add_argument("--bersihkan", metavar="FOLDER", help="buat salinan tanpa metadata")
    a = ap.parse_args()
    file = []
    for p in map(pathlib.Path, a.foto):
        file += sorted(x for x in p.rglob("*") if x.suffix.lower() in FORMAT) \
            if p.is_dir() else [p]
    if not file:
        sys.exit("[x] Tidak ada foto yang ditemukan.")
    hasil = []
    for f in file:
        try:
            h = baca(f)
            if a.bersihkan:
                h["salinan_bersih"] = str(bersihkan(f, pathlib.Path(a.bersihkan)))
        except Exception as e:
            log(f"[!] {f}: {type(e).__name__}: {str(e)[:100]}")
            continue
        hasil.append(h)
        log(f"[{h['risiko']:6}] {f.name}: {h['peta'] or 'tanpa GPS'}")
    hasil.sort(key=lambda h: ("TINGGI", "SEDANG", "RENDAH").index(h["risiko"]))
    if a.nama:
        t = folder_hasil(a.out, a.nama) / "metadata.json"
        tulis_json(t, hasil)
        print(f"[+] {t}: {len(hasil)} foto, {sum(bool(h['gps']) for h in hasil)} berisi GPS")
    else:
        print(json.dumps(hasil, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
