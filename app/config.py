"""Application configuration with safe local defaults."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "AI Evaluation & Observability Platform"
    environment: str = "development"
    database_url: str = "sqlite:///./data/evaluation.db"
    phoenix_enabled: bool = False
    phoenix_endpoint: str = "http://localhost:6006"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:0.5b"
    log_level: str = Field(default="INFO", pattern="^(DEBUG|INFO|WARNING|ERROR|CRITICAL)$")
    api_key: str = ""
    retention_days: int = Field(default=0, ge=0)


@lru_cache
def get_settings() -> Settings:
    return Settings()
