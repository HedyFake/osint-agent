---
name: osint-agent
description: Audit jejak digital diri sendiri (atau subjek yang memberi izin tertulis) — cek username di banyak situs, cari nama/email/nomor HP/alamat di Google, deteksi halaman yang membuka data pribadi, cek kebocoran email, lalu beri langkah penghapusan.
version: 1.0.0
author: xhedy_fake
license: MIT
target_os: [linux, debian, ubuntu, macos]
---

# OSINT Agent Skill

## Kapan skill ini aktif

- "cek data pribadi saya yang bocor di internet"
- "audit jejak digital saya / akun saya"
- "apa saja yang muncul kalau orang mencari nama saya"
- "nomor HP / alamat saya muncul di mana saja"

## Aturan (wajib)

1. **Subjek = pengguna sendiri**, atau orang yang sudah memberi izin tertulis
   (`--consent-file`). Jika pengguna meminta audit atas orang lain tanpa izin,
   tolak dan tawarkan audit untuk diri pengguna sendiri.
2. Tidak mengunduh foto, tidak pengenalan wajah, tidak geolokasi foto subjek.
3. Tidak login / scraping Facebook, Instagram, LinkedIn, TikTok, X; halaman
   mereka hanya dinilai dari judul + snippet hasil pencarian.
4. Pencarian Google memakai Custom Search JSON API resmi, bukan scraping HTML.
5. Situs lain dibuka dengan requests + BeautifulSoup4, taat `robots.txt`,
   jeda 1 detik per halaman.

## Workflow

```
[1] Isi subject.json → [2] Jalankan audit → [3] Baca REPORT.md → [4] Tutup kebocoran → [5] Ulangi berkala
```

### 1. Siapkan data subjek

```bash
cp osint-agent/templates/subject.example.json subject.json
# isi dengan data ANDA sendiri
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
tiap alamat, tiap username.

### 3. Baca hasil

- `audit_out/REPORT.md` — temuan diurutkan per tingkat:
  - **TINGGI**: nomor HP, alamat rumah, tanggal lahir terbuka
  - **SEDANG**: email terbuka
  - **RENDAH**: hanya nama / username
- `audit_out/findings.json` — data mentah.

Saat merangkum ke pengguna: sebut jumlah temuan TINGGI dulu, lalu langkah
penghapusan yang paling berdampak. Lihat `references/REMEDIATION.md`.

### 4. Tutup kebocoran

Ikuti kolom "Cara menutup" di laporan dan `references/REMEDIATION.md`.
