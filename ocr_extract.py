#!/usr/bin/env python3
"""Extract text from scanned PDFs using the glm-ocr vision model via Ollama."""

import argparse
import base64
import io
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed

import fitz  # PyMuPDF
import requests
from PIL import Image

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "glm-ocr"
PROMPT = "OCR this document page. Extract all text exactly as it appears, preserving the layout as much as possible."
MAX_DIMENSION = 2000  # Cap longest side to limit model inference time


def render_page_to_jpeg(page, dpi=200):
    """Render a PDF page to a JPEG byte string, resized to fit within MAX_DIMENSION."""
    zoom = dpi / 72.0
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat)
    img = Image.open(io.BytesIO(pix.tobytes("png")))
    # Downscale if either dimension exceeds the cap
    w, h = img.size
    if max(w, h) > MAX_DIMENSION:
        scale = MAX_DIMENSION / max(w, h)
        img = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=80)
    return buf.getvalue()


def ocr_image(image_bytes):
    """Send a base64-encoded image to the glm-ocr model via Ollama and return extracted text."""
    b64 = base64.b64encode(image_bytes).decode("utf-8")
    payload = {
        "model": MODEL,
        "stream": False,
        "messages": [
            {
                "role": "user",
                "content": PROMPT,
                "images": [b64],
            }
        ],
    }
    resp = requests.post(OLLAMA_URL, json=payload, timeout=300)
    resp.raise_for_status()
    data = resp.json()
    return data["message"]["content"]


def ocr_page(page_num, jpeg_bytes, total):
    """OCR a single page image. Returns (page_num, text)."""
    text = ocr_image(jpeg_bytes)
    print(f"  Page {page_num}/{total} done", flush=True)
    return page_num, text


def process_pdf(pdf_path, output_path, dpi=300, workers=4):
    """Process a single PDF: render pages, OCR each in parallel, write combined output."""
    doc = fitz.open(pdf_path)
    total = len(doc)
    print(f"Processing: {pdf_path} ({total} pages, {workers} workers)")

    # Render all pages to JPEG first (fast, CPU-bound)
    page_images = {}
    for i, page in enumerate(doc):
        page_images[i + 1] = render_page_to_jpeg(page, dpi=dpi)
    doc.close()
    print(f"  All pages rendered, starting OCR...")

    # OCR in parallel (slow, I/O-bound waiting on Ollama)
    results = {}
    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = {
            executor.submit(ocr_page, pn, img, total): pn
            for pn, img in page_images.items()
        }
        for future in as_completed(futures):
            pn, text = future.result()
            results[pn] = text

    # Write output in page order
    parts = [f"--- Page {pn} ---\n{results[pn]}" for pn in sorted(results)]
    output_text = "\n\n".join(parts) + "\n"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(output_text)
    print(f"Output written to: {output_path}")


def default_output_path(pdf_path):
    """Return the default .txt output path alongside the PDF."""
    base, _ = os.path.splitext(pdf_path)
    return base + ".txt"


def main():
    parser = argparse.ArgumentParser(description="Extract text from scanned PDFs using glm-ocr via Ollama.")
    parser.add_argument("input", help="Path to a PDF file or a directory of PDFs")
    parser.add_argument("--output", "-o", help="Output text file path (default: same name as input with .txt)")
    parser.add_argument("--dpi", type=int, default=200, help="Render DPI (default: 200)")
    parser.add_argument("--workers", "-w", type=int, default=4, help="Parallel OCR workers (default: 4)")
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
            process_pdf(pdf, out, dpi=args.dpi, workers=args.workers)
    elif os.path.isfile(input_path):
        out = args.output if args.output else default_output_path(input_path)
        process_pdf(input_path, out, dpi=args.dpi, workers=args.workers)
    else:
        print(f"Input not found: {input_path}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
