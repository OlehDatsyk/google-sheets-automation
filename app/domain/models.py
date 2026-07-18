"""
Domain entities.

These are plain dataclasses that represent core business concepts. They have
no dependency on FastAPI, Pydantic, Google, or OpenAI - keeping the domain
layer pure, per Clean Architecture principles.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class ReportType(str, Enum):
    SUMMARY = "summary"
    ANALYSIS = "analysis"
    CHART = "chart"


@dataclass(slots=True)
class SheetRange:
    """A logical reference to a range of cells inside a spreadsheet."""

    spreadsheet_id: str
    sheet_name: str
    cell_range: str | None = None

    @property
    def a1_notation(self) -> str:
        if self.cell_range:
            return f"{self.sheet_name}!{self.cell_range}"
        return self.sheet_name


@dataclass(slots=True)
class SheetData:
    """The raw tabular data read from (or to be written to) a spreadsheet."""

    headers: list[str]
    rows: list[list[str]] = field(default_factory=list)

    @property
    def row_count(self) -> int:
        return len(self.rows)

    @property
    def column_count(self) -> int:
        return len(self.headers)

    def as_records(self) -> list[dict[str, str]]:
        """Convert rows into a list of header -> value dictionaries."""
        records: list[dict[str, str]] = []
        for row in self.rows:
            padded = row + [""] * (len(self.headers) - len(row))
            records.append(dict(zip(self.headers, padded)))
        return records


@dataclass(slots=True)
class AnalysisJob:
    """Represents a persisted record of an AI analysis run."""

    id: int | None
    spreadsheet_id: str
    sheet_name: str
    prompt: str
    result: str
    report_type: ReportType
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
