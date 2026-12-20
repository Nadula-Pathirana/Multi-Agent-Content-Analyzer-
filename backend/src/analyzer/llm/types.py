from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class Message:
    role: Literal["system", "user", "assistant"]
    content: str


@dataclass(frozen=True)
class UsageRecord:
    """Tokens and time for ONE model call. This is the base for all metrics later."""

    agent: str
    model: str
    input_tokens: int
    output_tokens: int
    latency_seconds: float

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


@dataclass(frozen=True)
class LLMResponse:
    text: str
    usage: UsageRecord


@dataclass
class AgentUsage:
    """Totals for one agent (many calls, including repair retries)."""

    calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    latency_seconds: float = 0.0
