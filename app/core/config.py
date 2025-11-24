"""Application configuration."""
import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Telegram
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""

    # Alpha Vantage
    alpha_vantage_api_key: str = ""

    # Database
    database_url: str = "sqlite:///./notifications.db"

    # Server
    host: str = "0.0.0.0"
    port: int = int(os.getenv("PORT", "8000"))  # Heroku provides PORT env var
    debug: bool = True

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
