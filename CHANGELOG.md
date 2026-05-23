# Changelog

## Unreleased

### Changed

- [BUILD-001] Trim unused Qt modules from the PyInstaller bundle via `scripts/pdfcut.spec`, reducing `pdfcut.app` from ~102 MB to ~82 MB on macOS.
- [BUILD-002] Ship a single bundle icon by dropping redundant `--add-data` packaging and resolving the in-app icon from `Contents/Resources/icon.icns` when frozen (~1 MB smaller).
