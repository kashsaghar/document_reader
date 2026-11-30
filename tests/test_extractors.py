import io
from pathlib import Path

import pytest
from PIL import Image

from app.errors import DocumentError
from app.extractors import extract_text, read_docx, read_image, read_pdf, read_xlsx

SAMPLES = Path(__file__).resolve().parent.parent / "samples"


def load(name: str) -> bytes:
    return (SAMPLES / name).read_bytes()


def test_read_pdf_normal_text():
    text = read_pdf(load("text.pdf"))
    assert "normal text PDF" in text


def test_read_pdf_corrupted():
    with pytest.raises(DocumentError) as exc:
        read_pdf(load("corrupted.pdf"))
    assert exc.value.status_code == 422


def test_read_pdf_password_protected():
    with pytest.raises(DocumentError) as exc:
        read_pdf(load("encrypted.pdf"))
    assert exc.value.status_code == 422


def test_read_pdf_scanned_uses_ocr():
    text = read_pdf(load("scanned.pdf"))
    assert "SCANNED" in text.upper()


def test_read_docx_paragraph_and_table():
    text = read_docx(load("text.docx"))
    assert "normal Word document" in text
    assert "Widget | 9.99" in text


def test_read_docx_corrupted():
    with pytest.raises(DocumentError) as exc:
        read_docx(load("corrupted.docx"))
    assert exc.value.status_code == 422


def test_read_xlsx_sheet_and_values():
    text = read_xlsx(load("text.xlsx"))
    assert "[Sheet: Sheet1]" in text
    assert "Widget | 9.99" in text


def test_read_xlsx_corrupted():
    with pytest.raises(DocumentError) as exc:
        read_xlsx(load("corrupted.xlsx"))
    assert exc.value.status_code == 422


def test_read_image_ocr():
    text = read_image(load("scan.png"))
    assert len(text.strip()) > 0


def test_extract_text_dispatches_by_kind():
    assert "normal text PDF" in extract_text(load("text.pdf"), "pdf")
    assert "Widget | 9.99" in extract_text(load("text.docx"), "docx")
    assert "Widget | 9.99" in extract_text(load("text.xlsx"), "xlsx")


def test_extract_text_no_readable_text():
    blank = Image.new("RGB", (50, 50), color="white")
    buf = io.BytesIO()
    blank.save(buf, format="PNG")
    with pytest.raises(DocumentError) as exc:
        extract_text(buf.getvalue(), "png")
    assert exc.value.status_code == 422
