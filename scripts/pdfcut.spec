# PyInstaller spec for pdfcut (Widgets-only PySide6 UI).
#
# Excluded Qt pieces (not imported by src/pdfcut/ui.py):
# - QtQuick, QtQml, QtQmlModels, QtQmlMeta, QtQmlWorkerScript (QML stack)
# - QtPdf (PDF viewer module; pypdf handles PDF editing)
# - QtVirtualKeyboard, QtVirtualKeyboardQml (on-screen keyboard)
#
# Kept for macOS Widgets apps: QtCore, QtGui, QtWidgets, QtDBus, QtNetwork,
# QtOpenGL, QtSvg, and required platform/style/imageformat plugins.

from pathlib import Path

ROOT = Path(SPECPATH).resolve().parent
ICON = ROOT / "assets" / "icon.icns"

EXCLUDED_QT_MARKERS = (
    "QtQuick",
    "QtQml",
    "QtPdf",
    "QtVirtualKeyboard",
)

EXCLUDED_PYSIDE6_MODULES = (
    "PySide6/QtQuick",
    "PySide6/QtQml",
    "PySide6/QtQmlModels",
    "PySide6/QtQmlMeta",
    "PySide6/QtQmlWorkerScript",
    "PySide6/QtPdf",
    "PySide6/QtVirtualKeyboard",
    "PySide6/QtVirtualKeyboardQml",
    "PySide6.QtQuick",
    "PySide6.QtQml",
    "PySide6.QtQmlModels",
    "PySide6.QtQmlMeta",
    "PySide6.QtQmlWorkerScript",
    "PySide6.QtPdf",
    "PySide6.QtVirtualKeyboard",
    "PySide6.QtVirtualKeyboardQml",
)


def _bundle_path(entry: tuple) -> str:
    return entry[0]


def _exclude_qt_artifacts(items):
    filtered = []
    for item in items:
        path = _bundle_path(item)
        if any(marker in path for marker in EXCLUDED_QT_MARKERS):
            continue
        if any(marker in path for marker in EXCLUDED_PYSIDE6_MODULES):
            continue
        filtered.append(item)
    return filtered


a = Analysis(
    [str(ROOT / "src" / "pdfcut" / "ui.py")],
    pathex=[str(ROOT / "src")],
    binaries=[],
    datas=[(str(ICON), "assets")],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=list(EXCLUDED_PYSIDE6_MODULES),
    noarchive=False,
    optimize=0,
)

a.binaries = _exclude_qt_artifacts(a.binaries)
a.datas = _exclude_qt_artifacts(a.datas)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="pdfcut",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=[str(ICON)],
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="pdfcut",
)

app = BUNDLE(
    coll,
    name="pdfcut.app",
    icon=str(ICON),
    bundle_identifier="com.github.zanybaka.pdfcut",
)
