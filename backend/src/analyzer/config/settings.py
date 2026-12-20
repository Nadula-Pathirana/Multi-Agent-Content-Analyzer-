from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from analyzer.constants import AgentName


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

    # Models. model_default is used when an agent has no override.
    model_default: str = ""
    model_supervisor: str | None = None
    model_research: str | None = None
    model_analyst: str | None = None  # used by both analysts
    model_critic: str | None = None
    model_writer: str | None = None
    model_judge: str | None = None

    # NEW: LLM behaviour
    # "prompt"      = ask for JSON in the prompt only (works everywhere, our default)
    # "json_object" = Groq JSON mode (valid JSON, but no schema check by Groq)
    # "json_schema" = Groq structured outputs (best effort, only some models)
    structured_mode: Literal["prompt", "json_object", "json_schema"] = "prompt"
    llm_max_repair_attempts: int = Field(default=2, ge=0, le=5)
    llm_timeout_seconds: float = Field(default=60.0, gt=0)
    # Optional. Only set it if your model accepts it (some reasoning models do).
    groq_reasoning_format: Literal["parsed", "raw", "hidden"] | None = None

    # Retrieval (values are tuned on Day 6)
    chunk_size: int = Field(default=800, ge=100)  # max characters per chunk
    chunk_overlap: int = Field(default=150, ge=0)  # characters repeated between chunks
    retrieval_top_k: int = Field(default=5, ge=1, le=20)

    # Embeddings (Google) and vector store (Chroma, stored on disk, no server needed)
    embedding_model: str = "gemini-embedding-001"
    embedding_batch_size: int = Field(default=50, ge=1, le=100)
    chroma_dir: Path = Path("chroma_data")  # relative to where you run (backend/)

    # Langfuse (kept from the old plan; not used now, safe to leave)
    langfuse_enabled: bool = False
    langfuse_public_key: SecretStr = SecretStr("")
    langfuse_secret_key: SecretStr = SecretStr("")
    langfuse_host: str = "http://localhost:3000"

    # App
    log_level: str = "INFO"

    def model_for(self, agent: str) -> str:
        """Return the model name for an agent. Falls back to model_default."""
        overrides: dict[str, str | None] = {
            AgentName.SUPERVISOR: self.model_supervisor,
            AgentName.RESEARCH: self.model_research,
            AgentName.BENEFITS_ANALYST: self.model_analyst,
            AgentName.RISKS_ANALYST: self.model_analyst,
            AgentName.CRITIC: self.model_critic,
            AgentName.WRITER: self.model_writer,
            AgentName.JUDGE: self.model_judge,
        }
        return overrides.get(agent) or self.model_default


@lru_cache
def get_settings() -> Settings:
    """Return one cached Settings object for the whole app."""
    return Settings()
