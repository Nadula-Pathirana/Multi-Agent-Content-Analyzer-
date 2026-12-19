from enum import StrEnum

from pydantic import Field, field_validator

from analyzer.models.base import AppModel


class CitationValidity(StrEnum):
    UNCHECKED = "unchecked"  # not checked by code yet
    VALID = "valid"  # exact quote found in the chunk
    FUZZY = "fuzzy"  # found with small differences (used from Phase 05)
    INVALID = "invalid"  # quote not found, or chunk not found


class Citation(AppModel):
    """Points to an exact quote inside one chunk of one document."""

    document_id: str = Field(min_length=1)
    chunk_id: str = Field(min_length=1)
    quote: str
    validity: CitationValidity = CitationValidity.UNCHECKED

    @field_validator("quote")
    @classmethod
    def quote_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("quote must not be empty")
        return value
