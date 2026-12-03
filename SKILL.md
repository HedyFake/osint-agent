---
name: osint-agent
description: Audit jejak digital diri sendiri (atau subjek yang memberi izin tertulis) — cek username di banyak situs, cari nama/email/nomor HP/alamat di Google, deteksi halaman yang membuka data pribadi, cek kebocoran email, lalu beri langkah penghapusan.
version: 1.0.0
author: xhedy_fake
license: MIT
target_os: [linux, debian, ubuntu, macos]
---

# OSINT Agent Skill


- "cek data yang bocor di internet"

- "nomor HP / alamat saya muncul di mana saja"

# BACA SEMUA FILE UNTUK MENJALANKAN LANGKAH LANGKAH SKILL


## Workflow

```
[1] Isi subject.json → [2] Jalankan audit → [3] Baca semua file → [4] cari kebocoran → [5] Ulangi berkala
```

### 1. Siapkan data subjek

```bash
cp osint-agent/templates/subject.example.json subject.json
```
# tools
pipx install theHarvester || pip install theHarvester
spiderfoot
bash
pipx install spiderfoot
# CLI:  spiderfoot -l 127.0.0.1:5001
# Scan: spiderfoot -s example.com -o tab -q
sherlock & maigret
bash 
```
pipx install sherlock-project
pipx install maigret
holehe & ghunt
bash
pipx install holehe
pipx install ghunt
# init GHunt: ghunt login  (butuh cookies akun sendiri)
getcontact-ext
bash
git clone https://github.com/xenonyt3/getcontact-ext.git
cd getcontact-ext && pip install -r requirements.txt
python gtc_ui.py
```text
### 2. Jalankan

```bash
pip install requests beautifulsoup4
pipx install sherlock-project        # opsional, untuk cek username

export GOOGLE_API_KEY=...  GOOGLE_CX=...   # opsional; tanpa ini → tautan manual
export HIBP_API_KEY=...                    # opsional; cek kebocoran email

python3 -I osint-agent/scripts/footprint_audit.py \
    --config subject.json --i-am-the-subject --pages 3 --out audit_out
```

`--pages` = jumlah halaman hasil per kueri (maks 10, batas Custom Search API).
Kueri yang dijalankan: nama (+kota), nama di facebook/instagram/linkedin,
nama `filetype:pdf`, tiap email, tiap nomor HP (format 08…, +62…, 08xx-xxxx-xxxx),
tiap alamat, tiap username.Tempat, Tanggal Lahir:
  • Jenis Kelamin:  • Agama • Status Perkawinan • Kewarganegaraan:• Tinggi / Berat Badan Golongan Darah Alamat KTP • Alamat Domisili
  • Nomor • Email 
  B. Riwayat Pendidikan
  C. Pengalaman Kerja
  D. Pengalaman Organisasi
  E. Kemampuan (Skills)
  F. Prestasi


### 3. Baca hasil
semua selengkapnya

Saat merangkum ke pengguna: berikan susunan yang rapi,berikan juga foto foto yang di unduh dari sosial media


Trigger ketika user meminta:
- "cari username X di banyak platform"
- "cek email ini terdaftar di mana"
- "OSINT nama <X> / nomor <Y> / domain <Z>"
- "recon target <username|email|domain>"
- berikan deskripsi atau berita text mengenai x di platform yang ada
- jika ada gambar dari si x tolong unduh dan tampilkan dalam terminal kitty  ```contoh: https://www.google.com/search?sa=X&sca_esv=ccb58f222acbbe89&sxsrf=AKL5yDi19o8aG4P5ynJMNr-S1zC2hvuGtg:1796182756239&udm=2&fbs=ACAhTvw6mP8FTfVB4ojdPHcdX-lJffkxlSUzCFc904ZIfc_sqEPXKwSSgeNjarM5fZ-fPp8Yw4lHlgo9KyGwe-5k9w5OcZjSoeW5xq6_TeIObLk9O4ERtSnA6-vc7ArLDtEnuqkB6BjVeWm1kJvBzNcj5JtFJILg0qccOG1HVwZ2cLjkf7qGpWY-Ynz1XIuzcHXFHanxLCIpfu9xNyhHWH2IAntznM4vHQ&q={X}&ved=2ahUKEwioi4yZ5rOYAxVIzzgGHe9XEzgQtKgLegQIFhAB&biw=1344&bih=596&dpr=1 ``` parameter{x} sebagai terget
- ambil data dari facebook mulai dari tanggal postingan bio data secara lengkap```https://www.google.com/search?q=facebook+hedy+fake&oq=facebook+{x}&gs_lcrp=EgZjaHJvbWUyBggAEEUYOTIHCAEQIRigAdIBCDU4NjJqMGo0qAIAsAIB&sourceid=chrome&source=chrome.ob&ie=UTF-8 ``` parameter{x} sebagai terget
- ambil data dari instagram secara lengkap nama postingan dan lain lain ```https://www.google.com/search?q=instagram+{x}&oq=facebook+{x}&gs_lcrp=EgZjaHJvbWUyBggAEEUYOTIHCAEQIRigAdIBCDU4NjJqMGo0qAIAsAIB&sourceid=chrome&source=chrome.ob&ie=UTF-8 ``` parameter{x} sebagai terget
- ambil scribd data unduh filnya dan bancakan secara lengkap tentang user ```https://www.google.com/search?q=scripd+m+hedy+wibianto&sca_esv=ccb58f222acbbe89&sxsrf=AKL5yDhf0QnDPHo6pLzDd1xtTmVVuaTUOQ%3A1796184393603&ei=SZkPa7iiJI2Ug8UP8-2xqQE&uact=5&oq=scripd+{x}&gs_lp=Egxnd3Mtd2l6LXNlcnAiFnNjcmlwZCBtIGhlZHkgd2liaWFudG8yBxAhGAoYoAEyBxAhGAoYoAFIvlFQAFj9TnAAeACQAQCYAYgCoAGAGKoBBjYuMTEuNbgBA8gBAPgBAZgCF6AC_SvCAgQQIxgnwgILEAAYgAQYsQMYgwHCAggQABiABBixA8ICERAuGIAEGLEDGIMBGMcBGNEDwgIFEAAYgATCAgoQABiABBiKBRhDwgINEAAYgAQYigUYQxixA8ICCBAAGIAEGMsBwgIVEC4YgAQYChgLGLEDGIMBGMcBGNEDwgIJEAAYgAQYChgLwgIMEAAYgAQYChgLGLEDwgIQEAAYgAQYigUYChixAxiDAcICJBAuGIAEGAoYCxixAxiDARjHARjRAxiXBRjcBBjeBBjgBNgBAcICDxAAGIAEGAoYCxixAxiDAcICDxAuGIAEGAoYCxjHARjRA8ICCRAAGIAEGA0YE8ICCBAAGB4YDRgTwgIGEAAYHhgNwgIIEAAYBRgeGA3CAggQABgIGB4YDcICChAAGAgYHhgNGArCAgUQABjvBcICCBAAGIAEGKIEmAMAugYGCAEQARgUkgcKMC4xNy41LjctMaAH4oUBsgcGMC4xNy41uAeaHcIHCDItMi4xMi45yAeqA4AIAQ&sclient=gws-wiz-serp```   parameter{x} sebagai target      persing semua menggunakan BeautifulSoup4 ambil data diri secara lengkap dan unduh file bila ada data target 
## Workflow Utama
[1] Scope & Auth → [2] Wide Recon → [3] Deep Recon → [4] Correlate → [5] Report

### Step 1 — Wide Recon (domain/email)
Jalankan **theHarvester** + **spiderfoot** untuk pemetaan luas:
```bash
theHarvester -d {domain} -b google,bing,duckduckgo,crtsh -l 500 -f harvest_{domain}
spiderfoot -s {domain} -o tab -q
```
### Step 2 — Username Enumeration
```bash
sherlock {username} --output sherlock_{username}.txt
maigret {username} --html --pdf -J out_{username}.json
```

Gunakan scripts/profile_scraper.py untuk ambil bio dari platform yang ada di references/PLATFORMS.md.

### Step 3 — Email Investigation
bash
holehe {email}              # cek registrasi di situs mana
ghunt email {email}         # Google account footprint
Catatan: GHunt butuh cookie Google yang valid dan hanya untuk akun yang Anda punya akses.

### Step 4 — Phone Investigation
``` bash
python gtc_ui.py            # getcontact-ext (UI)
```

### Step 5 — Correlation & Report
Gabungkan hasil ke JSON lalu render ke template biodata:

``` bash
python scripts/merge_report.py --inputs out_*.json --template templates/biodata_template.txt --out REPORT.md
```
Step 6 — Image Handling (opsional)
bash
bash scripts/image_fetch.sh {profile_image_url}
# menampilkan: kitty +kitten icat cache/{hash}.jpg

# 🛰️ AI Geolocation — Tools, Workflow & Google Maps Verification

> Sub-modul dari skill `osint-recon` untuk menebak lokasi dari foto
> menggunakan AI, lalu **memverifikasi** hasilnya di Google Maps /
> Google Earth / Street View.
>
> **Kategori:** Images / Geolocation / Metadata / Verification
> **Risiko legal:** Sedang (lihat §7) · **Akurasi:** Variabel (lihat §6)

---

## 📑 Daftar Isi

1. [Kapan modul ini dipakai](#1-kapan-modul-ini-dipakai)
2. [Peta tool AI geolokasi](#2-peta-tool-ai-geolokasi)
3. [Tabel perbandingan fitur](#3-tabel-perbandingan-fitur)
4. [Integrasi CLI / script plugin](#4-integrasi-cli--script-plugin)
5. [Workflow end-to-end](#5-workflow-end-to-end)
6. [Akurasi & benchmark](#6-akurasi--benchmark)
7. [Catatan legal & etika](#7-catatan-legal--etika)
8. [Cheat sheet Google Maps / Earth](#8-cheat-sheet-google-maps--earth)

---

## 1. Kapan modul ini dipakai

Aktif ketika user meminta:

- "cari lokasi foto ini"
- "di mana foto ini diambil?"
- "geolocate image / gambar / video frame"
- "cocokkan foto dengan Google Maps"
- "AI bisa nebak lokasi foto?"

**Prasyarat:** foto sudah punya dugaan awal (dari caption, konteks, atau
petunjuk visual). AI **bukan pengganti verifikasi manual**.

---

## 2. Peta tool AI geolokasi

### 2.1 Diagram alur tool
┌─────────────────────────────┐
│ INPUT: foto / frame video │
└──────────────┬──────────────┘
│
┌──────────────▼──────────────┐
│ STEP 0 — Cek EXIF metadata │
│ exiftool -GPS* -time │
└──────────────┬──────────────┘
│ GPS ada? → selesai (akurat 100%)
│ GPS hilang / stripp ed
┌──────────────▼──────────────┐
│ STEP 1 — AI Prediction Layer│
└──────────────┬──────────────┘
│
┌───────────────┬───────────┼───────────┬───────────────┐
▼ ▼ ▼ ▼ ▼
┌─────────┐ ┌──────────┐ ┌─────────┐ ┌─────────┐ ┌──────────┐
│ Picarta │ │ GeoSpy │ │GeoSeer │ │GeoIntel│ │ Photo │
│ (web) │ │ (web) │ │(web) │ │(OSS) │ │ Location │
└────┬────┘ └────┬─────┘ └────┬────┘ └────┬────┘ │ (Apify) │
│ │ │ │ └────┬─────┘
└──────────────┴────────────┴───────────┴─────────────┘
│
┌──────────────▼──────────────┐
│ STEP 2 — Kandidat lokasi │
│ + confidence + googleMapsUrl│
└──────────────┬──────────────┘
│
┌──────────────▼──────────────┐
│ STEP 3 — VERIFIKASI MANUAL │
│ Google Maps / Earth / SV │
│ (bandingkan visual) │
└──────────────┬──────────────┘
│
┌──────────────▼──────────────┐
│ STEP 4 — Report + confidence │
│ merge_report.py → REPORT.md │
└─────────────────────────────┘

text

### 2.2 Katalog tool per tipe

#### 🟢 Web-based (tanpa instalasi)

| Tool | URL | Input | Output | Free tier | Best for |
|------|-----|-------|--------|-----------|----------|
| **Picarta** | https://picarta.ai/ | JPG/PNG | GPS + kota + negara + confidence + peta | 1 pencarian | Street-level photo, tanpa EXIF |
| **GeoSpy** | https://geospy.ai/ | JPG | Area geografis + analisis visual | License $39 lifetime | Second opinion terstruktur |
| **GeoSeer** | https://geoseer.ai/ | JPG | 8 kandidat + koordinat + reasoning + link GMaps | Mulai $19/bln | Kasus kompleks multi-agent |
| **Photo Location Finder** | https://apify.com/ (cari "photo-location-finder") | Batch 10 gambar | Nama lokasi, koordinat, confidence, landmark, `googleMapsUrl` | Pay-per-run | Batch processing via API |

#### 🔵 Open-source / self-host

| Tool | Install | Model | Output | Butuh API key? |
|------|---------|-------|--------|----------------|
| **GeoIntel** | `git clone <repo>` + `pip install -r requirements.txt` | Google Gemini (vision) | Koordinat + link GMaps | ✅ Gemini API |
| **GeoFinder (Chrome Ext)** | Chrome Web Store | Gemini vision | Link GMaps per image | ✅ Gemini API key |
| **GeoSpy-Docker** (varian komunitas) | `docker pull` dari registry komunitas | Model lokal / GeoCLIP | Lat/lon + top-K | ❌ |
| **GeoCLIP** | `pip install geoclip` | Contrastive learning (paper 2023) | Top-K GPS + confidence | ❌ |
| **Img2Loc (Microsoft)** | GitHub | Dense captioning + retrieval | Kandidat lokasi + penalaran | ❌ |

#### 🟡 Video / batch

| Tool | Tipe | Catatan |
|------|------|---------|
| **InVID / WeVerify** | Browser ext | Extract keyframe → cari manual di tool di atas |
| **FFmpeg + Picarta loop** | Script | Ekstrak frame tiap 5 detik → batch ke Picarta/Photo Location Finder |
| **Apify "Photo Location Finder"** | API | Handle 10 gambar sekaligus, output JSON siap merge |

---

## 3. Tabel perbandingan fitur

| Fitur | Picarta | GeoSpy | GeoSeer | GeoIntel (OSS) | Photo Location Finder |
|-------|---------|--------|---------|----------------|------------------------|
| **Harga** | Free (1x) / paid | $39 lifetime | $19+/bln | Gratis (bayar Gemini) | Pay-per-run |
| **Confidence score** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Link Google Maps** | ✅ (peta) | ❌ (butuh copy coord) | ✅ | ✅ langsung | ✅ (`googleMapsUrl`) |
| **Reasoning visual** | Terbatas | ✅ | ✅ detail | ✅ | ✅ |
| **Batch / API** | 💰 API | ❌ | ✅ | ✅ | ✅ |
| **Self-host** | ❌ | ❌ | ❌ | ✅ | ❌ |
| **Offline** | ❌ | ❌ | ❌ | ❌ | ❌ |
| **Bahasa output** | Multi | EN | EN | Configurable | EN |
| **Khusus face landmark** | ❌ | ❌ | ❌ | ❌ | ❌ |
| **Kombinasi dengan reverse image** | Manual | Manual | ✅ built-in | Manual | Manual |

---

Baca [`SKILL1.md`](SKILL1.md) sebelum memakai.
