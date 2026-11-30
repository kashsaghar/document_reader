import io
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
SAMPLES = Path(__file__).resolve().parent.parent / "samples"


def load(name: str) -> bytes:
    return (SAMPLES / name).read_bytes()


def test_empty_file_rejected():
    r = client.post("/analyze", files={"file": ("empty.pdf", io.BytesIO(b""))})
    assert r.status_code == 400
    assert "empty" in r.json()["error"].lower()


def test_oversized_file_rejected():
    big = b"x" * (10 * 1024 * 1024 + 1)
    r = client.post("/analyze", files={"file": ("big.pdf", io.BytesIO(big))})
    assert r.status_code == 413


def test_fake_extension_rejected():
    r = client.post("/analyze", files={"file": ("fake.pdf", io.BytesIO(load("fake.pdf")))})
    assert r.status_code == 415


def test_full_pdf_flow(monkeypatch):
    monkeypatch.setattr(
        "app.main.classify",
        lambda text: {"type": "invoice", "reason": "mocked for test"},
    )
    r = client.post("/analyze", files={"file": ("text.pdf", io.BytesIO(load("text.pdf")))})
    assert r.status_code == 200
    body = r.json()
    assert body["filename"] == "text.pdf"
    assert body["file_type"] == "pdf"
    assert body["classification"]["type"] == "invoice"
    assert body["characters_read"] > 0
