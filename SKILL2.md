1. Akurasi & benchmark
1.1 Angka yang perlu diketahui
Sumber	Metrik	Angka
Benchmark 2026 (Picarta/GeoSpy komparatif)	Akurasi dalam radius 1 km	65,6 %
Benchmark yang sama	Akurasi video cross-platform	6,4 %
GeoCLIP paper (2023)	Recall@1 (top-1 city)	~ 40 %
Img2Loc (Microsoft, 2024)	City-level accuracy (subset)	~ 55 %
Picarta (vendor claim)	Top-1 country	~ 88 %
GeoSpy (vendor claim)	Median error	~ 25 km
6.2 Bias yang harus diwaspadai
Geografis: lebih akurat di NA/EU (banyak data latih), kurang di Asia Tenggara, Afrika, Amerika Selatan.

Tipe scene: landmark ikonik > street scene > indoor > alam tanpa ciri.

Waktu: model dilatih sampai cut-off tertentu → bangunan baru tidak dikenali.

Kualitas foto: blur, crop ekstrem, filter → akurasi turun drastis.

1.3 Interpretasi confidence
Confidence	Interpretasi	Aksi
> 0,85	sangat mungkin benar	tetap verifikasi Street View
0,6 – 0,85	mungkin benar	cek konsistensi visual (rambu, medan)
0,4 – 0,6	kandidat lemah	multi-tool consensus + clue manual
< 0,4	tidak bisa diandalkan	jangan report, cari clue lain
❗ Aturan: AI tidak pernah boleh jadi satu-satunya sumber dalam laporan
final. Setiap klaim lokasi wajib disertai bukti visual dari Google Maps /
Street View / Google Earth.



2. Cheat sheet Google Maps / Earth
2.1 URL langsung ke koordinat
text
https://www.google.com/maps?q=LAT,LON
https://www.google.com/maps/@LAT,LON,15z            # zoom 15
https://www.google.com/maps/@LAT,LON,15z/data=!3m1!1e3  # satelit
https://www.google.com/maps/@LAT,LON,3a,75y,0h,90t  # street view angle
8.2 Google Street View manual
Buka https://www.google.com/maps

Zoom ke area prediksi

Seret Pegman (ikon kuning) ke jalan biru

Bandingkan dengan foto target:

Bangunan — bentuk atap, jumlah jendela, warna cat

Tiang listrik / lampu — model, posisi

Rambu / papan nama — bahasa, font, warna

Vegetasi — jenis pohon, tinggi

Jalan — lebar, marka, material aspal

Perhatikan tanggal citra (pojok kiri bawah Street View)

2.3 Google Earth historical imagery
Buka Google Earth Pro (gratis) atau earth.google.com

Zoom ke lokasi

Klik ikon jam (Time Machine) di toolbar

Geser slider ke tahun yang diinginkan

Cocokkan dengan foto (mis. bangunan yang di foto sudah tidak ada)

2.4 Format koordinat
Format	Contoh	Dipakai oleh
Decimal	-7.7956, 110.3695	API, tool AI
DMS	7°47'44"S 110°22'10"E	EXIF, peta resmi
Plus Code	6P3J+PP Yogyakarta	Google Maps share
Geo URI	geo:-7.7956,110.3695	Android intent
Konversi DMS → Decimal:

text
decimal = degrees + minutes/60 + seconds/3600
(negatif jika S / W)
2.5 Trik Street View lanjutan
Sun position check — posisi matahari harus konsisten dengan jam di foto

Shadow direction — bandingkan bayangan objek di foto vs citra

License plate / sign blur — Google mem-blur rambu, tapi bentuk & warna masih bisa dicocokkan

Historical Street View — klik "See more dates" di pojok kiri atas

📎 Lampiran — Skema JSON output geolocate.py
json
{
  "image": "photo.jpg",
  "exif": {
    "Model": "Canon EOS 90D",
    "DateTimeOriginal": "2023:08:14 10:32:11",
    "GPSPosition": null
  },
  "candidates": [
    {
      "provider": "picarta",
      "lat": -7.7956,
      "lon": 110.3695,
      "city": "Yogyakarta",
      "country": "Indonesia",
      "confidence": 0.82,
      "google_maps_url": "https://www.google.com/maps?q=-7.7956,110.3695",
      "raw": { "...": "..." }
    }
  ]
}
Output ini otomatis dikonsumsi merge_report.py dan muncul di bagian
"📍 Kandidat Geolokasi (AI)" pada laporan final.

Versi 1.0 · Terakhir diperbarui: {{DATE}} · Bagian dari osint-recon skill

text

---

## 📌 Ringkasan pemetaan

| Bagian MD | Fungsi |
|-----------|--------|
| **§2 Peta tool** | Diagram alur + katalog 3 tipe (web, OSS, video) |
| **§3 Tabel perbandingan** | 9 fitur × 5 tool utama untuk pemilihan cepat |
| **§4 Skrip `geolocate.py`** | Integrasi langsung ke plugin `osint-recon` |
| **§5 Workflow 7 langkah** | Dari EXIF → AI → Street View → report |
| **§6 Akurasi** | Angka benchmark jujur + tabel interpretasi confidence |
| **§7 Legal** | Matriks risiko + mitigasi per regulasi |
| **§8 Cheat sheet** | URL Google Maps, Street View, Time Machine, format koordinat |

```
---


# Photo Geolocation (AI + Google Maps)

Skill ini memandu agent menentukan **di mana sebuah foto diambil** melalui empat langkah: ekstraksi metadata, membaca petunjuk visual, menghasilkan kandidat lokasi dengan AI, lalu **mencocokkannya secara visual di Google Maps / Street View** sampai ada minimal 3 fitur yang cocok.

> Prinsip utama: **AI hanya menghasilkan hipotesis, verifikasinya tetap visual.** Tebakan Picarta/GeoSpy/LLM tidak pernah dianggap jawaban akhir sebelum dicocokkan di peta.

---

## 0. Gerbang Etika (WAJIB sebelum mulai)

Tanyakan atau pastikan dulu **tujuan** dan **siapa yang ada di foto**.

| ✅ Boleh dikerjakan 
|---|---|
| Verifikasi foto/video berita, hoaks, konflik, bencana | Mencari rumah, alamat, sekolah, atau tempat kerja orang pribadi |
| Foto milik sendiri (mengecek kebocoran lokasi) | Melacak keberadaan pasangan/mantan/kenalan/akun anonim |
| Kasus orang hilang lewat jalur resmi (TraceLabs, polisi) | Foto anak di bawah umur dengan tujuan mencari lokasinya |
| Landmark, pemandangan, tempat umum, latihan GeoGuessr | Mengidentifikasi orang lewat wajah lalu memetakan lokasinya |
| Riset keamanan/OSINT yang sudah diberi izin | Permintaan yang tujuannya mendatangi/menemui seseorang tanpa persetujuannya |




---

## 1. Amankan Bukti

1. Simpan file asli. Jangan pakai screenshot jika file aslinya tersedia, karena kompresi ulang merusak metadata dan detail.
2. Hitung hash: `sha256sum foto.jpg`.
3. Catat sumber: URL, akun pengunggah, waktu unggah (yt-dlp/gallery-dl menyimpan JSON metadata-nya).

## 2. Metadata (Cara Tercepat)

```bash
exiftool -G -a -s foto.jpg                       # semua tag
exiftool -gpslatitude -gpslongitude -n foto.jpg  # koordinat desimal
exiftool -DateTimeOriginal -Make -Model foto.jpg
```

- Jika ada GPS, buat link `https://www.google.com/maps/search/?api=1&query=LAT,LNG`, **tetapi tetap verifikasi secara visual** karena GPS bisa dipalsukan atau tidak akurat.
- Media sosial (IG, FB, X, WA) biasanya **menghapus EXIF**. Jika EXIF kosong, lanjut ke langkah 3.
- Alternatif tanpa instalasi: Jimpl, Exifinfo (jangan unggah foto sensitif ke layanan pihak ketiga).

## 3. Ekstraksi Petunjuk Visual

Isi checklist ini sebelum memakai AI, supaya tidak terbawa bias tebakan AI.

| Kelompok | Yang diperhatikan | Petunjuk yang didapat |
|---|---|---|
| Teks | Papan nama, bahasa, aksara, nomor telepon (kode area), domain `.id/.my`, nama toko | Negara / kota |
| Jalan | Sisi kemudi (kiri/kanan), marka jalan, warna garis tepi, bollard, rambu, desain lampu jalan | Negara / wilayah |
| Kendaraan | Format & warna pelat nomor, merek dominan, angkot/ojek | Negara / provinsi |
| Infrastruktur | Tiang listrik, kabel, trotoar, saluran air, halte | Wilayah |
| Arsitektur | Bentuk atap, material, masjid/gereja/pura, ruko | Wilayah / budaya |
| Alam | Vegetasi, jenis tanah, gunung, pantai, garis cakrawala | Iklim / topografi |
| Matahari | Arah & panjang bayangan | Arah kompas, perkiraan jam, belahan bumi |
| Bisnis | Waralaba lokal, logo bank, SPBU (Pertamina, Shell, Petronas) | Negara / kota |

## 4. Kandidat Lokasi dari AI (Hipotesis)

**Tool:**
- **Picarta** (picarta.ai): prediksi koordinat dari pixel.
- **GeoSpy** (geospy.ai): prediksi wilayah dari analisis visual.
- **LLM multimodal** (Claude/GPT/Gemini): reasoning dari petunjuk.
- **Reverse image search:** Google Lens, Yandex, Bing Visual Search, TinEye (urutkan *oldest*). Jika foto yang sama sudah pernah dipublikasikan dengan keterangan lokasi, itu jalan pintas terbaik.

**Template prompt untuk LLM vision:**

```
Analisis foto ini untuk geolokasi. JANGAN langsung menebak.
1. Daftar semua petunjuk visual (teks, jalan, kendaraan, arsitektur, alam, bayangan).
2. Untuk tiap petunjuk: apa yang ditunjukkannya + tingkat keyakinan.
3. Beri 3 kandidat lokasi (negara > kota > kawasan) beserta alasannya.
4. Sebutkan fitur unik yang bisa dicari di Google Maps/Street View untuk memverifikasi tiap kandidat.
5. Sebutkan bukti yang akan MEMBANTAH tiap kandidat.
Jangan identifikasi orang di foto.
```

## 5. Persempit Area

- **Pencarian Google Maps:** cari teks yang terbaca di foto (nama toko + kota kandidat).
- **Overpass Turbo** (overpass-turbo.eu): cari kombinasi fitur di peta OSM. Contoh, masjid dalam radius 200 m dari SPBU di Kota Jombang:

```
[out:json][timeout:60];
area["name"="Jombang"]["boundary"="administrative"]->.a;
node["amenity"="fuel"](area.a)->.spbu;
nwr["amenity"="place_of_worship"]["religion"="muslim"](around.spbu:200);
out center;
```

- **SunCalc** (suncalc.org): cocokkan arah bayangan dengan arah jalan untuk memastikan orientasi kamera.
- **Citra satelit:** Google Earth (mode historis), Sentinel Hub. Cocokkan bentuk atap, lapangan, dan sungai.

## 6. Pencocokan di Google Maps / Street View

1. Buka kandidat: `https://www.google.com/maps/search/?api=1&query=LAT,LNG`
2. Masuk ke Street View: `https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=LAT,LNG&heading=DERAJAT`
3. Putar `heading` sampai sudut pandang sama dengan foto.
4. Cocokkan **minimal 3 fitur independen** (contoh: bentuk tiang + papan toko + garis gunung).
5. Jika tidak ada Street View, pakai **Mapillary** (street-level crowdsourced) atau foto user di Google Maps.
6. Perhatikan **tanggal Street View**: bangunan bisa berubah, jadi pakai *time travel* jika tersedia.

## 7. Skor Keyakinan

| Level | Syarat |
|---|---|
| 🟢 **Terkonfirmasi** | ≥3 fitur unik cocok di Street View/satelit + sudut pandang sama |
| 🟡 **Kemungkinan besar** | 2 fitur cocok, atau AI + reverse search konsisten tetapi belum terlihat langsung |
| 🟠 **Kandidat** | Hanya cocok di level negara/kota berdasarkan petunjuk umum |
| 🔴 **Tidak diketahui** | Petunjuk tidak cukup, jadi katakan terus terang; jangan memaksakan tebakan |

## 8. Format Laporan

```markdown
## Hasil Geolokasi
- **Lokasi:** <nama tempat / kawasan>  (presisi dibatasi jika ada orang pribadi)
- **Koordinat:** <lat, lng> | Google Maps: <link>   (hanya untuk tempat publik)
- **Keyakinan:** 🟢/🟡/🟠/🔴
- **Fitur yang cocok:** 1) ... 2) ... 3) ...
- **Arah kamera:** <heading°>, **perkiraan waktu:** <dari bayangan>
- **Alur:** metadata → petunjuk → kandidat AI → verifikasi
- **Yang belum terverifikasi / batasan:** ...
- **Bukti:** hash file, screenshot Street View, arsip URL
```

Format JSON (untuk agent/otomasi):

```json
{
  "location_name": "",
  "lat": null, "lng": null,
  "precision": "country|city|district|exact",
  "confidence": "confirmed|likely|candidate|unknown",
  "matched_features": [],
  "camera_heading": null,
  "maps_url": "",
  "streetview_url": "",
  "limitations": "",
  "ethics_check": "public_place|own_photo|official_case|restricted_to_area"
}
```

---

## Peta Tool (dari README OSINT)

| Langkah | Kategori README | Tool |
|---|---|---|
| 1. Amankan bukti | Documentation & Evidence Capture | Hunchly, GoWitness, archive.today, yt-dlp |
| 2. Metadata | Metadata | ExifTool, Jimpl, Exifinfo, C2PA |
| 3. Keaslian foto | Deepfake & Synthetic Media | InVID/WeVerify, SynthID Detector, Forensically |
| 4. Kandidat AI | Images / Videos / Docs | Picarta, GeoSpy, Google Lens, Yandex, TinEye, Bing |
| 5. Persempit | Geolocation & Mapping | Overpass Turbo, SunCalc, Google Earth, Sentinel Hub |
| 6. Cocokkan | Geolocation & Mapping | Google Maps, Street View, Mapillary |
| Khusus video | Images / Videos / Docs | FFmpeg (keyframe), InVID keyframes |
| Khusus audio | Audio & Voice Analysis | thunderprint (petir → lokasi) |

BACA [`SKILL2.md`](SKILL2.md) sebelum memakai.
