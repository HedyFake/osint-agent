# Mode C: laporan insiden

Tujuannya membantu korban bertindak cepat dan melapor dengan bukti rapi. Yang ditelusuri adalah
**alat pelaku** (nomor, username, rekening, aplikasi, situs), bukan orang di baliknya.

`klien.py teror "<nama>" --nomor ...` langsung membuat laporan. Tidak perlu izin atau surat, karena
korban sendiri yang melapor dan yang diperiksa adalah alat pelaku.

## Data yang membantu

Tidak perlu lengkap sebelum laporan dibuat. Tambahkan belakangan dengan perintah yang sama.

1. Apa yang terjadi, dan kapan (tanggal dan jam)?
2. Nomor, username, rekening, aplikasi, atau tautan apa yang dipakai pelaku?
3. Data apa yang sudah disebarkan, dan ke siapa?
4. Berapa kerugiannya, dan kapan terakhir transfer? Bila baru saja, hubungi bank dan IASC **dulu**.
5. Bukti apa yang ada? Jangan menghapus percakapan sebelum semuanya disimpan.

## Bukti

- Tangkapan layar harus memperlihatkan nomor/username, tanggal, dan jam.
- Skrip menyalin bukti ke `osint/<nama>/bukti/` dengan kode B01, B02, dan mencatat SHA-256. File
  asli tidak diubah. Simpan juga percakapan di HP, karena polisi bisa memintanya.
- Bukti bisa memuat data orang lain (misalnya anggota grup). Serahkan hanya ke pihak berwenang.

## Menelusuri nomor dan username

1. Skrip menyiapkan kueri siap klik di bagian "Cari keluhan lain".
2. Cari dengan `web_search` di situs keluhan konsumen, forum, dan berita. Simpan URL ke `keluhan.txt`.
3. Skrip membuka tiap URL. Halaman masuk laporan hanya bila menyebut indikator yang sama **dan**
   berisi keluhan. Nomor yang sekadar muncul di iklan toko tidak dihitung.
4. Bila ketemu nama aplikasi atau perusahaan, tambahkan ke `aplikasi` lalu cek izinnya di OJK.

## Ke mana melapor

| Kejadian | Kanal |
|---|---|
| Baru transfer ke penipu | bank korban, lalu IASC: iasc.ojk.go.id |
| Pinjol ilegal | SIPASTI: sipasti.ojk.go.id |
| Pinjol berizin yang melanggar | Kontak 157: telepon 157, kontak157.ojk.go.id, konsumen@ojk.go.id |
| Nomor HP peneror | AduanNomor.id |
| Rekening penampung | CekRekening.id |
| Situs/unggahan berisi data korban | aduankonten.id, dan fitur Laporkan di platformnya |
| Korban perempuan atau anak | SAPA: telepon 129 |
| Ancaman, pemerasan, akses ilegal | patrolisiber.id, atau Polres/Polda dengan membawa `insiden.html` |
| Bahaya fisik | 110 |
| Korban tertekan berat | 119, healing119.id |

Kanal bisa berubah. Pastikan situsnya masih aktif sebelum memberikannya ke korban.

## Mengetahui siapa penerornya

Jalur yang bisa dipakai sebagai bukti adalah lewat penyidik: operator, platform, dan bank membuka data
pendaftar atas permintaan mereka. Permohonan itu sudah ada di `naskah-laporan.txt`. Yang mempercepat:

- laporan resmi secepatnya, dengan nomor dan jam kejadian yang tepat
- kejadian dicatat tiap hari dengan perintah `teror`
- `klien.py pola`: bila beberapa klien diserang nomor yang sama, laporkan bersama
- keterangan klien sendiri bila ia menduga seseorang, ditulis di kronologi sebagai dugaan

## Batas

- Kolom seperti nama asli, alamat, atau foto pelaku dibuang oleh skrip.
- `atas_nama` rekening boleh dicatat karena tertera di bukti transfer, tetapi pemiliknya belum tentu
  pelaku.
- Jangan menghubungi, memancing, atau meretas balik pelaku. Itu bisa merusak bukti dan melanggar hukum.
- Jangan mengunggah nomor atau nama terduga pelaku ke media sosial.
