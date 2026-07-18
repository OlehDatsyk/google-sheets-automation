"""
Pydantic v2 schemas used at the API boundary (request/response contracts).

Keeping these separate from `app.domain.models` follows Clean Architecture:
the inner domain layer stays framework-agnostic, while this module adapts
domain data to/from the outside world (HTTP/JSON).
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator


# --------------------------------------------------------------------------- #
# Shared
# --------------------------------------------------------------------------- #
class ReportTypeSchema(str, Enum):
    SUMMARY = "summary"
    ANALYSIS = "analysis"
    CHART = "chart"


class HealthResponse(BaseModel):
    status: str = "ok"
    app_name: str
    version: str
    openai_configured: bool
    google_configured: bool


class ErrorResponse(BaseModel):
    error: str
    detail: str | None = None


# --------------------------------------------------------------------------- #
# Sheets: read
# --------------------------------------------------------------------------- #
class SheetReadRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    spreadsheet_id: str = Field(..., min_length=10, description="Google Sheets spreadsheet ID")
    sheet_name: str = Field(..., min_length=1, description="Name of the sheet/tab")
    cell_range: str | None = Field(
        default=None, description="Optional A1 range, e.g. 'A1:D50'. Omit to read the whole sheet."
    )
    has_header: bool = Field(default=True, description="Whether the first row is a header row")


class SheetReadResponse(BaseModel):
    spreadsheet_id: str
    sheet_name: str
    headers: list[str]
    rows: list[list[str]]
    row_count: int
    column_count: int


# --------------------------------------------------------------------------- #
# Sheets: write
# --------------------------------------------------------------------------- #
class SheetWriteRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    spreadsheet_id: str = Field(..., min_length=10)
    sheet_name: str = Field(..., min_length=1)
    cell_range: str = Field(..., min_length=1, description="A1 range to write to, e.g. 'A1'")
    values: list[list[str]] = Field(..., min_length=1, description="2D array of values to write")

    @field_validator("values")
    @classmethod
    def validate_values_not_empty(cls, value: list[list[str]]) -> list[list[str]]:
        if not any(row for row in value):
            raise ValueError("values must contain at least one non-empty row")
        return value


class SheetWriteResponse(BaseModel):
    spreadsheet_id: str
    sheet_name: str
    updated_range: str
    updated_cells: int


# --------------------------------------------------------------------------- #
# Sheets: update rows
# --------------------------------------------------------------------------- #
class RowUpdate(BaseModel):
    row_number: int = Field(..., ge=1, description="1-indexed spreadsheet row number")
    values: list[str] = Field(..., min_length=1)


class SheetUpdateRowsRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    spreadsheet_id: str = Field(..., min_length=10)
    sheet_name: str = Field(..., min_length=1)
    updates: list[RowUpdate] = Field(..., min_length=1)


class SheetUpdateRowsResponse(BaseModel):
    spreadsheet_id: str
    sheet_name: str
    rows_updated: int


# --------------------------------------------------------------------------- #
# AI Analysis
# --------------------------------------------------------------------------- #
class AIAnalysisRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    spreadsheet_id: str = Field(..., min_length=10)
    sheet_name: str = Field(..., min_length=1)
    cell_range: str | None = None
    instruction: str = Field(
        ...,
        min_length=3,
        max_length=2000,
        description="What you want the AI to do with the data, e.g. 'Summarize sales trends'",
    )


class AIAnalysisResponse(BaseModel):
    spreadsheet_id: str
    sheet_name: str
    instruction: str
    result: str
    model: str


class AISummaryRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    spreadsheet_id: str = Field(..., min_length=10)
    sheet_name: str = Field(..., min_length=1)
    cell_range: str | None = None
    max_sentences: int = Field(default=5, ge=1, le=20)


class AISummaryResponse(BaseModel):
    spreadsheet_id: str
    sheet_name: str
    summary: str
    model: str


# --------------------------------------------------------------------------- #
# Reports & Charts
# --------------------------------------------------------------------------- #
class ReportGenerateRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    spreadsheet_id: str = Field(..., min_length=10)
    sheet_name: str = Field(..., min_length=1)
    cell_range: str | None = None
    report_type: ReportTypeSchema = ReportTypeSchema.SUMMARY
    title: str = Field(default="Automated Report", max_length=200)


class ReportGenerateResponse(BaseModel):
    id: int
    title: str
    report_type: ReportTypeSchema
    content: str
    created_at: datetime


class ChartRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    spreadsheet_id: str = Field(..., min_length=10)
    sheet_name: str = Field(..., min_length=1)
    cell_range: str | None = None
    category_column: str = Field(..., description="Header name to use as chart categories (x-axis)")
    value_column: str = Field(..., description="Header name to use as chart values (y-axis)")
    chart_type: str = Field(default="bar", pattern="^(bar|line|pie)$")


class ChartDataPoint(BaseModel):
    label: str
    value: float


class ChartResponse(BaseModel):
    chart_type: str
    category_column: str
    value_column: str
    data_points: list[ChartDataPoint]
    svg: str


# --------------------------------------------------------------------------- #
# Job history
# --------------------------------------------------------------------------- #
class AnalysisJobSchema(BaseModel):
    id: int
    spreadsheet_id: str
    sheet_name: str
    prompt: str
    result: str
    report_type: ReportTypeSchema
    created_at: datetime


class AnalysisJobListResponse(BaseModel):
    jobs: list[AnalysisJobSchema]
    count: int
