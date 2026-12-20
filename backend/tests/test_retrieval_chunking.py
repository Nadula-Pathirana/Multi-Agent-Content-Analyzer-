import itertools

import pytest

from analyzer.models import SourceDocument
from analyzer.retrieval.chunking import chunk_document
from analyzer.retrieval.loaders import ParsedDocument, ParsedPage


def _parsed(*pages: tuple[str, int | None]) -> ParsedDocument:
    document = SourceDocument(document_id="doc1", file_name="a.txt", file_type="txt")
    return ParsedDocument(document, [ParsedPage(text=t, page=p) for t, p in pages])


def _long_text(sentences: int = 60) -> str:
    return " ".join(f"Sentence number {i} is right here." for i in range(sentences))


def test_short_text_becomes_one_chunk() -> None:
    chunks = chunk_document(_parsed(("A short text. Just two sentences.", None)))

    assert len(chunks) == 1
    assert chunks[0].chunk_id == "doc1-0000"
    assert chunks[0].document_id == "doc1"
    assert chunks[0].position == 0
    assert chunks[0].page is None


def test_long_text_is_split_and_chunks_respect_the_size_limit() -> None:
    chunks = chunk_document(_parsed((_long_text(), None)), chunk_size=200, overlap=60)

    assert len(chunks) > 3
    assert all(len(chunk.text) <= 200 for chunk in chunks)
    assert [chunk.position for chunk in chunks] == list(range(len(chunks)))
    assert chunks[1].chunk_id == "doc1-0001"


def test_consecutive_chunks_overlap() -> None:
    chunks = chunk_document(_parsed((_long_text(), None)), chunk_size=200, overlap=60)

    for first, second in itertools.pairwise(chunks):
        last_sentence = first.text.split(". ")[-1]
        assert last_sentence.rstrip(".") in second.text


def test_no_overlap_when_overlap_is_zero() -> None:
    chunks = chunk_document(_parsed((_long_text(), None)), chunk_size=200, overlap=0)
    all_text = " ".join(chunk.text for chunk in chunks)
    assert all_text.count("Sentence number 10 ") == 1


def test_chunks_keep_page_numbers_and_never_cross_pages() -> None:
    chunks = chunk_document(
        _parsed(("Text on page one.", 1), ("Text on page two.", 2)), chunk_size=500, overlap=0
    )

    assert [(c.page, c.position) for c in chunks] == [(1, 0), (2, 1)]
    assert "page two" not in chunks[0].text


def test_a_very_long_word_run_is_still_split() -> None:
    chunks = chunk_document(_parsed(("x" * 1000, None)), chunk_size=300, overlap=0)
    assert len(chunks) == 4
    assert all(len(chunk.text) <= 300 for chunk in chunks)


def test_whitespace_is_collapsed() -> None:
    chunks = chunk_document(_parsed(("Line one.\n\n\n   Line   two.", None)))
    assert chunks[0].text == "Line one. Line two."


def test_bad_overlap_is_rejected() -> None:
    with pytest.raises(ValueError, match="overlap"):
        chunk_document(_parsed(("text", None)), chunk_size=100, overlap=100)
