"""Application configuration."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_NAME: str = "CareHealth AI"
    APP_VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = False

    DATABASE_URL: str = "postgresql+asyncpg://carehealth:carehealth@localhost:5432/carehealth"
    REDIS_URL: str = "redis://localhost:6379/0"
    RABBITMQ_URL: str = "amqp://guest:guest@localhost:5672/"

    JWT_SECRET_KEY: str = "CHANGE_ME_IN_PRODUCTION_USE_SECRETS_MANAGER"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o"
    OPENAI_MODEL_MINI: str = "gpt-4o-mini"

    GOOGLE_MAPS_API_KEY: str = ""

    TWILIO_ACCOUNT_SID: str = ""
    TWILIO_AUTH_TOKEN: str = ""
    TWILIO_FROM_NUMBER: str = ""

    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""

    CORS_ORIGINS: list[str] = ["http://localhost:3000"]

    MEDICAL_DISCLAIMER: str = (
        "CareHealth AI provides healthcare navigation and triage assistance only. "
        "It does NOT diagnose diseases, prescribe medications, or replace licensed "
        "medical professionals. If you believe you are experiencing a medical "
        "emergency, call your local emergency number immediately (e.g., 112, 911)."
    )

    TRIAGE_CONFIDENCE_THRESHOLD: float = 0.7
    HOSPITAL_DEFAULT_RADIUS_KM: float = 25.0


@lru_cache
def get_settings() -> Settings:
    return Settings()
