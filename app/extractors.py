import io

import pymupdf
import pytesseract
from docx import Document
from openpyxl import load_workbook
from PIL import Image

from app.errors import DocumentError


def read_pdf(data: bytes) -> str:
    try:
        doc = pymupdf.open(stream=data, filetype="pdf")
    except Exception:
        raise DocumentError(422, "PDF is corrupted and cannot be opened.")

    if doc.needs_pass:
        raise DocumentError(422, "PDF is password-protected.")

    text = "\n".join(page.get_text() for page in doc)
    if len(text.strip()) < 20:  # likely a scanned PDF
        text = ocr_pdf(doc)
    return text


def ocr_pdf(doc: "pymupdf.Document") -> str:
    parts = []
    for page in doc:
        pix = page.get_pixmap(dpi=200)
        img = Image.open(io.BytesIO(pix.tobytes("png")))
        parts.append(pytesseract.image_to_string(img))
    return "\n".join(parts)


def read_docx(data: bytes) -> str:
    try:
        doc = Document(io.BytesIO(data))
    except Exception:
        raise DocumentError(422, "Word file is corrupted and cannot be opened.")

    lines = [p.text for p in doc.paragraphs]
    for table in doc.tables:
        for row in table.rows:
            lines.append(" | ".join(c.text for c in row.cells))
    return "\n".join(lines)


def read_xlsx(data: bytes) -> str:
    try:
        wb = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    except Exception:
        raise DocumentError(422, "Excel file is corrupted and cannot be opened.")

    lines = []
    for ws in wb:
        lines.append(f"[Sheet: {ws.title}]")
        for row in ws.iter_rows(values_only=True):
            if any(c is not None for c in row):
                lines.append(" | ".join("" if c is None else str(c) for c in row))
    return "\n".join(lines)


def read_image(data: bytes) -> str:
    try:
        img = Image.open(io.BytesIO(data))
    except Exception:
        raise DocumentError(422, "Image file is corrupted and cannot be opened.")
    return pytesseract.image_to_string(img)


READERS = {
    "pdf": read_pdf,
    "docx": read_docx,
    "xlsx": read_xlsx,
    "png": read_image,
    "jpeg": read_image,
    "tiff": read_image,
}


def extract_text(data: bytes, kind: str) -> str:
    reader = READERS[kind]
    text = reader(data)
    if not text.strip():
        raise DocumentError(422, "No readable text found in this file.")
    return text
