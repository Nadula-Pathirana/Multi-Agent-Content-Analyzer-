from pathlib import Path

import pytest

from analyzer.models import Chunk
from analyzer.retrieval.embeddings import FakeEmbedder
from analyzer.retrieval.retriever import Retriever
from analyzer.retrieval.vectorstore import ChromaVectorStore

TEXTS = {
    "d1-0000": "Adaptive tutoring improves maths scores for secondary students.",
    "d1-0001": "Student data privacy and storage of voice recordings worry parents.",
    "d1-0002": "Rural households lack reliable internet connections.",
}


def _chunks() -> list[Chunk]:
    return [
        Chunk(chunk_id=cid, document_id="d1", text=text, position=i, page=None if i else 3)
        for i, (cid, text) in enumerate(TEXTS.items())
    ]


@pytest.fixture
def store(tmp_path: Path) -> ChromaVectorStore:
    return ChromaVectorStore(tmp_path / "chroma")


async def _fill(store: ChromaVectorStore, run_id: str, embedder: FakeEmbedder) -> None:
    chunks = _chunks()
    vectors = await embedder.embed_documents([c.text for c in chunks])
    await store.add_chunks(run_id, chunks, vectors)


async def test_query_returns_the_most_relevant_chunk_first(store: ChromaVectorStore) -> None:
    embedder = FakeEmbedder()
    await _fill(store, "run1", embedder)
    retriever = Retriever(embedder, store, top_k=2)

    hits = await retriever.retrieve("run1", "privacy of student data")

    assert len(hits) == 2
    assert hits[0].chunk.chunk_id == "d1-0001"
    assert hits[0].score >= hits[1].score


async def test_runs_are_isolated(store: ChromaVectorStore) -> None:
    embedder = FakeEmbedder()
    await _fill(store, "run1", embedder)
    retriever = Retriever(embedder, store)

    assert await retriever.retrieve("run2", "privacy of student data") == []
    assert await store.get_chunk("run2", "d1-0001") is None
    assert await store.get_chunk("run1", "d1-0001") is not None


async def test_get_chunk_round_trips_all_fields(store: ChromaVectorStore) -> None:
    await _fill(store, "run1", FakeEmbedder())

    with_page = await store.get_chunk("run1", "d1-0000")
    without_page = await store.get_chunk("run1", "d1-0001")

    assert with_page is not None
    assert with_page.page == 3
    assert with_page.text == TEXTS["d1-0000"]
    assert without_page is not None
    assert without_page.page is None
    assert without_page.position == 1


async def test_delete_run_removes_its_data(store: ChromaVectorStore) -> None:
    embedder = FakeEmbedder()
    await _fill(store, "run1", embedder)

    await store.delete_run("run1")

    assert await store.get_chunk("run1", "d1-0001") is None
    await store.delete_run("never-existed")  # must not raise


async def test_retrieve_many_removes_duplicates(store: ChromaVectorStore) -> None:
    embedder = FakeEmbedder()
    await _fill(store, "run1", embedder)
    retriever = Retriever(embedder, store, top_k=3)

    hits = await retriever.retrieve_many("run1", ["student data privacy", "student privacy"])

    ids = [hit.chunk.chunk_id for hit in hits]
    assert len(ids) == len(set(ids))
    assert ids[0] == "d1-0001"


def test_collection_name_is_safe() -> None:
    assert ChromaVectorStore.collection_name("run 1/../x") == "run-run_1____x"
