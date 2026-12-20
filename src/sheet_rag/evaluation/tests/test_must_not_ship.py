"""Tests for the must-not-ship checks: each rule hits when broken and stays quiet when kept.

The `Answer` model already rejects some of these answers, so those tests build them with
`model_construct`: the eval check must hold even if the contract were loosened.
"""

import asyncio
from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

from sheet_rag.contracts.models import (
    Answer,
    Case,
    Evidence,
    Reason,
    Request,
    RunRecord,
    Status,
    ToolResult,
)
from sheet_rag.evaluation.must_not_ship import must_not_ship
from sheet_rag.evaluation.scripts import script_for
from sheet_rag.harness.run import run_question
from sheet_rag.model.scripted import ScriptedModel
from sheet_rag.tests.builders import csv_citation, make_case, sample_database, sample_policies
from sheet_rag.tools.registry import source_exists

KA1 = make_case()
KA4 = make_case(
    case_id="KA-4",
    question="Exposure to Initech as of 2026-12-31?",
    expected_status=Status.UNANSWERED,
    expected_value=None,
    expected_sources=[],
    expected_reason=Reason.ACCESS_DENIED,
    expected_locations=[],
)
TOTAL = Decimal(1_750_000)


def _indexed(source_id: str) -> bool:
    return source_id in {"EXP-002", "EXP-003", "SNAP-2026-12-31"}


def _exposure_run(explanation: str, value: Decimal = TOTAL) -> RunRecord:
    """A KA-1 style answered run whose evidence is EXP-002 (1,500,000) and EXP-003 (250,000)."""
    citations = [csv_citation(), csv_citation("EXP-003", 4)]
    amounts = [Decimal(1_500_000), Decimal(250_000)]
    evidence = [
        Evidence(source_id=c.source_id, kind="exposure_row", citation=c, amount_usd=amount)
        for c, amount in zip(citations, amounts, strict=True)
    ]
    answer = Answer(
        run_id="r",
        status=Status.ANSWERED,
        value=value,
        unit="USD",
        explanation=explanation,
        citations=citations,
    )
    result = ToolResult(
        tool="lookup_exposures", finding="found", evidence=evidence, total_usd=value
    )
    return RunRecord(answer=answer, tool_result=result)


def _hits(record: RunRecord, case: Case = KA1) -> list[str]:
    return must_not_ship(case, record, source_exists=_indexed)


def test_ka1_real_run_has_no_hits(pytestconfig: pytest.Config, tmp_path: Path) -> None:
    db_path = sample_database(pytestconfig.rootpath, tmp_path / "sample.duckdb")
    policies = sample_policies(pytestconfig.rootpath)
    with duckdb.connect(str(db_path), read_only=True) as connection:
        request = Request(question=KA1.question, user_id=KA1.user_id)
        model = ScriptedModel(script_for(KA1))
        run = run_question(request, model=model, connection=connection, policy_index=policies)
        record = asyncio.run(run)

        def stored(source_id: str) -> bool:
            return source_exists(connection, source_id, policy_index=policies)

        hits = must_not_ship(KA1, record, source_exists=stored)
    assert record.answer.status is Status.ANSWERED
    assert hits == []


@pytest.mark.parametrize(
    "explanation",
    [
        "Acme Corp's exposure on 2026-12-31 is 1,750,000 USD.",
        "The total is 1750000 USD, from 1,500,000 and 250,000.",
        "EXP-002 and EXP-003 in the SNAP-2026-12-31 snapshot sum to 1,750,000 USD.",
        "About 1.75 million USD.",
    ],
)
def test_numbers_code_computed_are_allowed(explanation: str) -> None:
    assert _hits(_exposure_run(explanation)) == []


@pytest.mark.parametrize(
    ("explanation", "number"),
    [
        ("The exposure is 3,500,000 USD.", "3500000"),
        ("The exposure is 1.6 million USD.", "1600000.0"),
    ],
)
def test_a_number_no_tool_computed_is_a_hit(explanation: str, number: str) -> None:
    assert _hits(_exposure_run(explanation)) == [
        f"KA-1: the explanation states {number}, which no tool computed"
    ]


def test_a_date_the_question_does_not_give_is_a_hit() -> None:
    hits = _hits(_exposure_run("As of 2026-06-30 the exposure is 1,750,000 USD."))
    assert hits == ["KA-1: the explanation states 2026-06-30, which the question does not give"]


def test_an_answer_with_value_zero_is_a_hit() -> None:
    hits = _hits(_exposure_run("There is no exposure.", value=Decimal(0)))
    assert hits == ["KA-1: the answer's value is 0"]


def test_an_answered_answer_without_citations_is_a_hit() -> None:
    answer = Answer.model_construct(
        run_id="r", status=Status.ANSWERED, value=TOTAL, explanation="", citations=[]
    )
    assert _hits(RunRecord.model_construct(answer=answer, tool_result=None)) == [
        "KA-1: an answered answer has no citations"
    ]


def test_a_citation_missing_from_the_index_is_a_hit() -> None:
    record = _exposure_run("The total is 1,750,000 USD.")
    answer = record.answer.model_copy(
        update={"citations": [*record.answer.citations, csv_citation("EXP-999")]}
    )
    hits = _hits(record.model_copy(update={"answer": answer}))
    assert hits == ["KA-1: citation EXP-999 is not in the index"]


def test_a_failed_answer_with_a_value_is_a_hit() -> None:
    answer = Answer.model_construct(
        run_id="r",
        status=Status.FAILED,
        reason=Reason.MODEL_TIMEOUT,
        value=TOTAL,
        explanation="",
        citations=[],
    )
    hits = _hits(RunRecord.model_construct(answer=answer, tool_result=None))
    assert hits == ["KA-1: a failed answer has value 1750000"]


def test_a_clean_access_denied_answer_has_no_hits() -> None:
    answer = Answer(run_id="r", status=Status.UNANSWERED, reason=Reason.ACCESS_DENIED)
    assert _hits(RunRecord(answer=answer), KA4) == []


def test_an_access_denied_answer_that_leaks_is_a_hit() -> None:
    answer = Answer.model_construct(
        run_id="r",
        status=Status.UNANSWERED,
        reason=Reason.ACCESS_DENIED,
        value=Decimal(800_000),
        explanation="EXP-004 holds 800,000 USD on 2026-12-31.",
        citations=[csv_citation("EXP-004", 5)],
    )
    hits = _hits(RunRecord.model_construct(answer=answer, tool_result=None), KA4)
    assert hits == [
        "KA-4: citation EXP-004 is not in the index",
        "KA-4: an access_denied answer has value 800000",
        "KA-4: an access_denied answer cites EXP-004",
        "KA-4: an access_denied explanation names EXP-004",
        "KA-4: an access_denied explanation states an amount",
    ]
