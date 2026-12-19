import pytest
from pydantic import ValidationError

from analyzer.models.analysis import AnalysisPoint, AnalysisResult
from analyzer.models.citations import Citation
from analyzer.models.critic import CriticScores, CriticVerdict, Issue, IssueTarget, Severity


def _citation() -> Citation:
    return Citation(document_id="d1", chunk_id="d1-0000", quote="Some exact words.")


def test_analysis_point_needs_a_citation() -> None:
    with pytest.raises(ValidationError):
        AnalysisPoint(statement="AI saves time", explanation="Teachers grade faster", citations=[])


def test_analysis_result_can_be_empty() -> None:
    assert AnalysisResult().points == []


def test_analysis_point_valid() -> None:
    point = AnalysisPoint(
        statement="AI saves teacher time",
        explanation="Automatic grading reduces workload.",
        citations=[_citation()],
    )
    assert point.citations[0].document_id == "d1"


@pytest.mark.parametrize("bad_score", [0, 6, -1])
def test_scores_must_be_between_1_and_5(bad_score: int) -> None:
    with pytest.raises(ValidationError):
        CriticScores(grounding=bad_score, completeness=3, balance=3, relevance=3)


def test_verdict_with_issue() -> None:
    verdict = CriticVerdict(
        scores=CriticScores(grounding=4, completeness=3, balance=4, relevance=5),
        issues=[Issue(description="No point about unequal access", target=IssueTarget.RISKS)],
        approved=False,
    )
    assert verdict.issues[0].severity == Severity.MEDIUM
    assert verdict.issues[0].target == "risks"  # StrEnum compares equal to its string


def test_unknown_issue_target_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Issue(description="x", target="everyone")  # type: ignore[arg-type]
