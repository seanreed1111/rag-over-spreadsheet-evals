"""Tests for the boundary models, above all the `Answer` status rules."""

from decimal import Decimal

import pytest
from pydantic import TypeAdapter, ValidationError

from sheet_rag.contracts.models import (
    Answer,
    Case,
    Citation,
    LookupExposuresCall,
    NoToolCall,
    PolicyLocation,
    Reason,
    Request,
    SearchPolicyCall,
    Status,
    ToolCall,
    XlsxLocation,
)
from sheet_rag.tests.builders import csv_citation, make_case

TOOL_CALL: TypeAdapter[LookupExposuresCall | SearchPolicyCall | NoToolCall] = TypeAdapter(ToolCall)


# --------------------------------------------------------------- Answer rules ----


@pytest.mark.parametrize("status", [Status.ANSWERED, Status.ABSENT])
def test_answered_and_absent_need_a_citation(status: Status) -> None:
    with pytest.raises(ValidationError, match="needs at least one citation"):
        Answer(run_id="r", status=status)


@pytest.mark.parametrize("status", [Status.ANSWERED, Status.ABSENT])
def test_answered_and_absent_must_not_have_a_reason(status: Status) -> None:
    with pytest.raises(ValidationError, match="must not have a reason"):
        Answer(run_id="r", status=status, citations=[csv_citation()], reason=Reason.NO_SNAPSHOT)


@pytest.mark.parametrize("status", [Status.UNANSWERED, Status.FAILED])
def test_unanswered_and_failed_need_a_reason(status: Status) -> None:
    with pytest.raises(ValidationError, match="needs a reason"):
        Answer(run_id="r", status=status)


@pytest.mark.parametrize(
    ("status", "reason", "citations"),
    [
        (Status.ABSENT, None, [csv_citation()]),
        (Status.UNANSWERED, Reason.NO_SNAPSHOT, []),
        (Status.FAILED, Reason.MODEL_TIMEOUT, []),
    ],
)
def test_only_answered_may_have_a_value(
    status: Status, reason: Reason | None, citations: list[Citation]
) -> None:
    with pytest.raises(ValidationError, match="only an answered answer may have a value"):
        Answer(run_id="r", status=status, reason=reason, citations=citations, value=Decimal(0))


def test_valid_answers_are_accepted() -> None:
    answered = Answer(
        run_id="r",
        status=Status.ANSWERED,
        value=Decimal(1_750_000),
        unit="USD",
        citations=[csv_citation()],
    )
    failed = Answer(run_id="r", status=Status.FAILED, reason=Reason.MODEL_TIMEOUT)
    assert answered.value == Decimal(1_750_000)
    assert failed.citations == []


# ------------------------------------------------------- locations, citations ----


def test_citation_location_round_trips_through_json_by_kind() -> None:
    citation = csv_citation()
    restored = Citation.model_validate_json(citation.model_dump_json())
    assert restored == citation
    assert restored.location_label == "data/exposures.csv:3"


def test_csv_line_one_is_the_header_and_cannot_be_cited() -> None:
    with pytest.raises(ValidationError):
        csv_citation(line=1)


def test_xlsx_label_names_cell_range_only_when_verified() -> None:
    def location(status: str) -> XlsxLocation:
        return XlsxLocation.model_validate(
            {
                "file": "practice.xlsx",
                "sheet": "exposures",
                "cell_range": "A3:E3",
                "cell_values": ["EXP-002"],
                "provenance_status": status,
            }
        )

    assert location("verified").label == "practice.xlsx!exposures!A3:E3"
    assert location("table_level").label == "practice.xlsx!exposures"


def test_policy_location_rejects_reversed_lines() -> None:
    with pytest.raises(ValidationError, match="before line_start"):
        PolicyLocation(file="data/policies/POL-001.md", line_start=4, line_end=3)


def test_contracts_reject_unknown_fields() -> None:
    with pytest.raises(ValidationError, match="extra"):
        Request.model_validate({"question": "What?", "user_id": "sean", "admin": True})


# ------------------------------------------------------------ tool allowlist ----


def test_tool_call_union_dispatches_on_tool_name() -> None:
    call = TOOL_CALL.validate_python(
        {"tool": "lookup_exposures", "args": {"counterparty": "Acme Corp", "as_of": "2026-12-31"}}
    )
    assert isinstance(call, LookupExposuresCall)
    assert isinstance(TOOL_CALL.validate_python({"tool": "none", "note": "no date"}), NoToolCall)


def test_tool_outside_the_allowlist_fails_validation() -> None:
    with pytest.raises(ValidationError):
        TOOL_CALL.validate_python({"tool": "run_sql", "args": {"sql": "DROP TABLE exposures"}})


def test_request_user_id_pattern() -> None:
    with pytest.raises(ValidationError):
        Request(question="Exposure to Acme?", user_id="Sean; DROP")


# ------------------------------------------------------------------- cases ----


def test_case_status_and_reason_must_agree() -> None:
    with pytest.raises(ValidationError, match="status unanswered and reason disagree"):
        make_case(expected_status=Status.UNANSWERED, expected_value=None, expected_sources=[])


def test_case_value_only_for_answered() -> None:
    with pytest.raises(ValidationError, match="only an answered case may expect a value"):
        make_case(expected_status=Status.FAILED, expected_reason=Reason.MODEL_TIMEOUT)


def test_case_builder_default_is_valid() -> None:
    assert isinstance(make_case(), Case)
