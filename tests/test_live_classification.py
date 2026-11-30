import os
from pathlib import Path

import pytest
from dotenv import load_dotenv

from app.classifier import classify
from app.extractors import read_pdf

load_dotenv()

SAMPLES = Path(__file__).resolve().parent.parent / "samples"

requires_gemini_key = pytest.mark.skipif(
    not os.getenv("GEMINI_API_KEY"),
    reason="GEMINI_API_KEY not set, skipping live Gemini call",
)


def load_text(name: str) -> str:
    return read_pdf((SAMPLES / name).read_bytes())


@requires_gemini_key
def test_resume_classified_as_resume():
    result = classify(load_text("Kashmala_Saghar_AI_Resume.pdf"))
    assert result["type"] == "resume"


@requires_gemini_key
def test_invoice_classified_as_invoice():
    result = classify(load_text("Sample Vendor Invoice.pdf"))
    assert result["type"] == "invoice"
