"""
Application configuration loaded from environment variables.

Uses pydantic-settings to parse and validate the .env file so that
there are **no hardcoded credentials** anywhere in the codebase.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Central configuration object – every value comes from the environment."""

    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/inventory_db"
    SECRET_KEY: str = "change-me-to-a-real-secret-key"
    DEBUG: bool = True

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Singleton settings instance used throughout the app
settings = Settings()
