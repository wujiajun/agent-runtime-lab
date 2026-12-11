"""Application settings, read from environment variables and an optional .env file."""

from pathlib import Path
from typing import Final, Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_ENV_FILE: Final = Path(".env")


class Settings(BaseSettings):
    """Every setting the application reads, each from an ``ARL_`` variable."""

    model_config = SettingsConfigDict(env_prefix="ARL_", extra="ignore", frozen=True)

    environment: Literal["dev", "test", "prod"] = "dev"
    order_service_url: str = Field(min_length=1)
    order_service_timeout_seconds: float = Field(gt=0, default=5.0)
    llm_api_key: SecretStr = Field(min_length=1)
    llm_model: str = Field(min_length=1)


def load_settings(env_file: Path | None = DEFAULT_ENV_FILE) -> Settings:
    """Build the settings; call this at start-up, never at import time."""
    return Settings(_env_file=env_file)  # pyright: ignore[reportCallIssue]
