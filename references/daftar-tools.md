# Daftar tool dan kegunaannya

**Skrip** berarti dipanggil otomatis. **Perintah** berarti dijalankan agent. **Manual** berarti
dibuka user di browser atau aplikasi. Semua baris "milik sendiri" hanya untuk data, akun, atau
aset user. Cek yang sudah terpasang dengan `scripts/cek_tools.py`.

## Mode A: diri sendiri

| Kelompok | Tool | Cara | Untuk apa |
|---|---|---|---|
| Username | Sherlock, Maigret, tookie-osint | Skrip (`audit_diri.py`) | akun dengan username sendiri |
| | WhatsMyName, Blackbird, Social Analyzer, Snoop, socialscan, Nexfil | Perintah / manual | pembanding bila hasil di atas meragukan |
| Email | Have I Been Pwned | Skrip (`audit_diri.py`) | kebocoran email sendiri |
| | Holehe, GHunt | Perintah | situs tempat email sendiri terdaftar, jejak publik akun Google sendiri |
| | h8mail, Epieos, EmailRep, Intelligence X, DeHashed, LeakCheck | Manual | pembanding kebocoran, hanya email sendiri |
| | Hunter | Manual | pola email di domain sendiri |
| Nomor HP, nama, email | Browser Hermes atau `web_search` | Skrip (`browser_hermes.py`, `audit_diri.py`) | halaman yang memuat nomor sendiri |
| | GetContact, Truecaller | Manual | tag nama nomor sendiri, dan cara menghapusnya |
| | PhoneInfoga, Ignorant, NumVerify | Perintah / manual | info nomor sendiri |
| | CekRekening.id | Manual | cek rekening/nomor yang dilaporkan menipu |
| Media sosial | Instaloader | Perintah | arsip akun Instagram sendiri |
| | Social Blade, TGStat, Telepathy | Manual / perintah | statistik akun atau channel sendiri |
| | snscrape | Perintah | arsip posting sendiri, sering rusak karena perubahan situs |
| Pencarian orang | Pipl, Whitepages, Spokeo, TruePeopleSearch | Manual | cek data sendiri lalu ajukan opt-out (data AS) |
| Foto | ExifTool atau Pillow | Skrip (`metadata_foto.py`) | metadata foto sendiri |
| | MAT2 | Perintah | menghapus metadata file apa pun |
| | Google Lens, TinEye, Yandex Images | Manual | cari foto sendiri yang dipakai akun palsu |
| | FotoForensics, Hive, Deepware, Sightengine | Manual | cek foto/video sendiri yang dimanipulasi |
| | FOCA | Manual | metadata dokumen di situs sendiri |
| Audio | Audacity, Whisper | Manual / perintah | memeriksa dan mentranskrip rekaman sendiri |
| Peta | geo-sleuth | Perintah | apakah lokasi foto sendiri bisa ditebak |
| | Google Earth, SunCalc, Overpass Turbo, Mapillary | Manual | pencocokan, lihat `geolokasi.md` |
| Domain sendiri | Amass, Subfinder, crt.sh, DNSDumpster, dnsx, SecurityTrails, urlscan.io, PANDI | Perintah / manual | subdomain dan DNS milik sendiri |
| Jaringan sendiri | Nmap, Masscan, Wireshark, Aircrack-ng, Nuclei, Shodan, Censys, WiGLE | Perintah / manual | port terbuka dan keamanan Wi-Fi sendiri |
| Cloud sendiri | cloud_enum, S3Scanner, ScoutSuite, GrayhatWarfare | Perintah / manual | penyimpanan yang tidak sengaja publik |
| Kripto | Etherscan, Blockchair, WalletExplorer, Arkham | Manual | apa yang terlihat dari dompet sendiri |
| Framework | SpiderFoot, recon-ng, Maltego, OSINT Framework | Perintah / manual | audit aset sendiri yang lebih luas |

Memindai domain, jaringan, atau cloud orang lain tanpa izin bisa melanggar UU ITE.

## Mode C: laporan insiden

| Tool | Cara | Untuk apa |
|---|---|---|
| RDAP (data pendaftaran domain dan IP), urlscan.io | Skrip (`laporan_insiden.py`) | umur domain, hosting, kontak pemblokiran situs pelaku |
| `web_search` + `--tautan` | Skrip | keluhan korban lain tentang nomor, username, atau aplikasi |
| AduanNomor.id, CekRekening.id, SIPASTI, IASC | Manual | cek dan laporkan nomor, rekening, pinjol |
| crt.sh, DNSDumpster, VirusTotal | Manual | situs lain di domain pelaku, reputasi tautan |
| GetContact, Truecaller | Manual | hanya melihat apakah nomor ditandai penipu/spam |
| Etherscan, Blockchair, WalletExplorer | Manual | aliran dana ke dompet pelaku, untuk polisi |
| Hive, Deepware, FotoForensics | Manual | foto/video korban yang dimanipulasi untuk memeras |
| Whisper | Perintah | transkrip rekaman telepon ancaman |

## Mode B: tokoh publik

| Tool | Cara | Untuk apa |
|---|---|---|
| Wikidata, Wikipedia, Wikimedia Commons | Skrip (`tokoh_publik.py`) | biodata, rangkuman, foto berlisensi |
| GDELT | Skrip (`tokoh_publik.py`) | pencarian berita cadangan |
| `cek_tautan.py` | Skrip | memastikan tautan berita asli |
| PDDikti, SINTA | Manual | pendidikan dan publikasi dosen/peneliti |
| AHU Online, OSS | Manual | badan usaha yang terkait jabatannya |
| Direktori Putusan MA | Manual | perkara yang memang diberitakan |
| Social Blade, TGStat | Manual | statistik akun resmi |
| TinEye, FotoForensics, Hive, Deepware | Manual | cek keaslian foto/video yang beredar |

## Tidak dipakai

- **Osintgram** dan scraping Facebook/Instagram/TikTok/X: butuh login, melanggar ketentuan, dan
  dibuat untuk menggali akun orang lain. Untuk akun sendiri, pakai fitur unduh data resmi.
- **Pengenalan wajah** dan pencarian lokasi foto orang lain.
