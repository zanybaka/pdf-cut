# Deployment

How to publish a new macOS UI build.

## Release Flow

1. Finish and test the UI changes locally.
2. Update `pyproject.toml` version if this is a versioned release.
3. Regenerate `docs/screenshot.png` if the UI changed visually.
4. Push a version tag.
5. Check the GitHub Release created by the workflow.

## Local Preflight

Before tagging, build the local DMG once:

```bash
bash scripts/build_dmg.sh
```

Check that these files exist:

```bash
dist/pdfcut.app
dist/pdfcut.dmg
```

Open the DMG and verify it contains:

- `pdfcut.app`
- `Applications`
- `First Launch.txt`
- `Third party notices.txt`

Run the app from the DMG before publishing if the UI changed.

## Tag Release

The workflow at `.github/workflows/release.yml` builds a macOS DMG and attaches it to a GitHub Release when a version tag is pushed.

Use a `v*` tag:

```bash
git tag v0.1.0
git push origin v0.1.0
```

The workflow uploads:

```bash
dist/pdfcut.dmg
```

After the workflow completes, open the GitHub Release and confirm the DMG is attached.

## Screenshot Updates

If the UI changed, regenerate the README screenshot before tagging:

```bash
UV_PROJECT_ENVIRONMENT="$HOME/.venv/pdfcut" PYTHONPATH=src uv run python - <<'PY'
from PySide6.QtWidgets import QApplication
from pdfcut.ui import PdfCutWindow

app = QApplication([])
window = PdfCutWindow()
window.resize(760, 360)
window.show()
app.processEvents()
window.grab().save("docs/screenshot.png")
PY
```

## Signing and Notarization

Current state:

- The app is ad-hoc signed during local packaging.
- The app is not notarized.
- macOS may block first launch for users.

User workaround is documented in `First Launch.txt`.

Third-party dependency notices are documented in `Third party notices.txt` and included in the DMG.

For a polished public release later, add:

- Apple Developer ID signing.
- Notarization with Apple.
- Stapling the notarization ticket to `pdfcut.app` or the DMG.

