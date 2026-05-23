"""Core PDF cutting operations used by the CLI and UI."""

from pathlib import Path

from pypdf import PdfReader, PdfWriter


class NoPagesSelectedError(ValueError):
    """Raised when the requested page selection produces no output pages."""


def parse_pages(spec: str, total: int) -> list[int]:
    """Parse '1,3,5-7' into [1, 3, 5, 6, 7]. Pages are 1-based."""
    out = []
    for part in spec.replace(" ", "").split(","):
        if "-" in part:
            a, b = part.split("-", 1)
            out.extend(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return [p for p in out if 1 <= p <= total]


def cut_pdf(input_path: str | Path, page_spec: str, output_path: str | Path, *, invert: bool = False) -> int:
    """Write a PDF with selected pages and return the number of pages written."""
    reader = PdfReader(input_path)
    total = len(reader.pages)
    specified = set(parse_pages(page_spec, total))

    if invert:
        indices = [i for i in range(total) if (i + 1) not in specified]
    else:
        indices = [i - 1 for i in sorted(specified)]

    if not indices:
        raise NoPagesSelectedError("No pages to write")

    writer = PdfWriter()
    for i in indices:
        writer.add_page(reader.pages[i])

    output = Path(output_path)
    with output.open("wb") as f:
        writer.write(f)

    return len(indices)
