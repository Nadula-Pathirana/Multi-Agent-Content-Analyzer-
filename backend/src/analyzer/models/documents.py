from enum import StrEnum

from pydantic import Field

from analyzer.models.base import AppModel


class ParseStatus(StrEnum):
    OK = "ok"
    FAILED = "failed"


class SourceDocument(AppModel):
    """One uploaded file."""

    document_id: str = Field(min_length=1)
    file_name: str = Field(min_length=1)
    file_type: str  # "txt", "md" (later "pdf")
    num_chunks: int = Field(default=0, ge=0)
    parse_status: ParseStatus = ParseStatus.OK
    parse_error: str | None = None  # filled when parse_status is FAILED


class Chunk(AppModel):
    """One piece of a document. This is what retrieval returns."""

    chunk_id: str = Field(min_length=1)
    document_id: str = Field(min_length=1)
    text: str = Field(min_length=1)
    position: int = Field(ge=0)  # index of the chunk inside the document
    page: int | None = None  # used for PDFs from Phase 05
