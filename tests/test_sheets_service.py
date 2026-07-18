"""Tests for SheetData domain logic and validator utilities."""

from __future__ import annotations

from app.domain.models import SheetData, SheetRange
from app.utils.validators import is_valid_a1_range, is_valid_spreadsheet_id, safe_float


def test_sheet_range_a1_notation_with_range() -> None:
    sheet_range = SheetRange(spreadsheet_id="abc123", sheet_name="Sheet1", cell_range="A1:D10")
    assert sheet_range.a1_notation == "Sheet1!A1:D10"


def test_sheet_range_a1_notation_without_range() -> None:
    sheet_range = SheetRange(spreadsheet_id="abc123", sheet_name="Sheet1")
    assert sheet_range.a1_notation == "Sheet1"


def test_sheet_data_row_and_column_counts() -> None:
    data = SheetData(headers=["Name", "Revenue"], rows=[["Alice", "100"], ["Bob", "200"]])
    assert data.row_count == 2
    assert data.column_count == 2


def test_sheet_data_as_records_pads_short_rows() -> None:
    data = SheetData(headers=["Name", "Revenue", "Region"], rows=[["Alice", "100"]])
    records = data.as_records()
    assert records == [{"Name": "Alice", "Revenue": "100", "Region": ""}]


def test_is_valid_spreadsheet_id() -> None:
    assert is_valid_spreadsheet_id("1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms")
    assert not is_valid_spreadsheet_id("short")


def test_is_valid_a1_range() -> None:
    assert is_valid_a1_range("A1:D10")
    assert is_valid_a1_range("B5")
    assert not is_valid_a1_range("not-a-range")


def test_safe_float_parses_formatted_numbers() -> None:
    assert safe_float("$1,200.50") == 1200.50
    assert safe_float("45%") == 45.0
    assert safe_float("not-a-number", default=-1.0) == -1.0
