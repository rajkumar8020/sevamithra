from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_ENV_FILE = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    """Application settings loaded from environment variables or root .env."""

    app_env: str = "development"
    app_name: str = "SevaMitra AI"
    app_version: str = "0.1.0"

    backend_host: str = "127.0.0.1"
    backend_port: int = 8000
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    database_url: str = "sqlite:///./sevamitra.db"

    llm_provider: str = "mock"
    llm_model: str = "mock-model"
    llm_timeout_seconds: int = 15

    chroma_dir: str = "./data/chroma"
    embedding_provider: str = "mock"
    embedding_model: str = "intfloat/multilingual-e5-base"
    checkpoint_db_path: str = "./data/checkpoints.sqlite"

    admin_username: str = "admin"
    admin_password: str = "change-me-admin-pass"
    admin_password_hash: str = ""
    admin_jwt_secret: str = "change-me-in-env-use-32-plus-bytes-secret"
    admin_token_expire_minutes: int = 60
    rate_limit_chat: str = "20/minute"
    rate_limit_login: str = "5/minute"

    model_config = SettingsConfigDict(
        env_file=str(ROOT_ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        """Return non-empty CORS origin URLs parsed from comma-separated config."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
