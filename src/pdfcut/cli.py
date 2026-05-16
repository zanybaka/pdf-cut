#!/usr/bin/env python3
"""Cut PDF: input PDF + page numbers -> output PDF with only those pages (or without them if -i)."""

import argparse
import sys
from pypdf import PdfReader, PdfWriter


def parse_pages(spec: str, total: int) -> list[int]:
    """Parse '1,3,5-7' into [1,3,5,6,7]. 1-based, inclusive."""
    out = []
    for part in spec.replace(" ", "").split(","):
        if "-" in part:
            a, b = part.split("-", 1)
            out.extend(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return [p for p in out if 1 <= p <= total]


def main() -> None:
    p = argparse.ArgumentParser(
        description="Cut PDF by page numbers.",
        epilog="examples:\n  pdfcut doc.pdf 1,3,5-7 out.pdf\n  pdfcut -i doc.pdf 2,4 out.pdf",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("-i", "--invert", action="store_true", help="remove specified pages instead of keeping them")
    p.add_argument("input", help="input PDF")
    p.add_argument("pages", help="page spec: 1,3,5-7 (1-based)")
    p.add_argument("output", help="output PDF")
    if len(sys.argv) == 1:
        p.print_help()
        sys.exit(0)
    args = p.parse_args()
    reader = PdfReader(args.input)
    total = len(reader.pages)
    specified = set(parse_pages(args.pages, total))
    if args.invert:
        indices = [i for i in range(total) if (i + 1) not in specified]
    else:
        indices = [i - 1 for i in sorted(specified)]
    if not indices:
        print("No pages to write", file=sys.stderr)
        sys.exit(1)
    writer = PdfWriter()
    for i in indices:
        writer.add_page(reader.pages[i])
    with open(args.output, "wb") as f:
        writer.write(f)
    print(f"Written {len(indices)} page(s) -> {args.output}")


if __name__ == "__main__":
    main()
