"""
SQLite repository for AI analysis job history.

Uses Python's built-in `sqlite3` module directly (no ORM) to keep the
dependency footprint minimal, per Clean Architecture the repository is the
only layer aware of the storage engine.
"""

from __future__ import annotations

import logging
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from app.core.exceptions import RepositoryError
from app.domain.models import AnalysisJob, ReportType

logger = logging.getLogger(__name__)

_SCHEMA = """
CREATE TABLE IF NOT EXISTS analysis_jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    spreadsheet_id TEXT NOT NULL,
    sheet_name TEXT NOT NULL,
    prompt TEXT NOT NULL,
    result TEXT NOT NULL,
    report_type TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_analysis_jobs_spreadsheet
    ON analysis_jobs (spreadsheet_id);
"""


class SQLiteAnalysisJobRepository:
    """Handles CRUD operations for analysis job history in SQLite."""

    def __init__(self, db_path: Path) -> None:
        self._db_path = db_path
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_schema()

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except sqlite3.Error as exc:
            conn.rollback()
            logger.exception("SQLite operation failed")
            raise RepositoryError(f"Database operation failed: {exc}") from exc
        finally:
            conn.close()

    def _initialize_schema(self) -> None:
        with self._connection() as conn:
            conn.executescript(_SCHEMA)
        logger.info("SQLite schema initialized at %s", self._db_path)

    def save(self, job: AnalysisJob) -> AnalysisJob:
        with self._connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO analysis_jobs
                    (spreadsheet_id, sheet_name, prompt, result, report_type, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    job.spreadsheet_id,
                    job.sheet_name,
                    job.prompt,
                    job.result,
                    job.report_type.value,
                    job.created_at.isoformat(),
                ),
            )
            job.id = cursor.lastrowid
        logger.info("Saved analysis job id=%s spreadsheet=%s", job.id, job.spreadsheet_id)
        return job

    def list_recent(self, limit: int = 50) -> list[AnalysisJob]:
        with self._connection() as conn:
            rows = conn.execute(
                """
                SELECT id, spreadsheet_id, sheet_name, prompt, result, report_type, created_at
                FROM analysis_jobs
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [self._row_to_job(row) for row in rows]

    def get_by_id(self, job_id: int) -> AnalysisJob | None:
        with self._connection() as conn:
            row = conn.execute(
                """
                SELECT id, spreadsheet_id, sheet_name, prompt, result, report_type, created_at
                FROM analysis_jobs
                WHERE id = ?
                """,
                (job_id,),
            ).fetchone()
        return self._row_to_job(row) if row else None

    @staticmethod
    def _row_to_job(row: sqlite3.Row) -> AnalysisJob:
        return AnalysisJob(
            id=row["id"],
            spreadsheet_id=row["spreadsheet_id"],
            sheet_name=row["sheet_name"],
            prompt=row["prompt"],
            result=row["result"],
            report_type=ReportType(row["report_type"]),
            created_at=datetime.fromisoformat(row["created_at"]).replace(tzinfo=timezone.utc)
            if "+" not in row["created_at"]
            else datetime.fromisoformat(row["created_at"]),
        )
