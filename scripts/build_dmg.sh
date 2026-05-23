#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
ARTIFACT_ROOT="${PDFCUT_ARTIFACT_ROOT:-$HOME/.pyinstaller-out/pdf-cut}"
DIST_DIR="$ARTIFACT_ROOT/dist"

if [[ "$(uname -s)" != "Darwin" ]]; then
  echo "DMG builds require macOS." >&2
  exit 1
fi

bash scripts/build_app.sh

STAGING_DIR="$DIST_DIR/dmg-staging"
rm -rf "$STAGING_DIR"
mkdir -p "$STAGING_DIR"
cp -R "$DIST_DIR/pdfcut.app" "$STAGING_DIR/"
cp "First Launch.txt" "$STAGING_DIR/"
cp "Third party notices.txt" "$STAGING_DIR/"
ln -s /Applications "$STAGING_DIR/Applications"

rm -f "$DIST_DIR/pdfcut.dmg"
hdiutil create \
  -volname "pdfcut" \
  -srcfolder "$STAGING_DIR" \
  -ov \
  -format UDZO \
  "$DIST_DIR/pdfcut.dmg"
rm -rf "$STAGING_DIR"

echo "Built dist/pdfcut.dmg"
