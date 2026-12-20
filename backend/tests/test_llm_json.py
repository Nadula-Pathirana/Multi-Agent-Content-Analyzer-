import pytest

from analyzer.llm.json_utils import JSONExtractionError, extract_json


@pytest.mark.parametrize(
    "text",
    [
        '{"a": 1}',
        '```json\n{"a": 1}\n```',
        '<think>I should answer {"a": 2}</think>{"a": 1}',
        'Here you go: {"a": 1} Hope it helps!',
    ],
)
def test_extract_json_finds_the_object(text: str) -> None:
    assert extract_json(text) == {"a": 1}


@pytest.mark.parametrize(
    "text",
    ["no json here", '{"a": }', '<think>{"a": 1}'],  # last one: think block never closed
)
def test_extract_json_rejects_bad_replies(text: str) -> None:
    with pytest.raises(JSONExtractionError):
        extract_json(text)
