import json

import pytest

from app.classifier import classify
from app.errors import DocumentError


class FakeResponse:
    def __init__(self, text):
        self.text = text


class FakeModels:
    def __init__(self, response_text):
        self._response_text = response_text

    def generate_content(self, **kwargs):
        return FakeResponse(self._response_text)


class FakeClient:
    def __init__(self, response_text):
        self.models = FakeModels(response_text)


def test_classify_returns_parsed_json(monkeypatch):
    fake = FakeClient(json.dumps({"type": "invoice", "reason": "has line items and a total"}))
    monkeypatch.setattr("app.classifier._get_client", lambda: fake)

    result = classify("Invoice #123\nTotal due: $50.00")

    assert result == {"type": "invoice", "reason": "has line items and a total"}


def test_classify_wraps_failures(monkeypatch):
    def broken():
        raise RuntimeError("network down")

    monkeypatch.setattr("app.classifier._get_client", broken)

    with pytest.raises(DocumentError) as exc:
        classify("some text")
    assert exc.value.status_code == 502


def test_classify_wraps_bad_json(monkeypatch):
    fake = FakeClient("not valid json")
    monkeypatch.setattr("app.classifier._get_client", lambda: fake)

    with pytest.raises(DocumentError) as exc:
        classify("some text")
    assert exc.value.status_code == 502
