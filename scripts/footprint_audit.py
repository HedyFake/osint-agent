#!/usr/bin/env python3
"""
footprint_audit.py — Audit jejak digital DIRI SENDIRI (atau subjek yang
sudah memberi izin tertulis).

Yang dilakukan:
  1. Cek username milik subjek di ratusan situs (Sherlock, jika terpasang).
  2. Cari nama / email / nomor HP / alamat subjek via Google Custom Search
     API resmi (bukan scraping halaman Google).
  3. Buka setiap halaman hasil (taat robots.txt) dengan requests +
     BeautifulSoup4, lalu cek data pribadi mana yang TERBUKA di halaman itu.
  4. Cek kebocoran email di Have I Been Pwned (jika ada API key).
  5. Tulis REPORT.md berisi temuan + langkah penghapusan.

Yang sengaja TIDAK dilakukan:
  - mengunduh foto, pengenalan wajah, atau geolokasi foto subjek;
  - login / scraping Facebook & Instagram (melanggar ToS); halaman mereka
    hanya dicatat dari snippet hasil pencarian.

Pemakaian:
  python3 -I footprint_audit.py --config subject.json --i-am-the-subject
  python3 -I footprint_audit.py --config subject.json --consent-file izin.pdf

Env opsional:
  GOOGLE_API_KEY, GOOGLE_CX   → pencarian otomatis (Custom Search JSON API)
  HIBP_API_KEY                → cek kebocoran email
"""
import argparse
import datetime
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time
import urllib.robotparser
from urllib.parse import quote_plus, urlparse

import requests
from bs4 import BeautifulSoup

UA = "osint-agent/1.0 (self-audit; +https://github.com/sherlock-project)"
CSE_ENDPOINT = "https://www.googleapis.com/customsearch/v1"
HIBP_ENDPOINT = "https://haveibeenpwned.com/api/v3/breachedaccount/{}"

# Domain yang tidak di-fetch (butuh login / ToS melarang scraping).
NO_FETCH = ("facebook.com", "instagram.com", "linkedin.com", "tiktok.com",
            "x.com", "twitter.com", "threads.net")

SEVERITY = {"phone": "TINGGI", "address": "TINGGI", "birthdate": "TINGGI",
            "email": "SEDANG", "username": "RENDAH", "name": "RENDAH"}

REMEDIATION = {
    "facebook.com": "Facebook → Settings & privacy → Privacy Center → atur "
                    "'Who can see your friends list / contact info' ke Only me; "
                    "nonaktifkan 'Do you want search engines outside of Facebook to link to your profile'.",
    "instagram.com": "Instagram → Settings → Account privacy → Private account; "
                     "hapus nomor HP/email dari bio dan tombol kontak.",
    "linkedin.com": "LinkedIn → Settings → Visibility → Edit public profile → "
                    "sembunyikan bagian yang tidak perlu publik.",
    "google": "Google 'Results about you' (myactivity.google.com/results-about-you) "
              "untuk meminta penghapusan hasil berisi nomor HP, email, alamat rumah.",
    "default": "Hubungi admin situs / gunakan formulir penghapusan data; setelah "
               "dihapus, minta Google memperbarui cache lewat "
               "search.google.com/search-console/remove-outdated-content.",
}


# ───────────────────────── helpers ─────────────────────────

def log(msg):
    print(msg, file=sys.stderr)


def phone_variants(raw: str):
    """0812-3456-7890 → {'081234567890', '6281234567890'} (digit saja)."""
    d = re.sub(r"\D", "", raw)
    if d.startswith("0"):
        nat = d[1:]
    elif d.startswith("62"):
        nat = d[2:]
    else:
        nat = d
    return {"0" + nat, "62" + nat}


def phone_query_forms(raw: str):
    d = re.sub(r"\D", "", raw)
    nat = d[1:] if d.startswith("0") else d[2:] if d.startswith("62") else d
    return ["0" + nat, "+62" + nat, f"0{nat[:3]}-{nat[3:7]}-{nat[7:]}"]


def norm_text(s: str):
    return re.sub(r"\s+", " ", s).strip().lower()


def find_exposures(text: str, subject: dict):
    """Kembalikan daftar jenis data pribadi subjek yang muncul di teks."""
    found = []
    low = norm_text(text)
    if subject.get("full_name") and norm_text(subject["full_name"]) in low:
        found.append("name")
    for e in subject.get("emails", []):
        if e.lower() in low:
            found.append("email")
            break
    wanted = set()
    for p in subject.get("phones", []):
        wanted |= phone_variants(p)
    for cand in re.findall(r"\+?\d[\d\s\-().]{8,}\d", text):
        if phone_variants(cand) & wanted:
            found.append("phone")
            break
    for a in subject.get("addresses", []):
        if norm_text(a) in low:
            found.append("address")
            break
    for b in subject.get("birthdates", []):
        if norm_text(b) in low:
            found.append("birthdate")
            break
    for u in subject.get("usernames", []):
        if re.search(rf"(?<![\w.]){re.escape(u.lower())}(?![\w])", low):
            found.append("username")
            break
    return found


_robots = {}


def allowed_by_robots(url: str):
    p = urlparse(url)
    base = f"{p.scheme}://{p.netloc}"
    if base not in _robots:
        rp = urllib.robotparser.RobotFileParser(base + "/robots.txt")
        try:
            rp.read()
        except Exception:
            rp = None
        _robots[base] = rp
    rp = _robots[base]
    return True if rp is None else rp.can_fetch(UA, url)


def fetch_text(url: str):
    r = requests.get(url, headers={"User-Agent": UA}, timeout=15)
    r.raise_for_status()
    if "html" not in r.headers.get("Content-Type", ""):
        return ""
    soup = BeautifulSoup(r.text, "html.parser")
    for t in soup(["script", "style", "noscript"]):
        t.decompose()
    return soup.get_text(" ")


# ───────────────────────── modules ─────────────────────────

def run_sherlock(usernames, outdir: pathlib.Path):
    exe = shutil.which("sherlock")
    if not exe:
        log("[!] sherlock tidak ditemukan — lewati cek username "
            "(pipx install sherlock-project)")
        return {}
    res = {}
    for u in usernames:
        out = outdir / f"sherlock_{u}.txt"
        log(f"[*] sherlock {u}")
        subprocess.run([exe, u, "--print-found", "--output", str(out)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                       timeout=900)
        urls = []
        if out.exists():
            urls = [l.strip() for l in out.read_text().splitlines()
                    if l.startswith("http")]
        res[u] = urls
    return res


def build_queries(subject):
    q = []
    name = subject.get("full_name")
    if name:
        q.append(f'"{name}"')
        city = subject.get("city")
        if city:
            q.append(f'"{name}" "{city}"')
        for site in ("facebook.com", "instagram.com", "linkedin.com"):
            q.append(f'"{name}" site:{site}')
        q.append(f'"{name}" filetype:pdf')
    for e in subject.get("emails", []):
        q.append(f'"{e}"')
    for p in subject.get("phones", []):
        q.append(" OR ".join(f'"{v}"' for v in phone_query_forms(p)))
    for a in subject.get("addresses", []):
        q.append(f'"{a}"')
    for u in subject.get("usernames", []):
        q.append(f'"{u}"')
    return q


def cse_search(query, pages, key, cx):
    results = []
    for page in range(pages):  # CSE: maksimal 10 halaman × 10 hasil
        start = page * 10 + 1
        if start > 91:
            break
        r = requests.get(CSE_ENDPOINT, params={
            "key": key, "cx": cx, "q": query, "num": 10, "start": start,
        }, timeout=15)
        if r.status_code != 200:
            log(f"[!] CSE HTTP {r.status_code}: {r.text[:150]}")
            break
        items = r.json().get("items", [])
        results += [{"title": i.get("title"), "link": i.get("link"),
                     "snippet": i.get("snippet", "")} for i in items]
        if len(items) < 10:
            break
        time.sleep(1)
    return results


def hibp_check(email, key):
    r = requests.get(HIBP_ENDPOINT.format(quote_plus(email)),
                     params={"truncateResponse": "false"},
                     headers={"hibp-api-key": key, "user-agent": UA},
                     timeout=15)
    if r.status_code == 404:
        return []
    r.raise_for_status()
    return [{"name": b["Name"], "date": b.get("BreachDate"),
             "data": b.get("DataClasses", [])} for b in r.json()]


# ───────────────────────── report ─────────────────────────

def remediation_for(url):
    host = urlparse(url).netloc.lower()
    for dom, tip in REMEDIATION.items():
        if dom in host:
            return tip
    return REMEDIATION["default"]


def write_report(outdir, subject, sherlock, findings, manual_links, breaches):
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    rank = {"TINGGI": 0, "SEDANG": 1, "RENDAH": 2}
    rows = []
    for f in findings:
        if not f["exposed"]:
            continue
        sev = min((SEVERITY[e] for e in f["exposed"]), key=rank.get)
        rows.append((sev, f))
    rows.sort(key=lambda r: rank[r[0]])

    L = [f"# Laporan Audit Jejak Digital — {ts}", "",
         f"Subjek: **{subject.get('full_name', '-')}** (audit diri sendiri / "
         "dengan izin)", "",
         "## Ringkasan", "",
         f"- Halaman diperiksa: {len(findings)}",
         f"- Halaman yang memuat data pribadi: {len(rows)}",
         f"  - TINGGI (HP / alamat / tgl lahir): "
         f"{sum(1 for s, _ in rows if s == 'TINGGI')}",
         f"- Akun dengan username sama (Sherlock): "
         f"{sum(len(v) for v in sherlock.values())}",
         f"- Kebocoran email (HIBP): "
         f"{sum(len(v) for v in breaches.values() if isinstance(v, list))}",
         "", "## Temuan per halaman", ""]
    if rows:
        L += ["| Tingkat | Data terbuka | Halaman | Cara menutup |",
              "|---|---|---|---|"]
        for sev, f in rows:
            L.append(f"| {sev} | {', '.join(sorted(set(f['exposed'])))} | "
                     f"[{(f['title'] or f['link'])[:60]}]({f['link']}) | "
                     f"{remediation_for(f['link'])} |")
    else:
        L.append("_Tidak ada data pribadi yang terdeteksi di halaman hasil._")

    L += ["", "## Akun dengan username yang sama", ""]
    for u, urls in sherlock.items():
        L.append(f"**{u}** — {len(urls)} situs")
        L += [f"- {x}" for x in urls]
        L.append("")
    L.append("Periksa daftar ini: akun yang bukan milik Anda bisa jadi "
             "peniru; akun lama milik Anda sebaiknya dihapus.")

    L += ["", "## Kebocoran email (Have I Been Pwned)", ""]
    for e, b in breaches.items():
        if isinstance(b, str):
            L.append(f"- {e}: {b}")
        elif not b:
            L.append(f"- {e}: tidak ditemukan di kebocoran yang diketahui ✅")
        else:
            for x in b:
                L.append(f"- {e}: **{x['name']}** ({x['date']}) — "
                         f"{', '.join(x['data'])}")
    if any(isinstance(b, list) and b for b in breaches.values()):
        L.append("\n➡️ Ganti password di layanan tersebut dan semua layanan "
                 "yang memakai password sama; aktifkan 2FA.")

    if manual_links:
        L += ["", "## Pencarian manual",
              "", "GOOGLE_API_KEY/GOOGLE_CX tidak di-set. Buka tautan berikut "
              "dan periksa sendiri 2–3 halaman pertama:", ""]
        L += [f"- [{q}](https://www.google.com/search?q={quote_plus(q)})"
              for q in manual_links]

    L += ["", "## Langkah umum", "",
          f"- {REMEDIATION['google']}",
          "- Kunci profil Facebook & Instagram, hapus nomor HP dan alamat dari bio.",
          "- Ulangi audit ini 1–2 bulan sekali.", ""]
    p = outdir / "REPORT.md"
    p.write_text("\n".join(L), encoding="utf-8")
    return p


# ───────────────────────── main ─────────────────────────

def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True, help="subject.json")
    ap.add_argument("--out", default="audit_out")
    ap.add_argument("--pages", type=int, default=3,
                    help="halaman hasil per kueri (CSE, maks 10)")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--i-am-the-subject", action="store_true",
                   help="saya mengaudit data saya sendiri")
    g.add_argument("--consent-file",
                   help="bukti izin tertulis dari subjek")
    ap.add_argument("--skip-sherlock", action="store_true")
    args = ap.parse_args()

    if args.consent_file and not pathlib.Path(args.consent_file).is_file():
        sys.exit("[x] --consent-file tidak ditemukan.")

    subject = json.loads(pathlib.Path(args.config).read_text(encoding="utf-8"))
    outdir = pathlib.Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)

    sherlock = {} if args.skip_sherlock else run_sherlock(
        subject.get("usernames", []), outdir)

    key, cx = os.getenv("GOOGLE_API_KEY"), os.getenv("GOOGLE_CX")
    queries = build_queries(subject)
    findings, manual = [], []
    if key and cx:
        seen = set()
        for q in queries:
            log(f"[*] cari: {q}")
            for hit in cse_search(q, min(args.pages, 10), key, cx):
                link = hit["link"]
                if link in seen:
                    continue
                seen.add(link)
                text = hit["title"] + " " + hit["snippet"]
                host = urlparse(link).netloc.lower()
                if not any(d in host for d in NO_FETCH) and allowed_by_robots(link):
                    try:
                        text += " " + fetch_text(link)
                    except Exception as e:
                        log(f"[!] gagal buka {link}: {e}")
                    time.sleep(1)
                findings.append({**hit, "query": q,
                                 "exposed": find_exposures(text, subject)})
    else:
        log("[!] GOOGLE_API_KEY/GOOGLE_CX tidak di-set — hanya membuat "
            "tautan pencarian manual.")
        manual = queries

    breaches = {}
    hkey = os.getenv("HIBP_API_KEY")
    for e in subject.get("emails", []):
        if not hkey:
            breaches[e] = ("cek manual di https://haveibeenpwned.com "
                           "(HIBP_API_KEY tidak di-set)")
            continue
        try:
            breaches[e] = hibp_check(e, hkey)
        except Exception as ex:
            breaches[e] = f"gagal: {ex}"
        time.sleep(7)  # batas rate HIBP

    (outdir / "findings.json").write_text(json.dumps(
        {"sherlock": sherlock, "findings": findings, "breaches": breaches},
        indent=2, ensure_ascii=False), encoding="utf-8")
    rep = write_report(outdir, subject, sherlock, findings, manual, breaches)
    print(f"[+] laporan → {rep}")


if __name__ == "__main__":
    main()
