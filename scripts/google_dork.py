
---

## 2. `scripts/google_dork.py`

```python
#!/usr/bin/env python3
"""
Google dork via Google Custom Search JSON API (RESMI & stabil).
Fallback ke HTML parsing hanya untuk demo (akan kena rate-limit).
"""
import os, sys, json, argparse, requests
from urllib.parse import quote_plus

CSE_ENDPOINT = "https://www.googleapis.com/customsearch/v1"

def cse_search(query: str, num: int = 10, api_key=None, cx=None):
    api_key = api_key or os.getenv("GOOGLE_API_KEY")
    cx = cx or os.getenv("GOOGLE_CX")
    if not (api_key and cx):
        print("[!] Set GOOGLE_API_KEY & GOOGLE_CX env vars.", file=sys.stderr)
        return []
    results = []
    for start in range(1, num + 1, 10):
        r = requests.get(CSE_ENDPOINT, params={
            "key": api_key, "cx": cx, "q": query,
            "num": min(10, num - len(results)), "start": start,
        }, timeout=15)
        if r.status_code != 200:
            print(f"[!] HTTP {r.status_code}: {r.text[:200]}", file=sys.stderr)
            break
        for item in r.json().get("items", []):
            results.append({
                "title": item.get("title"),
                "link": item.get("link"),
                "snippet": item.get("snippet"),
            })
        if len(results) >= num:
            break
    return results[:num]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query")
    ap.add_argument("-n", "--num", type=int, default=10)
    ap.add_argument("-o", "--out", default=None)
    args = ap.parse_args()
    hits = cse_search(args.query, args.num)
    out = json.dumps({"query": args.query, "results": hits},
                     indent=2, ensure_ascii=False)
    if args.out:
        open(args.out, "w", encoding="utf-8").write(out)
        print(f"[+] saved → {args.out}")
    else:
        print(out)

if __name__ == "__main__":
    main()
