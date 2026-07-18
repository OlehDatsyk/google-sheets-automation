"""Routes for generating reports, charts, and browsing report history."""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, Query

from app.api.dependencies import get_chart_service, get_report_service, get_sheets_service
from app.domain.models import ReportType, SheetRange
from app.domain.schemas import (
    AnalysisJobListResponse,
    AnalysisJobSchema,
    ChartDataPoint,
    ChartRequest,
    ChartResponse,
    ReportGenerateRequest,
    ReportGenerateResponse,
)
from app.services.chart_service import ChartService
from app.services.google_sheets_service import GoogleSheetsService
from app.services.report_service import ReportService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/reports", tags=["Reports & Charts"])


@router.post("/generate", response_model=ReportGenerateResponse, summary="Generate an AI report")
def generate_report(
    payload: ReportGenerateRequest,
    report_service: ReportService = Depends(get_report_service),
) -> ReportGenerateResponse:
    job = report_service.generate_report(
        spreadsheet_id=payload.spreadsheet_id,
        sheet_name=payload.sheet_name,
        report_type=ReportType(payload.report_type.value),
        cell_range=payload.cell_range,
    )
    return ReportGenerateResponse(
        id=job.id,
        title=payload.title,
        report_type=payload.report_type,
        content=job.result,
        created_at=job.created_at,
    )


@router.get("/history", response_model=AnalysisJobListResponse, summary="List past reports")
def list_report_history(
    limit: int = Query(default=50, ge=1, le=200),
    report_service: ReportService = Depends(get_report_service),
) -> AnalysisJobListResponse:
    jobs = report_service.list_recent_reports(limit=limit)
    schemas = [
        AnalysisJobSchema(
            id=job.id,
            spreadsheet_id=job.spreadsheet_id,
            sheet_name=job.sheet_name,
            prompt=job.prompt,
            result=job.result,
            report_type=job.report_type.value,
            created_at=job.created_at,
        )
        for job in jobs
    ]
    return AnalysisJobListResponse(jobs=schemas, count=len(schemas))


@router.post("/chart", response_model=ChartResponse, summary="Generate a chart from sheet data")
def generate_chart(
    payload: ChartRequest,
    sheets_service: GoogleSheetsService = Depends(get_sheets_service),
    chart_service: ChartService = Depends(get_chart_service),
) -> ChartResponse:
    sheet_range = SheetRange(
        spreadsheet_id=payload.spreadsheet_id,
        sheet_name=payload.sheet_name,
        cell_range=payload.cell_range,
    )
    sheet_data = sheets_service.read_range(sheet_range)
    data_points, svg = chart_service.generate(
        sheet_data=sheet_data,
        category_column=payload.category_column,
        value_column=payload.value_column,
        chart_type=payload.chart_type,
    )
    return ChartResponse(
        chart_type=payload.chart_type,
        category_column=payload.category_column,
        value_column=payload.value_column,
        data_points=[ChartDataPoint(label=label, value=value) for label, value in data_points],
        svg=svg,
    )
