# Mode B: tokoh publik

## Siapa yang dianggap tokoh publik

`tokoh_publik.py` hanya menerima orang yang punya artikel Wikipedia **dan** jabatan atau pekerjaan
yang tercatat di Wikidata, serta bukan anak di bawah 18 tahun. Orang yang sekadar viral, korban
kejadian, atau keluarga tokoh tidak termasuk. Kalau skrip menolak, jangan menyusunnya manual.

## Sumber

| Data | Sumber | Catatan |
|---|---|---|
| Biodata, jabatan, akun resmi | Wikidata | bebas dipakai (CC0), kadang kurang lengkap |
| Rangkuman | Wikipedia | wajib mencantumkan sumber (CC BY-SA) |
| Foto | Wikimedia Commons | lisensi dan pembuat ikut dicatat |
| Berita | `web_search` agent, atau GDELT | semua tautan diperiksa |

Sumber tambahan yang baik untuk Indonesia: situs resmi kementerian/DPR/KPU, PDDikti dan SINTA
(dosen/peneliti), IDX (direksi perusahaan terbuka), Direktori Putusan MA (perkara yang memang
diberitakan). Jangan mengambil alamat atau NIK dari dokumen-dokumen itu.

## Pemeriksaan tautan

```bash
python3 ${HERMES_SKILL_DIR}/scripts/cek_tautan.py --nama "<nama>" --file tautan.txt --out berita.json
```

Tautan ditolak bila tidak bisa dibuka, judul aslinya berbeda dari yang ditulis, atau artikelnya
tidak membahas tokoh itu. Pemeriksaan ini penting karena banyak situs berita membuka artikel lain
(bukan halaman error) ketika nomor di URL-nya salah.

## Bentuk tokoh.json

```json
{
  "mode": "tokoh-publik",
  "nama": "...",
  "data_pribadi": {"Nama Lengkap": "...", "Tempat Lahir": "...", "Pekerjaan": "..."},
  "pendidikan": [{"teks": "S1 Sastra Rusia, Universitas Indonesia", "periode": "lulus 1997",
                  "sumber": "https://..."}],
  "karier": [{"teks": "...", "periode": "2014–2019", "sumber": "https://..."}],
  "penghargaan": [],
  "ringkasan": [{"judul": "...", "teks": "...", "sumber": "https://..."}],
  "berita": [{"url": "...", "judul": "...", "media": "...", "tanggal": "...", "lolos": true}],
  "foto": [{"file": "foto/01.jpg", "keterangan": "...", "pembuat": "...", "lisensi": "..."}]
}
```

Kolom `data_pribadi` yang diterima: Nama Lengkap, Nama Panggilan, Gelar, Tempat Lahir, Tanggal
Lahir, Tanggal Wafat, Jenis Kelamin, Agama, Kewarganegaraan, Pekerjaan, Jabatan, Partai, Pendidikan
Terakhir, Situs Resmi, serta Ayah/Ibu/Pasangan (tokoh publik).

`buat_laporan.py` membuang kolom lain, butir tanpa `sumber`, dan berita yang `lolos`-nya bukan
`true`, lalu menyensor nomor HP dan email. Jangan mengubah `lolos` dengan tangan. Untuk menambah
berita, tambahkan ke `tautan.txt` dan jalankan ulang skrip. Jalankan ulang **sebelum** melengkapi
`tokoh.json`, karena file itu ditulis ulang.
