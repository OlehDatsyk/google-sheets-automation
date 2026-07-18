"""Tests for OpenAIService using a mocked OpenAI client (no real API calls)."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from app.core.config import Settings
from app.core.exceptions import ConfigurationError
from app.domain.models import SheetData
from app.services.openai_service import OpenAIService


def _settings(api_key: str = "sk-test-key") -> Settings:
    return Settings(openai_api_key=api_key, openai_model="gpt-4.1-mini")


def test_analyze_raises_when_not_configured() -> None:
    service = OpenAIService(settings=_settings(api_key=""))
    sheet_data = SheetData(headers=["A"], rows=[["1"]])
    with pytest.raises(ConfigurationError):
        service.analyze(sheet_data, "Summarize this")


@patch("app.services.openai_service.OpenAI")
def test_analyze_calls_responses_api_and_returns_text(mock_openai_cls: MagicMock) -> None:
    mock_client = MagicMock()
    mock_client.responses.create.return_value = SimpleNamespace(output_text="Great insights here.")
    mock_openai_cls.return_value = mock_client

    service = OpenAIService(settings=_settings())
    sheet_data = SheetData(headers=["Name", "Revenue"], rows=[["Alice", "100"]])

    result = service.analyze(sheet_data, "Summarize revenue")

    assert result == "Great insights here."
    mock_client.responses.create.assert_called_once()
    call_kwargs = mock_client.responses.create.call_args.kwargs
    assert call_kwargs["model"] == "gpt-4.1-mini"
    assert call_kwargs["input"][0]["role"] == "system"
    assert "Summarize revenue" in call_kwargs["input"][1]["content"]


@patch("app.services.openai_service.OpenAI")
def test_summarize_uses_summary_prompt(mock_openai_cls: MagicMock) -> None:
    mock_client = MagicMock()
    mock_client.responses.create.return_value = SimpleNamespace(output_text="Summary text.")
    mock_openai_cls.return_value = mock_client

    service = OpenAIService(settings=_settings())
    sheet_data = SheetData(headers=["Name"], rows=[["Alice"]])

    result = service.summarize(sheet_data, max_sentences=3)

    assert result == "Summary text."
    call_kwargs = mock_client.responses.create.call_args.kwargs
    assert "at most 3 sentences" in call_kwargs["input"][1]["content"]
