# Backlog

## Phase: Packaging and build size

- [x] [BUILD-001] Trim unused Qt modules from PyInstaller bundle
Task Context
Reduce `pdfcut.app` size by excluding Qt/PySide6 pieces that `src/pdfcut/ui.py` does not use (Widgets-only UI today). Current bundle is ~100 MB; PyInstaller pulls QtQuick, QtQml, QtPdf, VirtualKeyboard, and related plugins transitively. Add a checked-in PyInstaller spec (or extend `scripts/build_app.sh`) with explicit excludes/hooks for unused modules and frameworks. Keep QtCore, QtGui, QtWidgets, and platform plugins required for macOS windowing. Rebuild with `bash scripts/build_app.sh`, compare `du -sh dist/pdfcut.app` before/after, and smoke-test the packaged app (launch, file pickers, cut PDF, window icon).
Task DOD
- [ ] Checked-in build config documents which Qt modules are excluded and why.
- [ ] `dist/pdfcut.app` is measurably smaller than the current ~100 MB baseline (target ~15–25 MB reduction if safe).
- [ ] Packaged app launches on macOS and core UI flows work without missing-library errors.
- [ ] `bash scripts/build_dmg.sh` still produces a working DMG.

- [ ] [BUILD-002] Remove duplicate app icon from PyInstaller bundle
Task Context
PyInstaller currently passes the same `assets/icon.icns` twice in `scripts/build_app.sh`: via `--icon` (bundle icon in `Contents/Resources`) and via `--add-data "$ICON:assets"` (~1.4 MB duplicate). Remove the redundant packaging path and align `app_icon_path()` in `src/pdfcut/ui.py` so the in-window icon resolves from the single remaining location when frozen (macOS Resources and/or `_MEIPASS` as appropriate). Do not break dev mode (running via `uv run pdfcut-ui`).
Task DOD
- [ ] Only one copy of `icon.icns` is shipped inside `pdfcut.app` (verify with `du` or bundle inspection).
- [ ] Dock/Finder icon and in-app window icon both render correctly in the packaged app.
- [ ] Dev launch (`bash scripts/run_ui.sh` or equivalent) still shows the app icon.
- [ ] Net bundle size drops by roughly the removed duplicate (~1–1.5 MB).
