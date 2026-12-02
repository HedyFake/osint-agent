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



## Workflow

```
[1] Isi subject.json → [2] Jalankan audit → [3] Baca semua file → [4] cari kebocoran → [5] Ulangi berkala
```

### 1. Siapkan data subjek

```bash
cp osint-agent/templates/subject.example.json subject.json
```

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
tiap alamat, tiap username.Tempat, Tanggal Lahir: Surabaya, 14 Mei 1999
  • Jenis Kelamin: Laki-laki
  • Agama: Islam
  • Status Perkawinan: Belum Menikah
  • Kewarganegaraan: Indonesia
  • Tinggi / Berat Badan: 172 cm / 65 kg
  • Golongan Darah: O
  • Alamat KTP: Jl. Ngagel Jaya Selatan No. 24, Pucang Sewu, Gubeng, Surabaya, Jawa Timur 60283
  • Alamat Domisili: Jl. Ngagel Jaya Selatan No. 24, Pucang Sewu, Gubeng, Surabaya, Jawa Timur 60283
  • Nomor Telepon / WhatsApp: 0812-3456-7890
  • Email: bagas.pratama@email.com
  B. Riwayat Pendidikan
  C. Pengalaman Kerja
  D. Pengalaman Organisasi
  E. Kemampuan (Skills)
  F. Prestasi


### 3. Baca hasil
semua selengkapnya

Saat merangkum ke pengguna: berikan susunan yang rapi,berikan juga foto foto yang di unduh dari sosial media


