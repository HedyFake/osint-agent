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
