from enum import StrEnum

from pydantic import Field

from analyzer.models.base import AppModel


class IssueTarget(StrEnum):
    BENEFITS = "benefits"
    RISKS = "risks"
    BOTH = "both"


class Severity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Issue(AppModel):
    """One problem the Critic found."""

    description: str = Field(min_length=1)
    target: IssueTarget  # which analyst should fix it
    severity: Severity = Severity.MEDIUM


class CriticScores(AppModel):
    """Scores from 1 (poor) to 5 (excellent)."""

    grounding: int = Field(ge=1, le=5)
    completeness: int = Field(ge=1, le=5)
    balance: int = Field(ge=1, le=5)
    relevance: int = Field(ge=1, le=5)


class CriticVerdict(AppModel):
    """The Critic's structured review."""

    scores: CriticScores
    issues: list[Issue] = Field(default_factory=list)
    approved: bool
    summary: str = ""
    threshold_used: float | None = None  # set by code in task 3.2
