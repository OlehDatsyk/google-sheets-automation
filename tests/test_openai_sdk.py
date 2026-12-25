"""Drive OpenAIService through the real OpenAI SDK against a fake HTTP server.

The other AI tests replace the SDK with a MagicMock, so they cannot notice
when the installed openai package lacks an API the service calls.
"""

from __future__ import annotations

import json

import httpx
import pytest
from openai import OpenAI

from app.core.config import Settings
from app.core.exceptions import OpenAIServiceError
from app.domain.models import SheetData
from app.services.openai_service import OpenAIService

SHEET = SheetData(headers=["Region", "Sales"], rows=[["North", "120"], ["South", "80"]])


def _response_body(text: str) -> dict:
    return {
        "id": "resp_1",
        "object": "response",
        "created_at": 1700000000,
        "status": "completed",
        "model": "gpt-4.1-mini",
        "output": [
            {
                "type": "message",
                "id": "msg_1",
                "status": "completed",
                "role": "assistant",
                "content": [{"type": "output_text", "text": text, "annotations": []}],
            }
        ],
        "parallel_tool_calls": True,
        "tool_choice": "auto",
        "tools": [],
    }


def _service(handler) -> tuple[OpenAIService, list[httpx.Request]]:
    requests: list[httpx.Request] = []

    def record(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return handler(request)

    service = OpenAIService(Settings(openai_api_key="sk-test-key", openai_model="gpt-4.1-mini"))
    service._client = OpenAI(
        api_key="sk-test-key",
        http_client=httpx.Client(transport=httpx.MockTransport(record)),
        max_retries=0,
    )
    return service, requests


def test_analyze_calls_the_responses_endpoint() -> None:
    service, requests = _service(lambda r: httpx.Response(200, json=_response_body("  North leads.  ")))

    assert service.analyze(SHEET, "Which region sells most?") == "North leads."

    (request,) = requests
    assert request.url.path == "/v1/responses"
    body = json.loads(request.content)
    assert body["model"] == "gpt-4.1-mini"
    assert [item["role"] for item in body["input"]] == ["system", "user"]
    assert "Which region sells most?" in body["input"][1]["content"]
    assert "North\t120" in body["input"][1]["content"]


def test_summarize_returns_output_text() -> None:
    service, _ = _service(lambda r: httpx.Response(200, json=_response_body("Two regions.")))

    assert service.summarize(SHEET, max_sentences=2) == "Two regions."


def test_api_error_becomes_service_error() -> None:
    service, _ = _service(
        lambda r: httpx.Response(401, json={"error": {"message": "Incorrect API key", "type": "invalid_request_error"}})
    )

    with pytest.raises(OpenAIServiceError, match="OpenAI API request failed"):
        service.analyze(SHEET, "Anything")
