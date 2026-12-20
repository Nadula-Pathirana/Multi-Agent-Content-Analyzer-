import pytest

from analyzer.config.settings import Settings
from analyzer.llm import GroqLLMClient, LLMConfigError, Message


def test_missing_api_key_gives_clear_error() -> None:
    settings = Settings(_env_file=None, groq_api_key="", model_default="some-model")
    with pytest.raises(LLMConfigError, match="GROQ_API_KEY"):
        GroqLLMClient(settings)


async def test_missing_model_gives_clear_error() -> None:
    settings = Settings(_env_file=None, groq_api_key="test-key", model_default="")
    client = GroqLLMClient(settings)
    with pytest.raises(LLMConfigError, match="MODEL_DEFAULT"):
        await client.complete(agent="critic", messages=[Message("user", "hi")])
