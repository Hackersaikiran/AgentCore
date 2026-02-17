"""Application configuration loaded from environment variables."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed settings for the application."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = Field(default="AgentCore")
    environment: Literal["development", "staging", "production"] = Field(
        default="development"
    )
    log_level: str = Field(default="INFO")

    mongodb_uri: str = Field(..., alias="MONGODB_URI")
    mongodb_db: str = Field(default="agentcore", alias="MONGODB_DB")

    hf_api_key: str = Field(..., alias="HF_API_KEY")
    hf_model: str = Field(
        default="mistralai/Mistral-7B-Instruct-v0.2", alias="HF_MODEL"
    )

    rate_limit_max_requests: int = Field(default=30, alias="RATE_LIMIT_MAX_REQUESTS")
    rate_limit_window_seconds: int = Field(default=60, alias="RATE_LIMIT_WINDOW_SECONDS")

    llm_max_retries: int = Field(default=3, alias="LLM_MAX_RETRIES")
    llm_retry_backoff_seconds: float = Field(
        default=1.0, alias="LLM_RETRY_BACKOFF_SECONDS"
    )
    llm_timeout_seconds: float = Field(default=30.0, alias="LLM_TIMEOUT_SECONDS")


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""

    return Settings()
