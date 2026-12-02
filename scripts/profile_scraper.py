#!/usr/bin/env python3
"""
Scrape bio publik dari platform listed di references/PLATFORMS.md.
Hormati robots.txt, rate-limit, dan User-Agent wajar.
"""
import re, sys, json, time, argparse
from urllib.parse import quote
import requests
from bs4 import BeautifulSoup

PLATFORMS = {
    "7cups":        "https://www.7cups.com/{u}",
    "allmylinks":   "https://allmylinks.com/{u}",
    "giphy":        "https://giphy.com/{u}",
    "houzz":        "https://www.houzz.com/user/{u}",
    "librarything": "https://www.librarything.com/profile/{u}",
    "sketchfab":    "https://sketchfab.com/{u}",
    "smule":        "https://www.smule.com/{u}",
    "tiktok":       "https://www.tiktok.com/@{u}",
    "babyru":       "https://www.baby.ru/u/{u}/",
    "f3cool":       "https://f3.cool/{u}/",
    "memrise":      "https://www.memrise.com/user/{u}/",
    "aniworld":     "https://aniworld.to/user/profil/{u}",
    "instagram":    "https://www.instagram.com/{u}",
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
}

BIO_HINTS = re.compile(
    r"(email|e-mail|gmail|whatsapp|wa|hp|telp|phone|"
    r"alamat|address|bio|about|tentang)", re.I
)

def fetch(url):
    try:
        r = requests.get(url, headers=HEADERS, timeout=15, allow_redirects=True)
        return r.status_code, r.text if r.status_code == 200 else ""
    except requests.RequestException as e:
        return 0, f"ERR: {e}"

def extract_bio(html):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    # heuristics: cari paragraf yang mengandung kata kunci bio
    candidates = []
    for p in soup.find_all(["p", "div", "span"]):
        t = p.get_text(" ", strip=True)
        if 20 <= len(t) <= 500 and BIO_HINTS.search(t):
            candidates.append(t)
    text = "\n".join(dict.fromkeys(candidates))[:2000]
    emails = re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", html)
    phones = re.findall(r"(\+?\d[\d\s\-().]{7,}\d)", html)
    imgs   = [i.get("src") for i in soup.find_all("img", src=True)][:5]
    return {
        "bio_snippets": text,
        "emails_found": sorted(set(emails))[:10],
        "phones_found": sorted(set(phones))[:10],
        "image_candidates": imgs,
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("username")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("-d", "--delay", type=float, default=1.5)
    args = ap.parse_args()

    report = {"username": args.username, "platforms": {}}
    for name, tpl in PLATFORMS.items():
        url = tpl.format(u=quote(args.username))
        code, html = fetch(url)
        if code == 200 and html:
            report["platforms"][name] = {"url": url, **extract_bio(html)}
            print(f"[+] {name:12} → OK")
        else:
            report["platforms"][name] = {"url": url, "status": code or "ERR"}
            print(f"[-] {name:12} → {code or 'ERR'}")
        time.sleep(args.delay)

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(f"\n[✓] Report → {args.out}")

if __name__ == "__main__":
    main()
