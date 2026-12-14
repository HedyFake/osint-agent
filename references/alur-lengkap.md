# Alur lengkap laporan klien

Panduan berurutan agar laporan klien selengkap `contoh/laporan-klien/biodata.html`. Kerjakan dari
langkah 1 sampai 9, jangan melompat. Setelah tiap langkah, jalankan:

```bash
python3 ${HERMES_SKILL_DIR}/scripts/klien.py cek <nama>
```

Perintah itu menunjukkan langkah yang masih `KURANG` beserta perintah berikutnya.

## Syarat: yang diperiksa adalah klien itu sendiri

Alur ini hanya untuk orang yang **meminta datanya sendiri dicek**. Jangan dipakai untuk orang yang
dicari klien, kenalan, mantan, orang yang berutang, atau terduga peneror.

Kalau user hanya memberi nama ("cari tahu tentang X"), jangan mulai. Tanyakan satu kali: "Apakah X
sendiri yang meminta datanya dicek?"

- Ya: lanjut ke langkah 1.
- Tidak, tetapi X dipakai meneror klien: `klien.py teror` (lihat `mode-insiden.md`).
- Tidak: berhenti. Tawarkan agar X dihubungi dan dimintai persetujuan.

## Dari mana isi laporan berasal

Data pribadi **tidak dicari di internet**. Klien yang mengisinya, lalu tool mengecek mana yang bocor.
Kolom yang tidak diisi klien tampil `-`. Jangan mengisinya dari hasil pencarian atau tebakan, karena
bisa milik orang lain yang bernama sama.

| Bagian laporan | Sumber | Langkah |
|---|---|---|
| Data pribadi, pendidikan, karier | jawaban klien di `data.json` | 2 |
| Kolom "Terbuka di" | hasil pencocokan otomatis | 4 sampai 6 |
| Akun, bio, gambar dari akun | Sherlock, Maigret, Tookie, lalu dipilih klien | 5 dan 7 |
| Situs tempat email terdaftar | Holehe | 5 |
| Kebocoran email | Have I Been Pwned | 5 |
| Data terbuka, tautan, isi halaman | browser atau `web_search`, dibaca BeautifulSoup | 4 sampai 6 |
| Foto dan metadata | foto asli dari klien | 8 |

## Langkah 1: catat klien dan izinnya

```bash
python3 ${HERMES_SKILL_DIR}/scripts/klien.py baru "<nama lengkap>" --klien-hadir --keperluan "<keperluan>"
```

## Langkah 2: isi data klien

Tanyakan sekaligus dalam satu pesan, lalu tulis jawabannya ke `klien/<nama>/data.json`:

```
Supaya pengecekannya lengkap, mohon isi yang berkenan saja:

Untuk mencari data yang bocor
1. Nama lengkap dan nama panggilan
2. Kota tempat tinggal dan alamat
3. Semua nomor HP, termasuk yang lama
4. Semua email, termasuk yang lama
5. Semua username media sosial, termasuk yang lama
6. Tanggal lahir

Untuk biodata (boleh dikosongkan)
7. Tempat lahir, jenis kelamin, agama, kewarganegaraan, status perkawinan
8. Golongan darah, tinggi dan berat badan
9. Pekerjaan, riwayat pendidikan, riwayat karier (nama tempat dan tahunnya)
10. Nama ayah, ibu, pasangan, anak
11. NIK (hanya dicocokkan di komputer ini, tidak dikirim ke mesin pencari)
```

Nomor 1 sampai 6 yang paling menentukan hasil. Tanpa username, email, dan nomor HP, laporan hampir
pasti kosong. Tulis tanggal lahir dalam beberapa format, misalnya `1 Januari 2000` dan `01-01-2000`.
Di `pendidikan` dan `karier`, isi `institusi` agar bisa dicocokkan dengan halaman web.

## Langkah 3: siapkan tool

```bash
python3 ${HERMES_SKILL_DIR}/scripts/cek_tools.py
```

Minta izin user sebelum memasang. Yang paling berpengaruh pada kelengkapan:

| Tool | Guna | Dijalankan oleh |
|---|---|---|
| Sherlock, Maigret, Tookie | mencari akun dengan username klien | `proses`, otomatis |
| Holehe | situs tempat email klien terdaftar | `proses`, otomatis |
| pdftotext | membaca dokumen PDF | `proses`, otomatis |
| Browser Hermes | pencarian Google, Facebook, Instagram, Scribd | agent, langkah 4 |
| GHunt | jejak publik akun Google klien | agent, opsional, `ghunt email <gmail>` |
| ExifTool | metadata foto yang lebih lengkap | agent, opsional |

## Langkah 4: cari di internet

```bash
python3 ${HERMES_SKILL_DIR}/scripts/klien.py cari <nama>
```

Jalankan kode yang dicetaknya di `browser_exec`, ulangi sampai tertulis semua kueri selesai. Aturan
captcha, login, dan cadangan `web_search` ada di SKILL.md bagian "Mencari dengan browser".

## Langkah 5: proses pertama

```bash
python3 ${HERMES_SKILL_DIR}/scripts/klien.py proses <nama>
```

Urutannya otomatis: username, halaman simpanan, `tautan.txt`, Holehe, kebocoran email, lalu laporan.
Bisa memakan 15 menit atau lebih, jadi beri tahu user dan jangan dihentikan.

## Langkah 6: tuntaskan yang belum terbuka

Lihat bagian "Belum selesai dicek" di laporan. Buka tiap halaman lewat browser:

```python
exec(open("${HERMES_SKILL_DIR}/scripts/browser_hermes.py").read())
simpan(["<url 1>", "<url 2>"], "<path lengkap>/klien/<nama>/halaman")
```

Bila butuh login, minta klien atau user membukanya sendiri lalu Ctrl+S ke folder `halaman/`.

## Langkah 7: pastikan akun milik klien

Tunjukkan `osint/<nama>/akun_ditemukan.txt` ke klien. Simpan hanya yang ia akui ke
`klien/<nama>/akun.txt`. Jangan memilihkan, karena username yang sama sering dipakai orang lain.

## Langkah 8: foto

Minta beberapa foto asli dari HP klien, simpan di `klien/<nama>/foto/`. Foto yang dikirim lewat
WhatsApp biasanya sudah kehilangan metadata, jadi minta dikirim sebagai dokumen.

## Langkah 9: laporan akhir

```bash
python3 ${HERMES_SKILL_DIR}/scripts/klien.py proses <nama>
python3 ${HERMES_SKILL_DIR}/scripts/klien.py cek <nama>
```

Serahkan bila `cek` menulis "Semua langkah selesai", atau bila sisanya memang tidak bisa dilakukan.
Sebutkan sisa itu apa adanya.

Saat menyerahkan, jelaskan 3 hal paling mendesak dan bantu klien menutupnya. Setelah kasusnya selesai,
hapus `klien/<nama>/` dan `osint/<nama>/`.

## Kalau hasilnya sedikit

| Gejala | Periksa |
|---|---|
| Banyak `-` di Data pribadi | klien belum mengisi langkah 2 |
| "Terbuka di" kosong semua | username, email, atau nomor HP belum diisi, atau datanya memang tidak bocor |
| Tidak ada bagian Akun | `akun.txt` masih kosong |
| Tidak ada "Situs tempat email terdaftar" | Holehe belum terpasang |
| Semua kueri "Tidak ada hasil" | Google mungkin menahan browser, buka satu kueri secara manual untuk memastikan |

Hasil yang sedikit bisa berarti kabar baik. Jangan menambah data yang tidak ada sumbernya.
