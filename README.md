# Document Reader

Upload a file — PDF, Word, Excel, or a scanned image — and get back its extracted text plus what kind of document it is (invoice, contract, report, resume, receipt, letter, form, spreadsheet/data, or other), classified by Gemini.

## How it works

1. **Upload** — `POST /analyze` with the file.
2. **Detect** — the real file type is read from the file's content (its "magic bytes"), not its extension, so a renamed or mislabeled file is caught instead of mishandled.
3. **Extract** — text is pulled out with the library that matches the real type:
   - PDF → PyMuPDF (falls back to OCR automatically if the PDF is a scanned image with no real text layer)
   - Word (`.docx`) → python-docx (paragraphs and table cells)
   - Excel (`.xlsx`) → openpyxl (calculated values, not formulas)
   - Images (PNG/JPEG/TIFF) → Tesseract OCR directly
4. **Classify** — the extracted text (first 8,000 characters) is sent to Gemini, which returns a document type, a confidence score, and a one-sentence reason.

## Supported formats

| Format | Notes |
|---|---|
| `.pdf` | Text and scanned (image-only) PDFs both work |
| `.docx` | Modern Word format only |
| `.xlsx` | Modern Excel format only |
| `.png`, `.jpg`/`.jpeg`, `.tiff` | Read via OCR |

Not supported: legacy `.doc`/`.xls`, and password-protected Office/PDF files (both raise a clear error instead of failing silently).

## Setup

### 1. Python environment

```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux
pip install -r requirements.txt
```

### 2. Tesseract OCR

Tesseract is a separate program, not a Python package — `pytesseract` just calls it. Install it for your OS (on Windows, the [UB Mannheim installer](https://github.com/UB-Mannheim/tesseract/wiki)) and make sure `tesseract` is on your `PATH`. Verify with:

```bash
tesseract --version
```

### 3. Gemini API key

Get a free key from [Google AI Studio](https://aistudio.google.com/apikey), then:

```bash
cp .env.example .env
```

Edit `.env` and set:

```
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-3.1-flash-lite
```

`GEMINI_MODEL` is configurable because Google periodically retires older models — if classification starts failing, check [AI Studio](https://aistudio.google.com/) for a currently-available model name and update `.env`, no code changes needed.

## Running it

```bash
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for an interactive test page, or call it directly:

```bash
curl -X POST http://127.0.0.1:8000/analyze -F "file=@samples/text.pdf"
```

Example response:

```json
{
  "filename": "text.pdf",
  "file_type": "pdf",
  "characters_read": 96,
  "classification": {
    "type": "other",
    "confidence": 0.85,
    "reason": "The document text does not contain typical business or formal structure."
  }
}
```

## Running tests

```bash
pytest tests/ -v
```

30 tests, all offline — Gemini calls are mocked so tests never hit the network, burn API quota, or depend on an internet connection. Sample files used by the tests (and generated on their own) live in `samples/`.

## Error handling

Every failure returns a clear JSON error instead of crashing:

| Status | Cause |
|---|---|
| 400 | Empty file |
| 413 | File larger than 10 MB |
| 415 | Unsupported or unrecognized file type (including a fake/mislabeled extension) |
| 422 | Corrupted file, password-protected file, old `.doc`/`.xls` format, or no readable text found |
| 502 | Gemini classification failed (service down, quota, bad response) |

```json
{ "error": "PDF is password-protected." }
```

## Known limits

- Legacy `.doc`/`.xls` and encrypted Office files are not supported.
- OCR accuracy depends on scan quality — low-resolution or skewed scans will read poorly.
- Only the first 8,000 characters of extracted text are sent to Gemini for classification.
- Subject to the Gemini free-tier rate limits.
- 10 MB max upload size.

## Project layout

```
app/
  main.py         # FastAPI app and the /analyze endpoint
  detector.py     # real file type from bytes
  extractors.py   # PDF, Word, Excel, image/OCR text extraction
  classifier.py   # Gemini classification call
  errors.py       # DocumentError + its FastAPI exception handler
tests/            # pytest suite, one file per module
samples/          # sample files used by the tests
```
