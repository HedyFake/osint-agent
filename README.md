# 🛡️ OSINT Agent — Audit Jejak Digital

Skill/plugin (Hermes / Claude Code) untuk **mengaudit jejak digital**:
apa saja data pribadi Anda yang bisa ditemukan orang lain di internet, 



## Fitur
baca folder scripts/   itu adalah kumpulan tools 
pipx install theHarvester || pip install theHarvester
spiderfoot
bash
pipx install spiderfoot
# CLI:  spiderfoot -l 127.0.0.1:5001
# Scan: spiderfoot -s example.com -o tab -q
sherlock & maigret
bash
pipx install sherlock-project
pipx install maigret
holehe & ghunt
bash
pipx install holehe
pipx install ghunt
# init GHunt: ghunt login  (butuh cookies akun sendiri)
getcontact-ext
bash
git clone https://github.com/xenonyt3/getcontact-ext.git
cd getcontact-ext && pip install -r requirements.txt
python gtc_ui.py
text
| Langkah | Alat | Keterangan |
|---|---|---|
| Cek username | [Sherlock](https://github.com/sherlock-project/sherlock) | Akun dengan username Anda di ratusan situs (opsional) |
| Pencarian web | Google Custom Search JSON API | Nama, email, nomor HP (08…, +62…, 08xx-xxxx-xxxx), alamat, username; 1–10 halaman per kueri   BIODATA DIRI
   A. Data Pribadi

  • Nama Lengkap: Bagas Pratama Wijaya, S.Ak.
  • Nama Panggilan: Bagas
  • Tempat, Tanggal Lahir: Surabaya, 14 Mei 1999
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

  • S1 Akuntansi – Universitas Airlangga, Surabaya (2017–2021) | IPK: 3,65
  • SMA Negeri 5 Surabaya – Jurusan IPS (2014–2017)

  C. Pengalaman Kerja

  • Staf Administrasi & Keuangan – PT Karya Sejahtera Nusantara, Surabaya (2021–Sekarang)
      • Menyusun laporan kas harian, rekonsiliasi bank, dan invoice bulanan.
      • Mengelola arsip dokumen keuangan serta data vendor.

  D. Pengalaman Organisasi

  • Bendahara – Himpunan Mahasiswa Akuntansi (2019–2020)

  E. Kemampuan (Skills)

  • Software: Microsoft Excel (Pivot Table, VLOOKUP), Microsoft Word, Accurate Accounting
  • Bahasa: Bahasa Indonesia (Aktif), Bahasa Inggris (Menengah)

  F. Prestasi

  • Juara 2 Kompetisi Akuntansi Tingkat Mahasiswa se-Jawa Timur (2020)
  Beautiful Soup4 untuk mencari data orang tersebut di sosial media scraping facebook instagram dan google link yang ada di beranda mulai dari page 1 sampai 20 dan untuk itu unduh foto yang ada lalu berikan agar ai dapat menebak dan mencocokkan ke google lalu bisa di gunakan untuk mencari gambar lewat google maps |
| Deteksi kebocoran | requests + BeautifulSoup4 | Membuka halaman hasil (taat `robots.txt`) dan mendeteksi data pribadi yang terbuka |
| Kebocoran email | [Have I Been Pwned](https://haveibeenpwned.com) API | Daftar breach yang memuat email Anda (opsional) |


Tingkat risiko:
- **TINGGI** — nomor HP, alamat rumah, tanggal lahir
- **SEDANG** — email
- **RENDAH** — nama, username

lakukan: mengunduh foto, pengenalan wajah, geolokasi
foto, dan login/scraping Facebook, Instagram, LinkedIn, TikTok, X 

## Struktur

```
osint-agent/
├── README.md ← file ini
├── SKILL.md ← manifest skill (untuk Claude Code / Hermes)
|── SKILL1.md
|── SKILL2.md 
├── scripts/
│ ├── google_dork.py ← Google CSE (resmi) wrapper
│ ├── profile_scraper.py ← scraper bio publik (BS4)
│ ├── contact_harvester.py ← wrapper holehe + theHarvester
│ ├── image_fetch.sh ← download + kitty icat
│ └── merge_report.py ← gabung JSON → REPORT.md
├── references/
│ ├── TOOLS.md ← instalasi lengkap
│ ├── PLATFORMS.md ← template URL platform
│ ├── LEGAL_NOTES.md ← checklist legal
│ └── TOOLS_CATALOG.md ← katalog tools (lihat §5)
└── templates/
└── biodata_template.txt
```
 **👤 Identitas & Jejak Orang**
  - [Username Investigation](#username-investigation) — 28
  - [Email Address](#email-address) — 26
  - [Telephone Numbers](#telephone-numbers) — 24
  - [Social Networks](#social-networks) — 16
  - [Instant Messaging](#instant-messaging) — 20
  - [Forums & Communities](#forums--communities) — 8
  - [Gaming & Metaverse](#gaming--metaverse) — 12
  - [Dating](#dating) — 12
  - [People Search Engines](#people-search-engines) — 32
  - [Contact Enrichment](#contact-enrichment) — 21
  - [Identity Verification](#identity-verification) — 16
  - [Professional & Employment](#professional--employment) — 21
  - [Genealogy & Family Links](#genealogy--family-links) — 34
- **📂 Catatan Publik, Bisnis & Keuangan**
  - [Public Records](#public-records) — 25
  - [Business Records](#business-records) — 24
  - [Financial & Fraud Intelligence](#financial--fraud-intelligence) — 11
  - [Marketplace & E-commerce](#marketplace--e-commerce) — 12
  - [Digital Currency](#digital-currency) — 12
- **🌐 Infrastruktur Internet**
  - [Domain Name](#domain-name) — 21
  - [Certificate & DNS Intelligence](#certificate--dns-intelligence) — 19
  - [IP & MAC Address](#ip--mac-address) — 20
  - [Cloud & Hosting](#cloud--hosting) — 9
  - [Network & Wi-Fi](#network--wi-fi) — 11
  - [IoT & Device Fingerprinting](#iot--device-fingerprinting) — 12
- **🖼️ Media, Metadata & Lokasi**
  - [Images / Videos / Docs](#images--videos--docs) — 23
  - [Metadata](#metadata) — 15
  - [Geolocation & Mapping](#geolocation--mapping) — 2
  - [Deepfake & Synthetic Media](#deepfake--synthetic-media) — 11
  - [Audio & Voice Analysis](#audio--voice-analysis) — 13
- **📰 Pemantauan & Bahasa**
  - [News & Media Monitoring](#news--media-monitoring) — 10
  - [Language & Translation](#language--translation) — 14
- **🛡️ Keamanan & Intelijen Ancaman**
  - [Threat Intelligence](#threat-intelligence) — 30
  - [Incident Response OSINT](#incident-response-osint) — 21
  - [Malicious File Analysis](#malicious-file-analysis) — 18
  - [Exploits & Advisories](#exploits--advisories) — 23
  - [Dark Web](#dark-web) — 19
  - [Terrorism & Extremism](#terrorism--extremism) — 15
- **🔒 Operasional & Pembelajaran**
  - [OpSec (Operational Security)](#opsec-operational-security) — 20
  - [Documentation & Evidence Capture](#documentation--evidence-capture) — 8
  - [Mobile Emulation](#mobile-emulation) — 18
  - [Training & Documentation](#training--documentation) — 20
## Instalasi

```bash
git clone https://github.com/HedyFake/osint-agent.git
pip install requests beautifulsoup4
pipx install sherlock-project      # opsional
```

Sebagai skill Claude Code, salin folder ke direktori skill:

```bash
cp -r osint-agent ~/.claude/skills/osint-agent
```

## Pemakaian

```bash
cp osint-agent/templates/subject.example.json subject.json
# isi subject.json dengan data ANDA sendiri

# opsional — tanpa ini skrip hanya membuat tautan pencarian manual
export GOOGLE_API_KEY=...   # https://developers.google.com/custom-search/v1/overview
export GOOGLE_CX=...        # https://programmablesearchengine.google.com
export HIBP_API_KEY=...     # https://haveibeenpwned.com/API/Key

python3 -I osint-agent/scripts/footprint_audit.py \
    --config subject.json --i-am-the-subject --pages 3 --out audit_out
```

| Opsi | Arti |
|---|---|
| `--config` | file JSON data subjek |
| `--i-am-the-subject` | saya mengaudit data saya sendiri |
| `--consent-file` | bukti izin tertulis jika subjek orang lain |
| `--pages` | halaman hasil per kueri (default 3, maks 10) |
| `--out` | folder output (default `audit_out`) |
| `--skip-sherlock` | lewati cek username |

Hasil:
- `audit_out/REPORT.md` — laporan yang bisa dibaca
- `audit_out/findings.json` — data mentah

berikan data diri yang lengkap dan jelas

## Lisensi

MIT
