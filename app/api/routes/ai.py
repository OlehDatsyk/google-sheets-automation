"""Routes for AI-powered analysis and summarization of spreadsheet data."""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends

from app.api.dependencies import get_openai_service, get_sheets_service
from app.core.config import Settings, get_settings
from app.domain.models import SheetRange
from app.domain.schemas import (
    AIAnalysisRequest,
    AIAnalysisResponse,
    AISummaryRequest,
    AISummaryResponse,
)
from app.services.google_sheets_service import GoogleSheetsService
from app.services.openai_service import OpenAIService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/ai", tags=["AI Analysis"])


@router.post("/analyze", response_model=AIAnalysisResponse, summary="Run AI analysis on sheet data")
def analyze_sheet(
    payload: AIAnalysisRequest,
    sheets_service: GoogleSheetsService = Depends(get_sheets_service),
    openai_service: OpenAIService = Depends(get_openai_service),
    settings: Settings = Depends(get_settings),
) -> AIAnalysisResponse:
    sheet_range = SheetRange(
        spreadsheet_id=payload.spreadsheet_id,
        sheet_name=payload.sheet_name,
        cell_range=payload.cell_range,
    )
    sheet_data = sheets_service.read_range(sheet_range)
    result = openai_service.analyze(sheet_data, payload.instruction)
    return AIAnalysisResponse(
        spreadsheet_id=payload.spreadsheet_id,
        sheet_name=payload.sheet_name,
        instruction=payload.instruction,
        result=result,
        model=settings.openai_model,
    )


@router.post("/summarize", response_model=AISummaryResponse, summary="Summarize sheet data")
def summarize_sheet(
    payload: AISummaryRequest,
    sheets_service: GoogleSheetsService = Depends(get_sheets_service),
    openai_service: OpenAIService = Depends(get_openai_service),
    settings: Settings = Depends(get_settings),
) -> AISummaryResponse:
    sheet_range = SheetRange(
        spreadsheet_id=payload.spreadsheet_id,
        sheet_name=payload.sheet_name,
        cell_range=payload.cell_range,
    )
    sheet_data = sheets_service.read_range(sheet_range)
    summary = openai_service.summarize(sheet_data, max_sentences=payload.max_sentences)
    return AISummaryResponse(
        spreadsheet_id=payload.spreadsheet_id,
        sheet_name=payload.sheet_name,
        summary=summary,
        model=settings.openai_model,
    )
