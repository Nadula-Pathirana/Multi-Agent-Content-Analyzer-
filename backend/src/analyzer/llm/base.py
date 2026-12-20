import json
import logging
from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel

from analyzer.llm.errors import StructuredOutputError
from analyzer.llm.json_utils import describe_error, extract_json
from analyzer.llm.types import AgentUsage, LLMResponse, Message, UsageRecord

logger = logging.getLogger(__name__)


def _json_rules(schema: dict[str, Any]) -> str:
    return (
        "Reply with ONLY one valid JSON object that follows this JSON Schema. "
        "No explanations, no markdown fences, no text before or after the JSON.\n"
        f"JSON Schema:\n{json.dumps(schema)}"
    )


class LLMClient(ABC):
    """What every agent uses to talk to a model.

    Subclasses implement only `complete()`. Everything else is shared.
    """

    def __init__(self, max_repair_attempts: int = 2) -> None:
        self.max_repair_attempts = max_repair_attempts
        self.usage: list[UsageRecord] = []

    @abstractmethod
    async def complete(
        self,
        *,
        agent: str,
        messages: list[Message],
        temperature: float = 0.0,
        response_schema: dict[str, Any] | None = None,
    ) -> LLMResponse:
        """Make ONE raw model call. No retries, no parsing."""

    async def _tracked_call(
        self,
        *,
        agent: str,
        messages: list[Message],
        temperature: float,
        response_schema: dict[str, Any] | None = None,
    ) -> LLMResponse:
        response = await self.complete(
            agent=agent,
            messages=messages,
            temperature=temperature,
            response_schema=response_schema,
        )
        self.usage.append(response.usage)
        logger.debug(
            "llm_call agent=%s model=%s in=%d out=%d seconds=%.2f",
            response.usage.agent,
            response.usage.model,
            response.usage.input_tokens,
            response.usage.output_tokens,
            response.usage.latency_seconds,
        )
        return response

    async def generate_text(
        self, *, agent: str, system: str, user: str, temperature: float = 0.0
    ) -> str:
        """Plain text answer."""
        messages = [Message("system", system), Message("user", user)]
        response = await self._tracked_call(agent=agent, messages=messages, temperature=temperature)
        return response.text

    async def generate_structured[T: BaseModel](
        self,
        *,
        agent: str,
        system: str,
        user: str,
        schema: type[T],
        temperature: float = 0.0,
    ) -> T:
        """Return a validated Pydantic object. Retries with a repair message if needed."""
        schema_dict = schema.model_json_schema()
        messages = [
            Message("system", f"{system}\n\n{_json_rules(schema_dict)}"),
            Message("user", user),
        ]
        total_attempts = self.max_repair_attempts + 1
        last_error = ""

        for attempt in range(1, total_attempts + 1):
            response = await self._tracked_call(
                agent=agent,
                messages=messages,
                temperature=temperature,
                response_schema=schema_dict,
            )
            try:
                return schema.model_validate(extract_json(response.text))
            except ValueError as exc:
                last_error = describe_error(exc)
                logger.warning(
                    "structured_output_invalid agent=%s attempt=%d/%d error=%s",
                    agent,
                    attempt,
                    total_attempts,
                    last_error,
                )
                # Show the model its own bad reply and what was wrong with it.
                messages = [
                    *messages,
                    Message("assistant", response.text),
                    Message(
                        "user",
                        f"Your previous reply could not be used: {last_error}\n"
                        "Reply again with ONLY the corrected JSON object.",
                    ),
                ]

        raise StructuredOutputError(agent, schema.__name__, total_attempts, last_error)

    def usage_by_agent(self) -> dict[str, AgentUsage]:
        """Sum the recorded usage per agent."""
        summary: dict[str, AgentUsage] = {}
        for record in self.usage:
            item = summary.setdefault(record.agent, AgentUsage())
            item.calls += 1
            item.input_tokens += record.input_tokens
            item.output_tokens += record.output_tokens
            item.latency_seconds += record.latency_seconds
        return summary
