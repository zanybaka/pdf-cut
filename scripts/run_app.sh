#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
ARTIFACT_ROOT="${PDFCUT_ARTIFACT_ROOT:-$HOME/.pyinstaller-out/pdf-cut}"
DIST_DIR="$ARTIFACT_ROOT/dist"

if [[ "$(uname -s)" != "Darwin" ]]; then
  echo "Running .app bundles requires macOS." >&2
  exit 1
fi

if [[ ! -d "$DIST_DIR/pdfcut.app" ]]; then
  bash scripts/build_app.sh
else
  bash scripts/link_artifacts.sh
fi

open "$DIST_DIR/pdfcut.app"
