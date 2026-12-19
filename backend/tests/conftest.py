import pytest

from analyzer.models import (
    AnalysisPoint,
    AnalysisRequest,
    AnalysisResult,
    AnalysisState,
    CategoryQueries,
    Citation,
    CriticScores,
    CriticVerdict,
    FinalReport,
    Issue,
    IssueTarget,
    Plan,
    ResearchFinding,
    ResearchResult,
    SourceDocument,
)


@pytest.fixture
def sample_citation() -> Citation:
    return Citation(
        document_id="doc1",
        chunk_id="doc1-0000",
        quote="Adaptive tools can adjust exercises to each student.",
    )


@pytest.fixture
def full_state(sample_citation: Citation) -> AnalysisState:
    """A state where every field is filled. Use it in tests that need a complete run."""
    return AnalysisState(
        run_id="run-001",
        request=AnalysisRequest(topic="AI in education", requirements="Balanced report"),
        documents=[
            SourceDocument(document_id="doc1", file_name="a.txt", file_type="txt", num_chunks=3)
        ],
        plan=Plan(
            tasks=["Extract information", "Analyse benefits", "Analyse risks"],
            retrieval_queries=[
                CategoryQueries(category="benefits", queries=["personalised learning"]),
                CategoryQueries(category="risks", queries=["student data privacy"]),
            ],
            analysis_angles=["personalisation", "privacy"],
        ),
        research=ResearchResult(
            findings=[
                ResearchFinding(
                    claim="Adaptive tools personalise exercises",
                    category="benefits",
                    citations=[sample_citation],
                )
            ],
            gaps=["No data on rural schools"],
        ),
        benefits=AnalysisResult(
            points=[
                AnalysisPoint(
                    statement="AI can personalise learning",
                    explanation="Exercises adapt to each student.",
                    citations=[sample_citation],
                )
            ]
        ),
        risks=AnalysisResult(
            points=[
                AnalysisPoint(
                    statement="Student data may be exposed",
                    explanation="Tools collect detailed learning data.",
                    citations=[sample_citation],
                )
            ]
        ),
        critic_verdict=CriticVerdict(
            scores=CriticScores(grounding=4, completeness=3, balance=4, relevance=5),
            issues=[Issue(description="Missing equity risk", target=IssueTarget.RISKS)],
            approved=False,
            summary="Needs a point about unequal access.",
        ),
        citation_validity_score=0.9,
        final_report=FinalReport(
            executive_summary="Summary.",
            introduction="Intro.",
            key_findings="Findings.",
            benefits_and_opportunities="Benefits.",
            risks_and_challenges="Risks.",
            balanced_discussion="Discussion.",
            conclusion="Conclusion.",
            limitations=["Missing equity risk", "No data on rural schools"],
            citations=[sample_citation],
        ),
        limitations=["Missing equity risk"],
        errors=[],
    )
