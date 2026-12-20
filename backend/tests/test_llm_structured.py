import pytest
from pydantic import BaseModel, Field

from analyzer.constants import AgentName
from analyzer.llm import FakeLLM, LLMError, StructuredOutputError
from analyzer.models import Plan

GOOD = '{"name": "red", "hex_code": "#ff0000"}'


class Color(BaseModel):
    name: str
    hex_code: str = Field(min_length=4)


async def test_generate_text_returns_the_reply() -> None:
    llm = FakeLLM({"supervisor": ["hello there"]})
    text = await llm.generate_text(agent="supervisor", system="s", user="u")
    assert text == "hello there"


async def test_structured_success_on_first_try() -> None:
    llm = FakeLLM({"research": [GOOD]})
    result = await llm.generate_structured(agent="research", system="s", user="u", schema=Color)
    assert result.name == "red"
    assert len(llm.calls) == 1


async def test_structured_repairs_invalid_json() -> None:
    llm = FakeLLM({"research": ["not json at all", GOOD]})
    result = await llm.generate_structured(agent="research", system="s", user="u", schema=Color)
    assert result.hex_code == "#ff0000"
    assert len(llm.calls) == 2


async def test_repair_message_names_the_problem() -> None:
    llm = FakeLLM({"research": ['{"name": "red"}', GOOD]})  # hex_code is missing
    await llm.generate_structured(agent="research", system="s", user="u", schema=Color)

    repair_message = llm.calls[1].messages[-1].content
    assert "hex_code" in repair_message
    assert "could not be used" in repair_message


async def test_structured_fails_after_all_repairs() -> None:
    llm = FakeLLM({"research": ["bad", "bad", "bad", GOOD]}, max_repair_attempts=2)
    with pytest.raises(StructuredOutputError) as info:
        await llm.generate_structured(agent="research", system="s", user="u", schema=Color)

    assert info.value.attempts == 3
    assert len(llm.calls) == 3  # the 4th scripted reply was never used


async def test_zero_repairs_means_one_attempt() -> None:
    llm = FakeLLM({"research": ["bad", GOOD]}, max_repair_attempts=0)
    with pytest.raises(StructuredOutputError):
        await llm.generate_structured(agent="research", system="s", user="u", schema=Color)
    assert len(llm.calls) == 1


async def test_structured_handles_think_block_and_fences() -> None:
    reply = f"<think>let me think</think>\n```json\n{GOOD}\n```"
    llm = FakeLLM({"research": [reply]})
    result = await llm.generate_structured(agent="research", system="s", user="u", schema=Color)
    assert result.name == "red"


async def test_structured_works_with_a_project_model() -> None:
    reply = (
        '{"tasks": ["Extract"], '
        '"retrieval_queries": [{"category": "benefits", "queries": ["learning"]}]}'
    )
    llm = FakeLLM({AgentName.SUPERVISOR: [reply]})
    plan = await llm.generate_structured(
        agent=AgentName.SUPERVISOR, system="s", user="u", schema=Plan
    )
    assert plan.retrieval_queries[0].category == "benefits"


async def test_schema_is_sent_to_the_model() -> None:
    llm = FakeLLM({"research": [GOOD]})
    await llm.generate_structured(agent="research", system="s", user="u", schema=Color)

    assert llm.calls[0].response_schema is not None
    assert "hex_code" in llm.calls[0].messages[0].content  # schema is in the system message


async def test_usage_is_recorded_for_every_call_including_repairs() -> None:
    llm = FakeLLM({"research": ["bad", GOOD], "critic": ["fine"]})
    await llm.generate_structured(agent="research", system="s", user="u", schema=Color)
    await llm.generate_text(agent="critic", system="s", user="u")

    summary = llm.usage_by_agent()
    assert summary["research"].calls == 2
    assert summary["critic"].calls == 1
    assert len(llm.usage) == 3


async def test_scripted_exceptions_are_raised() -> None:
    llm = FakeLLM({"critic": [TimeoutError("slow")]})
    with pytest.raises(TimeoutError):
        await llm.generate_text(agent="critic", system="s", user="u")


async def test_fake_llm_runs_out_of_replies() -> None:
    llm = FakeLLM()
    with pytest.raises(LLMError):
        await llm.generate_text(agent="critic", system="s", user="u")
