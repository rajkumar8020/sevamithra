from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_ENV_FILE = Path(__file__).resolve().parents[3] / ".env"
BACKEND_ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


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
    admin_setup_key: str = ""
    rate_limit_chat: str = "20/minute"
    rate_limit_login: str = "5/minute"
    rate_limit_forgot_ip: str = "5/hour"
    rate_limit_forgot_email: str = "3/hour"
    rate_limit_reset: str = "10/hour"
    rate_limit_setup: str = "5/hour"
    rate_limit_sms: str = "10/hour"

    frontend_url: str = "http://127.0.0.1:5173"
    public_api_base_url: str = "http://127.0.0.1:8000"
    sms_provider: str = "mock"
    textbelt_api_key: str = ""
    callmebot_api_key: str = ""
    whatsapp_phone_number_id: str = ""
    whatsapp_access_token: str = ""
    whatsapp_api_version: str = "v23.0"
    sms_webhook_url: str = ""
    sms_webhook_token: str = ""
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_from_number: str = ""
    twilio_template_body: str = ""
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    mail_from: str = "noreply@sevamitra.local"
    reset_reveal_email_match: bool = True

    model_config = SettingsConfigDict(
        env_file=(str(ROOT_ENV_FILE), str(BACKEND_ENV_FILE)),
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
