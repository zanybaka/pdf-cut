from pathlib import Path
from importlib.metadata import PackageNotFoundError, version
import subprocess
import sys

from PySide6.QtCore import QByteArray, Qt, QUrl
from PySide6.QtGui import QDesktopServices, QIcon, QPalette, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QRadioButton,
    QStyle,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from pdfcut.core import NoPagesSelectedError, cut_pdf


REPOSITORY_URL = "https://github.com/zanybaka/pdf-cut"
APP_VERSION = "0.1.0"


def app_version() -> str:
    try:
        return version("pdfcut")
    except PackageNotFoundError:
        return APP_VERSION


def app_icon_path() -> Path | None:
    if getattr(sys, "frozen", False):
        bundle_resources = Path(sys.executable).resolve().parent.parent / "Resources"
        candidates = [
            bundle_resources / "icon.icns",
        ]
    else:
        base = Path(__file__).resolve().parents[2]
        candidates = [
            base / "assets" / name
            for name in ("icon.icns", "icon-source.png", "AppIcon.appiconset/AppIcon-1024.png")
        ]
    for path in candidates:
        if path.is_file():
            return path
    return None


def app_icon() -> QIcon | None:
    path = app_icon_path()
    if path is None:
        return None
    icon = QIcon(str(path))
    return icon if not icon.isNull() else None


class PdfCutWindow(QWidget):
    """Desktop form for selecting input, output, and pages."""

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("PdfCutWindow")
        self.input_path = QLineEdit()
        self.output_path = QLineEdit()
        self.page_spec = QLineEdit()
        self.keep_pages = QRadioButton("Keep selected pages")
        self.remove_pages = QRadioButton("Remove selected pages")
        self.status_icon = QLabel()
        self.status = QLabel("Choose a PDF and enter pages like 1,3,5-7.")
        self.reveal_button = QToolButton()
        self.github_button = QToolButton()
        self.cut_button = QPushButton("Cut PDF")
        self._last_output_path: Path | None = None

        self._build()

    def _build(self) -> None:
        self.input_path.setPlaceholderText("Select a source PDF")
        self.page_spec.setPlaceholderText("Example: 1,3,5-7")
        self.output_path.setPlaceholderText("Choose where to save the result")
        self.input_path.setMinimumWidth(360)
        self.page_spec.setMinimumWidth(360)
        self.output_path.setMinimumWidth(360)
        self.input_path.setAccessibleName("Input PDF path")
        self.page_spec.setAccessibleName("Pages to keep or remove")
        self.output_path.setAccessibleName("Output PDF path")
        self.status.setWordWrap(True)
        self.status_icon.setFixedSize(18, 18)
        self.reveal_button.setToolTip("Reveal in Finder")
        self.reveal_button.setAccessibleName("Reveal output PDF in Finder")
        self.reveal_button.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DirOpenIcon))
        self.reveal_button.setAutoRaise(True)
        self.reveal_button.setVisible(False)
        self.reveal_button.clicked.connect(self._reveal_output)
        self.keep_pages.setChecked(True)

        title = QLabel("Cut it down")
        title_font = title.font()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setStyleSheet("color: #1d1d1f;")

        self.github_button.setToolTip("Open GitHub repository")
        self.github_button.setAccessibleName("Open GitHub repository")
        self.github_button.setFixedSize(30, 30)
        self.github_button.setIcon(self._github_icon())
        self.github_button.setIconSize(self.github_button.size() * 0.55)
        self.github_button.clicked.connect(self._open_repository)
        self.github_button.setStyleSheet(self._round_tool_button_style())

        header_row = QHBoxLayout()
        header_row.setContentsMargins(0, 0, 0, 0)
        header_row.addWidget(title)
        header_row.addStretch()
        header_row.addWidget(self.github_button)

        subtitle = QLabel("Choose which pages to keep or remove.")
        subtitle.setWordWrap(True)
        subtitle.setStyleSheet("color: #6e6e73;")

        input_button = QPushButton("Choose...")
        input_button.setFixedWidth(96)
        input_button.clicked.connect(self._browse_input)

        mode_row = QHBoxLayout()
        mode_row.setContentsMargins(0, 0, 0, 0)
        mode_row.setSpacing(18)
        mode_row.addWidget(self.keep_pages)
        mode_row.addWidget(self.remove_pages)
        mode_row.addStretch()

        output_button = QPushButton("Save As...")
        output_button.setFixedWidth(96)
        output_button.clicked.connect(self._browse_output)

        input_label = QLabel("Input PDF")
        pages_label = QLabel("Pages")
        mode_label = QLabel("Mode")
        output_label = QLabel("Output PDF")
        for label in (input_label, pages_label, mode_label, output_label):
            label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        form = QGridLayout()
        form.setContentsMargins(18, 16, 18, 16)
        form.setHorizontalSpacing(12)
        form.setVerticalSpacing(10)
        form.setColumnMinimumWidth(0, 92)
        form.setColumnStretch(1, 1)
        form.addWidget(input_label, 0, 0)
        form.addWidget(self.input_path, 0, 1)
        form.addWidget(input_button, 0, 2)
        form.addWidget(pages_label, 1, 0)
        form.addWidget(self.page_spec, 1, 1, 1, 2)
        form.addWidget(mode_label, 2, 0)
        form.addLayout(mode_row, 2, 1, 1, 2)
        form.addWidget(output_label, 3, 0)
        form.addWidget(self.output_path, 3, 1)
        form.addWidget(output_button, 3, 2)

        settings_group = QFrame()
        settings_group.setObjectName("SettingsGroup")
        settings_group.setLayout(form)
        settings_group.setStyleSheet(self._settings_group_style())

        self.cut_button.setDefault(True)
        self.cut_button.setAutoDefault(True)
        self.cut_button.setText("Cut")
        self.cut_button.setFixedWidth(88)
        self.cut_button.clicked.connect(self._cut_pdf)
        self.input_path.returnPressed.connect(self._cut_pdf)
        self.page_spec.returnPressed.connect(self._cut_pdf)
        self.output_path.returnPressed.connect(self._cut_pdf)

        action_row = QHBoxLayout()
        action_row.addStretch()
        action_row.addWidget(self.cut_button)

        notice_row = QHBoxLayout()
        notice_row.setContentsMargins(0, 0, 0, 0)
        notice_row.setSpacing(8)
        notice_row.addWidget(self.status_icon)
        notice_row.addWidget(self.status, 1)
        notice_row.addWidget(self.reveal_button)

        layout = QVBoxLayout()
        layout.setContentsMargins(28, 24, 28, 20)
        layout.setSpacing(9)
        layout.addLayout(header_row)
        layout.addWidget(subtitle)
        layout.addSpacing(8)
        layout.addWidget(settings_group)
        layout.addSpacing(6)
        layout.addLayout(action_row)
        layout.addLayout(notice_row)
        self.setLayout(layout)
        self.setTabOrder(self.input_path, input_button)
        self.setTabOrder(input_button, self.page_spec)
        self.setTabOrder(self.page_spec, self.keep_pages)
        self.setTabOrder(self.keep_pages, self.remove_pages)
        self.setTabOrder(self.remove_pages, self.output_path)
        self.setTabOrder(self.output_path, output_button)
        self.setTabOrder(output_button, self.cut_button)
        self.setTabOrder(self.cut_button, self.github_button)
        self._set_notice("info", "Choose a PDF and enter pages like 1,3,5-7.")

    def _browse_input(self) -> None:
        selected, _ = QFileDialog.getOpenFileName(
            self,
            "Choose input PDF",
            "",
            "PDF files (*.pdf);;All files (*)",
        )
        if not selected:
            return

        self.input_path.setText(selected)
        if not self.output_path.text():
            input_file = Path(selected)
            self.output_path.setText(str(input_file.with_name(f"{input_file.stem}_cut.pdf")))

    def _browse_output(self) -> None:
        selected, _ = QFileDialog.getSaveFileName(
            self,
            "Save output PDF",
            "",
            "PDF files (*.pdf);;All files (*)",
        )
        if selected:
            self.output_path.setText(selected)

    def _cut_pdf(self) -> None:
        input_path = self.input_path.text().strip()
        output_path = self.output_path.text().strip()
        page_spec = self.page_spec.text().strip()
        self.reveal_button.setVisible(False)

        if not input_path or not output_path or not page_spec:
            self._set_notice("error", "Choose input/output files and enter a page range.")
            return

        self._set_notice("info", "Cutting PDF...")
        try:
            page_count = cut_pdf(input_path, page_spec, output_path, invert=self.remove_pages.isChecked())
        except NoPagesSelectedError as exc:
            self._last_output_path = None
            self._set_notice("error", str(exc))
        except Exception as exc:
            self._last_output_path = None
            self._set_notice("error", f"Could not cut PDF: {exc}")
        else:
            self._last_output_path = Path(output_path)
            self._set_notice("success", f"Written {page_count} page(s) to {output_path}")
            self.reveal_button.setVisible(True)

    def _reveal_output(self) -> None:
        if self._last_output_path is None:
            return

        try:
            if sys.platform == "darwin":
                subprocess.run(["open", "-R", str(self._last_output_path)], check=False)
            else:
                subprocess.run(["open", str(self._last_output_path.parent)], check=False)
        except OSError as exc:
            self._set_notice("error", f"Could not reveal output: {exc}")

    def _open_repository(self) -> None:
        QDesktopServices.openUrl(QUrl(REPOSITORY_URL))

    def _github_icon(self) -> QIcon:
        text_color = self.palette().color(QPalette.ColorRole.WindowText).name()
        svg = """
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 98 96">
          <path fill="{text_color}" d="M49 0C21.9 0 0 22 0 49.1c0 21.7 14 40.1 33.5 46.6 2.4.4 3.3-1.1 3.3-2.4 0-1.2 0-5.2-.1-9.4-13.6 3-16.5-5.8-16.5-5.8-2.2-5.7-5.4-7.2-5.4-7.2-4.4-3 .3-3 .3-3 4.9.3 7.5 5 7.5 5 4.4 7.5 11.5 5.3 14.3 4.1.4-3.2 1.7-5.3 3.1-6.6-10.9-1.2-22.3-5.4-22.3-24.2 0-5.4 1.9-9.7 5-13.2-.5-1.2-2.2-6.2.5-13 0 0 4.1-1.3 13.5 5 3.9-1.1 8.1-1.6 12.3-1.6 4.2 0 8.4.6 12.3 1.6 9.4-6.4 13.5-5 13.5-5 2.7 6.8 1 11.8.5 13 3.1 3.4 5 7.8 5 13.2 0 18.8-11.5 23-22.4 24.2 1.8 1.5 3.3 4.5 3.3 9.1 0 6.6-.1 11.9-.1 13.5 0 1.3.9 2.8 3.4 2.4C84 89.1 98 70.7 98 49.1 98 22 76.1 0 49 0Z"/>
        </svg>
        """.format(text_color=text_color)
        pixmap = QPixmap()
        pixmap.loadFromData(QByteArray(svg.encode("utf-8")), "SVG")
        return QIcon(pixmap)

    def _settings_group_style(self) -> str:
        colors = self._semantic_colors()
        return f"""
            QFrame#SettingsGroup {{
                background: {colors["group_surface"]};
                border: 1px solid {colors["outline"]};
                border-radius: 10px;
            }}
            """

    def _round_tool_button_style(self) -> str:
        colors = self._semantic_colors()
        return f"""
            QToolButton {{
                background: {colors["group_surface"]};
                border: 1px solid {colors["outline"]};
                border-radius: 15px;
            }}
            QToolButton:hover {{
                background: {colors["hover_surface"]};
            }}
            """

    def _semantic_colors(self) -> dict[str, str]:
        palette = self.palette()
        window = palette.color(QPalette.ColorRole.Window)
        text = palette.color(QPalette.ColorRole.WindowText)
        group_surface = window.lighter(106).name()
        hover_surface = window.darker(104).name()
        outline = palette.color(QPalette.ColorRole.Mid).name()
        return {
            "group_surface": group_surface,
            "hover_surface": hover_surface,
            "outline": outline,
            "text": text.name(),
        }

    def _set_notice(self, level: str, message: str) -> None:
        styles = {
            "info": ("i", "#007aff", "#6e6e73"),
            "success": ("\u2713", "#248a3d", "#1f7a36"),
            "error": ("!", "#d70015", "#b00020"),
        }
        icon_text, icon_color, text_color = styles[level]
        self.status_icon.setText(icon_text)
        self.status_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_icon.setStyleSheet(
            f"""
            border-radius: 9px;
            color: white;
            background: {icon_color if icon_text else "transparent"};
            font-weight: 700;
            """
        )
        self.status.setText(message)
        self.status.setStyleSheet(f"color: {text_color};")


def main() -> None:
    app = QApplication(sys.argv)
    icon = app_icon()
    if icon is not None:
        app.setWindowIcon(icon)
    window = PdfCutWindow()
    if icon is not None:
        window.setWindowIcon(icon)
    window.setWindowTitle(f"pdfcut {app_version()}")
    window.resize(660, 260)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
