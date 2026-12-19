from pydantic import Field

from analyzer.models.base import AppModel
from analyzer.models.citations import Citation


class AnalysisPoint(AppModel):
    """One point made by an analyst."""

    statement: str = Field(min_length=1)  # the point, in one sentence
    explanation: str = Field(min_length=1)  # short reasoning
    citations: list[Citation] = Field(min_length=1)


class AnalysisResult(AppModel):
    """Everything one analyst returns (used for both Benefits and Risks)."""

    points: list[AnalysisPoint] = Field(default_factory=list)
