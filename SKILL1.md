## 4. Integrasi CLI / script plugin

### 4.1 Skrip `scripts/geolocate.py`

Skrip bantu untuk mengekstrak EXIF terlebih dahulu, lalu memanggil
tool AI via API (jika tersedia), dan menormalkan hasil ke skema plugin.

```python
#!/usr/bin/env python3
"""
geolocate.py — Analisis lokasi dari foto.

Step 0: extract EXIF (exiftool)
Step 1: call AI provider (picarta / geospy / geointel / apify)
Step 2: normalize → {candidates:[{lat,lon,confidence,google_maps_url,...}]}
Step 3: emit JSON for merge_report.py
"""
import json, subprocess, argparse, sys, os, pathlib, requests

def extract_exif(path):
    try:
        r = subprocess.run(
            ["exiftool", "-json", "-GPSLatitude", "-GPSLongitude",
             "-GPSPosition", "-DateTimeOriginal", "-Model", "-Make",
             "-LensModel", "-Software", path],
            capture_output=True, text=True, timeout=30,
        )
        data = json.loads(r.stdout or "[]")
        return data[0] if data else {}
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"[!] exiftool gagal: {e}", file=sys.stderr)
        return {}

def picarta_predict(path, api_key=None):
    api_key = api_key or os.getenv("PICARTA_API_KEY")
    if not api_key:
        return {"error": "PICARTA_API_KEY belum diset"}
    with open(path, "rb") as f:
        r = requests.post(
            "https://picarta.ai/api/v1/geo",
            headers={"Authorization": f"Bearer {api_key}"},
            files={"image": f}, timeout=60,
        )
    if r.status_code != 200:
        return {"error": f"HTTP {r.status_code}: {r.text[:200]}"}
    d = r.json()
    return {
        "provider": "picarta",
        "lat": d.get("latitude"), "lon": d.get("longitude"),
        "city": d.get("city"), "country": d.get("country"),
        "confidence": d.get("confidence"),
        "google_maps_url":
            f"https://www.google.com/maps?q={d.get('latitude')},{d.get('longitude')}",
        "raw": d,
    }

def apify_photo_location(path, token=None):
    token = token or os.getenv("APIFY_TOKEN")
    if not token:
        return {"error": "APIFY_TOKEN belum diset"}
    # Upload image as base64 ke actor (contoh endpoint generik)
    import base64
    b64 = base64.b64encode(pathlib.Path(path).read_bytes()).decode()
    r = requests.post(
        "https://api.apify.com/v2/acts/photo-location-finder/run-sync-get-dataset-items",
        params={"token": token},
        json={"imageBase64": b64}, timeout=120,
    )
    if r.status_code != 200:
        return {"error": f"HTTP {r.status_code}: {r.text[:200]}"}
    items = r.json()
    if not items:
        return {"error": "no items returned"}
    it = items[0]
    return {
        "provider": "apify_photo_location_finder",
        "lat": it.get("latitude"), "lon": it.get("longitude"),
        "location_name": it.get("locationName"),
        "confidence": it.get("confidence"),
        "landmarks": it.get("landmarks", []),
        "google_maps_url": it.get("googleMapsUrl"),
        "raw": it,
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--provider", choices=["picarta", "apify", "none"],
                    default="none")
    ap.add_argument("-o", "--out", default="out_geo.json")
    args = ap.parse_args()

    report = {
        "image": args.image,
        "exif": extract_exif(args.image),
        "candidates": [],
    }

    if args.provider == "picarta":
        report["candidates"].append(picarta_predict(args.image))
    elif args.provider == "apify":
        report["candidates"].append(apify_photo_location(args.image))

    pathlib.Path(args.out).write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"[✓] {args.out}")

    if report["exif"].get("GPSPosition"):
        print(f"[★] EXIF GPS sudah ada: {report['exif']['GPSPosition']}")
        print("    → verifikasi langsung di Google Maps (lebih akurat dari AI)")

if __name__ == "__main__":
    main()

```

# 4.2 Penggunaan
bash
# Step 0 saja (gratis, akurat jika ada GPS)
python scripts/geolocate.py photo.jpg --provider none -o out_geo.json

# Dengan Picarta (butuh API key berbayar)
export PICARTA_API_KEY="xxxx"
python scripts/geolocate.py photo.jpg --provider picarta -o out_geo.json

# Dengan Apify Photo Location Finder
export APIFY_TOKEN="xxxx"
python scripts/geolocate.py photo.jpg --provider apify -o out_geo.json
4.3 Batch video → frame → geolocate
bash
#!/usr/bin/env bash
# video_geolocate.sh — extract frames + loop geolocate.py
set -euo pipefail
VIDEO="${1:?usage: video_geolocate.sh <video.mp4>}"
OUT="geo_${VIDEO%.*}"; mkdir -p "$OUT"

# 1. Ekstrak 1 frame tiap 5 detik
ffmpeg -i "$VIDEO" -vf "fps=1/5" -q:v 2 "$OUT/frame_%04d.jpg"

# 2. Loop
for f in "$OUT"/frame_*.jpg; do
  python scripts/geolocate.py "$f" --provider picarta \
    -o "${f%.jpg}.geo.json"
done

# 3. Gabungkan
python scripts/merge_report.py \
  --inputs "${OUT}/frame_*.geo.json" \
  --out "REPORT_${VIDEO%.*}.md"
4.4 Integrasi ke merge_report.py
geolocate.py menghasilkan skema yang kompatibel dengan merge_report.py
(kunci candidates[].lat/lon/confidence/google_maps_url). Field ini akan
otomatis muncul di tabel "📍 Geolokasi" pada REPORT_<target>.md.

Tambahkan blok berikut di scripts/merge_report.py (setelah fungsi render):

python
def render_geo(docs):
    rows = []
    for _, d in docs:
        for c in d.get("candidates", []):
            rows.append(
                f"| {c.get('provider','-')} | "
                f"{c.get('lat','?')}, {c.get('lon','?')} | "
                f"{c.get('confidence','-')} | "
                f"[Maps]({c.get('google_maps_url','-')}) |"
            )
    if not rows:
        return ""
    return "\n## 📍 Kandidat Geolokasi (AI)\n\n"
    "| Provider | Lat, Lon | Confidence | Google Maps |\n"
    "|----------|----------|------------|-------------|\n" + "\n".join(rows)
5. Workflow end-to-end
5.1 Flow utama (7 langkah)
#	Langkah	Tools	Output
0	Cek EXIF metadata	exiftool	GPS (jika ada → selesai)
1	Ekstrak petunjuk visual manual	mata + zoom	daftar clue (rambu, arsitektur, vegetasi, bahasa)
2	AI prediction	Picarta / GeoSpy / GeoSeer	top-k koordinat + confidence
3	Generate Google Maps URL	manual atau via skrip	google.com/maps?q=lat,lon
4	Buka Street View	Google Maps → Pegman	citra jalanan
5	Bandingkan visual 1:1	mata + screenshot	cocok / tidak cocok
6	Time Machine check	Google Earth historical imagery	kondisi masa lalu
7	Report + confidence	merge_report.py	REPORT_*.md
5.2 Contoh konkret — foto tanpa EXIF
bash
# 1. Cek metadata
exiftool photo.jpg | grep -Ei "gps|date|model|lens"
# → tidak ada GPS. Ada "Model: Canon EOS 90D", "Date: 2023-08-14"

# 2. Analisis visual manual
#   - Rambu jalan: "Jl. Malioboro" → Yogyakarta
#   - Vegetasi: pohon tanjung
#   - Arsitektur: kolonial Belanda + gapura Jawa
#   Hipotesis: Yogyakarta, area Malioboro / Kraton

# 3. AI prediction (Picarta)
python scripts/geolocate.py photo.jpg --provider picarta -o out_geo.json
# → lat=-7.7956, lon=110.3695, city=Yogyakarta, confidence=0.82
# → google_maps_url=https://www.google.com/maps?q=-7.7956,110.3695

# 4. Buka URL → Street View
#   - Cocokkan: bentuk gapura, warna paving, posisi PKL
#   - Time Machine (Google Earth): cek foto 2023 vs foto target

# 5. Report
python scripts/merge_report.py \
  --inputs out_geo.json \
  --out REPORT_photo_20260814.md
5.3 Decision tree — kapan AI vs manual
text
EXIF GPS ada? ── ya ──► verifikasi Street View → DONE (confidence: High)
       │
       tidak
       ▼
Petunjuk visual jelas? (rambu, landmark ikonik, bahasa)
       │
       ya ──► manual search di Google Maps dulu
       │       (AI bisa konfirmasi / second opinion)
       │
       tidak ──► AI prediction → verifikasi visual
                 │
                 ├─ confidence > 0.7 ──► Street View cross-check
                 ├─ confidence 0.4-0.7 ──► multi-tool consensus
                 └─ confidence < 0.4 ──► jangan report, cari clue lain 
