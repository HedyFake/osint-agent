# OSINT Agent

Skill untuk Hermes Agent dan Claude Code dengan tiga mode:

- **Diri sendiri atau klien**: cari tahu data pribadi yang terbuka di internet (username,
  email, nomor HP, alamat, foto, dokumen), lalu cara menutupnya. Untuk klien, izin lisan dicatat otomatis.
- **Laporan insiden**: untuk korban teror, pinjol, penipuan, atau pemerasan. Menelusuri keluhan lain
  tentang nomor, username, rekening, dan situs pelaku, lalu menyusun bukti dan naskah laporan.
- **Tokoh publik**: susun biografi pejabat, artis, atau tokoh lain dari sumber terbuka, dengan foto
  berlisensi bebas dan tautan berita yang sudah diperiksa.

Hasilnya laporan HTML di `osint/<nama>/biodata.html`. Contoh dengan data karangan:
`contoh/laporan-klien/biodata.html` dan `contoh/laporan-insiden/insiden.html`. Skill ini tidak dibuat untuk melacak orang
pribadi.

## Instalasi

```bash
git clone https://github.com/HedyFake/osint-agent.git
cd osint-agent
pip install requests beautifulsoup4 pillow
python3 scripts/cek_tools.py      # lihat tool opsional yang belum ada
```

## Pemakaian

Minta lewat agent, misalnya "cek data saya yang bocor di internet" atau "buat biodata <tokoh>
lengkap dengan berita dan foto". Bisa juga dijalankan langsung.

**Diri sendiri**

```bash
cp templates/subject.example.json subject.json    # isi dengan data Anda
python3 scripts/audit_diri.py --config subject.json --saya-subjek
# pilih akun milik Anda dari osint/<nama>/akun_ditemukan.txt, simpan ke akun_saya.txt
python3 scripts/profil_saya.py --config subject.json --akun akun_saya.txt --saya-subjek
python3 scripts/metadata_foto.py folder_foto --nama "Nama Anda"
python3 scripts/buat_laporan.py osint/<nama>
```

**Klien yang diteror atau ditipu**: satu perintah, laporan langsung jadi. Ulangi setiap ada teror baru.

```bash
python3 scripts/klien.py teror "Nama Klien" --nomor 0812xxxx --cerita "Mengancam lewat WA" --bukti chat.jpg
python3 scripts/klien.py pola      # peneror yang menyerang beberapa klien
```

**Data klien yang terbuka di internet**

```bash
python3 scripts/klien.py baru "Nama Klien" --klien-hadir --keperluan "diteror pinjol"
# isi klien/nama-klien/data.json
python3 scripts/klien.py cari nama-klien       # agent menjalankan kuerinya di browser
python3 scripts/klien.py proses nama-klien     # atau: proses --semua
```

**Tokoh publik**

```bash
python3 scripts/tokoh_publik.py "Nama Tokoh" --tautan tautan.txt
python3 scripts/buat_laporan.py osint/<nama>
```

## Struktur

```
SKILL.md                       alur utama untuk AI
references/
  mode-diri-sendiri.md         rincian mode diri sendiri dan klien
  alur-lengkap.md              urutan langkah dan tool untuk laporan klien lengkap
  mode-tokoh-publik.md         rincian mode tokoh publik
  mode-insiden.md              rincian laporan insiden dan kanal lapor
  geolokasi.md                 menebak lokasi foto sendiri
  daftar-tools.md              semua tool dan kegunaannya
  platforms.md                 pola URL profil
  direktori-osint.md           direktori sumber OSINT
scripts/
  klien.py                     kelola dan proses banyak klien
  laporan_insiden.py           laporan untuk korban teror/penipuan
  browser_hermes.py            jalankan kueri di browser Hermes dan simpan halamannya
  audit_diri.py                username, pencarian Google, kebocoran email
  profil_saya.py               data yang terbaca di profil Anda
  metadata_foto.py             baca dan hapus metadata foto
  tokoh_publik.py              biografi dari Wikidata, Wikipedia, Commons, berita
  cek_tautan.py                periksa keaslian tautan berita
  buat_laporan.py              laporan HTML
  cek_tools.py                 tool yang sudah dan belum terpasang
  geo-sleuth/                  geolokasi foto, dari github.com/Oldcircle/geo-sleuth (MIT)
templates/
  subject.example.json         data yang diisi pemiliknya
  insiden.example.json         data kejadian dan nomor/akun pelaku
contoh/                        contoh kedua laporan, semua data karangan
```

Folder `klien/`, `osint/`, dan `subject.json` berisi data pribadi dan sudah masuk `.gitignore`.

## Lisensi

MIT. geo-sleuth memakai lisensi MIT miliknya sendiri di `scripts/geo-sleuth/LICENSE`.
