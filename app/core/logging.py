"""
Centralized logging configuration.

Call `configure_logging()` once at application startup. All modules should
then use `logging.getLogger(__name__)` to obtain a logger instance.
"""

from __future__ import annotations

import logging
import sys

from app.core.config import get_settings

_LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

_configured = False


def configure_logging() -> None:
    """Configure root logging handlers exactly once per process."""
    global _configured
    if _configured:
        return

    settings = get_settings()

    handler = logging.StreamHandler(stream=sys.stdout)
    handler.setFormatter(logging.Formatter(_LOG_FORMAT, datefmt=_DATE_FORMAT))

    root_logger = logging.getLogger()
    root_logger.setLevel(settings.log_level)
    root_logger.handlers.clear()
    root_logger.addHandler(handler)

    # Quiet down noisy third-party loggers unless we're debugging.
    if settings.log_level != "DEBUG":
        for noisy in ("uvicorn.access", "googleapiclient.discovery_cache", "httpx"):
            logging.getLogger(noisy).setLevel(logging.WARNING)

    _configured = True
    logging.getLogger(__name__).info(
        "Logging configured (level=%s, env=%s)", settings.log_level, settings.app_env
    )
