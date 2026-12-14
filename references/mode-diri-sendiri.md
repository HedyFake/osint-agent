# Mode A: diri sendiri atau klien

Cara kerjanya mencocokkan data yang **sudah diberikan pemiliknya** dengan halaman di internet.
Tujuannya tahu apa yang terbuka, lalu menutupnya.

## Izin klien

- Izin lisan cukup. `klien.py baru ... --klien-hadir --keperluan "..."` mencatat waktu dan
  keperluannya di `izin.json`, dan catatan itu muncul di laporan.
- Cocokkan nama klien dengan KTP-nya saat ia datang, supaya tidak ada yang meminta data orang lain.
- Izin hanya berlaku untuk data klien sendiri, bukan keluarga, pasangan, atau penagihnya.
- Klien di bawah 18 tahun perlu izin orang tua atau wali.
- Serahkan laporan hanya ke klien, lalu hapus `osint/<nama>/` setelah kasusnya selesai.

## Isi subject.json

| Kunci | Isi |
|---|---|
| `full_name` | nama lengkap (wajib) |
| `city` | kota, untuk menyaring orang bernama sama |
| `usernames` | semua username yang pernah dipakai, termasuk yang lama |
| `emails`, `phones` | semua yang masih atau pernah dipakai |
| `addresses` | alamat sesuai cara biasa ditulis, boleh beberapa versi |
| `birthdates` | beberapa format, misalnya `1 Januari 2000` dan `01-01-2000` |
| `nik` | opsional. Hanya dicocokkan di halaman yang dibuka, tidak dikirim ke Google, dan disamarkan di laporan |
| `biodata` | opsional, mengisi tabel Data pribadi di laporan |
| `pendidikan`, `karier` | opsional. `institusi` dipakai untuk pencocokan |

Nama keluarga, sekolah, dan kantor baru dihitung terbuka bila nama lengkap pemiliknya ada di
halaman yang sama.

File ini berisi data sensitif dan sudah masuk `.gitignore`.

## Hasil tiap langkah

| File di `osint/<nama>/` | Dari | Isi |
|---|---|---|
| `audit.json` | `audit_diri.py` | akun per username, halaman yang memuat data, kebocoran email |
| `akun_ditemukan.txt` | `audit_diri.py` | daftar akun untuk dipilah pemiliknya |
| `dokumen/` | `audit_diri.py` | salinan PDF asli yang memuat data pemilik, kontak orang lain tidak ditutup |
| `isi/` | `audit_diri.py` | teks halaman yang memuat data pemilik, kontak orang lain ditutup |
| `profil.json` | `profil_saya.py` | bio dan data yang terbaca di tiap profil |
| `metadata.json` | `metadata_foto.py` | GPS, waktu, dan perangkat tiap foto |
| `biodata.html` | `buat_laporan.py` | gabungan semuanya |

Risiko: **TINGGI** untuk NIK, nomor HP, alamat, tanggal lahir, nama ibu, dan foto ber-GPS.
**SEDANG** untuk email, keluarga lain, dan nomor seri kamera. **RENDAH** untuk nama, username,
sekolah, dan pekerjaan.

## Dokumen Scribd

Skrip menyiapkan kueri `intext:"<nama/username/email>" site:scribd.com`. Scribd sering hanya
menampilkan sebagian isi. Bila dokumennya memuat data pemilik, catat URL-nya lalu minta
penghapusan lewat pusat bantuan Scribd.

## Pencarian di internet

Skrip menyusun kueri, agent menjalankannya di browser atau `web_search` (langkahnya di SKILL.md), lalu
skrip membaca hasilnya. NIK tidak pernah dimasukkan ke kueri.

API pencarian Google (Custom Search) tidak dipakai, karena ditutup untuk pengguna baru dan berhenti
1 Januari 2027.

| Sumber | Cara masuk ke laporan |
|---|---|
| Browser (`browser_hermes.py`) | `halaman/*.html`, cuplikan di `halaman/pencarian.json` |
| Disimpan user dengan Ctrl+S, atau PDF unduhan | taruh di `halaman/` |
| `web_search` | `tautan.txt`, dengan baris `# kueri: ...` di atas hasilnya |

Halaman di `halaman/` bisa memuat data orang lain. Hapus setelah kasusnya selesai.

Cek kebocoran email otomatis butuh `export HIBP_API_KEY=...` (haveibeenpwned.com/API/Key, berbayar).
Tanpa itu, buka haveibeenpwned.com.

## Unduh data akun (cara mengambil SEMUA foto sendiri)

Skrip tidak membuka Instagram, Facebook, TikTok, X, dan LinkedIn karena butuh login dan scraping
dilarang ketentuannya. Fitur resmi ini lebih lengkap, termasuk tanggal posting dan keterangan:

- **Instagram dan Facebook**: Pusat Akun > Informasi dan izin Anda > Unduh informasi Anda
- **TikTok**: Pengaturan > Akun > Unduh data Anda
- **X**: Pengaturan > Akun Anda > Unduh arsip data Anda
- **Google**: takeout.google.com

Alternatif untuk Instagram: `instaloader --login <username_sendiri> <username_sendiri>`.

Ekstrak hasilnya, lalu jalankan `metadata_foto.py` pada folder itu. Media sosial biasanya sudah
menghapus metadata, jadi periksa juga foto asli dari HP.

Untuk melihat profil sendiri seperti orang asing, buka dari jendela penyamaran tanpa login.

## Nomor HP sendiri

- Tag nama: aplikasi GetContact dan Truecaller, daftar dengan nomor sendiri. Keduanya punya fitur
  menghapus atau menyembunyikan nomor.
- Laporan penipuan atas nomor atau rekening: cekrekening.id.

## Menutup data yang terbuka

1. Ubah atau hapus di sumbernya (profil, dokumen Scribd, forum).
2. Minta admin situs menghapus bila bukan user yang mengunggah. Dasar hukumnya UU No. 27/2022
   tentang Pelindungan Data Pribadi.
3. Ajukan ke Google lewat `myactivity.google.com/results-about-you`.
4. Bila halaman asli sudah hilang tetapi masih muncul di Google:
   `search.google.com/search-console/remove-outdated-content`.
5. Untuk email yang bocor, ganti kata sandi dan aktifkan verifikasi dua langkah.
