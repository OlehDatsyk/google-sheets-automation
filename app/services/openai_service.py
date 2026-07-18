"""
OpenAI service.

Wraps the OpenAI Python SDK's Responses API (`client.responses.create`) to
perform AI-powered analysis and summarization of spreadsheet data.
"""

from __future__ import annotations

import logging

from openai import APIError, OpenAI, OpenAIError

from app.core.config import Settings
from app.core.exceptions import ConfigurationError, OpenAIServiceError
from app.domain.models import SheetData

logger = logging.getLogger(__name__)

_ANALYSIS_SYSTEM_PROMPT = (
    "You are a meticulous data analyst assistant embedded in a spreadsheet "
    "automation platform. You are given tabular data extracted from a Google "
    "Sheet along with an instruction. Respond with clear, well-structured, "
    "concise analysis in plain text (use short paragraphs or bullet points). "
    "Never invent data that is not present in the provided table."
)

_SUMMARY_SYSTEM_PROMPT = (
    "You are a summarization assistant embedded in a spreadsheet automation "
    "platform. Summarize the given tabular data into a short, factual "
    "overview highlighting the most important patterns, totals, or "
    "outliers. Do not invent data that is not present in the table."
)

# Cap how much raw table text we send to the model to control token usage.
_MAX_ROWS_IN_PROMPT = 200


class OpenAIService:
    """High-level interface for AI analysis and summarization via OpenAI."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client: OpenAI | None = None

    def _get_client(self) -> OpenAI:
        if not self._settings.is_openai_configured:
            raise ConfigurationError(
                "OPENAI_API_KEY is not set. Add it to your .env file. "
                "See INSTRUCTION.md section 10 for how to obtain a key."
            )
        if self._client is None:
            self._client = OpenAI(api_key=self._settings.openai_api_key)
        return self._client

    @staticmethod
    def _sheet_data_to_text(sheet_data: SheetData) -> str:
        """Render SheetData as a compact, model-friendly text table."""
        lines = ["\t".join(sheet_data.headers)]
        for row in sheet_data.rows[:_MAX_ROWS_IN_PROMPT]:
            lines.append("\t".join(row))
        if sheet_data.row_count > _MAX_ROWS_IN_PROMPT:
            lines.append(f"... ({sheet_data.row_count - _MAX_ROWS_IN_PROMPT} more rows truncated)")
        return "\n".join(lines)

    def _call_responses_api(self, system_prompt: str, user_prompt: str) -> str:
        client = self._get_client()
        try:
            response = client.responses.create(
                model=self._settings.openai_model,
                input=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
        except (APIError, OpenAIError) as exc:
            logger.exception("OpenAI Responses API call failed")
            raise OpenAIServiceError(f"OpenAI API request failed: {exc}") from exc

        text = getattr(response, "output_text", None)
        if not text:
            raise OpenAIServiceError("OpenAI API returned an empty response.")
        return text.strip()

    def analyze(self, sheet_data: SheetData, instruction: str) -> str:
        """Run a free-form AI analysis instruction against spreadsheet data."""
        table_text = self._sheet_data_to_text(sheet_data)
        user_prompt = (
            f"Instruction: {instruction}\n\n"
            f"Spreadsheet data ({sheet_data.row_count} rows, "
            f"{sheet_data.column_count} columns):\n{table_text}"
        )
        logger.info("Requesting AI analysis (%d rows)", sheet_data.row_count)
        return self._call_responses_api(_ANALYSIS_SYSTEM_PROMPT, user_prompt)

    def summarize(self, sheet_data: SheetData, max_sentences: int = 5) -> str:
        """Generate a concise natural-language summary of spreadsheet data."""
        table_text = self._sheet_data_to_text(sheet_data)
        user_prompt = (
            f"Summarize the following data in at most {max_sentences} sentences.\n\n"
            f"Spreadsheet data ({sheet_data.row_count} rows, "
            f"{sheet_data.column_count} columns):\n{table_text}"
        )
        logger.info("Requesting AI summary (%d rows)", sheet_data.row_count)
        return self._call_responses_api(_SUMMARY_SYSTEM_PROMPT, user_prompt)
