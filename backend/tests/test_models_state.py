import json

import pytest
from pydantic import ValidationError

from analyzer.models import AnalysisRequest, AnalysisState, CitationValidity


def test_new_state_needs_only_run_id_and_request() -> None:
    state = AnalysisState(run_id="r1", request=AnalysisRequest(topic="AI in education"))
    assert state.plan is None
    assert state.research is None
    assert state.final_report is None
    assert state.errors == []


def test_state_round_trip_through_json(full_state: AnalysisState) -> None:
    as_json = full_state.model_dump_json()
    restored = AnalysisState.model_validate_json(as_json)
    assert restored == full_state


def test_state_json_is_valid_and_readable(full_state: AnalysisState) -> None:
    data = json.loads(full_state.model_dump_json())
    assert data["run_id"] == "run-001"
    # enums are stored as plain strings
    assert data["benefits"]["points"][0]["citations"][0]["validity"] == "unchecked"


def test_round_trip_keeps_enum_values(full_state: AnalysisState) -> None:
    restored = AnalysisState.model_validate_json(full_state.model_dump_json())
    citation = restored.benefits.points[0].citations[0]  # type: ignore[union-attr]
    assert citation.validity == CitationValidity.UNCHECKED


def test_citation_validity_score_must_be_between_0_and_1() -> None:
    with pytest.raises(ValidationError):
        AnalysisState(
            run_id="r1",
            request=AnalysisRequest(topic="x"),
            citation_validity_score=1.5,
        )


def test_request_needs_a_topic() -> None:
    with pytest.raises(ValidationError):
        AnalysisRequest(topic="")


def test_state_can_be_copied_with_changes(full_state: AnalysisState) -> None:
    updated = full_state.model_copy(update={"errors": ["research failed once"]})
    assert updated.errors == ["research failed once"]
    assert full_state.errors == []  # the original is not changed
