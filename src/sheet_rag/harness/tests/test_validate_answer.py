"""Tests for building and validating the final answer."""

from decimal import Decimal

import pytest

from sheet_rag.contracts.models import (
    Answer,
    Citation,
    CsvLocation,
    DraftAnswer,
    Evidence,
    PolicyLocation,
    Reason,
    Status,
    ToolResult,
)
from sheet_rag.harness.validate_answer import (
    AnswerChecks,
    answer_for_unanswered_result,
    answer_from_result,
    failed,
)
from sheet_rag.tests.builders import csv_citation

EXP_003_LINE = "EXP-003,CP-001,2026-12-31,250,USD_THOUSANDS"
SNAP_LINE = "2026-12-31,SNAP-2026-12-31"
STORED = {"EXP-002", "EXP-003", "SNAP-2026-12-31"}
KA_1_QUESTION = "What was our total exposure to Acme Corp on 2026-12-31?"

KA_1 = ToolResult(
    tool="lookup_exposures",
    finding="found",
    total_usd=Decimal(1_750_000),
    evidence=[
        Evidence(source_id="EXP-002", kind="exposure_row", citation=csv_citation()),
        Evidence(
            source_id="EXP-003",
            kind="exposure_row",
            citation=csv_citation("EXP-003", 4, EXP_003_LINE),
            amount_usd=Decimal(250_000),
            conversion="250.00 USD_THOUSANDS x 1000 = 250000.00 USD",
        ),
    ],
)
SNAPSHOT_CITATION = Citation(
    source_id="SNAP-2026-12-31",
    location=CsvLocation(file="data/snapshots.csv", line=3, raw_text=SNAP_LINE),
    quote=SNAP_LINE,
)
KA_2 = ToolResult(
    tool="lookup_exposures",
    finding="absent",
    evidence=[Evidence(source_id="SNAP-2026-12-31", kind="snapshot", citation=SNAPSHOT_CITATION)],
)
POLICY_CITATION = Citation(
    source_id="POL-001",
    location=PolicyLocation(file="data/policies/POL-001.md", line_start=3, line_end=3),
    quote="Amounts stored in thousands are reported in USD.",
)
POLICY = ToolResult(
    tool="search_policy",
    finding="found",
    evidence=[Evidence(source_id="POL-001", kind="policy_passage", citation=POLICY_CITATION)],
)


def _draft(
    *cited: str, supported: bool = True, explanation: str = "From the cited rows."
) -> DraftAnswer:
    return DraftAnswer(explanation=explanation, cited_source_ids=list(cited), supported=supported)


def _answer(result: ToolResult, draft: DraftAnswer, stored: set[str] = STORED) -> Answer:
    checks = AnswerChecks(question=KA_1_QUESTION, source_exists=stored.__contains__)
    return answer_from_result("run-1", result, draft, model="scripted", checks=checks)


def test_ka_1_is_answered_with_the_computed_total_and_both_citations() -> None:
    answer = _answer(KA_1, _draft("EXP-002"))
    assert answer.status is Status.ANSWERED
    assert answer.value == Decimal(1_750_000)
    assert answer.unit == "USD"
    assert [c.location_label for c in answer.citations] == [
        "data/exposures.csv:3",
        "data/exposures.csv:4",
    ]
    assert answer.explanation == "From the cited rows."
    assert answer.model == "scripted"
    assert answer.reason is None


def test_ka_2_is_absent_with_no_value_and_cites_the_snapshot() -> None:
    answer = _answer(KA_2, _draft())
    assert answer.status is Status.ABSENT
    assert answer.value is None
    assert answer.unit is None
    assert [c.location_label for c in answer.citations] == ["data/snapshots.csv:3"]


def test_the_explanation_may_restate_the_total_and_evidence_amounts() -> None:
    explanation = "On 2026-12-31 it is 1.75 million USD, 250,000 of it from EXP-003."
    answer = _answer(KA_1, _draft("EXP-003", explanation=explanation))
    assert answer.status is Status.ANSWERED
    assert answer.explanation == explanation


def test_a_policy_explanation_is_not_number_checked() -> None:
    explanation = "Amounts stored in thousands are multiplied by 1,000."
    answer = _answer(POLICY, _draft("POL-001", explanation=explanation), {"POL-001"})
    assert answer.status is Status.ANSWERED
    assert answer.value is None


def test_ka_4_unanswered_result_keeps_the_tool_reason() -> None:
    result = ToolResult(tool="lookup_exposures", finding="unanswered", reason=Reason.ACCESS_DENIED)
    answer = answer_for_unanswered_result("run-1", result, "scripted")
    assert answer.status is Status.UNANSWERED
    assert answer.reason is Reason.ACCESS_DENIED
    assert answer.citations == []


def test_only_an_unanswered_result_skips_the_explainer() -> None:
    with pytest.raises(ValueError, match="expected an unanswered tool result"):
        answer_for_unanswered_result("run-1", KA_1, "scripted")
    result = ToolResult(tool="lookup_exposures", finding="unanswered", reason=Reason.NO_SNAPSHOT)
    with pytest.raises(ValueError, match="no draft to validate"):
        _answer(result, _draft())


@pytest.mark.parametrize(
    ("result", "draft", "stored", "detail"),
    [
        (
            KA_1,
            _draft("EXP-002", "EXP-004"),
            STORED,
            "rule 1: cited sources not in the evidence: EXP-004",
        ),
        (KA_1, _draft(), {"EXP-002"}, "rule 5: cited sources not in the store: EXP-003"),
        (
            KA_1,
            _draft(explanation="The total is 0."),
            STORED,
            "rule 3: the explanation states a value of zero, but the computed total is 1750000",
        ),
        (
            KA_1,
            _draft(explanation="The total is 1.6 million USD."),
            STORED,
            "rule 2: the explanation states 1600000.0, which no tool computed",
        ),
        (
            KA_2,
            _draft(explanation="Globex's exposure is zero."),
            STORED,
            "rule 3: the explanation states a value of zero, but no total was computed",
        ),
        (KA_1.model_copy(update={"total_usd": None}), _draft(), STORED, "has no total"),
        (KA_2.model_copy(update={"evidence": []}), _draft(), STORED, "answer contract"),
    ],
    ids=[
        "cited-outside-evidence",
        "source-missing",
        "stated-zero",
        "uncomputed-number",
        "absent-stated-zero",
        "no-total",
        "no-citation",
    ],
)
def test_a_broken_rule_fails_the_run_and_names_the_rule(
    result: ToolResult, draft: DraftAnswer, stored: set[str], detail: str
) -> None:
    answer = _answer(result, draft, stored)
    assert answer.status is Status.FAILED
    assert answer.reason is Reason.VALIDATION_FAILED
    assert detail in answer.explanation
    assert answer.value is None
    assert answer.citations == []


def test_an_unsupported_policy_draft_is_unanswered() -> None:
    answer = _answer(POLICY, _draft("POL-001", supported=False))
    assert answer.status is Status.UNANSWERED
    assert answer.reason is Reason.NO_SUPPORTING_PASSAGE


def test_failed_records_the_detail_and_model() -> None:
    answer = failed("run-1", Reason.MODEL_TIMEOUT, "read timed out", "scripted")
    assert (answer.status, answer.reason, answer.explanation, answer.model) == (
        Status.FAILED,
        Reason.MODEL_TIMEOUT,
        "read timed out",
        "scripted",
    )
