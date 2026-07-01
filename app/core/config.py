"""
Application settings loaded from environment variables.

Uses pydantic-settings for validation and .env support.
"""

from functools import lru_cache
from pathlib import Path

from pydantic import Field, PostgresDsn, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for SunCorp AI."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = Field(default="SunCorp AI", alias="APP_NAME")
    app_env: str = Field(default="development", alias="APP_ENV")
    debug: bool = Field(default=False, alias="DEBUG")
    api_v1_prefix: str = Field(default="/api/v1", alias="API_V1_PREFIX")

    postgres_host: str = Field(default="localhost", alias="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, alias="POSTGRES_PORT")
    postgres_user: str = Field(default="suncorp", alias="POSTGRES_USER")
    postgres_password: str = Field(default="changeme", alias="POSTGRES_PASSWORD")
    postgres_db: str = Field(default="suncorp_ai", alias="POSTGRES_DB")

    # Optional full URL override (postgresql+asyncpg://...)
    database_url: str | None = Field(default=None, alias="DATABASE_URL")

    # Reserved for future pgvector embedding columns (no tables in phase 1)
    pgvector_enabled: bool = Field(default=False, alias="PGVECTOR_ENABLED")
    pgvector_dimension: int = Field(default=1536, alias="PGVECTOR_DIMENSION")

    knowledge_base_path: Path = Field(
        default_factory=lambda: Path(__file__).resolve().parent.parent.parent / "knowledge",
        alias="KNOWLEDGE_BASE_PATH",
    )

    @computed_field  # type: ignore[prop-decorator]
    @property
    def async_database_url(self) -> str:
        """Build async SQLAlchemy URL unless DATABASE_URL is set."""
        if self.database_url:
            url = self.database_url
            if url.startswith("postgresql://"):
                return url.replace("postgresql://", "postgresql+asyncpg://", 1)
            return url
        built = PostgresDsn.build(
            scheme="postgresql+asyncpg",
            username=self.postgres_user,
            password=self.postgres_password,
            host=self.postgres_host,
            port=self.postgres_port,
            path=self.postgres_db,
        )
        return str(built)


@lru_cache
def get_settings() -> Settings:
    """Cached settings singleton for the process lifetime."""
    return Settings()


settings = get_settings()
