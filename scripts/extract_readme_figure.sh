#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PDF="$ROOT/citations/mlit-guideline.pdf"
OUT="$ROOT/citations/figures"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

need_cmd() {
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "missing on PATH: $1" >&2
    exit 1
  fi
}

need_cmd pdfimages
mkdir -p "$OUT"

pdfimages -png -f 4 -l 4 "$PDF" "$TMP/img"
cp "$TMP/img-000.png" "$OUT/proximity-warning.png"
cp "$TMP/img-001.png" "$OUT/hazard-area-warning.png"
cp "$TMP/img-002.png" "$OUT/navigation-support.png"
cp "$TMP/img-003.png" "$OUT/pre-voyage-info.png"
cp "$TMP/img-004.png" "$OUT/other-info.png"
cp "$TMP/img-005.png" "$OUT/emergency-contact.png"
echo "wrote $OUT"
