# Geolokasi foto sendiri

Dipakai di Mode A untuk menjawab: "Kalau foto ini saya unggah, apakah orang bisa tahu tempatnya?"
Juga boleh untuk foto tanpa orang (pemandangan, bangunan, foto berita, latihan GeoGuessr).

Jangan dipakai untuk foto orang lain, akun orang lain, atau foto tokoh publik. Kalau asal fotonya
tidak jelas, tanyakan dulu.

## Urutan kerja

1. **Metadata dulu.** `metadata_foto.py`. Bila ada GPS, lokasinya sudah diketahui.
2. **Catat petunjuk visual** dengan tabel di bawah, sebelum menebak.
3. **Jalankan geo-sleuth.** Panduan lengkapnya `scripts/geo-sleuth/SKILL.md`.
4. **Cocokkan di peta**, minimal 3 ciri yang berdiri sendiri.
5. **Beri saran**: bagian foto mana yang membocorkan lokasi dan perlu dipotong atau diburamkan.

## geo-sleuth

Butuh `uv` (`pipx install uv`). Unduhan pertama cukup besar, jadi beri batas waktu 10 menit lebih.

```bash
export CLAUDE_SKILL_DIR=${HERMES_SKILL_DIR}/scripts/geo-sleuth
uv run $CLAUDE_SKILL_DIR/scripts/doctor.py
uv run $CLAUDE_SKILL_DIR/scripts/intake.py foto.jpg --out-dir intake/ --no-rev
uv run $CLAUDE_SKILL_DIR/scripts/board.py init --photo foto.jpg
```

- `--no-rev` mematikan pencarian gambar terbalik. Tanpa opsi itu, foto **diunggah ke Baidu dan
  Yandex**, jadi minta izin user dulu.
- Belum ada paket wilayah Indonesia (`regions/id`), jadi pelat nomor dan kode area Indonesia
  dibaca manual dari tabel di bawah.
- `board.py` menyimpan kandidat dan bukti, `match.py` membandingkan dengan Street View,
  `sun.py` menghitung bayangan, `osm.py` mencari kombinasi bangunan di OpenStreetMap.

## Petunjuk visual

| Kelompok | Yang dilihat | Menunjukkan |
|---|---|---|
| Teks | papan nama, nomor telepon, nama toko | kota, kadang alamat persis |
| Pelat nomor | B Jakarta, D Bandung, L Surabaya, AB Yogyakarta, DK Bali, BK Medan | wilayah kendaraan |
| Kode area | 021 Jakarta, 022 Bandung, 031 Surabaya, 0274 Yogyakarta, 0361 Bali | wilayah telepon |
| Jalan | marka, rambu, bentuk lampu, tiang listrik | wilayah |
| Bangunan | bentuk atap, masjid/gereja/pura, ruko | budaya setempat |
| Alam | gunung, pantai, tanaman, garis cakrawala | bentang alam |
| Matahari | arah dan panjang bayangan | arah kamera dan jam |

Kendaraan bisa berada jauh dari daerah asalnya, jadi pelat nomor hanya petunjuk awal.

## Mencocokkan di peta

- Titik: `https://www.google.com/maps/search/?api=1&query=LAT,LNG`
- Street View: `https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=LAT,LNG&heading=DERAJAT`
- Tanpa Street View: Mapillary atau citra lama di Google Earth.
- Kombinasi fitur dengan Overpass Turbo, contoh masjid dalam 200 m dari SPBU di Jombang:

```
[out:json][timeout:60];
area["name"="Jombang"]["boundary"="administrative"]->.a;
node["amenity"="fuel"](area.a)->.spbu;
nwr["amenity"="place_of_worship"]["religion"="muslim"](around.spbu:200);
out center;
```

Koordinat derajat ke desimal: `derajat + menit/60 + detik/3600`, negatif untuk Selatan dan Barat.

## Tingkat keyakinan

| Tingkat | Syarat |
|---|---|
| Terkonfirmasi | 3 ciri atau lebih cocok di Street View/satelit dari sudut yang sama |
| Kemungkinan besar | 2 ciri cocok |
| Kandidat | hanya cocok di tingkat kota atau provinsi |
| Tidak diketahui | petunjuk kurang, katakan apa adanya |

Tebakan AI adalah dugaan, bukan jawaban akhir.
