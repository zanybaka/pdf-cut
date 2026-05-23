#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

export UV_PROJECT_ENVIRONMENT="${UV_PROJECT_ENVIRONMENT:-$HOME/.venv/pdfcut}"
ARTIFACT_ROOT="${PDFCUT_ARTIFACT_ROOT:-$HOME/.pyinstaller-out/pdf-cut}"
BUILD_DIR="$ARTIFACT_ROOT/build"
DIST_DIR="$ARTIFACT_ROOT/dist"

ICON="$ROOT_DIR/assets/icon.icns"
if [[ ! -f "$ICON" ]]; then
  bash scripts/build_icon.sh
fi

bash scripts/link_artifacts.sh
mkdir -p "$BUILD_DIR/pyinstaller" "$DIST_DIR"
uv sync --dev
uv run pyinstaller \
  --noconfirm \
  --clean \
  --distpath "$DIST_DIR" \
  --workpath "$BUILD_DIR/pyinstaller" \
  "$ROOT_DIR/scripts/pdfcut.spec"

if [[ "$(uname -s)" == "Darwin" ]] && command -v codesign >/dev/null 2>&1; then
  xattr -cr "$DIST_DIR/pdfcut.app" 2>/dev/null || true
  codesign --force --deep --sign - "$DIST_DIR/pdfcut.app"
fi

echo "Built dist/pdfcut.app"
