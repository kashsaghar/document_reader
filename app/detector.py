import io
import zipfile

from app.errors import DocumentError


def detect_type(data: bytes) -> str:
    if data.startswith(b"%PDF-"):
        return "pdf"

    if data.startswith(b"PK\x03\x04"):  # zip container
        try:
            names = zipfile.ZipFile(io.BytesIO(data)).namelist()
        except zipfile.BadZipFile:
            raise DocumentError(422, "File is corrupted.")
        if any(n.startswith("word/") for n in names):
            return "docx"
        if any(n.startswith("xl/") for n in names):
            return "xlsx"
        raise DocumentError(415, "Unsupported or unrecognized file type.")

    if data.startswith(b"\xd0\xcf\x11\xe0"):
        raise DocumentError(
            422,
            "Password-protected or old Office file (.doc/.xls) is not supported.",
        )

    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if data.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if data[:4] in (b"II*\x00", b"MM\x00*"):
        return "tiff"

    raise DocumentError(415, "Unsupported or unrecognized file type.")
