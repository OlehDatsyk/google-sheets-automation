"""Health check endpoint - used for monitoring and startup verification."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app import __version__
from app.api.dependencies import get_app_settings
from app.core.config import Settings
from app.domain.schemas import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse, summary="Service health check")
def health_check(settings: Settings = Depends(get_app_settings)) -> HealthResponse:
    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
        version=__version__,
        openai_configured=settings.is_openai_configured,
        google_configured=settings.is_google_configured,
    )
