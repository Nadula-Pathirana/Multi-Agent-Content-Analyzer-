import pytest
from pydantic import ValidationError

from analyzer.models.citations import Citation, CitationValidity
from analyzer.models.documents import Chunk, ParseStatus, SourceDocument


def test_citation_starts_unchecked() -> None:
    citation = Citation(
        document_id="doc1", chunk_id="doc1-0000", quote="AI can personalise learning."
    )
    assert citation.validity == CitationValidity.UNCHECKED


@pytest.mark.parametrize("bad_quote", ["", "   ", "\n"])
def test_blank_quote_is_rejected(bad_quote: str) -> None:
    with pytest.raises(ValidationError):
        Citation(document_id="doc1", chunk_id="doc1-0000", quote=bad_quote)


def test_extra_fields_are_rejected() -> None:
    with pytest.raises(ValidationError):
        Citation(document_id="d", chunk_id="c", quote="q", colour="red")  # type: ignore[call-arg]


def test_source_document_defaults() -> None:
    doc = SourceDocument(document_id="doc1", file_name="a.txt", file_type="txt")
    assert doc.parse_status == ParseStatus.OK
    assert doc.num_chunks == 0
    assert doc.parse_error is None


def test_chunk_rejects_negative_position() -> None:
    with pytest.raises(ValidationError):
        Chunk(chunk_id="c1", document_id="d1", text="hello", position=-1)
