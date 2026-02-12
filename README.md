# PDF OCR Extraction Tool

Two approaches for extracting text from scanned PDF documents, both running entirely locally.

## Approaches

| Script | Engine | Speed | Best For |
|--------|--------|-------|----------|
| `ocr_ollama.py` | glm-ocr vision model via Ollama | Slower (~10-20s/page) | Degraded scans, complex layouts |
| `ocr_tesseract.py` | Tesseract via OCRmyPDF | Fast (~1-2s/page) | Clean scans, batch processing |

Both scripts share the same CLI interface and accept a single PDF or a directory of PDFs.

---

## ocr_ollama.py — Vision Model Approach

Renders each PDF page to a JPEG image, sends it to the `glm-ocr` vision model via Ollama's local API, and combines the extracted text into a `.txt` file. Pages are processed in parallel (4 workers by default).

### Prerequisites

- **Python 3.8+**
- **Ollama** installed and running locally (`http://localhost:11434`)
- **glm-ocr** model pulled:
  ```
  ollama pull glm-ocr
  ```

### Installation

```bash
pip install PyMuPDF Pillow requests
```

### Usage

```bash
python3 ocr_ollama.py document.pdf
python3 ocr_ollama.py /path/to/pdfs/
```

### Options

| Flag | Default | Description |
|------|---------|-------------|
| `--output`, `-o` | `<input>.txt` | Custom output file path |
| `--dpi` | `200` | Render resolution (higher = better quality, slower) |
| `--workers`, `-w` | `4` | Number of parallel OCR workers |

### Output Format

```
--- Page 1 ---
Text from page one...

--- Page 2 ---
Text from page two...
```

---

## ocr_tesseract.py — Tesseract Approach

Uses OCRmyPDF to run Tesseract OCR on the PDF. Produces both a `.txt` text file and a searchable PDF (with an embedded text layer so you can Cmd+F/Ctrl+F in the PDF).

### Prerequisites

- **Python 3.8+**
- **Tesseract** and **Ghostscript**:
  ```bash
  brew install tesseract ghostscript
  ```

### Installation

```bash
pip install ocrmypdf
```

### Usage

```bash
python3 ocr_tesseract.py document.pdf
python3 ocr_tesseract.py /path/to/pdfs/
```

This creates two files per PDF:
- `document.txt` — extracted text
- `document_searchable.pdf` — searchable copy of the original PDF

### Options

| Flag | Default | Description |
|------|---------|-------------|
| `--output`, `-o` | `<input>.txt` | Custom output file path |
| `--dpi` | `200` | Image DPI for OCR |

---

## Performance Tips

- **DPI**: 200 is a good default. Use 150 for faster processing of clean documents, or 300 for fine print.
- **Ollama workers**: Increase `--workers` if your GPU/CPU has headroom. Each worker sends a concurrent request to Ollama.
- The Ollama approach auto-caps images at 2000px on the longest side to keep inference fast.
- The Tesseract approach is significantly faster and doesn't require a GPU, but may produce lower quality results on degraded scans.
