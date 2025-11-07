from pydantic_settings import BaseSettings
from functools import lru_cache
import os


class Settings(BaseSettings):
    """Application settings with environment variable support"""

    # Required settings
    openai_api_key: str

    # Optional with defaults
    llm_provider: str = "openai"
    environment: str = "development"
    api_rate_limit: str = "10/minute"
    cors_origins: str = "http://localhost:3000,http://localhost:8000"

    # Database
    database_url: str = "sqlite:///./gitagpt.db"

    # Vector DB
    chroma_persist_dir: str = "chroma_db"
    force_rebuild_index: bool = False

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    Using lru_cache ensures settings are loaded only once.
    """
    return Settings()
