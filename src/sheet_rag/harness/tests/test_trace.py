"""Tests for traces and log redaction (architecture §19)."""

import asyncio
import json
import logging
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path

import duckdb
import pytest

from sheet_rag.contracts.models import Request, RunRecord, Status
from sheet_rag.harness.run import run_question
from sheet_rag.harness.trace import (
    REDACTED,
    RedactionFilter,
    Trace,
    redact,
    trace_for,
    write_raw_outputs,
    write_trace,
)
from sheet_rag.model.scripted import ScriptedModel
from sheet_rag.tests.builders import sample_database
from sheet_rag.tools.policy_search import PolicyIndex

FAKE_KEY = "mstrlK4vQ9xT2bLmFAKEFAKEFAKEp7RzW3nYc8HdJ5"
AT = datetime(2026, 12, 20, 17, 30, tzinfo=UTC)
EXPLANATION = "Acme Corp's exposure is 1,750,000 USD across the two cited rows."
KA_1 = Request(question="What is Acme Corp's total exposure as of 2026-12-31?", user_id="sean")
KA_1_SCRIPT = [
    json.dumps(
        {"tool": "lookup_exposures", "args": {"counterparty": "Acme Corp", "as_of": "2026-12-31"}}
    ),
    json.dumps(
        {"explanation": EXPLANATION, "cited_source_ids": ["EXP-002", "EXP-003"], "supported": True}
    ),
]


@pytest.fixture(scope="module")
def ka_1(pytestconfig: pytest.Config, tmp_path_factory: pytest.TempPathFactory) -> RunRecord:
    path = sample_database(pytestconfig.rootpath, tmp_path_factory.mktemp("db") / "sample.duckdb")
    with duckdb.connect(str(path), read_only=True) as connection:
        run = run_question(
            KA_1,
            model=ScriptedModel(KA_1_SCRIPT),
            connection=connection,
            policy_index=PolicyIndex([]),
        )
        return asyncio.run(run)


def test_a_ka_1_trace_has_every_listed_field(ka_1: RunRecord) -> None:
    trace = trace_for(ka_1, KA_1, at=AT)
    assert trace.run_id == ka_1.answer.run_id
    assert trace.user_id == "sean"
    assert trace.question_length == len(KA_1.question)
    assert len(trace.question_sha256) == 64
    assert trace.tool == "lookup_exposures"
    assert trace.tool_args == {"counterparty": "Acme Corp", "as_of": "2026-12-31"}
    assert (trace.finding, trace.tool_reason) == ("found", None)
    assert trace.evidence_ids == ["EXP-002", "EXP-003"]
    assert trace.sql is not None
    assert trace.sql.startswith("SELECT")
    assert trace.sql_param_names == ["as_of", "cp_id"]
    assert trace.model == "scripted"
    assert [call.kind for call in trace.calls] == ["route", "explain"]
    assert (trace.model_calls, trace.retries, trace.repairs) == (2, 0, 0)
    assert (trace.status, trace.reason) == (Status.ANSWERED, None)
    assert trace.schema_valid


def test_the_written_trace_holds_no_text(ka_1: RunRecord, tmp_path: Path) -> None:
    path = write_trace(trace_for(ka_1, KA_1, at=AT), tmp_path)
    written = path.read_text(encoding="utf-8")
    assert set(json.loads(written)) == set(Trace.model_fields)
    assert EXPLANATION not in written
    assert KA_1.question not in written
    for citation in ka_1.answer.citations:
        assert citation.quote not in written
    for raw in KA_1_SCRIPT:
        assert raw not in written


def test_each_run_appends_one_line_to_the_day_s_file(ka_1: RunRecord, tmp_path: Path) -> None:
    trace = trace_for(ka_1, KA_1, at=AT)
    first = write_trace(trace, tmp_path)
    second = write_trace(trace, tmp_path)
    assert first == second == tmp_path / "2026-12-20.jsonl"
    assert len(first.read_text(encoding="utf-8").splitlines()) == 2


def test_raw_outputs_are_written_only_when_asked(ka_1: RunRecord, tmp_path: Path) -> None:
    write_trace(trace_for(ka_1, KA_1, at=AT), tmp_path)
    assert list(tmp_path.glob("*.raw.json")) == []
    path = write_raw_outputs(ka_1, tmp_path)
    outputs = json.loads(path.read_text(encoding="utf-8"))
    assert [output["raw_text"] for output in outputs] == KA_1_SCRIPT
    assert [output["kind"] for output in outputs] == ["route", "explain"]


def test_redact_replaces_the_key_and_bearer_tokens() -> None:
    text = f"key={FAKE_KEY} header=Authorization: Bearer abc.def-123 done"
    assert redact(text, [FAKE_KEY]) == f"key={REDACTED} header=Authorization: {REDACTED} done"
    assert redact("nothing secret", [""]) == "nothing secret"


@pytest.fixture
def redacted_logger() -> Iterator[logging.Logger]:
    logger = logging.getLogger("sheet_rag.tests.redaction")
    redaction = RedactionFilter([FAKE_KEY])
    logger.addFilter(redaction)
    yield logger
    logger.removeFilter(redaction)


def test_the_log_filter_redacts_a_fake_key_and_a_bearer_header(
    redacted_logger: logging.Logger, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.INFO, logger=redacted_logger.name):
        redacted_logger.info("calling with %s and %s", FAKE_KEY, f"Bearer {FAKE_KEY}")
    [record] = caplog.records
    assert FAKE_KEY not in record.getMessage()
    assert "Bearer" not in record.getMessage()
    assert record.getMessage() == f"calling with {REDACTED} and {REDACTED}"
    assert FAKE_KEY not in caplog.text
