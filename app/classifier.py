import json
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from app.errors import DocumentError

load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")

CATEGORIES = [
    "invoice", "contract", "report", "resume", "receipt",
    "letter", "form", "spreadsheet/data", "other",
]

_client = None


def _get_client() -> genai.Client:
    global _client
    if _client is None:
        _client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    return _client


def classify(text: str) -> dict:
    prompt = (
        f"Classify this document into one of: {CATEGORIES}.\n"
        'Reply as JSON: {"type": "...", "reason": "one short sentence"}\n\n'
        f"Document text:\n{text[:8000]}"
    )
    try:
        resp = _get_client().models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json"),
        )
        return json.loads(resp.text)
    except Exception:
        raise DocumentError(502, "Classification service failed. Try again later.")
