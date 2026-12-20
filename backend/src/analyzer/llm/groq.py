import time
from typing import Any

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_groq import ChatGroq

from analyzer.config import Settings, get_settings
from analyzer.llm.base import LLMClient
from analyzer.llm.errors import LLMConfigError
from analyzer.llm.types import LLMResponse, Message, UsageRecord


def _to_langchain(message: Message) -> BaseMessage:
    if message.role == "system":
        return SystemMessage(content=message.content)
    if message.role == "assistant":
        return AIMessage(content=message.content)
    return HumanMessage(content=message.content)


class GroqLLMClient(LLMClient):
    """LLMClient backed by Groq. This is the only file that knows about LangChain."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()
        super().__init__(max_repair_attempts=self._settings.llm_max_repair_attempts)
        if not self._settings.groq_api_key.get_secret_value():
            raise LLMConfigError("GROQ_API_KEY is empty. Add it to your .env file.")
        self._chat_models: dict[tuple[str, float], ChatGroq] = {}

    def _chat_model(self, model_name: str, temperature: float) -> ChatGroq:
        key = (model_name, temperature)
        if key not in self._chat_models:
            extra: dict[str, Any] = {}
            if self._settings.groq_reasoning_format:
                extra["reasoning_format"] = self._settings.groq_reasoning_format
            self._chat_models[key] = ChatGroq(
                model_name=model_name,
                temperature=temperature,
                groq_api_key=self._settings.groq_api_key,
                request_timeout=self._settings.llm_timeout_seconds,
                max_retries=0,  # we add our own retry and backoff on Day 11
                **extra,
            )
        return self._chat_models[key]

    def _response_format(self, schema: dict[str, Any]) -> dict[str, Any] | None:
        mode = self._settings.structured_mode
        if mode == "json_object":
            return {"type": "json_object"}
        if mode == "json_schema":
            return {
                "type": "json_schema",
                "json_schema": {"name": "response", "schema": schema, "strict": False},
            }
        return None  # "prompt" mode: the JSON rules in the prompt are enough

    async def complete(
        self,
        *,
        agent: str,
        messages: list[Message],
        temperature: float = 0.0,
        response_schema: dict[str, Any] | None = None,
    ) -> LLMResponse:
        model_name = self._settings.model_for(agent)
        if not model_name:
            raise LLMConfigError(f"No model set for agent '{agent}'. Set MODEL_DEFAULT in .env.")

        runnable: Any = self._chat_model(model_name, temperature)
        if response_schema is not None:
            response_format = self._response_format(response_schema)
            if response_format is not None:
                runnable = runnable.bind(response_format=response_format)

        started = time.perf_counter()
        reply = await runnable.ainvoke([_to_langchain(m) for m in messages])
        latency = time.perf_counter() - started

        content = reply.content
        text = content if isinstance(content, str) else "".join(str(part) for part in content)
        meta = reply.usage_metadata or {}
        usage = UsageRecord(
            agent=str(agent),
            model=model_name,
            input_tokens=int(meta.get("input_tokens", 0)),
            output_tokens=int(meta.get("output_tokens", 0)),
            latency_seconds=latency,
        )
        return LLMResponse(text=text, usage=usage)
