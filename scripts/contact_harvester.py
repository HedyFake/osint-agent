#!/usr/bin/env python3
"""
Wrapper untuk holehe + theHarvester + deteksi tool lain.
TIDAK otomatis scraping GetContact — see LEGAL_NOTES.md.
"""
import shutil, subprocess, argparse, sys, json, datetime

def which_or_warn(name):
    path = shutil.which(name)
    if not path:
        print(f"[!] {name} tidak terpasang. Install dulu.", file=sys.stderr)
    return path

def run(cmd):
    print(f"$ {' '.join(cmd)}")
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(cmd, 124, "", "timeout")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--email")
    ap.add_argument("--domain")
    ap.add_argument("-o", "--out", default="contact_report.json")
    args = ap.parse_args()
    report = {"timestamp": datetime.datetime.utcnow().isoformat(), "results": {}}

    if args.email:
        if which_or_warn("holehe"):
            r = run(["holehe", args.email, "--no-color"])
            report["results"]["holehe"] = r.stdout

    if args.domain:
        if which_or_warn("theHarvester"):
            r = run(["theHarvester", "-d", args.domain,
                     "-b", "crtsh,duckduckgo,bing", "-l", "300",
                     "-f", f"harvest_{args.domain}"])
            report["results"]["theHarvester"] = r.stdout[-4000:]

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(f"[✓] {args.out}")

if __name__ == "__main__":
    main()
