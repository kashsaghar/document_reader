import io
import zipfile

import pytest

from app.detector import detect_type
from app.errors import DocumentError


def make_zip(*entry_names: str) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for name in entry_names:
            zf.writestr(name, "x")
    return buf.getvalue()


def test_pdf():
    assert detect_type(b"%PDF-1.4 rest of file") == "pdf"


def test_docx():
    data = make_zip("word/document.xml", "[Content_Types].xml")
    assert detect_type(data) == "docx"


def test_xlsx():
    data = make_zip("xl/workbook.xml", "[Content_Types].xml")
    assert detect_type(data) == "xlsx"


def test_corrupted_zip():
    with pytest.raises(DocumentError) as exc:
        detect_type(b"PK\x03\x04" + b"not a real zip")
    assert exc.value.status_code == 422


def test_unrecognized_zip():
    data = make_zip("some/other/file.txt")
    with pytest.raises(DocumentError) as exc:
        detect_type(data)
    assert exc.value.status_code == 415


def test_old_office_format():
    with pytest.raises(DocumentError) as exc:
        detect_type(b"\xd0\xcf\x11\xe0" + b"rest")
    assert exc.value.status_code == 422


def test_png():
    assert detect_type(b"\x89PNG\r\n\x1a\n" + b"rest") == "png"


def test_jpeg():
    assert detect_type(b"\xff\xd8\xff" + b"rest") == "jpeg"


def test_tiff_little_endian():
    assert detect_type(b"II*\x00" + b"rest") == "tiff"


def test_tiff_big_endian():
    assert detect_type(b"MM\x00*" + b"rest") == "tiff"


def test_unsupported_type():
    with pytest.raises(DocumentError) as exc:
        detect_type(b"random garbage bytes")
    assert exc.value.status_code == 415


def test_empty_bytes():
    with pytest.raises(DocumentError):
        detect_type(b"")
