#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

SOURCE_PNG="${1:-assets/icon-source.png}"
APPICONSET="assets/AppIcon.appiconset"
ICNS="assets/icon.icns"
ICONSET_BASE="$(mktemp -d "${TMPDIR:-/tmp}/pdfcut-icon-XXXXXX")"
ICONSET="${ICONSET_BASE}.iconset"
mv "$ICONSET_BASE" "$ICONSET"

cleanup() {
  rm -rf "$ICONSET"
}
trap cleanup EXIT

if [[ "$(uname -s)" != "Darwin" ]]; then
  echo "Icon generation requires macOS." >&2
  exit 1
fi

if [[ ! -f "$SOURCE_PNG" ]]; then
  echo "Source PNG not found: $SOURCE_PNG" >&2
  exit 1
fi

width=$(sips -g pixelWidth "$SOURCE_PNG" | awk '/pixelWidth/ {print $2}')
height=$(sips -g pixelHeight "$SOURCE_PNG" | awk '/pixelHeight/ {print $2}')
if [[ "$width" -ne "$height" ]]; then
  echo "Source PNG must be square. Got ${width}x${height}: $SOURCE_PNG" >&2
  exit 1
fi

if [[ "$width" -lt 1024 ]]; then
  echo "Warning: source PNG is ${width}x${height}; 1024x1024 or larger is recommended." >&2
fi

if ! command -v macos-icon-gen >/dev/null 2>&1; then
  uv tool install git+https://github.com/zanybaka/MacOS-icon-generator
fi

mkdir -p "$APPICONSET"
macos-icon-gen "$SOURCE_PNG" -p "$ROOT_DIR" -o "$APPICONSET"

copy_icon() {
  local dest="$1"
  local src="$2"
  if [[ ! -f "$APPICONSET/$src" ]]; then
    echo "Missing masked icon: $APPICONSET/$src" >&2
    exit 1
  fi
  cp "$APPICONSET/$src" "$ICONSET/$dest"
}

# iconutil expects icon_NxN naming. Use masked PNGs from macos-icon-gen
# (824px safe zone + Apple squircle), not the raw square source.
copy_icon icon_16x16.png AppIcon-16.png
copy_icon icon_16x16@2x.png AppIcon-32.png
copy_icon icon_32x32.png AppIcon-32.png
copy_icon icon_32x32@2x.png AppIcon-64.png
copy_icon icon_128x128.png AppIcon-128.png
copy_icon icon_128x128@2x.png AppIcon-256.png
copy_icon icon_256x256.png AppIcon-256.png
copy_icon icon_256x256@2x.png AppIcon-512.png
copy_icon icon_512x512.png AppIcon-512.png
copy_icon icon_512x512@2x.png AppIcon-1024.png

iconutil -c icns "$ICONSET" -o "$ICNS"
echo "Built $ICNS from masked AppIcon.appiconset"
