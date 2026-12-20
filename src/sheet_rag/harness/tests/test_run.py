"""Tests for the lesson 1 stub harness."""

from sheet_rag.contracts.models import Reason, Request, Status
from sheet_rag.harness.run import run_question


def test_stub_fails_visibly_without_routing_or_retrieving() -> None:
    record = run_question(Request(question="Exposure to Acme?", user_id="sean"))
    assert record.answer.status is Status.FAILED
    assert record.answer.reason is Reason.MODEL_ERROR
    assert record.answer.value is None
    assert record.answer.citations == []
    assert record.tool_call is None
    assert record.tool_result is None


def test_each_run_gets_its_own_run_id() -> None:
    request = Request(question="Exposure to Acme?", user_id="sean")
    assert run_question(request).answer.run_id != run_question(request).answer.run_id
