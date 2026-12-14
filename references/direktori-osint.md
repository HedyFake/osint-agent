# 🔎 OSINT Toolkit Directory

Kumpulan tools & sumber **Open Source Intelligence (OSINT)** yang dikelompokkan per kategori. Setiap kategori saling terhubung lewat daftar isi dan bagian **"Lihat juga"**, jadi alur investigasi bisa berpindah dari satu jenis data ke jenis data lain.

> Katalog referensi, bukan instruksi. Aturan pemakaian ada di `SKILL.md`, dan tool yang dipakai skill
> ini ada di `daftar-tools.md`.

Legenda: 🐙 = repo GitHub / open-source · 🌐 = layanan web · 💲 = berbayar / freemium · 🇮🇩 = sumber Indonesia

---

## 📑 Daftar Isi

- **👤 Identitas & Jejak Orang**
  - [Username Investigation](#username-investigation)
  - [Email Address](#email-address)
  - [Telephone Numbers](#telephone-numbers)
  - [Social Networks](#social-networks)
  - [Instant Messaging](#instant-messaging)
  - [Forums & Communities](#forums--communities)
  - [Gaming & Metaverse](#gaming--metaverse)
  - [Dating](#dating)
  - [People Search Engines](#people-search-engines)
  - [Contact Enrichment](#contact-enrichment)
  - [Identity Verification](#identity-verification)
  - [Professional & Employment](#professional--employment)
  - [Genealogy & Family Links](#genealogy--family-links)
- **📂 Catatan Publik, Bisnis & Keuangan**
  - [Public Records](#public-records)
  - [Business Records](#business-records)
  - [Financial & Fraud Intelligence](#financial--fraud-intelligence)
  - [Marketplace & E-commerce](#marketplace--e-commerce)
  - [Digital Currency](#digital-currency)
- **🌐 Infrastruktur Internet**
  - [Domain Name](#domain-name)
  - [Certificate & DNS Intelligence](#certificate--dns-intelligence)
  - [IP & MAC Address](#ip--mac-address)
  - [Cloud & Hosting](#cloud--hosting)
  - [Network & Wi-Fi](#network--wi-fi)
  - [IoT & Device Fingerprinting](#iot--device-fingerprinting)
- **🖼️ Media, Metadata & Lokasi**
  - [Images / Videos / Docs](#images--videos--docs)
  - [Metadata](#metadata)
  - [Geolocation & Mapping](#geolocation--mapping)
  - [Deepfake & Synthetic Media](#deepfake--synthetic-media)
  - [Audio & Voice Analysis](#audio--voice-analysis)
- **🧰 Lainnya**
  - [Framework All-in-One](#framework-all-in-one)
  - [Daftar Kurasi Lain](#daftar-kurasi-lain)
  - [Lindungi Data Diri Sendiri](#lindungi-data-diri-sendiri)

### 🗺️ Peta Alur Investigasi

```
Username ──► Email ──► Telephone
   │           │           │
   ▼           ▼           ▼
Social Networks / Messaging / Forums / Gaming
   │
   ▼
Images/Videos ──► Metadata ──► Geolocation ──► Deepfake check

Domain ──► Certificate & DNS ──► IP & MAC ──► Cloud / IoT / Network
   │
   ▼
Business Records ──► Public Records ──► Financial & Fraud ──► Digital Currency
```

---

# 👤 Identitas & Jejak Orang

## Username Investigation

Mencari akun dengan username yang sama di banyak situs.

| Tool | Jenis | Keterangan |
|---|---|---|
| [Sherlock](https://github.com/sherlock-project/sherlock) | 🐙 | Cek username di ratusan situs |
| [Maigret](https://github.com/soxoj/maigret) | 🐙 | Turunan Sherlock, 3.000+ situs, laporan HTML/PDF |
| [WhatsMyName](https://github.com/WebBreacher/WhatsMyName) | 🐙 | Database deteksi username ([versi web](https://whatsmyname.app/)) |
| [Blackbird](https://github.com/p1ngul1n0/blackbird) | 🐙 | Cari akun berdasarkan username / email |
| [Social Analyzer](https://github.com/qeeqbox/social-analyzer) | 🐙 | API, CLI & web app analisis profil |
| [Snoop](https://github.com/snooppr/snoop) | 🐙 | Pencarian username, kuat untuk situs Rusia/CIS |
| [socialscan](https://github.com/iojw/socialscan) | 🐙 | Cek ketersediaan username & email |
| [Nexfil](https://github.com/thewhiteh4t/nexfil) | 🐙 | Pencarian username cepat |
| [Namechk](https://namechk.com/) | 🌐 | Cek username & domain |
| [Instant Username Search](https://instantusername.com/) | 🌐 | Cek ketersediaan real-time |
| [KnowEm](https://knowem.com/) | 🌐 | Cek username di ratusan jejaring |

🔗 **Lihat juga:** [Email Address](#email-address) · [Social Networks](#social-networks) · [Gaming & Metaverse](#gaming--metaverse)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Email Address

Verifikasi email, akun terdaftar, dan kebocoran data.

| Tool | Jenis | Keterangan |
|---|---|---|
| [Holehe](https://github.com/megadose/holehe) | 🐙 | Cek email terdaftar di 120+ situs |
| [GHunt](https://github.com/mxrch/GHunt) | 🐙 | Investigasi akun Google |
| [h8mail](https://github.com/khast3x/h8mail) | 🐙 | Pencarian email di data breach |
| [theHarvester](https://github.com/laramies/theHarvester) | 🐙 | Kumpulkan email & subdomain dari domain |
| [Have I Been Pwned](https://haveibeenpwned.com/) | 🌐 | Cek email di kebocoran data |
| [Epieos](https://epieos.com/) | 🌐💲 | Reverse email lookup |
| [Hunter](https://hunter.io/) | 🌐💲 | Pola & verifikasi email perusahaan |
| [EmailRep](https://emailrep.io/) | 🌐 | Reputasi email |
| [Intelligence X](https://intelx.io/) | 🌐💲 | Pencarian leak, paste, darknet |
| [DeHashed](https://dehashed.com/) | 🌐💲 | Mesin pencari data breach |
| [LeakCheck](https://leakcheck.io/) | 🌐💲 | Cek kebocoran email/username |
| [Phonebook.cz](https://phonebook.cz/) | 🌐 | Daftar email/URL per domain |

🔗 **Lihat juga:** [Username Investigation](#username-investigation) · [Contact Enrichment](#contact-enrichment) · [Domain Name](#domain-name)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Telephone Numbers

Analisis nomor: operator, negara, jenis saluran, akun terkait.

| Tool | Jenis | Keterangan |
|---|---|---|
| [PhoneInfoga](https://github.com/sundowndev/phoneinfoga) | 🐙 | Scan nomor telepon internasional |
| [Ignorant](https://github.com/megadose/ignorant) | 🐙 | Cek nomor terdaftar di beberapa situs |
| [libphonenumber](https://github.com/google/libphonenumber) | 🐙 | Library Google: parsing & validasi nomor |
| [NumVerify](https://numverify.com/) | 🌐💲 | API validasi nomor & operator |
| [Truecaller](https://www.truecaller.com/) | 🌐 | Caller ID & laporan spam |
| [GetContact](https://www.getcontact.com/) | 🌐 | Tag nama kontak (populer di Indonesia) |
| [Sync.ME](https://sync.me/) | 🌐 | Caller ID & spam |
| [CekRekening.id](https://cekrekening.id/) | 🌐🇮🇩 | Cek rekening/nomor terlapor penipuan (Komdigi) |

🔗 **Lihat juga:** [Instant Messaging](#instant-messaging) · [Financial & Fraud Intelligence](#financial--fraud-intelligence)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Social Networks

| Tool | Jenis | Keterangan |
|---|---|---|
| [Instaloader](https://github.com/instaloader/instaloader) | 🐙 | Unduh posting & metadata Instagram |
| [Osintgram](https://github.com/Datalux/Osintgram) | 🐙 | Analisis akun Instagram |
| [snscrape](https://github.com/JustAnotherArchivist/snscrape) | 🐙 | Scraper berbagai media sosial |
| [Twint](https://github.com/twintproject/twint) | 🐙 | Scraper Twitter/X (sudah diarsipkan, referensi) |
| [Social Blade](https://socialblade.com/) | 🌐 | Statistik YouTube, TikTok, Instagram, dll |
| [Who Posted What](https://whopostedwhat.com/) | 🌐 | Pencarian posting Facebook per tanggal |
| [SOWSearch](https://www.sowsearch.info/) | 🌐 | Pencarian Facebook |
| [Wayback Machine](https://web.archive.org/) | 🌐 | Arsip profil/halaman lama |

🔗 **Lihat juga:** [Username Investigation](#username-investigation) · [Images / Videos / Docs](#images--videos--docs) · [Forums & Communities](#forums--communities)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Instant Messaging

| Tool | Jenis | Keterangan |
|---|---|---|
| [Telepathy](https://github.com/jordanwildon/Telepathy) | 🐙 | OSINT untuk channel & grup Telegram |
| [TGStat](https://tgstat.com/) | 🌐 | Katalog & statistik channel Telegram |
| [Telemetr.io](https://telemetr.io/) | 🌐 | Analitik channel Telegram |
| [Lyzem](https://lyzem.com/) | 🌐 | Mesin pencari konten Telegram |
| [Disboard](https://disboard.org/) | 🌐 | Direktori server Discord publik |
| [Discord ID Lookup](https://discord.id/) | 🌐 | Info akun dari Discord ID |

🔗 **Lihat juga:** [Telephone Numbers](#telephone-numbers) · [Forums & Communities](#forums--communities)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Forums & Communities

| Tool | Jenis | Keterangan |
|---|---|---|
| [PullPush](https://pullpush.io/) | 🌐 | Arsip & pencarian Reddit |
| [F5Bot](https://f5bot.com/) | 🌐 | Notifikasi kata kunci di Reddit / Hacker News |
| [Reddit Search](https://www.reddit.com/search/) | 🌐 | Pencarian bawaan Reddit |
| [Kaskus](https://www.kaskus.co.id/) | 🌐🇮🇩 | Forum terbesar Indonesia |
| [Hacker News Search](https://hn.algolia.com/) | 🌐 | Pencarian Hacker News |
| [Google Groups](https://groups.google.com/) | 🌐 | Arsip milis |
| [Archive.today](https://archive.ph/) | 🌐 | Snapshot halaman forum |

🔗 **Lihat juga:** [Social Networks](#social-networks) · [Username Investigation](#username-investigation)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Gaming & Metaverse

| Tool | Jenis | Keterangan |
|---|---|---|
| [SteamID I/O](https://steamid.io/) | 🌐 | Konversi & lookup Steam ID |
| [SteamDB](https://steamdb.info/) | 🌐 | Database Steam |
| [Tracker.gg](https://tracker.gg/) | 🌐 | Statistik pemain berbagai game |
| [NameMC](https://namemc.com/) | 🌐 | Riwayat username Minecraft |
| [Xbox Gamertag](https://xboxgamertag.com/) | 🌐 | Lookup gamertag Xbox |
| [PSNProfiles](https://psnprofiles.com/) | 🌐 | Profil PlayStation Network |
| [Rolimons](https://www.rolimons.com/) | 🌐 | Data pemain & item Roblox |

🔗 **Lihat juga:** [Username Investigation](#username-investigation) · [Instant Messaging](#instant-messaging)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Dating

Fokus: **verifikasi profil & deteksi romance scam / catfish**.

| Tool | Jenis | Keterangan |
|---|---|---|
| [Social Catfish](https://socialcatfish.com/) | 🌐💲 | Verifikasi identitas lawan kencan online |
| [TinEye](https://tineye.com/) | 🌐 | Cek foto profil dipakai di tempat lain |
| [Google Lens](https://lens.google/) | 🌐 | Reverse image search |
| [Yandex Images](https://yandex.com/images/) | 🌐 | Reverse image search |
| [FTC – Romance Scams](https://consumer.ftc.gov/articles/what-know-about-romance-scams) | 🌐 | Panduan mengenali romance scam |

🔗 **Lihat juga:** [Images / Videos / Docs](#images--videos--docs) · [Deepfake & Synthetic Media](#deepfake--synthetic-media) · [Financial & Fraud Intelligence](#financial--fraud-intelligence)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## People Search Engines

Kebanyakan berbasis data **Amerika Serikat** (data broker). Lihat juga [cara opt-out](#lindungi-data-diri-sendiri).

| Tool | Jenis | Keterangan |
|---|---|---|
| [Pipl](https://pipl.com/) | 🌐💲 | Identity search (bisnis) |
| [Whitepages](https://www.whitepages.com/) | 🌐💲 | Direktori orang & telepon (AS) |
| [Spokeo](https://www.spokeo.com/) | 🌐💲 | Agregator data publik (AS) |
| [TruePeopleSearch](https://www.truepeoplesearch.com/) | 🌐 | People search (AS) |
| [FastPeopleSearch](https://www.fastpeoplesearch.com/) | 🌐 | People search (AS) |
| [That's Them](https://thatsthem.com/) | 🌐 | People search (AS) |
| [PeekYou](https://www.peekyou.com/) | 🌐 | Agregator profil online |
| [Radaris](https://radaris.com/) | 🌐💲 | People search (AS) |

🔗 **Lihat juga:** [Public Records](#public-records) · [Genealogy & Family Links](#genealogy--family-links) · [Contact Enrichment](#contact-enrichment)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Contact Enrichment

Data kontak profesional (B2B / sales).

| Tool | Jenis | Keterangan |
|---|---|---|
| [Hunter](https://hunter.io/) | 🌐💲 | Email perusahaan |
| [Apollo](https://www.apollo.io/) | 🌐💲 | Database kontak B2B |
| [RocketReach](https://rocketreach.co/) | 🌐💲 | Kontak profesional |
| [Lusha](https://www.lusha.com/) | 🌐💲 | Kontak profesional |
| [Snov.io](https://snov.io/) | 🌐💲 | Email finder & verifier |
| [Phonebook.cz](https://phonebook.cz/) | 🌐 | Email per domain |
| [CrossLinked](https://github.com/m8sec/CrossLinked) | 🐙 | Susun pola nama/email karyawan dari LinkedIn |

🔗 **Lihat juga:** [Email Address](#email-address) · [Professional & Employment](#professional--employment)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Identity Verification

Layanan KYC (Know Your Customer) resmi untuk bisnis.

| Tool | Jenis | Keterangan |
|---|---|---|
| [Onfido (Entrust)](https://onfido.com/) | 🌐💲 | Verifikasi dokumen & wajah |
| [Jumio](https://www.jumio.com/) | 🌐💲 | KYC & AML |
| [Veriff](https://www.veriff.com/) | 🌐💲 | Verifikasi identitas |
| [Sumsub](https://sumsub.com/) | 🌐💲 | KYC/KYB |
| [Persona](https://withpersona.com/) | 🌐💲 | Identity platform |
| [iDenfy](https://www.idenfy.com/) | 🌐💲 | Verifikasi ID |
| [VIDA](https://vida.id/) | 🌐💲🇮🇩 | Identitas digital & e-KYC Indonesia |
| [Privy](https://privy.id/) | 🌐💲🇮🇩 | Tanda tangan & identitas digital Indonesia |

🔗 **Lihat juga:** [Deepfake & Synthetic Media](#deepfake--synthetic-media) · [Financial & Fraud Intelligence](#financial--fraud-intelligence)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Professional & Employment

| Tool | Jenis | Keterangan |
|---|---|---|
| [LinkedIn](https://www.linkedin.com/) | 🌐 | Profil profesional |
| [Glassdoor](https://www.glassdoor.com/) | 🌐 | Ulasan perusahaan & gaji |
| [GitHub Search](https://github.com/search) | 🌐 | Jejak kode & kontribusi |
| [ORCID](https://orcid.org/) | 🌐 | ID peneliti |
| [Google Scholar](https://scholar.google.com/) | 🌐 | Publikasi akademik |
| [SINTA](https://sinta.kemdiktisaintek.go.id/) | 🌐🇮🇩 | Profil peneliti & dosen Indonesia |
| [PDDikti](https://pddikti.kemdiktisaintek.go.id/) | 🌐🇮🇩 | Data mahasiswa, dosen, perguruan tinggi |
| [CrossLinked](https://github.com/m8sec/CrossLinked) | 🐙 | Enumerasi karyawan via mesin pencari |

🔗 **Lihat juga:** [Contact Enrichment](#contact-enrichment) · [Business Records](#business-records)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Genealogy & Family Links

| Tool | Jenis | Keterangan |
|---|---|---|
| [FamilySearch](https://www.familysearch.org/) | 🌐 | Arsip silsilah gratis terbesar |
| [Ancestry](https://www.ancestry.com/) | 🌐💲 | Silsilah & catatan historis |
| [MyHeritage](https://www.myheritage.com/) | 🌐💲 | Pohon keluarga |
| [Geni](https://www.geni.com/) | 🌐 | Pohon keluarga kolaboratif |
| [WikiTree](https://www.wikitree.com/) | 🌐 | Pohon keluarga wiki |
| [Find a Grave](https://www.findagrave.com/) | 🌐 | Data makam |
| [BillionGraves](https://billiongraves.com/) | 🌐 | Foto & data nisan |

🔗 **Lihat juga:** [People Search Engines](#people-search-engines) · [Public Records](#public-records)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

# 📂 Catatan Publik, Bisnis & Keuangan

## Public Records

| Tool | Jenis | Keterangan |
|---|---|---|
| [Direktori Putusan MA](https://putusan3.mahkamahagung.go.id/) | 🌐🇮🇩 | Putusan pengadilan Indonesia |
| [JDIH BPK](https://peraturan.bpk.go.id/) | 🌐🇮🇩 | Database peraturan Indonesia |
| [LPSE / INAPROC](https://inaproc.id/) | 🌐🇮🇩 | Pengadaan barang/jasa pemerintah |
| [Satu Data Indonesia](https://data.go.id/) | 🌐🇮🇩 | Portal data terbuka pemerintah |
| [CourtListener](https://www.courtlistener.com/) | 🌐 | Dokumen pengadilan AS |
| [PACER](https://pacer.uscourts.gov/) | 🌐💲 | Pengadilan federal AS |
| [Wayback Machine](https://web.archive.org/) | 🌐 | Arsip halaman lama |

🔗 **Lihat juga:** [Business Records](#business-records) · [Genealogy & Family Links](#genealogy--family-links)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Business Records

| Tool | Jenis | Keterangan |
|---|---|---|
| [AHU Online](https://ahu.go.id/) | 🌐🇮🇩 | Badan hukum PT/CV/yayasan (Kemenkum) |
| [OSS](https://oss.go.id/) | 🌐🇮🇩 | Perizinan berusaha (NIB) |
| [OpenCorporates](https://opencorporates.com/) | 🌐 | Database perusahaan global |
| [SEC EDGAR](https://www.sec.gov/edgar/search/) | 🌐 | Laporan perusahaan terbuka AS |
| [UK Companies House](https://find-and-update.company-information.service.gov.uk/) | 🌐 | Registri perusahaan Inggris |
| [ICIJ Offshore Leaks](https://offshoreleaks.icij.org/) | 🌐 | Panama/Pandora Papers |
| [LittleSis](https://littlesis.org/) | 🌐 | Peta relasi tokoh & korporasi |
| [IDX](https://www.idx.co.id/) | 🌐🇮🇩 | Laporan emiten Bursa Efek Indonesia |

🔗 **Lihat juga:** [Public Records](#public-records) · [Financial & Fraud Intelligence](#financial--fraud-intelligence) · [Domain Name](#domain-name)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Financial & Fraud Intelligence

| Tool | Jenis | Keterangan |
|---|---|---|
| [CekRekening.id](https://cekrekening.id/) | 🌐🇮🇩 | Rekening terlapor penipuan |
| [OJK – Investasi Ilegal](https://www.ojk.go.id/) | 🌐🇮🇩 | Daftar pinjol/investasi berizin & ilegal (Satgas PASTI) |
| [OpenSanctions](https://www.opensanctions.org/) | 🌐 | Database sanksi & PEP |
| [OFAC Sanctions Search](https://sanctionssearch.ofac.treas.gov/) | 🌐 | Daftar sanksi AS |
| [ICIJ Offshore Leaks](https://offshoreleaks.icij.org/) | 🌐 | Entitas offshore |
| [ScamAdviser](https://www.scamadviser.com/) | 🌐 | Cek reputasi situs toko |
| [AbuseIPDB](https://www.abuseipdb.com/) | 🌐 | Laporan IP penipuan/serangan |

🔗 **Lihat juga:** [Digital Currency](#digital-currency) · [Marketplace & E-commerce](#marketplace--e-commerce) · [Telephone Numbers](#telephone-numbers)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Marketplace & E-commerce

| Tool | Jenis | Keterangan |
|---|---|---|
| [Google Lens](https://lens.google/) | 🌐 | Cari sumber foto produk |
| [Keepa](https://keepa.com/) | 🌐💲 | Riwayat harga Amazon |
| [CamelCamelCamel](https://camelcamelcamel.com/) | 🌐 | Riwayat harga Amazon |
| [eBay Advanced Search](https://www.ebay.com/sch/ebayadvsearch) | 🌐 | Pencarian listing & penjual |
| [ScamAdviser](https://www.scamadviser.com/) | 🌐 | Reputasi toko online |
| [BuiltWith](https://builtwith.com/) | 🌐 | Teknologi di balik toko online |

🔗 **Lihat juga:** [Financial & Fraud Intelligence](#financial--fraud-intelligence) · [Images / Videos / Docs](#images--videos--docs)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Digital Currency

| Tool | Jenis | Keterangan |
|---|---|---|
| [Blockchain.com Explorer](https://www.blockchain.com/explorer) | 🌐 | Explorer Bitcoin |
| [Mempool.space](https://mempool.space/) | 🌐🐙 | Explorer Bitcoin open-source |
| [Etherscan](https://etherscan.io/) | 🌐 | Explorer Ethereum |
| [Blockchair](https://blockchair.com/) | 🌐 | Explorer multi-chain |
| [WalletExplorer](https://www.walletexplorer.com/) | 🌐 | Clustering wallet Bitcoin |
| [OXT](https://oxt.me/) | 🌐 | Analisis transaksi Bitcoin |
| [Breadcrumbs](https://www.breadcrumbs.app/) | 🌐💲 | Visualisasi aliran dana |
| [Arkham Intelligence](https://intel.arkm.com/) | 🌐 | Atribusi entitas on-chain |

🔗 **Lihat juga:** [Financial & Fraud Intelligence](#financial--fraud-intelligence)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

# 🌐 Infrastruktur Internet

## Domain Name

| Tool | Jenis | Keterangan |
|---|---|---|
| [Amass](https://github.com/owasp-amass/amass) | 🐙 | Enumerasi subdomain & attack surface |
| [Subfinder](https://github.com/projectdiscovery/subfinder) | 🐙 | Subdomain passive |
| [theHarvester](https://github.com/laramies/theHarvester) | 🐙 | Subdomain, email, host |
| [who.is](https://who.is/) | 🌐 | WHOIS lookup |
| [DomainTools Whois](https://whois.domaintools.com/) | 🌐💲 | WHOIS & riwayat |
| [ViewDNS.info](https://viewdns.info/) | 🌐 | Reverse IP/WHOIS, riwayat DNS |
| [SecurityTrails](https://securitytrails.com/) | 🌐💲 | Riwayat DNS & subdomain |
| [urlscan.io](https://urlscan.io/) | 🌐 | Scan & screenshot URL |
| [BuiltWith](https://builtwith.com/) | 🌐 | Teknologi website |
| [PANDI WHOIS](https://pandi.id/) | 🌐🇮🇩 | Registry domain .id |

🔗 **Lihat juga:** [Certificate & DNS Intelligence](#certificate--dns-intelligence) · [IP & MAC Address](#ip--mac-address) · [Business Records](#business-records)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Certificate & DNS Intelligence

| Tool | Jenis | Keterangan |
|---|---|---|
| [crt.sh](https://crt.sh/) | 🌐 | Certificate Transparency logs |
| [Cert Spotter](https://sslmate.com/certspotter/) | 🌐 | Monitoring sertifikat |
| [Censys](https://search.censys.io/) | 🌐💲 | Sertifikat & host |
| [DNSDumpster](https://dnsdumpster.com/) | 🌐 | Peta DNS domain |
| [dnsx](https://github.com/projectdiscovery/dnsx) | 🐙 | DNS toolkit cepat |
| [dnsrecon](https://github.com/darkoperator/dnsrecon) | 🐙 | Enumerasi DNS |
| [MassDNS](https://github.com/blechschmidt/massdns) | 🐙 | Resolver DNS massal |
| [MXToolbox](https://mxtoolbox.com/) | 🌐 | MX, SPF, DMARC, blacklist |
| [DNSChecker](https://dnschecker.org/) | 🌐 | Propagasi DNS global |

🔗 **Lihat juga:** [Domain Name](#domain-name) · [IP & MAC Address](#ip--mac-address)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## IP & MAC Address

| Tool | Jenis | Keterangan |
|---|---|---|
| [IPinfo](https://ipinfo.io/) | 🌐 | Geolokasi, ASN, ISP |
| [AbuseIPDB](https://www.abuseipdb.com/) | 🌐 | Reputasi IP |
| [GreyNoise](https://viz.greynoise.io/) | 🌐 | Noise scanner internet |
| [Hurricane Electric BGP](https://bgp.he.net/) | 🌐 | ASN, prefix, peering |
| [VirusTotal](https://www.virustotal.com/) | 🌐 | Reputasi IP/URL/file |
| [Shodan](https://www.shodan.io/) | 🌐💲 | Port & banner per IP |
| [MAC Vendors](https://macvendors.com/) | 🌐 | Vendor dari MAC address |
| [MAC Lookup](https://maclookup.app/) | 🌐 | Database OUI |

🔗 **Lihat juga:** [Cloud & Hosting](#cloud--hosting) · [IoT & Device Fingerprinting](#iot--device-fingerprinting) · [Network & Wi-Fi](#network--wi-fi)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Cloud & Hosting

| Tool | Jenis | Keterangan |
|---|---|---|
| [cloud_enum](https://github.com/initstring/cloud_enum) | 🐙 | Enumerasi aset AWS/Azure/GCP |
| [S3Scanner](https://github.com/sa7mon/S3Scanner) | 🐙 | Cek bucket S3 terbuka |
| [Cloudlist](https://github.com/projectdiscovery/cloudlist) | 🐙 | Daftar aset cloud milik sendiri |
| [GrayhatWarfare](https://buckets.grayhatwarfare.com/) | 🌐💲 | Pencarian bucket publik |
| [ScoutSuite](https://github.com/nccgroup/ScoutSuite) | 🐙 | Audit konfigurasi cloud |
| [HostingChecker](https://hostingchecker.com/) | 🌐 | Cek penyedia hosting |

🔗 **Lihat juga:** [IP & MAC Address](#ip--mac-address) · [Domain Name](#domain-name)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Network & Wi-Fi

| Tool | Jenis | Keterangan |
|---|---|---|
| [WiGLE](https://wigle.net/) | 🌐 | Peta jaringan Wi-Fi global |
| [Nmap](https://nmap.org/) | 🐙 | Network scanner |
| [Masscan](https://github.com/robertdavidgraham/masscan) | 🐙 | Port scanner sangat cepat |
| [ZMap](https://github.com/zmap/zmap) | 🐙 | Internet-wide scanner |
| [Wireshark](https://www.wireshark.org/) | 🐙 | Analisis paket |
| [Kismet](https://www.kismetwireless.net/) | 🐙 | Deteksi Wi-Fi/Bluetooth |
| [Aircrack-ng](https://www.aircrack-ng.org/) | 🐙 | Audit keamanan Wi-Fi (jaringan sendiri) |

🔗 **Lihat juga:** [IP & MAC Address](#ip--mac-address) · [IoT & Device Fingerprinting](#iot--device-fingerprinting)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## IoT & Device Fingerprinting

| Tool | Jenis | Keterangan |
|---|---|---|
| [Shodan](https://www.shodan.io/) | 🌐💲 | Mesin pencari perangkat terhubung |
| [Censys](https://search.censys.io/) | 🌐💲 | Host & layanan |
| [ZoomEye](https://www.zoomeye.org/) | 🌐💲 | Cyberspace search |
| [FOFA](https://en.fofa.info/) | 🌐💲 | Cyberspace search |
| [ONYPHE](https://www.onyphe.io/) | 🌐💲 | Cyber defense search |
| [Criminal IP](https://www.criminalip.io/) | 🌐💲 | Threat intel & aset |
| [Nuclei](https://github.com/projectdiscovery/nuclei) | 🐙 | Scanner berbasis template |
| [httpx](https://github.com/projectdiscovery/httpx) | 🐙 | Fingerprint web server |

🔗 **Lihat juga:** [Network & Wi-Fi](#network--wi-fi) · [IP & MAC Address](#ip--mac-address)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

# 🖼️ Media, Metadata & Lokasi

## Images / Videos / Docs

| Tool | Jenis | Keterangan |
|---|---|---|
| [Google Lens](https://lens.google/) | 🌐 | Reverse image search |
| [TinEye](https://tineye.com/) | 🌐 | Reverse image search |
| [Yandex Images](https://yandex.com/images/) | 🌐 | Reverse image search |
| [Bing Visual Search](https://www.bing.com/visualsearch) | 🌐 | Reverse image search |
| [InVID-WeVerify](https://www.invid-project.eu/tools-and-services/invid-verification-plugin/) | 🌐 | Plugin verifikasi video |
| [FotoForensics](https://fotoforensics.com/) | 🌐 | Error Level Analysis |
| [Forensically](https://29a.ch/photo-forensics/) | 🌐 | Forensik foto di browser |
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | 🐙 | Unduh video untuk arsip |
| [Amnesty YouTube DataViewer](https://citizenevidence.amnestyusa.org/) | 🌐 | Waktu upload & thumbnail |

🔗 **Lihat juga:** [Metadata](#metadata) · [Geolocation & Mapping](#geolocation--mapping) · [Deepfake & Synthetic Media](#deepfake--synthetic-media)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Metadata

| Tool | Jenis | Keterangan |
|---|---|---|
| [ExifTool](https://exiftool.org/) | 🐙 | Baca/tulis metadata segala jenis file |
| [Metagoofil](https://github.com/opsdisk/metagoofil) | 🐙 | Ambil metadata dokumen publik suatu domain |
| [FOCA](https://github.com/ElevenPaths/FOCA) | 🐙 | Metadata dokumen (Windows) |
| [MAT2](https://0xacab.org/jvoisin/mat2) | 🐙 | **Hapus** metadata dari file |
| [Jimpl](https://jimpl.com/) | 🌐 | EXIF viewer online |
| [Metadata2Go](https://www.metadata2go.com/) | 🌐 | Metadata viewer online |

🔗 **Lihat juga:** [Images / Videos / Docs](#images--videos--docs) · [Geolocation & Mapping](#geolocation--mapping)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Geolocation & Mapping

| Tool | Jenis | Keterangan |
|---|---|---|
| [Google Earth](https://earth.google.com/) | 🌐 | Citra satelit & 3D |
| [SunCalc](https://www.suncalc.org/) | 🌐 | Posisi matahari → perkiraan waktu/arah |
| [Overpass Turbo](https://overpass-turbo.eu/) | 🌐 | Query fitur OpenStreetMap |
| [Sentinel Hub EO Browser](https://apps.sentinel-hub.com/eo-browser/) | 🌐 | Citra satelit gratis |
| [PeakVisor](https://peakvisor.com/) | 🌐 | Identifikasi gunung dari foto |
| [Mapillary](https://www.mapillary.com/) | 🌐 | Foto jalanan crowdsourced |

🔗 **Lihat juga:** [Metadata](#metadata) · [Images / Videos / Docs](#images--videos--docs)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Deepfake & Synthetic Media

| Tool | Jenis | Keterangan |
|---|---|---|
| [Hive AI Detector](https://hivemoderation.com/ai-generated-content-detection) | 🌐 | Deteksi gambar/teks AI |
| [Sightengine](https://sightengine.com/detect-ai-generated-images) | 🌐💲 | Deteksi gambar AI & deepfake |
| [AI or Not](https://www.aiornot.com/) | 🌐💲 | Deteksi gambar/audio AI |
| [Deepware Scanner](https://scanner.deepware.ai/) | 🌐 | Deteksi video deepfake |
| [InVID-WeVerify](https://www.invid-project.eu/tools-and-services/invid-verification-plugin/) | 🌐 | Analisis keyframe video |
| [Content Credentials (C2PA)](https://contentcredentials.org/verify) | 🌐 | Cek tanda asal-usul konten |
| [FotoForensics](https://fotoforensics.com/) | 🌐 | Deteksi manipulasi foto |

🔗 **Lihat juga:** [Images / Videos / Docs](#images--videos--docs) · [Audio & Voice Analysis](#audio--voice-analysis) · [Identity Verification](#identity-verification)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Audio & Voice Analysis

| Tool | Jenis | Keterangan |
|---|---|---|
| [Audacity](https://www.audacityteam.org/) | 🐙 | Editor & analisis audio |
| [Sonic Visualiser](https://www.sonicvisualiser.org/) | 🐙 | Spektrogram & analisis detail |
| [Spek](https://www.spek.cc/) | 🐙 | Spektrum analyzer |
| [Praat](https://www.fon.hum.uva.nl/praat/) | 🐙 | Analisis fonetik suara |
| [Whisper](https://github.com/openai/whisper) | 🐙 | Transkripsi audio multibahasa |
| [Shazam](https://www.shazam.com/) | 🌐 | Identifikasi lagu |
| [ACRCloud](https://www.acrcloud.com/) | 🌐💲 | Audio fingerprinting |

🔗 **Lihat juga:** [Deepfake & Synthetic Media](#deepfake--synthetic-media) · [Images / Videos / Docs](#images--videos--docs)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

# 🧰 Lainnya

## Framework All-in-One

| Tool | Jenis | Keterangan |
|---|---|---|
| [SpiderFoot](https://github.com/smicallef/spiderfoot) | 🐙 | Otomasi OSINT 200+ modul |
| [recon-ng](https://github.com/lanmaster53/recon-ng) | 🐙 | Framework recon modular |
| [Maltego](https://www.maltego.com/) | 🌐💲 | Analisis graf relasi |
| [OSINT Framework](https://osintframework.com/) | 🌐 | Peta tools interaktif |
| [IntelTechniques Tools](https://inteltechniques.com/tools/) | 🌐 | Kumpulan search tools |

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Daftar Kurasi Lain

- [jivoi/awesome-osint](https://github.com/jivoi/awesome-osint)
- [edwardtay/awesome-osint](https://github.com/edwardtay/awesome-osint)
- [Jieyab89/OSINT-Cheat-sheet-](https://github.com/Jieyab89/OSINT-Cheat-sheet-) 🇮🇩
- [cipher387/osint_stuff_tool_collection](https://github.com/cipher387/osint_stuff_tool_collection)
- [cipher387/OSINT-Github-profiles](https://github.com/cipher387/OSINT-Github-profiles)
- [wddadk/Offensive-OSINT-Tools](https://github.com/wddadk/Offensive-OSINT-Tools)
- [Ph055a/OSINT_Collection](https://github.com/Ph055a/OSINT_Collection)

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

## Lindungi Data Diri Sendiri

Pakai tools di atas untuk **mengaudit jejak digital sendiri**, lalu bersihkan:

- Cek kebocoran akun di [Have I Been Pwned](https://haveibeenpwned.com/) dan aktifkan 2FA.
- Hapus metadata foto sebelum upload dengan [MAT2](https://0xacab.org/jvoisin/mat2) atau [ExifTool](https://exiftool.org/).
- Minta penghapusan hasil pencarian lewat [Google "Results about you"](https://myactivity.google.com/results-about-you).
- Panduan opt-out data broker: [Big Ass Data Broker Opt-Out List](https://github.com/yaelwrites/Big-Ass-Data-Broker-Opt-Out-List).
- Hak subjek data di Indonesia: **UU No. 27/2022 (UU PDP)**.

[⬆ Kembali ke Daftar Isi](#-daftar-isi)

---

<sub>Disusun untuk edukasi & riset keamanan. Status tools bisa berubah (diarsipkan, berbayar, atau ganti URL), jadi cek ulang sebelum dipakai.</sub>
