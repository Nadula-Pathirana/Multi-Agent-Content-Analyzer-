from collections.abc import Callable
from pathlib import Path

import pytest

from analyzer.models import ParseStatus
from analyzer.retrieval import (
    ChromaVectorStore,
    FakeEmbedder,
    IngestionError,
    Retriever,
    collect_files,
    ingest,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATASET_1 = PROJECT_ROOT / "data" / "eval_cases" / "case_01_ai_education"


@pytest.fixture
def store(tmp_path: Path) -> ChromaVectorStore:
    return ChromaVectorStore(tmp_path / "chroma")


async def test_ingest_stores_chunks_and_sets_document_ids(
    tmp_path: Path, store: ChromaVectorStore
) -> None:
    (tmp_path / "b_second.txt").write_text("Electric buses cut noise.", encoding="utf-8")
    (tmp_path / "a_first.md").write_text("Student data privacy matters.", encoding="utf-8")

    result = await ingest(
        run_id="run1",
        paths=collect_files(tmp_path),
        embedder=FakeEmbedder(),
        store=store,
    )

    assert [d.document_id for d in result.documents] == ["doc1", "doc2"]
    assert result.documents[0].file_name == "a_first.md"  # sorted by file name
    assert all(d.num_chunks == 1 for d in result.documents)
    assert {c.chunk_id for c in result.chunks} == {"doc1-0000", "doc2-0000"}
    assert await store.get_chunk("run1", "doc1-0000") is not None


async def test_one_bad_file_does_not_stop_the_others(
    tmp_path: Path, store: ChromaVectorStore
) -> None:
    (tmp_path / "good.txt").write_text("Some useful text here.", encoding="utf-8")
    (tmp_path / "broken.pdf").write_bytes(b"not a pdf")

    result = await ingest(
        run_id="run1",
        paths=[tmp_path / "good.txt", tmp_path / "broken.pdf"],
        embedder=FakeEmbedder(),
        store=store,
    )

    statuses = {d.file_name: d.parse_status for d in result.documents}
    assert statuses == {"broken.pdf": ParseStatus.FAILED, "good.txt": ParseStatus.OK}
    assert len(result.chunks) == 1


async def test_all_files_failing_raises(tmp_path: Path, store: ChromaVectorStore) -> None:
    (tmp_path / "empty.txt").write_text("  ", encoding="utf-8")

    with pytest.raises(IngestionError, match=r"empty\.txt"):
        await ingest(
            run_id="run1",
            paths=[tmp_path / "empty.txt"],
            embedder=FakeEmbedder(),
            store=store,
        )


async def test_ingest_pdf_keeps_page_numbers(
    tmp_path: Path, store: ChromaVectorStore, make_pdf: Callable[[list[str]], bytes]
) -> None:
    (tmp_path / "paper.pdf").write_bytes(make_pdf(["First page text.", "Second page text."]))

    result = await ingest(
        run_id="run1", paths=[tmp_path / "paper.pdf"], embedder=FakeEmbedder(), store=store
    )

    assert [c.page for c in result.chunks] == [1, 2]
    stored = await store.get_chunk("run1", "doc1-0001")
    assert stored is not None
    assert stored.page == 2


def test_collect_files_ignores_unsupported_files(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_text("x", encoding="utf-8")
    (tmp_path / "case.json").write_text("{}", encoding="utf-8")
    (tmp_path / "image.png").write_bytes(b"x")

    assert [p.name for p in collect_files(tmp_path)] == ["a.txt"]


@pytest.mark.skipif(not DATASET_1.exists(), reason="data/eval_cases is not in the repo yet")
async def test_dataset_1_ingest_and_retrieve(store: ChromaVectorStore) -> None:
    embedder = FakeEmbedder()
    result = await ingest(
        run_id="demo", paths=collect_files(DATASET_1), embedder=embedder, store=store
    )
    assert len(result.documents) == 3
    assert all(d.parse_status == ParseStatus.OK for d in result.documents)

    hits = await Retriever(embedder, store, top_k=3).retrieve(
        "demo", "How do parents feel about student data privacy and storage?"
    )

    assert hits
    assert any("student data" in hit.chunk.text.lower() for hit in hits)
