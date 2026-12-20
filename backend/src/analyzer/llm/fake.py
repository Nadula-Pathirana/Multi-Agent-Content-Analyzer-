from dataclasses import dataclass
from typing import Any

from analyzer.llm.base import LLMClient
from analyzer.llm.errors import LLMError
from analyzer.llm.types import LLMResponse, Message, UsageRecord


@dataclass
class FakeCall:
    """A record of one call, so tests can look at what was sent."""

    agent: str
    messages: list[Message]
    response_schema: dict[str, Any] | None


class FakeLLM(LLMClient):
    """A model that returns scripted replies. Used in all tests and in CI.

    scripts = {"critic": ['{"a": 1}', ValueError("boom")]}
    Each call for an agent takes the next item from its list.
    A str is returned as the reply. An Exception is raised.
    """

    def __init__(
        self,
        scripts: dict[str, list[str | Exception]] | None = None,
        *,
        max_repair_attempts: int = 2,
    ) -> None:
        super().__init__(max_repair_attempts=max_repair_attempts)
        self._scripts = {agent: list(replies) for agent, replies in (scripts or {}).items()}
        self.calls: list[FakeCall] = []

    async def complete(
        self,
        *,
        agent: str,
        messages: list[Message],
        temperature: float = 0.0,
        response_schema: dict[str, Any] | None = None,
    ) -> LLMResponse:
        self.calls.append(FakeCall(str(agent), list(messages), response_schema))

        queue = self._scripts.get(agent)
        if not queue:
            raise LLMError(f"FakeLLM has no scripted reply left for agent '{agent}'")

        reply = queue.pop(0)
        if isinstance(reply, Exception):
            raise reply

        usage = UsageRecord(
            agent=str(agent),
            model="fake-model",
            input_tokens=sum(len(m.content.split()) for m in messages),  # rough: words
            output_tokens=len(reply.split()),
            latency_seconds=0.0,
        )
        return LLMResponse(text=reply, usage=usage)
