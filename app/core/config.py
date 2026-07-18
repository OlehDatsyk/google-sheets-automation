"""
Centralized application configuration.

All environment-driven settings are declared here using pydantic-settings.
This is the single source of truth for configuration values across the
application. Nothing outside this module should call `os.getenv` directly.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    """Application settings loaded from environment variables / .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- Application ---
    app_name: str = Field(default="Google Sheets Automation")
    app_env: str = Field(default="development")
    app_host: str = Field(default="0.0.0.0")
    app_port: int = Field(default=8000)
    log_level: str = Field(default="INFO")

    # --- OpenAI ---
    openai_api_key: str = Field(default="")
    openai_model: str = Field(default="gpt-4.1-mini")

    # --- Google Sheets / Google Cloud ---
    google_client_secret_file: str = Field(default="credentials/client_secret.json")
    google_token_file: str = Field(default="credentials/token.json")
    google_default_spreadsheet_id: str = Field(default="")

    # --- Database ---
    database_url: str = Field(default="sqlite:///./data/app.db")

    # --- Security ---
    cors_allowed_origins: str = Field(default="*")

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, value: str) -> str:
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        upper = value.upper()
        if upper not in allowed:
            raise ValueError(f"log_level must be one of {allowed}, got {value!r}")
        return upper

    @property
    def cors_origins_list(self) -> list[str]:
        if self.cors_allowed_origins.strip() == "*":
            return ["*"]
        return [origin.strip() for origin in self.cors_allowed_origins.split(",") if origin.strip()]

    @property
    def is_openai_configured(self) -> bool:
        return bool(self.openai_api_key) and not self.openai_api_key.startswith("sk-your-")

    @property
    def is_google_configured(self) -> bool:
        return (BASE_DIR / self.google_client_secret_file).exists()

    @property
    def sqlite_path(self) -> Path:
        """Resolve the filesystem path of the SQLite database from the URL."""
        raw = self.database_url.replace("sqlite:///", "", 1)
        path = Path(raw)
        if not path.is_absolute():
            path = BASE_DIR / path
        return path


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance (loaded once per process)."""
    return Settings()
