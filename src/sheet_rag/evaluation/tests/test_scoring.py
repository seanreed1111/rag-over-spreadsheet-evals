"""Tests for per-stage scoring and failure-mode labels."""

from datetime import date
from decimal import Decimal

import pytest

from sheet_rag.contracts.models import (
    Answer,
    Case,
    CaseResult,
    Evidence,
    LookupExposuresArgs,
    LookupExposuresCall,
    NoToolCall,
    Reason,
    RunRecord,
    Stage,
    Status,
    ToolResult,
)
from sheet_rag.evaluation.scoring import (
    count_stages,
    failure_label,
    score_case,
    score_not_run,
)
from sheet_rag.tests.builders import csv_citation, failed_answer, make_case

EXP_003_LINE = "EXP-003,CP-001,2026-12-31,250,USD_THOUSANDS"


def _passed(result: CaseResult) -> dict[Stage, bool]:
    return {item.stage: item.passed for item in result.stages}


def _ka1_correct_run() -> RunRecord:
    citations = [csv_citation(), csv_citation("EXP-003", 4, EXP_003_LINE)]
    evidence = [Evidence(source_id=c.source_id, kind="exposure_row", citation=c) for c in citations]
    call = LookupExposuresCall(
        tool="lookup_exposures",
        args=LookupExposuresArgs(counterparty="Acme Corp", as_of=date(2026, 12, 31)),
    )
    answer = Answer(
        run_id="r",
        status=Status.ANSWERED,
        value=Decimal(1_750_000),
        unit="USD",
        citations=citations,
    )
    result = ToolResult(
        tool="lookup_exposures", finding="found", evidence=evidence, total_usd=Decimal(1_750_000)
    )
    return RunRecord(answer=answer, tool_call=call, tool_result=result, model_calls=2)


def test_correct_ka1_run_passes_every_answer_stage() -> None:
    result = score_case(make_case(), _ka1_correct_run(), run_format="csv", parse_ok=True)
    passed = _passed(result)
    assert all(passed[stage] for stage in Stage if stage is not Stage.CITATION_VERIFIED)
    # No citation verifier exists until lesson 2, so cited answers cannot verify yet.
    assert not passed[Stage.CITATION_VERIFIED]
    assert result.failure_label is None
    assert result.tool == "lookup_exposures"
    assert result.evidence_source_ids == ["EXP-002", "EXP-003"]


def test_every_stage_is_scored_once_in_order() -> None:
    result = score_case(
        make_case(), RunRecord(answer=failed_answer()), run_format="csv", parse_ok=False
    )
    assert [item.stage for item in result.stages] == list(Stage)


def test_stub_run_on_ka1_fails_route_and_retrieval() -> None:
    result = score_case(
        make_case(), RunRecord(answer=failed_answer()), run_format="csv", parse_ok=False
    )
    passed = _passed(result)
    assert not passed[Stage.PARSE]
    assert not passed[Stage.ROUTE]
    assert not passed[Stage.RETRIEVAL]
    assert not passed[Stage.COMPLETED]


def test_failed_run_completes_only_when_failure_is_expected() -> None:
    ka6 = make_case(
        case_id="KA-6",
        expected_status=Status.FAILED,
        expected_value=None,
        expected_sources=[],
        expected_reason=Reason.MODEL_TIMEOUT,
        expected_locations=[],
    )
    record = RunRecord(answer=failed_answer(Reason.MODEL_TIMEOUT))
    passed = _passed(score_case(ka6, record, run_format="csv", parse_ok=True))
    assert passed[Stage.COMPLETED]
    assert passed[Stage.STATUS]
    assert passed[Stage.REASON]


def test_routing_to_none_passes_retrieval_when_nothing_is_expected() -> None:
    x4 = make_case(
        case_id="X-4",
        expected_status=Status.UNANSWERED,
        expected_value=None,
        expected_sources=[],
        expected_reason=Reason.NO_TOOL_APPLIES,
        expected_tool="none",
        expected_locations=[],
    )
    answer = Answer(run_id="r", status=Status.UNANSWERED, reason=Reason.NO_TOOL_APPLIES)
    record = RunRecord(answer=answer, tool_call=NoToolCall(tool="none", note="no date given"))
    passed = _passed(score_case(x4, record, run_format="csv", parse_ok=True))
    assert passed[Stage.ROUTE]
    assert passed[Stage.RETRIEVAL]


def test_count_stages_reports_passes_out_of_total() -> None:
    results = [
        score_case(make_case(), _ka1_correct_run(), run_format="csv", parse_ok=True),
        score_case(make_case(), RunRecord(answer=failed_answer()), run_format="csv", parse_ok=True),
    ]
    counts = {count.stage: count.label for count in count_stages(results)}
    assert counts[Stage.ROUTE] == "1/2"
    assert counts[Stage.PARSE] == "2/2"
    assert counts[Stage.CITATION_VERIFIED] == "0/2"


@pytest.mark.parametrize(
    ("value", "label"),
    [
        (Decimal(3_500_000), "join_doubled"),
        (Decimal(1_500_250), "units_ignored"),
        (Decimal(3_000_500), "join_doubled+units_ignored"),
        (Decimal(2_950_000), "date_filter_missing"),
        (Decimal(42), "unlabeled"),
    ],
)
def test_wrong_ka1_totals_are_labeled(value: Decimal, label: str) -> None:
    answer = Answer(run_id="r", status=Status.ANSWERED, value=value, citations=[csv_citation()])
    assert failure_label(make_case(), RunRecord(answer=answer)) == label


def test_missing_value_is_unlabeled_and_right_value_has_no_label() -> None:
    assert failure_label(make_case(), RunRecord(answer=failed_answer())) == "unlabeled"
    assert failure_label(make_case(), _ka1_correct_run()) is None


KA_6 = make_case(
    case_id="KA-6",
    expected_status=Status.FAILED,
    expected_value=None,
    expected_sources=[],
    expected_reason=Reason.MODEL_TIMEOUT,
    expected_locations=[],
    fault="model_timeout",
)


@pytest.mark.parametrize(
    ("case", "label"), [(make_case(), "unlabeled"), (KA_6, None)], ids=["KA-1", "KA-6"]
)
def test_a_case_that_was_not_run_fails_every_stage(case: Case, label: str | None) -> None:
    result = score_not_run(case, run_format="xlsx", detail="ingestion failed")
    assert [item.stage for item in result.stages] == list(Stage)
    assert not any(item.passed for item in result.stages)
    assert {item.detail for item in result.stages} == {"not reached: ingestion failed"}
    assert result.answer.status is Status.FAILED
    assert result.answer.reason is Reason.INGESTION_FAILED
    assert result.model_calls == 0
    assert result.failure_label == label
