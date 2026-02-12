# PDF OCR Extraction Tool

Extract text from scanned PDF documents using the [glm-ocr](https://ollama.com/library/glm-ocr) vision model running locally via [Ollama](https://ollama.com).

## How It Works

1. Renders each PDF page to a JPEG image using PyMuPDF
2. Sends each image to the `glm-ocr` model via Ollama's local API for text extraction
3. Combines results into a single `.txt` file with page separators

Pages are processed in parallel (4 workers by default) to speed up extraction.

## Prerequisites

- **Python 3.8+**
- **Ollama** installed and running locally (`http://localhost:11434`)
- **glm-ocr** model pulled:
  ```
  ollama pull glm-ocr
  ```

## Installation

```bash
pip install PyMuPDF Pillow requests
```

## Usage

### Single PDF

```bash
python3 ocr_extract.py document.pdf
```

This creates `document.txt` alongside the input file.

### Directory of PDFs

```bash
python3 ocr_extract.py /path/to/pdfs/
```

Processes all `.pdf` files in the directory, creating a `.txt` file next to each one.

### Options

| Flag | Default | Description |
|------|---------|-------------|
| `--output`, `-o` | `<input>.txt` | Custom output file path |
| `--dpi` | `200` | Render resolution (higher = better quality, slower) |
| `--workers`, `-w` | `4` | Number of parallel OCR workers |

### Examples

```bash
# Custom output path
python3 ocr_extract.py scan.pdf -o extracted.txt

# Higher quality for small or fine print
python3 ocr_extract.py scan.pdf --dpi 300

# More parallelism if your system can handle it
python3 ocr_extract.py scan.pdf --workers 8
```

## Output Format

Each page is separated by a header:

```
--- Page 1 ---
Text from page one...

--- Page 2 ---
Text from page two...
```

## Performance Tips

- **DPI**: 200 is a good default. Use 150 for faster processing of clean documents, or 300 for fine print.
- **Workers**: Increase if your GPU/CPU has headroom. Each worker sends a concurrent request to Ollama.
- Images are automatically capped at 2000px on the longest side to keep inference fast.
