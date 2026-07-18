"""
Database service.

Thin factory around the SQLite repository so the rest of the app depends on
an abstraction rather than constructing `sqlite3` connections directly.
"""

from __future__ import annotations

from functools import lru_cache

from app.core.config import Settings, get_settings
from app.repositories.sqlite_repository import SQLiteAnalysisJobRepository


@lru_cache
def get_job_repository() -> SQLiteAnalysisJobRepository:
    """Return a process-wide singleton repository backed by the configured SQLite file."""
    settings: Settings = get_settings()
    return SQLiteAnalysisJobRepository(db_path=settings.sqlite_path)
