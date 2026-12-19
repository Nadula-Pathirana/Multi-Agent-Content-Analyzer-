from pydantic import Field

from analyzer.models.base import AppModel
from analyzer.models.citations import Citation


class ResearchFinding(AppModel):
    """One claim or fact taken from the sources."""

    claim: str = Field(min_length=1)
    category: str = Field(min_length=1)
    citations: list[Citation] = Field(min_length=1)  # no citation, no finding


class ResearchResult(AppModel):
    """Everything the Research Agent returns."""

    findings: list[ResearchFinding] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)  # topics the sources do not cover
