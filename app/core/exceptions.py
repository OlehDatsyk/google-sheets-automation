"""
Application-specific exception hierarchy.

Using typed exceptions lets the API layer translate errors into consistent,
predictable HTTP responses instead of leaking raw stack traces to clients.
"""

from __future__ import annotations


class AppError(Exception):
    """Base class for all application-raised errors."""

    status_code: int = 500
    default_message: str = "An unexpected error occurred."

    def __init__(self, message: str | None = None) -> None:
        self.message = message or self.default_message
        super().__init__(self.message)


class ConfigurationError(AppError):
    """Raised when required configuration/credentials are missing or invalid."""

    status_code = 500
    default_message = "The service is not configured correctly."


class GoogleSheetsError(AppError):
    """Raised when an interaction with the Google Sheets API fails."""

    status_code = 502
    default_message = "Failed to communicate with Google Sheets."


class SpreadsheetNotFoundError(GoogleSheetsError):
    status_code = 404
    default_message = "The requested spreadsheet or range could not be found."


class OpenAIServiceError(AppError):
    """Raised when an interaction with the OpenAI API fails."""

    status_code = 502
    default_message = "Failed to communicate with the OpenAI API."


class ValidationFailedError(AppError):
    """Raised when input data fails a domain-level validation rule."""

    status_code = 422
    default_message = "The provided data is invalid."


class ReportGenerationError(AppError):
    """Raised when a report or chart could not be generated."""

    status_code = 500
    default_message = "Failed to generate the report."


class RepositoryError(AppError):
    """Raised when a persistence-layer operation fails."""

    status_code = 500
    default_message = "A database error occurred."
