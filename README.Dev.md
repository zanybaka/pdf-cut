# Development

How to run and package `pdfcut` from source.

The project uses a `src/` layout and `uv`. Helper scripts keep the development virtual environment outside the project folder:

```bash
UV_PROJECT_ENVIRONMENT="$HOME/.venv/pdfcut"
```

Build artifacts also live outside the project folder. After running a distribution build, `build/` and `dist/` are symlinks to:

```bash
~/.pyinstaller-out/pdf-cut
```

## Run the UI

```bash
bash scripts/run_ui.sh
```

This runs `uv sync` and launches `pdfcut-ui` from the external development environment.

## App Icon

Source art lives in a square `assets/icon-source.png` (1024×1024). Regenerate icons with:

```bash
bash scripts/build_icon.sh
```

This uses `macos-icon-gen` for `assets/AppIcon.appiconset` (824px safe zone and Apple squircle mask), then builds `assets/icon.icns` from those masked PNGs.

## Build the macOS App

```bash
bash scripts/build_app.sh
```

PyInstaller settings live in `scripts/pdfcut.spec`. The spec drops unused Qt modules (QML, Quick, Pdf, VirtualKeyboard) that the Widgets-only UI does not need.

Output:

```bash
dist/pdfcut.app
```

## Run the Built App

```bash
bash scripts/run_app.sh
```

If `dist/pdfcut.app` does not exist yet, the script builds it first.

## Build the DMG

```bash
bash scripts/build_dmg.sh
```

Output:

```bash
dist/pdfcut.dmg
```

The DMG contains:

- `pdfcut.app`
- `Applications` symlink
- `First Launch.txt`

## VS Code Tasks

Available tasks:

- `dev: run UI`
- `dist: prep artifact links`
- `dist: build macOS app`
- `dist: run macOS app`
- `dist: build macOS dmg`
