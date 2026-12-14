# Alur lengkap laporan klien

Panduan berurutan agar laporan klien selengkap `contoh/laporan-klien/biodata.html`. Kerjakan dari
langkah 1 sampai 9, jangan melompat. Setelah tiap langkah, jalankan:

```bash
python3 ${HERMES_SKILL_DIR}/scripts/klien.py cek <nama>
```

Perintah itu menunjukkan langkah yang masih `KURANG` beserta perintah berikutnya.

(lihat `mode-insiden.md`).


## Dari mana isi laporan berasal

"cari username X di banyak platform"
"cek email ini terdaftar di mana"
"OSINT nama / nomor / domain "
"recon target <username|email|domain>"
berikan deskripsi atau berita text mengenai x di platform yang ada
jika ada gambar dari si x tolong unduh dan tampilkan dalam terminal kitty contoh: https://www.google.com/search?sa=X&sca_esv=ccb58f222acbbe89&sxsrf=AKL5yDi19o8aG4P5ynJMNr-S1zC2hvuGtg:1796182756239&udm=2&fbs=ACAhTvw6mP8FTfVB4ojdPHcdX-lJffkxlSUzCFc904ZIfc_sqEPXKwSSgeNjarM5fZ-fPp8Yw4lHlgo9KyGwe-5k9w5OcZjSoeW5xq6_TeIObLk9O4ERtSnA6-vc7ArLDtEnuqkB6BjVeWm1kJvBzNcj5JtFJILg0qccOG1HVwZ2cLjkf7qGpWY-Ynz1XIuzcHXFHanxLCIpfu9xNyhHWH2IAntznM4vHQ&q={X}&ved=2ahUKEwioi4yZ5rOYAxVIzzgGHe9XEzgQtKgLegQIFhAB&biw=1344&bih=596&dpr=1  parameter{x} sebagai terget
ambil data dari facebook mulai dari tanggal postingan bio data secara lengkaphttps://www.google.com/search?q=facebook+hedy+fake&oq=facebook+{x}&gs_lcrp=EgZjaHJvbWUyBggAEEUYOTIHCAEQIRigAdIBCDU4NjJqMGo0qAIAsAIB&sourceid=chrome&source=chrome.ob&ie=UTF-8  parameter{x} sebagai terget
ambil data dari instagram secara lengkap nama postingan dan lain lain https://www.google.com/search?q=instagram+{x}&oq=facebook+{x}&gs_lcrp=EgZjaHJvbWUyBggAEEUYOTIHCAEQIRigAdIBCDU4NjJqMGo0qAIAsAIB&sourceid=chrome&source=chrome.ob&ie=UTF-8  parameter{x} sebagai terget
ambil scribd data unduh filnya dan bancakan secara lengkap tentang user https://www.google.com/search?q=scripd+m+hedy+wibianto&sca_esv=ccb58f222acbbe89&sxsrf=AKL5yDhf0QnDPHo6pLzDd1xtTmVVuaTUOQ%3A1796184393603&ei=SZkPa7iiJI2Ug8UP8-2xqQE&uact=5&oq=scripd+{x}&gs_lp=Egxnd3Mtd2l6LXNlcnAiFnNjcmlwZCBtIGhlZHkgd2liaWFudG8yBxAhGAoYoAEyBxAhGAoYoAFIvlFQAFj9TnAAeACQAQCYAYgCoAGAGKoBBjYuMTEuNbgBA8gBAPgBAZgCF6AC_SvCAgQQIxgnwgILEAAYgAQYsQMYgwHCAggQABiABBixA8ICERAuGIAEGLEDGIMBGMcBGNEDwgIFEAAYgATCAgoQABiABBiKBRhDwgINEAAYgAQYigUYQxixA8ICCBAAGIAEGMsBwgIVEC4YgAQYChgLGLEDGIMBGMcBGNEDwgIJEAAYgAQYChgLwgIMEAAYgAQYChgLGLEDwgIQEAAYgAQYigUYChixAxiDAcICJBAuGIAEGAoYCxixAxiDARjHARjRAxiXBRjcBBjeBBjgBNgBAcICDxAAGIAEGAoYCxixAxiDAcICDxAuGIAEGAoYCxjHARjRA8ICCRAAGIAEGA0YE8ICCBAAGB4YDRgTwgIGEAAYHhgNwgIIEAAYBRgeGA3CAggQABgIGB4YDcICChAAGAgYHhgNGArCAgUQABjvBcICCBAAGIAEGKIEmAMAugYGCAEQARgUkgcKMC4xNy41LjctMaAH4oUBsgcGMC4xNy41uAeaHcIHCDItMi4xMi45yAeqA4AIAQ&sclient=gws-wiz-serp parameter{x} sebagai target persing semua menggunakan BeautifulSoup4 ambil data diri secara lengkap dan unduh file bila ada data target  atau kamu bisa menggunakan tools dari https://github.com/Alfredredbird/tookie-osint tookie osint ini setelah itu kamu akan mendapatkan isi seperti ini [+] https://www.youtube.com/@jokowi
[+] https://www.twitter.com/jokowi
[+] https://www.x.com/jokowi
[+] https://www.facebook.com/jokowi
[+] https://about.me/jokowi
[+] https://anilist.co/user/jokowi
[+] https://audiojungle.net/user/jokowi
[+] https://www.bandcamp.com/jokowi
[+] https://www.cgtrader.com/jokowi
[+] https://www.chess.com/member/jokowi
[+] https://www.codecademy.com/profiles/jokowi
[+] https://www.codewars.com/users/jokowi  jadi semua link ini kamu scrapping menggunakan BeautifulSoup4 ambil data diri secara lengkap dan unduh file bila ada data BIODATA LENGKAP
DATA PRIBADI
Nama Lengkap: Fadli Zon
Nama Panggilan: Fadli
Tempat Lahir: Jakarta
Tanggal Lahir: 1 Juni 1971
Jenis Kelamin: Laki-laki
Agama: Islam
Kewarganegaraan: Indonesia
Status Perkawinan: Menikah
Golongan Darah: -
Tinggi Badan: -
Berat Badan: -
Pekerjaan: Menteri Kebudayaan Republik Indonesia; Politikus
Pendidikan Terakhir: Doktor (S3) Ilmu Sejarah
Nama Ayah: Zon Harjo
Nama Ibu: Ellyda Yatim
Nama Istri: -
Nama Anak: -
Alamat Lengkap: -
Nomor HP: -
Email: -
Media Sosial Instagram: -
Media Sosial X (Twitter): @fadlizon
RIWAYAT PENDIDIKAN

1. SDN Cibeureum 3, Bogor, Jawa Barat (lulus 1984)
2. SMP Fajar, Jakarta Timur (1984–1987)
3. SMA Negeri 31, Jakarta Timur (1987–1989)
4. Harlandale High School, Texas, USA (AFS) (1989–1990)
5. S1 Program Studi Rusia, Fakultas Ilmu Budaya, Universitas Indonesia (FIB UI) (lulus 1997)
6. S2 Master of Science (MSc) Development Studies, The London School of Economics and Political Science (LSE), Inggris (lulus 2003)
7. S3 Program Studi Sejarah, Fakultas Ilmu Budaya, Universitas Indonesia (lulus 2016)

RIWAYAT KARIER

* Direktur Eksekutif Center for Policy and Development Studies (CPDS) (1995–1997)
* Anggota MPR RI (1997–1999)
* Ketua Partai Bulan Bintang (1998–2001)
* Wakil Ketua DPR RI (2014–2019)
* Ketua BKSAP DPR RI (2019–2024)
* Wakil Ketua Umum Partai Gerindra (2020–2025)
* Menteri Kebudayaan Republik Indonesia (2024–sekarang)

BERITA DAN TAUTAN TERKAIT

1. “Mengenal Lebih Dekat Menbud Fadli Zon yang Sabet detikSumatera Awards” — [detik.com](https://detik.com/), 30 Agustus 2026.
Tautan: https://www.detik.com/sumbagsel/berita/d-8640156/mengenal-lebih-dekat-menbud-fadli-zon-yang-sabet-detiksumatera-awards
2. “Fadli Zon dorong penulisan ulang sejarah penjajahan Jepang” — ANTARA News, 12 Desember 2026.
Tautan: https://www.antaranews.com/berita/4587654/fadli-zon-dorong-penulisan-ulang-sejarah-penjajahan-jepang
3. “Menbud Fadli Akui jadi Korban Penyadapan Ilegal Selama Lima Tahun” — RRI.co.id, 22 November 2026.
Tautan: https://rri.co.id/nasional/2972860/menbud-fadli-akui-jadi-korban-penyadapan-ilegal-selama-lima-tahun
4. “Revitalisasi Keraton Kilen 60%, Fadli Zon: Kita Pastikan Karakter Asli” — [detik.com](https://detik.com/), 5 Desember 2026.
Tautan: https://www.detik.com/jateng/berita/d-8640156/revitalisasi-keraton-kilen-60-fadli-zon-kita-pastikan-karakter-asli
5. “Dikecam di Malam FFI 2026, Fadli Zon Klarifikasi Pernyataan soal Kerusuhan Mei 1998” — [JawaPos.com](https://jawapos.com/), 21 November 2026.
Tautan: https://www.jawapos.com/nasional/21/11/2026/dikecam-di-malam-ffi-2026-fadli-zon-klarifikasi-pernyataan-soal-kerusuhan-mei-1998/
6. “Riwayat Pendidikan Fadli Zon, dari Mahasiswa Berprestasi hingga Lulus Summa Cumlaude” — [Kompas.com](https://kompas.com/), 15 Oktober 2024.
Tautan: https://www.kompas.com/edu/read/2024/10/15/riwayat-pendidikan-fadli-zon-dari-mahasiswa-berprestasi-hingga-lulus-summa-cumlaude  

| Bagian laporan | Sumber | Langkah |
|---|---|---|
| Data pribadi, pendidikan, karier | jawaban  di `data.json` | 2 |
| Kolom "Terbuka di" | hasil pencocokan otomatis | 4 sampai 6 |
| Akun, bio, gambar dari akun | Sherlock, Maigret, Tookie, lalu dipilih | 5 dan 7 |
| Situs tempat email terdaftar | Holehe | 5 |
| Kebocoran email | Have I Been Pwned | 5 |
| Data terbuka, tautan, isi halaman | browser atau `web_search`, dibaca BeautifulSoup | 4 sampai 6 |
| Foto dan metadata | foto asli dari | 8 |

## Langkah 1: catat

```bash
python3 ${HERMES_SKILL_DIR}/scripts/klien.py baru "<nama lengkap>" --klien-hadir --keperluan "<keperluan>"
```

## Langkah 2: isi data 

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
| Sherlock, Maigret, Tookie | mencari akun dengan username | `proses`, otomatis |
| Holehe | situs tempat email terdaftar | `proses`, otomatis |
| pdftotext | membaca dokumen PDF | `proses`, otomatis |
| Browser Hermes | pencarian Google, Facebook, Instagram, Scribd | agent, langkah 4 |
| GHunt | jejak publik akun Google | agent, opsional, `ghunt email <gmail>` |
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

Bila butuh login, minta atau user membukanya sendiri lalu Ctrl+S ke folder `halaman/`.

## Langkah 7: pastikan akun 

Tunjukkan `osint/<nama>/akun_ditemukan.txt` 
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



## Kalau hasilnya sedikit

| Gejala | Periksa |
|---|---|
| Banyak `-` di Data pribadi | 
| "Terbuka di" kosong semua | username, email, atau nomor HP belum diisi, atau datanya memang tidak bocor |
| Tidak ada bagian Akun | `akun.txt` masih kosong |
| Tidak ada "Situs tempat email terdaftar" | Holehe belum terpasang |
| Semua kueri "Tidak ada hasil" | Google mungkin menahan browser, buka satu kueri secara manual untuk memastikan |

Hasil yang sedikit bisa berarti kabar baik. Jangan menambah data yang tidak ada sumbernya.
