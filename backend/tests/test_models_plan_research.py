import pytest
from pydantic import ValidationError

from analyzer.models.citations import Citation
from analyzer.models.plan import CategoryQueries, Plan
from analyzer.models.research import ResearchFinding, ResearchResult


def _citation() -> Citation:
    return Citation(document_id="d1", chunk_id="d1-0000", quote="Some exact words.")


def test_plan_can_be_built() -> None:
    plan = Plan(
        tasks=["Extract information", "Analyse benefits"],
        retrieval_queries=[CategoryQueries(category="benefits", queries=["personalised learning"])],
    )
    assert plan.retrieval_queries[0].category == "benefits"
    assert plan.analysis_angles == []


def test_plan_needs_at_least_one_task() -> None:
    with pytest.raises(ValidationError):
        Plan(tasks=[], retrieval_queries=[CategoryQueries(category="x", queries=["q"])])


def test_category_needs_queries() -> None:
    with pytest.raises(ValidationError):
        CategoryQueries(category="benefits", queries=[])


def test_finding_needs_a_citation() -> None:
    with pytest.raises(ValidationError):
        ResearchFinding(claim="AI helps students", category="benefits", citations=[])


def test_research_result_defaults_to_empty() -> None:
    result = ResearchResult()
    assert result.findings == []
    assert result.gaps == []


def test_research_result_with_finding_and_gap() -> None:
    finding = ResearchFinding(
        claim="AI helps students", category="benefits", citations=[_citation()]
    )
    result = ResearchResult(findings=[finding], gaps=["No data on rural schools"])
    assert len(result.findings) == 1
    assert result.gaps == ["No data on rural schools"]
