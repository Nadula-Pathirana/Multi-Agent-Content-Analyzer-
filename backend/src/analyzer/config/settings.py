from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from analyzer.models.agents import AgentName


class Settings(BaseSettings):
    """All app settings. Loaded from environment variables and .env."""

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Secrets
    groq_api_key: SecretStr = SecretStr("")
    google_api_key: SecretStr = SecretStr("")

    # Models. One default, with optional per-agent overrides.
    model_default: str = "qwen/qwen3.8-27b"
    model_supervisor: str | None = None
    model_research: str | None = None
    model_analyst: str | None = None  # used by both analysts
    model_critic: str | None = None
    model_writer: str | None = None
    model_judge: str | None = None  # used in Phase 08

    # Reasoning effort: "none" (fast, cheap), "low", "medium", "high", "default"
    reasoning_effort_default: str = "none"
    reasoning_effort_critic: str | None = None
    reasoning_effort_writer: str | None = None

    # LLM call settings
    llm_temperature: float = 0.3
    llm_max_tokens: int = 4096
    llm_timeout_seconds: float = 60.0
    llm_max_attempts: int = 3  # attempts for structured output (repair retries)

    # Langfuse (optional)
    langfuse_enabled: bool = False
    langfuse_public_key: SecretStr = SecretStr("")
    langfuse_secret_key: SecretStr = SecretStr("")
    langfuse_host: str = "http://localhost:3000"

    # App
    log_level: str = "INFO"

    def model_for(self, agent: AgentName) -> str:
        """Model name for an agent. Falls back to the default model."""
        overrides: dict[AgentName, str | None] = {
            AgentName.SUPERVISOR: self.model_supervisor,
            AgentName.RESEARCH: self.model_research,
            AgentName.BENEFITS_ANALYST: self.model_analyst,
            AgentName.RISKS_ANALYST: self.model_analyst,
            AgentName.CRITIC: self.model_critic,
            AgentName.WRITER: self.model_writer,
        }
        return overrides[agent] or self.model_default

    def reasoning_effort_for(self, agent: AgentName) -> str:
        """Reasoning effort for an agent. Falls back to the default."""
        overrides: dict[AgentName, str | None] = {
            AgentName.CRITIC: self.reasoning_effort_critic,
            AgentName.WRITER: self.reasoning_effort_writer,
        }
        return overrides.get(agent) or self.reasoning_effort_default


@lru_cache
def get_settings() -> Settings:
    """Return one cached Settings object for the whole app."""
    return Settings()
