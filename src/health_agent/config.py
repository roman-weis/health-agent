"""Zentrale Konfiguration: liest Werte aus Umgebungsvariablen bzw. `.env`."""

from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# src/health_agent/config.py -> parents[2] ist das Projektverzeichnis
PROJECT_ROOT = Path(__file__).resolve().parents[2]

_SQLITE_PREFIX = "sqlite:///"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        env_ignore_empty=True,  # leere Werte wie `OPENAI_API_KEY=` gelten als fehlend
        extra="ignore",
    )

    database_url: str
    openai_api_key: SecretStr
    openai_model: str

    @field_validator("database_url")
    @classmethod
    def _resolve_sqlite_path(cls, url: str) -> str:
        """Relative SQLite-Pfade gegen das Projektverzeichnis auflösen.

        So nutzen App und Tests dieselbe Datei, egal aus welchem Ordner
        gestartet wird. Andere Datenbanken (z. B. Postgres) bleiben unverändert.
        """
        if not url.startswith(_SQLITE_PREFIX):
            return url
        path = url.removeprefix(_SQLITE_PREFIX)
        if path == ":memory:" or Path(path).is_absolute():
            return url
        return _SQLITE_PREFIX + str(PROJECT_ROOT / path)


@lru_cache
def get_settings() -> Settings:
    """Settings einmal laden und danach wiederverwenden."""
    return Settings()
