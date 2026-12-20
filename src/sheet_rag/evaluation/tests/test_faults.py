"""Tests for the faults injected into a live model."""

import asyncio
import json
from pathlib import Path

import duckdb
import pytest

from sheet_rag.contracts.models import Reason, Request, Status, ToolResult
from sheet_rag.evaluation.faults import with_fault
from sheet_rag.harness.run import run_question
from sheet_rag.model.base import CallKind, ModelTimeoutError
from sheet_rag.model.scripted import ScriptedModel
from sheet_rag.tests.builders import sample_database
from sheet_rag.tools.policy_search import PolicyIndex

KA_6 = Request(question="Total exposure to Acme Corp as of 2026-12-31?", user_id="sean")
ROUTE = json.dumps(
    {"tool": "lookup_exposures", "args": {"counterparty": "Acme Corp", "as_of": "2026-12-31"}}
)


def test_no_fault_returns_the_model_itself() -> None:
    model = ScriptedModel([ROUTE])
    assert with_fault(model, None, case_id="KA-1") is model


def test_the_timeout_passes_the_route_call_through() -> None:
    model = ScriptedModel([ROUTE])
    output = asyncio.run(with_fault(model, "model_timeout", case_id="KA-6").route(KA_6))
    assert output.text == ROUTE
    assert [call.kind for call in model.calls] == [CallKind.ROUTE]


def test_the_explain_call_times_out_without_calling_the_model() -> None:
    model = ScriptedModel([])
    faulty = with_fault(model, "model_timeout", case_id="KA-6")
    result = ToolResult(tool="lookup_exposures", finding="absent")
    with pytest.raises(ModelTimeoutError, match="KA-6: injected model_timeout"):
        asyncio.run(faulty.explain(KA_6, result))
    assert model.calls == ()


def test_ka_6_through_the_fault_fails_with_model_timeout(
    pytestconfig: pytest.Config, tmp_path: Path
) -> None:
    path = sample_database(pytestconfig.rootpath, tmp_path / "sample.duckdb")
    model = ScriptedModel([ROUTE])
    faulty = with_fault(model, "model_timeout", case_id="KA-6")
    with duckdb.connect(str(path), read_only=True) as connection:
        run = run_question(KA_6, model=faulty, connection=connection, policy_index=PolicyIndex([]))
        record = asyncio.run(run)
    assert record.answer.status is Status.FAILED
    assert record.answer.reason is Reason.MODEL_TIMEOUT
    assert record.answer.value is None
    assert record.tool_result is not None
    assert len(model.calls) == 1
