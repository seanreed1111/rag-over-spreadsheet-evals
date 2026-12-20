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
    StageResult,
    Status,
    TableName,
    ToolResult,
)
from sheet_rag.evaluation.citations import CitationChecker
from sheet_rag.evaluation.scoring import (
    count_stages,
    failure_label,
    score_case,
    score_not_run,
)
from sheet_rag.sources.policy_loader import load_policies
from sheet_rag.tests.builders import csv_citation, failed_answer, make_case

EXP_003_LINE = "EXP-003,CP-001,2026-12-31,250,USD_THOUSANDS"


@pytest.fixture
def checker(pytestconfig: pytest.Config) -> CitationChecker:
    tables: dict[str, TableName] = {"data/exposures.csv": "exposures"}
    return CitationChecker(project_root=pytestconfig.rootpath, table_files=tables)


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


def test_correct_ka1_run_passes_every_answer_stage(checker: CitationChecker) -> None:
    result = score_case(
        make_case(), _ka1_correct_run(), run_format="csv", parse_ok=True, citations=checker
    )
    passed = _passed(result)
    assert all(passed.values())
    assert result.failure_label is None
    assert result.tool == "lookup_exposures"
    assert result.evidence_source_ids == ["EXP-002", "EXP-003"]


def test_every_stage_is_scored_once_in_order(checker: CitationChecker) -> None:
    result = score_case(
        make_case(),
        RunRecord(answer=failed_answer()),
        run_format="csv",
        parse_ok=False,
        citations=checker,
    )
    assert [item.stage for item in result.stages] == list(Stage)


def test_stub_run_on_ka1_fails_route_and_retrieval(checker: CitationChecker) -> None:
    result = score_case(
        make_case(),
        RunRecord(answer=failed_answer()),
        run_format="csv",
        parse_ok=False,
        citations=checker,
    )
    passed = _passed(result)
    assert not passed[Stage.PARSE]
    assert not passed[Stage.ROUTE]
    assert not passed[Stage.RETRIEVAL]
    assert not passed[Stage.COMPLETED]


def test_failed_run_completes_only_when_failure_is_expected(checker: CitationChecker) -> None:
    ka6 = make_case(
        case_id="KA-6",
        expected_status=Status.FAILED,
        expected_value=None,
        expected_sources=[],
        expected_reason=Reason.MODEL_TIMEOUT,
        expected_locations=[],
    )
    record = RunRecord(answer=failed_answer(Reason.MODEL_TIMEOUT))
    passed = _passed(score_case(ka6, record, run_format="csv", parse_ok=True, citations=checker))
    assert passed[Stage.COMPLETED]
    assert passed[Stage.STATUS]
    assert passed[Stage.REASON]


def test_routing_to_none_passes_retrieval_when_nothing_is_expected(
    checker: CitationChecker,
) -> None:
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
    passed = _passed(score_case(x4, record, run_format="csv", parse_ok=True, citations=checker))
    assert passed[Stage.ROUTE]
    assert passed[Stage.RETRIEVAL]


def test_count_stages_reports_passes_out_of_total(checker: CitationChecker) -> None:
    results = [
        score_case(
            make_case(), _ka1_correct_run(), run_format="csv", parse_ok=True, citations=checker
        ),
        score_case(
            make_case(),
            RunRecord(answer=failed_answer()),
            run_format="csv",
            parse_ok=True,
            citations=checker,
        ),
    ]
    counts = {count.stage: count.label for count in count_stages(results)}
    assert counts[Stage.ROUTE] == "1/2"
    assert counts[Stage.PARSE] == "2/2"
    assert counts[Stage.CITATION_VERIFIED] == "1/2"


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


def _citation_detail(case: Case, record: RunRecord, checker: CitationChecker) -> StageResult:
    result = score_case(case, record, run_format="csv", parse_ok=True, citations=checker)
    (stage,) = [item for item in result.stages if item.stage is Stage.CITATION_VERIFIED]
    return stage


def test_a_quote_that_is_not_the_cited_line_fails_citation_verified(
    checker: CitationChecker,
) -> None:
    run = _ka1_correct_run()
    bad = run.answer.citations[0].model_copy(update={"quote": "EXP-002 was 0"})
    answer = run.answer.model_copy(update={"citations": [bad, run.answer.citations[1]]})
    stage = _citation_detail(make_case(), run.model_copy(update={"answer": answer}), checker)
    assert not stage.passed
    assert stage.detail == "data/exposures.csv:3: quote is not the cited line"


def test_missing_and_unexpected_locations_are_named(checker: CitationChecker) -> None:
    case = make_case(expected_locations=["exposures:EXP-002", "exposures:EXP-004"])
    stage = _citation_detail(case, _ka1_correct_run(), checker)
    assert not stage.passed
    assert stage.detail == (
        "missing locations ['exposures:EXP-004']; unexpected locations ['exposures:EXP-003']"
    )


def test_no_citations_pass_only_when_no_locations_are_expected(checker: CitationChecker) -> None:
    record = RunRecord(answer=failed_answer())
    assert not _citation_detail(make_case(), record, checker).passed
    assert _citation_detail(make_case(expected_locations=[]), record, checker).passed


def test_ka5_policy_sentences_verify_against_one_merged_location(
    checker: CitationChecker, pytestconfig: pytest.Config
) -> None:
    chunks = [
        c
        for c in load_policies(pytestconfig.rootpath, "data/policies")
        if c.chunk_id.startswith("POL-001")
    ]
    answer = Answer(run_id="r", status=Status.ANSWERED, citations=[c.citation for c in chunks])
    case = make_case(
        case_id="KA-5",
        expected_value=None,
        expected_sources=["POL-001"],
        expected_tool="search_policy",
        expected_locations=["POL-001:3-4"],
    )
    stage = _citation_detail(case, RunRecord(answer=answer), checker)
    assert stage.passed, stage.detail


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
