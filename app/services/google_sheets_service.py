"""
Google Sheets service.

Wraps the Google Sheets API (v4) via `google-api-python-client`, handling
OAuth 2.0 authentication (with token caching) and exposing simple, typed
methods for reading and writing spreadsheet data.
"""

from __future__ import annotations

import logging
from pathlib import Path

from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from app.core.config import Settings
from app.core.exceptions import ConfigurationError, GoogleSheetsError, SpreadsheetNotFoundError
from app.domain.models import SheetData, SheetRange

logger = logging.getLogger(__name__)

# Read/write scope for Google Sheets. See docs/OAUTH_GUIDE.md for details.
SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]


class GoogleSheetsService:
    """High-level interface for reading and writing Google Sheets data."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._base_dir = Path(__file__).resolve().parent.parent.parent
        self._client_secret_path = self._base_dir / settings.google_client_secret_file
        self._token_path = self._base_dir / settings.google_token_file
        self._service = None  # lazily built googleapiclient Resource

    # ------------------------------------------------------------------ #
    # Authentication
    # ------------------------------------------------------------------ #
    def _get_credentials(self) -> Credentials:
        """Load cached OAuth credentials, refreshing or re-authorizing as needed."""
        if not self._client_secret_path.exists():
            raise ConfigurationError(
                "Google client secret file not found at "
                f"'{self._client_secret_path}'. See docs/GOOGLE_CLOUD_SETUP.md."
            )

        creds: Credentials | None = None
        if self._token_path.exists():
            creds = Credentials.from_authorized_user_file(str(self._token_path), SCOPES)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except RefreshError as exc:
                    logger.warning("Token refresh failed, re-running OAuth flow: %s", exc)
                    creds = self._run_oauth_flow()
            else:
                creds = self._run_oauth_flow()

            self._token_path.parent.mkdir(parents=True, exist_ok=True)
            self._token_path.write_text(creds.to_json(), encoding="utf-8")
            logger.info("Google OAuth token saved to %s", self._token_path)

        return creds

    def _run_oauth_flow(self) -> Credentials:
        """Launch the interactive OAuth consent flow (opens a local browser)."""
        flow = InstalledAppFlow.from_client_secrets_file(str(self._client_secret_path), SCOPES)
        logger.info("Starting Google OAuth consent flow (browser window will open)...")
        return flow.run_local_server(port=0)

    def _get_service(self):
        if self._service is None:
            creds = self._get_credentials()
            self._service = build("sheets", "v4", credentials=creds, cache_discovery=False)
        return self._service

    # ------------------------------------------------------------------ #
    # Read / Write operations
    # ------------------------------------------------------------------ #
    def read_range(self, sheet_range: SheetRange, has_header: bool = True) -> SheetData:
        """Read a range of cells and return it as structured SheetData."""
        service = self._get_service()
        try:
            result = (
                service.spreadsheets()
                .values()
                .get(spreadsheetId=sheet_range.spreadsheet_id, range=sheet_range.a1_notation)
                .execute()
            )
        except HttpError as exc:
            self._raise_mapped_error(exc, sheet_range)

        values: list[list[str]] = result.get("values", [])
        if not values:
            return SheetData(headers=[], rows=[])

        if has_header:
            headers, rows = values[0], values[1:]
        else:
            headers = [f"col_{i + 1}" for i in range(len(values[0]))]
            rows = values

        logger.info(
            "Read %d rows x %d cols from %s", len(rows), len(headers), sheet_range.a1_notation
        )
        return SheetData(headers=headers, rows=rows)

    def write_range(self, sheet_range: SheetRange, values: list[list[str]]) -> dict:
        """Write a 2D array of values starting at the given range."""
        service = self._get_service()
        try:
            result = (
                service.spreadsheets()
                .values()
                .update(
                    spreadsheetId=sheet_range.spreadsheet_id,
                    range=sheet_range.a1_notation,
                    valueInputOption="USER_ENTERED",
                    body={"values": values},
                )
                .execute()
            )
        except HttpError as exc:
            self._raise_mapped_error(exc, sheet_range)

        logger.info(
            "Wrote %d cells to %s", result.get("updatedCells", 0), sheet_range.a1_notation
        )
        return result

    def update_rows(
        self, spreadsheet_id: str, sheet_name: str, row_updates: dict[int, list[str]]
    ) -> int:
        """Update multiple, potentially non-contiguous rows in a single batch call."""
        service = self._get_service()
        data = [
            {
                "range": f"{sheet_name}!A{row_number}",
                "values": [values],
            }
            for row_number, values in row_updates.items()
        ]
        body = {"valueInputOption": "USER_ENTERED", "data": data}
        try:
            result = (
                service.spreadsheets()
                .values()
                .batchUpdate(spreadsheetId=spreadsheet_id, body=body)
                .execute()
            )
        except HttpError as exc:
            self._raise_mapped_error(
                exc, SheetRange(spreadsheet_id=spreadsheet_id, sheet_name=sheet_name)
            )

        updated = result.get("totalUpdatedRows", len(row_updates))
        logger.info("Updated %d rows in sheet '%s'", updated, sheet_name)
        return updated

    # ------------------------------------------------------------------ #
    # Helpers
    # ------------------------------------------------------------------ #
    @staticmethod
    def _raise_mapped_error(exc: HttpError, sheet_range: SheetRange) -> None:
        status = getattr(exc.resp, "status", 500)
        if status in (404, 400):
            raise SpreadsheetNotFoundError(
                f"Spreadsheet or range not found: {sheet_range.a1_notation} "
                f"(spreadsheet_id={sheet_range.spreadsheet_id})"
            ) from exc
        raise GoogleSheetsError(f"Google Sheets API error ({status}): {exc}") from exc
