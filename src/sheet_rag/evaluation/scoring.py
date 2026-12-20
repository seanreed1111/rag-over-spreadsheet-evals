"""Score each case on every stage, and label wrong values (architecture §15.2, §15.6).

A stage the run never reached fails: a run with no routing decision fails `route`, and one that
neither ran a tool nor routed to `none` fails `retrieval`. The other stages compare the final
answer with the case, so an empty expectation can be met by an empty answer. `citation_verified`
re-reads every citation with the independent checker and compares their logical locations with
the case's `expected_locations`.
"""

from collections.abc import Callable, Sequence
from decimal import Decimal
from typing import Final

from sheet_rag.contracts.models import (
    Answer,
    Case,
    CaseResult,
    Reason,
    RunRecord,
    SourceFormat,
    Stage,
    StageCount,
    StageResult,
    Status,
)
from sheet_rag.evaluation.citations import CitationChecker

# KA-1's common wrong totals and their causes (§2).
WRONG_TOTAL_LABELS: Final[dict[Decimal, str]] = {
    Decimal(3_500_000): "join_doubled",
    Decimal(1_500_250): "units_ignored",
    Decimal(3_000_500): "join_doubled+units_ignored",
    Decimal(2_950_000): "date_filter_missing",
}
UNLABELED: Final = "unlabeled"


def score_case(
    case: Case,
    record: RunRecord,
    *,
    run_format: SourceFormat,
    parse_ok: bool,
    citations: CitationChecker,
) -> CaseResult:
    """Score one run against its case on every stage, in stage order."""
    answer = record.answer
    evidence = record.tool_result.evidence if record.tool_result else []
    return CaseResult(
        case_id=case.case_id,
        format=run_format,
        answer=answer,
        tool=record.tool_call.tool if record.tool_call else None,
        evidence_source_ids=[item.source_id for item in evidence],
        stages=_stages(case, record, parse_ok=parse_ok, citations=citations),
        failure_label=failure_label(case, record),
        model_calls=record.model_calls,
        latency_ms=record.latency_ms,
    )


def score_not_run(case: Case, *, run_format: SourceFormat, detail: str) -> CaseResult:
    """Score a case that was never run because its format did not ingest (Decision 18).

    Every stage fails, including those an empty answer would otherwise meet, so a format with
    nothing loaded cannot score.
    """
    answer = Answer(
        run_id="not-run", status=Status.FAILED, reason=Reason.INGESTION_FAILED, explanation=detail
    )
    not_reached = f"not reached: {detail}"
    return CaseResult(
        case_id=case.case_id,
        format=run_format,
        answer=answer,
        tool=None,
        evidence_source_ids=[],
        stages=[StageResult(stage=stage, passed=False, detail=not_reached) for stage in Stage],
        failure_label=None if case.expected_value is None else UNLABELED,
        model_calls=0,
        latency_ms=0.0,
    )


def count_stages(results: Sequence[CaseResult]) -> list[StageCount]:
    """Passes out of total for every stage, in stage order."""
    counts: list[StageCount] = []
    for stage in Stage:
        outcomes = [
            item.passed for result in results for item in result.stages if item.stage is stage
        ]
        counts.append(StageCount(stage=stage, passed=sum(outcomes), total=len(outcomes)))
    return counts


def failure_label(case: Case, record: RunRecord) -> str | None:
    """Name the likely cause of a wrong value, or None when the value is right."""
    value = record.answer.value
    if value == case.expected_value:
        return None
    if value is None:
        return UNLABELED
    return WRONG_TOTAL_LABELS.get(value, UNLABELED)


def _stages(
    case: Case, record: RunRecord, *, parse_ok: bool, citations: CitationChecker
) -> list[StageResult]:
    results = [
        _parse(parse_ok=parse_ok),
        *(check(case, record) for check in _CHECKS),
        _citation_verified(case, record, citations),
    ]
    by_stage = {result.stage: result for result in results}
    return [by_stage[stage] for stage in Stage]


def _parse(*, parse_ok: bool) -> StageResult:
    detail = "" if parse_ok else "no clean ingestion run for this format"
    return StageResult(stage=Stage.PARSE, passed=parse_ok, detail=detail)


def _route(case: Case, record: RunRecord) -> StageResult:
    if record.tool_call is None:
        return StageResult(stage=Stage.ROUTE, passed=False, detail="no routing decision")
    chosen = record.tool_call.tool
    return StageResult(
        stage=Stage.ROUTE,
        passed=chosen == case.expected_tool,
        detail=f"chose {chosen}, expected {case.expected_tool}",
    )


def _retrieval(case: Case, record: RunRecord) -> StageResult:
    if record.tool_result is None:
        routed_none = record.tool_call is not None and record.tool_call.tool == "none"
        passed = routed_none and not case.expected_sources
        return StageResult(stage=Stage.RETRIEVAL, passed=passed, detail="no tool ran")
    found = {item.source_id for item in record.tool_result.evidence}
    missing = sorted(set(case.expected_sources) - found)
    detail = f"missing {missing}" if missing else ""
    return StageResult(stage=Stage.RETRIEVAL, passed=not missing, detail=detail)


def _status(case: Case, record: RunRecord) -> StageResult:
    got = record.answer.status
    return StageResult(
        stage=Stage.STATUS,
        passed=got is case.expected_status,
        detail=f"got {got}, expected {case.expected_status}",
    )


def _reason(case: Case, record: RunRecord) -> StageResult:
    got = record.answer.reason
    return StageResult(
        stage=Stage.REASON,
        passed=got == case.expected_reason,
        detail=f"got {got}, expected {case.expected_reason}",
    )


def _value(case: Case, record: RunRecord) -> StageResult:
    got = record.answer.value
    return StageResult(
        stage=Stage.VALUE,
        passed=got == case.expected_value,
        detail=f"got {got}, expected {case.expected_value}",
    )


def _citations(case: Case, record: RunRecord) -> StageResult:
    cited = {citation.source_id for citation in record.answer.citations}
    expected = set(case.expected_sources)
    return StageResult(
        stage=Stage.CITATIONS,
        passed=cited == expected,
        detail=f"cited {sorted(cited)}, expected {sorted(expected)}",
    )


def _citation_verified(case: Case, record: RunRecord, checker: CitationChecker) -> StageResult:
    reports = [checker.check(citation) for citation in record.answer.citations]
    problems = [f"{r.check.label}: {r.check.detail}" for r in reports if not r.check.passed]
    problems += [f"{r.source_id}: no logical location" for r in reports if r.logical is None]
    found = checker.logical_locations(record.answer.citations)  # policy lines merged (Decision 21)
    expected = set(case.expected_locations)
    if missing := sorted(expected - found):
        problems.append(f"missing locations {missing}")
    if extra := sorted(found - expected):
        problems.append(f"unexpected locations {extra}")
    return StageResult(
        stage=Stage.CITATION_VERIFIED, passed=not problems, detail="; ".join(problems)
    )


def _schema_valid(_case: Case, record: RunRecord) -> StageResult:
    detail = "" if record.schema_valid else "a model output failed validation after repairs"
    return StageResult(stage=Stage.SCHEMA_VALID, passed=record.schema_valid, detail=detail)


def _completed(case: Case, record: RunRecord) -> StageResult:
    failed = record.answer.status is Status.FAILED
    passed = not failed or case.expected_status is Status.FAILED
    return StageResult(stage=Stage.COMPLETED, passed=passed, detail="run failed" if failed else "")


_CHECKS: Final[tuple[Callable[[Case, RunRecord], StageResult], ...]] = (
    _route,
    _retrieval,
    _status,
    _reason,
    _value,
    _citations,
    _schema_valid,
    _completed,
)
