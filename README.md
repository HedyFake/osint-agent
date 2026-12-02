# 🛡️ OSINT Agent — Audit Jejak Digital

Skill/plugin (Hermes / Claude Code) untuk **mengaudit jejak digital diri sendiri**:
apa saja data pribadi Anda yang bisa ditemukan orang lain di internet, seberapa
berbahaya, dan bagaimana cara menutupnya.

> ⚠️ **Hanya untuk data Anda sendiri**, atau orang yang sudah memberi izin
> tertulis. Skrip menolak berjalan tanpa `--i-am-the-subject` atau
> `--consent-file`.

## Fitur

| Langkah | Alat | Keterangan |
|---|---|---|
| Cek username | [Sherlock](https://github.com/sherlock-project/sherlock) | Akun dengan username Anda di ratusan situs (opsional) |
| Pencarian web | Google Custom Search JSON API | Nama, email, nomor HP (08…, +62…, 08xx-xxxx-xxxx), alamat, username; 1–10 halaman per kueri |
| Deteksi kebocoran | requests + BeautifulSoup4 | Membuka halaman hasil (taat `robots.txt`) dan mendeteksi data pribadi yang terbuka |
| Kebocoran email | [Have I Been Pwned](https://haveibeenpwned.com) API | Daftar breach yang memuat email Anda (opsional) |
| Laporan | `REPORT.md` | Temuan per tingkat risiko + cara menutup per situs |

Tingkat risiko:
- **TINGGI** — nomor HP, alamat rumah, tanggal lahir
- **SEDANG** — email
- **RENDAH** — nama, username

Yang **sengaja tidak** dilakukan: mengunduh foto, pengenalan wajah, geolokasi
foto, dan login/scraping Facebook, Instagram, LinkedIn, TikTok, X (melanggar
ToS — halaman mereka hanya dinilai dari judul + snippet hasil pencarian).

## Struktur

```
osint-agent/
├── README.md
├── SKILL.md                       ← manifest skill (name: osint-agent)
├── scripts/footprint_audit.py     ← skrip audit
├── references/REMEDIATION.md      ← cara menghapus data per platform
└── templates/subject.example.json ← contoh data subjek
```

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

## Setelah audit

Ikuti [`references/REMEDIATION.md`](references/REMEDIATION.md): Google
*Results about you*, pengaturan privasi Facebook/Instagram/LinkedIn,
permintaan penghapusan berdasarkan UU PDP No. 27/2022, dan langkah setelah
email bocor. Ulangi audit 1–2 bulan sekali.

## Lisensi

MIT
