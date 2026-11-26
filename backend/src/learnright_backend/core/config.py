from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, field_validator


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # ----------------------
    # Application
    # ----------------------
    APP_NAME: str = "LearnRight"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"  # development | staging | production

    # ----------------------
    # Server
    # ----------------------
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # ----------------------
    # Database
    # ----------------------
    DATABASE_URL: str = Field(
        ...,  # Required – no default
        description="Async database connection string"
    )

    # ----------------------
    # Security
    # ----------------------
    SECRET_KEY: str = Field(..., min_length=32)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    # ----------------------
    # LLM (Groq)
    # ----------------------
    GROQ_API_KEY: str = Field(..., min_length=10)
    GROQ_MODEL: str = "openai/gpt-oss-20b"

    # ----------------------
    # WhatsApp
    # ----------------------
    WHATSAPP_TOKEN: str = Field(...)
    WHATSAPP_PHONE_NUMBER_ID: str = Field(...)
    WHATSAPP_VERIFY_TOKEN: str = Field(...)
    WHATSAPP_API_VERSION: str = "v21.0"

    # ----------------------
    # CORS
    # ----------------------
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors(cls, v):
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v


@lru_cache
def get_settings() -> Settings:
    return Settings()