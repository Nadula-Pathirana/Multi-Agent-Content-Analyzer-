import math

import pytest

from analyzer.config.settings import Settings
from analyzer.retrieval.embeddings import FakeEmbedder, GoogleEmbedder
from analyzer.retrieval.errors import RetrievalConfigError


def _dot(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b, strict=True))


async def test_same_text_gives_same_vector() -> None:
    embedder = FakeEmbedder()
    first = await embedder.embed_query("student data privacy")
    second = await embedder.embed_query("student data privacy")
    assert first == second


async def test_vectors_have_length_one() -> None:
    vector = await FakeEmbedder().embed_query("adaptive tutoring improves maths scores")
    assert math.isclose(math.sqrt(_dot(vector, vector)), 1.0)


async def test_similar_texts_are_closer_than_unrelated_texts() -> None:
    embedder = FakeEmbedder()
    query = await embedder.embed_query("privacy of student data")
    related, unrelated = await embedder.embed_documents(
        ["Student data privacy is a concern for parents.", "Electric buses reduce noise."]
    )
    assert _dot(query, related) > _dot(query, unrelated)


def test_google_embedder_needs_an_api_key() -> None:
    settings = Settings(_env_file=None, google_api_key="")
    with pytest.raises(RetrievalConfigError, match="GOOGLE_API_KEY"):
        GoogleEmbedder(settings)
