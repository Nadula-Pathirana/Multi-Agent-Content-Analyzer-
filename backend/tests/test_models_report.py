import pytest
from pydantic import ValidationError

from analyzer.models.report import REPORT_SECTION_TITLES, FinalReport


def _report(**overrides: object) -> FinalReport:
    data: dict[str, object] = {
        "executive_summary": "Summary.",
        "introduction": "Intro.",
        "key_findings": "Findings.",
        "benefits_and_opportunities": "Benefits.",
        "risks_and_challenges": "Risks.",
        "balanced_discussion": "Discussion.",
        "conclusion": "Conclusion.",
    }
    data.update(overrides)
    return FinalReport(**data)  # type: ignore[arg-type]


def test_report_can_be_built() -> None:
    report = _report(limitations=["No data on rural schools"])
    assert report.limitations == ["No data on rural schools"]
    assert report.citations == []


def test_empty_section_is_rejected() -> None:
    with pytest.raises(ValidationError):
        _report(introduction="")


def test_section_titles_match_the_model_fields() -> None:
    fields = set(FinalReport.model_fields)
    for field_name, _title in REPORT_SECTION_TITLES:
        assert field_name in fields
    assert len(REPORT_SECTION_TITLES) == 8
