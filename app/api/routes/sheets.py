"""Routes for reading, writing, and updating Google Sheets data."""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends

from app.api.dependencies import get_sheets_service
from app.domain.models import SheetRange
from app.domain.schemas import (
    SheetReadRequest,
    SheetReadResponse,
    SheetUpdateRowsRequest,
    SheetUpdateRowsResponse,
    SheetWriteRequest,
    SheetWriteResponse,
)
from app.services.google_sheets_service import GoogleSheetsService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/sheets", tags=["Sheets"])


@router.post("/read", response_model=SheetReadResponse, summary="Read spreadsheet data")
def read_sheet(
    payload: SheetReadRequest,
    sheets_service: GoogleSheetsService = Depends(get_sheets_service),
) -> SheetReadResponse:
    sheet_range = SheetRange(
        spreadsheet_id=payload.spreadsheet_id,
        sheet_name=payload.sheet_name,
        cell_range=payload.cell_range,
    )
    sheet_data = sheets_service.read_range(sheet_range, has_header=payload.has_header)
    return SheetReadResponse(
        spreadsheet_id=payload.spreadsheet_id,
        sheet_name=payload.sheet_name,
        headers=sheet_data.headers,
        rows=sheet_data.rows,
        row_count=sheet_data.row_count,
        column_count=sheet_data.column_count,
    )


@router.post("/write", response_model=SheetWriteResponse, summary="Write spreadsheet data")
def write_sheet(
    payload: SheetWriteRequest,
    sheets_service: GoogleSheetsService = Depends(get_sheets_service),
) -> SheetWriteResponse:
    sheet_range = SheetRange(
        spreadsheet_id=payload.spreadsheet_id,
        sheet_name=payload.sheet_name,
        cell_range=payload.cell_range,
    )
    result = sheets_service.write_range(sheet_range, payload.values)
    return SheetWriteResponse(
        spreadsheet_id=payload.spreadsheet_id,
        sheet_name=payload.sheet_name,
        updated_range=result.get("updatedRange", sheet_range.a1_notation),
        updated_cells=result.get("updatedCells", 0),
    )


@router.post(
    "/update-rows", response_model=SheetUpdateRowsResponse, summary="Update specific rows"
)
def update_rows(
    payload: SheetUpdateRowsRequest,
    sheets_service: GoogleSheetsService = Depends(get_sheets_service),
) -> SheetUpdateRowsResponse:
    row_updates = {update.row_number: update.values for update in payload.updates}
    updated = sheets_service.update_rows(
        spreadsheet_id=payload.spreadsheet_id,
        sheet_name=payload.sheet_name,
        row_updates=row_updates,
    )
    return SheetUpdateRowsResponse(
        spreadsheet_id=payload.spreadsheet_id,
        sheet_name=payload.sheet_name,
        rows_updated=updated,
    )
