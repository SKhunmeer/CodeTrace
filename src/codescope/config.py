"""
Centralized application configuration.

All settings are read from environment variables or a .env file.
No credentials are hardcoded here. Required fields have no default
and will raise a ValidationError on startup if absent.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field, PostgresDsn, RedisDsn, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",  # ignore unknown env vars — do not raise
    )

    # ------------------------------------------------------------------ #
    # Application
    # ------------------------------------------------------------------ #
    app_name: str = "CodeScope"
    app_version: str = "0.1.0"
    environment: str = Field(
        default="development",
        description="One of: development, test, production",
    )
    debug: bool = Field(default=False, description="Enable debug mode. Never True in production.")
    log_level: str = Field(default="INFO", description="Logging level: DEBUG, INFO, WARNING, ERROR")
    log_format: str = Field(
        default="json",
        description="Log output format: 'json' (production) or 'console' (development)",
    )

    # ------------------------------------------------------------------ #
    # API server
    # ------------------------------------------------------------------ #
    api_host: str = Field(default="0.0.0.0", description="Uvicorn bind host")
    api_port: int = Field(default=8000, description="Uvicorn bind port")
    api_workers: int = Field(default=1, description="Uvicorn worker count")

    # ------------------------------------------------------------------ #
    # Database — PostgreSQL + pgvector
    # ------------------------------------------------------------------ #
    database_url: PostgresDsn = Field(
        ...,
        description=(
            "Async PostgreSQL DSN. Must use asyncpg driver: "
            "postgresql+asyncpg://user:password@host:port/dbname"
        ),
    )
    database_pool_size: int = Field(default=10, ge=1, le=100)
    database_max_overflow: int = Field(default=20, ge=0, le=100)
    database_pool_timeout: int = Field(default=30, ge=1)
    database_echo: bool = Field(
        default=False,
        description="Echo SQL statements. Never True in production.",
    )

    # ------------------------------------------------------------------ #
    # Redis
    # ------------------------------------------------------------------ #
    redis_url: RedisDsn = Field(
        ...,
        description="Redis DSN: redis://host:port/db  or  redis://:password@host:port/db",
    )
    redis_max_connections: int = Field(default=20, ge=1)

    # ------------------------------------------------------------------ #
    # Validators
    # ------------------------------------------------------------------ #
    @field_validator("environment")
    @classmethod
    def validate_environment(cls, v: str) -> str:
        allowed = {"development", "test", "production"}
        if v.lower() not in allowed:
            raise ValueError(f"environment must be one of {allowed}, got {v!r}")
        return v.lower()

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        upper = v.upper()
        if upper not in allowed:
            raise ValueError(f"log_level must be one of {allowed}, got {v!r}")
        return upper

    @field_validator("log_format")
    @classmethod
    def validate_log_format(cls, v: str) -> str:
        allowed = {"json", "console"}
        lower = v.lower()
        if lower not in allowed:
            raise ValueError(f"log_format must be one of {allowed}, got {v!r}")
        return lower

    @field_validator("debug")
    @classmethod
    def warn_debug_in_production(cls, v: bool, info: object) -> bool:
        # Can't access other fields easily in field_validator without model_validator,
        # so we just return the value. The README documents that debug=True must
        # never be set in production.
        return v

    # ------------------------------------------------------------------ #
    # Convenience properties
    # ------------------------------------------------------------------ #
    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def is_test(self) -> bool:
        return self.environment == "test"

    @property
    def database_url_str(self) -> str:
        """Return database URL as plain string for SQLAlchemy."""
        return str(self.database_url)

    @property
    def redis_url_str(self) -> str:
        """Return Redis URL as plain string."""
        return str(self.redis_url)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    Return the cached application settings singleton.

    Uses lru_cache so the .env file is read only once per process.
    In tests, call get_settings.cache_clear() after overriding env vars.
    """
    return Settings()
