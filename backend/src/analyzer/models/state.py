from pydantic import Field

from analyzer.models.analysis import AnalysisResult
from analyzer.models.base import AppModel
from analyzer.models.critic import CriticVerdict
from analyzer.models.documents import SourceDocument
from analyzer.models.plan import Plan
from analyzer.models.report import FinalReport
from analyzer.models.research import ResearchResult


class AnalysisRequest(AppModel):
    """What the user asks for."""

    topic: str = Field(min_length=1)
    requirements: str = ""  # extra instructions, e.g. "balanced report, 3 sections on ethics"


class AnalysisState(AppModel):
    """The shared state of one run. Agents read from it and write to it."""

    run_id: str = Field(min_length=1)
    request: AnalysisRequest

    documents: list[SourceDocument] = Field(default_factory=list)
    plan: Plan | None = None
    research: ResearchResult | None = None
    benefits: AnalysisResult | None = None
    risks: AnalysisResult | None = None
    critic_verdict: CriticVerdict | None = None
    citation_validity_score: float | None = Field(default=None, ge=0.0, le=1.0)
    final_report: FinalReport | None = None

    limitations: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
