#!/usr/bin/env bash
# Download profile image & display via kitty icat
set -euo pipefail
URL="${1:?usage: image_fetch.sh <url> [--show]}"
CACHE="${CACHE_DIR:-$HOME/.cache/osint-images}"
mkdir -p "$CACHE"
HASH=$(printf '%s' "$URL" | sha256sum | cut -c1-16)
EXT="${URL##*.}"; EXT="${EXT%%\?*}"
OUT="$CACHE/${HASH}.${EXT:-jpg}"
if [[ ! -f "$OUT" ]]; then
  curl -sSL --max-time 20 -A "Mozilla/5.0" "$URL" -o "$OUT"
  echo "[+] cached: $OUT"
else
  echo "[=] already cached: $OUT"
fi
if command -v kitty >/dev/null && [[ "${2:-}" == "--show" ]]; then
  kitty +kitten icat "$OUT"
fi
echo "$OUT"image_fetch.sh
