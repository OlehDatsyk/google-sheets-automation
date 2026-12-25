"""
Application entry point.

Creates and configures the FastAPI application: logging, CORS, exception
handlers, and route registration. Run with:

    uvicorn app.main:app --reload
"""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app import __version__
from app.api.routes import ai, health, reports, sheets
from app.core.config import get_settings
from app.core.exceptions import AppError
from app.core.logging import configure_logging

configure_logging()
logger = logging.getLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    logger.info("%s v%s starting up (env=%s)", settings.app_name, __version__, settings.app_env)
    if not settings.is_openai_configured:
        logger.warning("OPENAI_API_KEY is not configured - AI endpoints will fail until it is set.")
    if not settings.is_google_configured:
        logger.warning(
            "Google client secret not found at '%s' - Sheets endpoints will fail until "
            "OAuth is configured. See docs/GOOGLE_CLOUD_SETUP.md.",
            settings.google_client_secret_file,
        )
    yield


app = FastAPI(
    title=settings.app_name,
    description=(
        "AI-powered Google Sheets automation platform: read/write "
        "spreadsheets, run AI analysis, generate reports, charts, and "
        "summaries via a clean, modular REST API."
    ),
    version=__version__,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    """Translate application exceptions into consistent JSON error responses."""
    logger.error("AppError on %s %s: %s", request.method, request.url.path, exc.message)
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.__class__.__name__, "detail": exc.message},
    )


app.include_router(health.router)
app.include_router(sheets.router)
app.include_router(ai.router)
app.include_router(reports.router)


@app.get("/", tags=["Health"], summary="Root endpoint")
async def root() -> dict[str, str]:
    return {
        "message": f"{settings.app_name} is running.",
        "docs": "/docs",
        "health": "/health",
    }
