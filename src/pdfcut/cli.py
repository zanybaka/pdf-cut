#!/usr/bin/env python3
"""Cut PDF: input PDF + page numbers -> output PDF with only those pages (or without them if -i)."""

import argparse
import sys

from pdfcut.core import NoPagesSelectedError, cut_pdf, parse_pages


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

    try:
        page_count = cut_pdf(args.input, args.pages, args.output, invert=args.invert)
    except NoPagesSelectedError:
        print("No pages to write", file=sys.stderr)
        sys.exit(1)

    print(f"Written {page_count} page(s) -> {args.output}")


if __name__ == "__main__":
    main()
