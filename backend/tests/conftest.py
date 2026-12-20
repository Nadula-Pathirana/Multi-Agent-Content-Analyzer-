from collections.abc import Callable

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


def _build_pdf(page_texts: list[str]) -> bytes:
    """Build a tiny valid PDF with one line of text per page."""
    count = len(page_texts)
    kids = " ".join(f"{4 + 2 * i} 0 R" for i in range(count))
    objects: list[bytes] = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        f"<< /Type /Pages /Kids [{kids}] /Count {count} >>".encode(),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    for i, text in enumerate(page_texts):
        escaped = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        stream = f"BT /F1 12 Tf 72 720 Td ({escaped}) Tj ET".encode()
        objects.append(
            (
                "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
                f"/Resources << /Font << /F1 3 0 R >> >> /Contents {5 + 2 * i} 0 R >>"
            ).encode()
        )
        objects.append(f"<< /Length {len(stream)} >>\nstream\n".encode() + stream + b"\nendstream")

    out = bytearray(b"%PDF-1.4\n")
    offsets: list[int] = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{number} 0 obj\n".encode() + body + b"\nendobj\n"

    xref_position = len(out)
    out += f"xref\n0 {len(objects) + 1}\n".encode()
    out += b"0000000000 65535 f \n"
    for offset in offsets:
        out += f"{offset:010d} 00000 n \n".encode()
    out += (
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_position}\n%%EOF\n"
    ).encode()
    return bytes(out)


@pytest.fixture
def make_pdf() -> Callable[[list[str]], bytes]:
    return _build_pdf
