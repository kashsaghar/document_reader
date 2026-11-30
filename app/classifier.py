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


SYSTEM_INSTRUCTION = "You are a document classification system."

CATEGORY_LIST = "\n".join(f"- {c}" for c in CATEGORIES)


def classify(text: str) -> dict:
    prompt = (
        f"Classify the document into one of these categories:\n{CATEGORY_LIST}\n\n"
        "Return a JSON object containing:\n"
        "- type\n"
        "- confidence (a number from 0 to 1)\n"
        "- reason (one short sentence)\n\n"
        f"DOCUMENT TEXT:\n{text[:8000]}"
    )
    try:
        resp = _get_client().models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                response_mime_type="application/json",
            ),
        )
        return json.loads(resp.text)
    except Exception:
        raise DocumentError(502, "Classification service failed. Try again later.")
