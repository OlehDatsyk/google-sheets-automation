"""
FastAPI dependency providers.

Centralizes construction of services so route handlers stay thin and
testable. Services are cached per-process where it is safe to do so.
"""

from __future__ import annotations

from functools import lru_cache

from app.core.config import Settings, get_settings
from app.services.chart_service import ChartService
from app.services.database_service import get_job_repository
from app.services.google_sheets_service import GoogleSheetsService
from app.services.openai_service import OpenAIService
from app.services.report_service import ReportService


@lru_cache
def get_sheets_service() -> GoogleSheetsService:
    return GoogleSheetsService(settings=get_settings())


@lru_cache
def get_openai_service() -> OpenAIService:
    return OpenAIService(settings=get_settings())


@lru_cache
def get_chart_service() -> ChartService:
    return ChartService()


@lru_cache
def get_report_service() -> ReportService:
    return ReportService(
        sheets_service=get_sheets_service(),
        openai_service=get_openai_service(),
        job_repository=get_job_repository(),
    )


def get_app_settings() -> Settings:
    return get_settings()
