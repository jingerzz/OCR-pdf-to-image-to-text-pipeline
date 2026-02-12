#!/usr/bin/env python3
"""Extract text from scanned PDFs using OCRmyPDF (Tesseract) and produce a text file."""

import argparse
import os
import subprocess
import sys
import tempfile


def process_pdf(pdf_path, output_path, dpi=200):
    """Run OCRmyPDF on a PDF, producing both a searchable PDF and a sidecar text file."""
    searchable_pdf = os.path.splitext(output_path)[0] + "_searchable.pdf"

    print(f"Processing: {pdf_path}")
    cmd = [
        sys.executable, "-m", "ocrmypdf",
        "--force-ocr",
        "--sidecar", output_path,
        "--image-dpi", str(dpi),
        "--output-type", "pdf",
        pdf_path,
        searchable_pdf,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"  Error: {result.stderr.strip()}", file=sys.stderr)
        return False

    print(f"  Text output:       {output_path}")
    print(f"  Searchable PDF:    {searchable_pdf}")
    return True


def default_output_path(pdf_path):
    """Return the default .txt output path alongside the PDF."""
    base, _ = os.path.splitext(pdf_path)
    return base + ".txt"


def main():
    parser = argparse.ArgumentParser(
        description="Extract text from scanned PDFs using OCRmyPDF (Tesseract)."
    )
    parser.add_argument("input", help="Path to a PDF file or a directory of PDFs")
    parser.add_argument("--output", "-o", help="Output text file path (default: same name as input with .txt)")
    parser.add_argument("--dpi", type=int, default=200, help="Image DPI for OCR (default: 200)")
    args = parser.parse_args()

    input_path = os.path.abspath(args.input)

    if os.path.isdir(input_path):
        pdfs = sorted(
            os.path.join(input_path, f)
            for f in os.listdir(input_path)
            if f.lower().endswith(".pdf")
        )
        if not pdfs:
            print(f"No PDF files found in {input_path}", file=sys.stderr)
            sys.exit(1)
        for pdf in pdfs:
            out = default_output_path(pdf)
            process_pdf(pdf, out, dpi=args.dpi)
    elif os.path.isfile(input_path):
        out = args.output if args.output else default_output_path(input_path)
        process_pdf(input_path, out, dpi=args.dpi)
    else:
        print(f"Input not found: {input_path}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
