"""
Report service.

Orchestrates the Google Sheets service, OpenAI service, and job repository
to produce persisted "reports" (AI-generated summaries or analyses of
spreadsheet data). This is the primary use-case coordinator for the
"Generate Reports" feature.
"""

from __future__ import annotations

import logging

from app.domain.models import AnalysisJob, ReportType, SheetRange
from app.repositories.sqlite_repository import SQLiteAnalysisJobRepository
from app.services.google_sheets_service import GoogleSheetsService
from app.services.openai_service import OpenAIService

logger = logging.getLogger(__name__)

_REPORT_PROMPTS: dict[ReportType, str] = {
    ReportType.SUMMARY: (
        "Produce an executive summary report of this data: key totals, "
        "notable trends, and any anomalies worth flagging."
    ),
    ReportType.ANALYSIS: (
        "Produce a detailed analytical report of this data: break down "
        "patterns by category, compare values, and provide actionable "
        "insights or recommendations grounded strictly in the data shown."
    ),
    ReportType.CHART: (
        "Describe, in words, what a chart of this data would reveal: which "
        "categories dominate, the overall distribution, and any outliers."
    ),
}


class ReportService:
    """Generates and persists AI-powered reports for spreadsheet data."""

    def __init__(
        self,
        sheets_service: GoogleSheetsService,
        openai_service: OpenAIService,
        job_repository: SQLiteAnalysisJobRepository,
    ) -> None:
        self._sheets_service = sheets_service
        self._openai_service = openai_service
        self._job_repository = job_repository

    def generate_report(
        self,
        spreadsheet_id: str,
        sheet_name: str,
        report_type: ReportType,
        cell_range: str | None = None,
    ) -> AnalysisJob:
        sheet_range = SheetRange(
            spreadsheet_id=spreadsheet_id, sheet_name=sheet_name, cell_range=cell_range
        )
        sheet_data = self._sheets_service.read_range(sheet_range)

        prompt = _REPORT_PROMPTS[report_type]
        result = self._openai_service.analyze(sheet_data, prompt)

        job = AnalysisJob(
            id=None,
            spreadsheet_id=spreadsheet_id,
            sheet_name=sheet_name,
            prompt=prompt,
            result=result,
            report_type=report_type,
        )
        saved = self._job_repository.save(job)
        logger.info("Generated %s report (job id=%s)", report_type.value, saved.id)
        return saved

    def list_recent_reports(self, limit: int = 50) -> list[AnalysisJob]:
        return self._job_repository.list_recent(limit=limit)

    def get_report(self, job_id: int) -> AnalysisJob | None:
        return self._job_repository.get_by_id(job_id)
