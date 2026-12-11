from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All app settings. Loaded from environment variables and .env."""

    model_config = SettingsConfigDict(
        # works whether you run from the project root or from backend/
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Secrets (SecretStr hides the value when printed or logged)
    groq_api_key: SecretStr = SecretStr("")
    google_api_key: SecretStr = SecretStr("")

    # Models (real values chosen in task 1.3)
    model_default: str = ""
    model_supervisor: str | None = None
    model_research: str | None = None
    model_analyst: str | None = None
    model_critic: str | None = None
    model_writer: str | None = None
    model_judge: str | None = None

    # Langfuse (optional)
    langfuse_enabled: bool = False
    langfuse_public_key: SecretStr = SecretStr("")
    langfuse_secret_key: SecretStr = SecretStr("")
    langfuse_host: str = "http://localhost:3000"

    # App
    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    """Return one cached Settings object for the whole app."""
    return Settings()
