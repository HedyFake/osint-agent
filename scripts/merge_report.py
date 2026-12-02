#!/usr/bin/env python3
"""
Gabungkan hasil JSON (sherlock, maigret, profile_scraper, contact_harvester)
menjadi satu REPORT.md terstruktur + template biodata.
"""
import json, glob, argparse, datetime, re, pathlib

def load_all(patterns):
    docs = []
    for pat in patterns:
        for fp in glob.glob(pat):
            try:
                docs.append((fp, json.load(open(fp, encoding="utf-8"))))
            except Exception as e:
                print(f"[!] skip {fp}: {e}")
    return docs

def extract_pii(docs):
    emails, phones, names, urls = set(), set(), set(), set()
    for _, d in docs:
        s = json.dumps(d, ensure_ascii=False)
        emails |= set(re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", s))
        phones |= set(re.findall(r"\+?\d[\d\s\-().]{8,}\d", s))
        for k in ("name", "fullname", "username", "nama"):
            if isinstance(d.get(k), str):
                names.add(d[k])
    return emails, phones, names

def render(docs, template_path):
    emails, phones, names = extract_pii(docs)
    ts = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    body = [
        f"# OSINT Report — generated {ts}",
        "",
        "## Executive Summary",
        f"- Dokumen sumber: {len(docs)}",
        f"- Email teridentifikasi: {len(emails)}",
        f"- Nomor HP teridentifikasi: {len(phones)}",
        "",
        "## 🔍 Data Pribadi (kandidat — verifikasi manual)",
        "| Field | Value | Confidence |",
        "|-------|-------|------------|",
    ]
    for e in emails: body.append(f"| Email | `{e}` | Medium |")
    for p in phones: body.append(f"| Phone | `{p}` | Low |")
    for n in names:  body.append(f"| Name  | {n}   | Medium |")
    body += ["", "## 📡 Sumber Data"]
    for fp, _ in docs:
        body.append(f"- `{fp}`")
    body += ["",]
    return "\n".join(body)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", nargs="+", required=True)
    ap.add_argument("--template")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    docs = load_all(args.inputs)
    if not docs:
        raise SystemExit("[!] tidak ada input yang bisa dibaca")
    md = render(docs, args.template)
    pathlib.Path(args.out).write_text(md, encoding="utf-8")
    print(f"[✓] {args.out}")

if __name__ == "__main__":
    main()
