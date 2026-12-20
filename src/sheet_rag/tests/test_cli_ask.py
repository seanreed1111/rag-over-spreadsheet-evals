"""Tests for `sheet-rag ask`, with the client on a mock transport: no request leaves the machine."""

import functools
import json
from collections.abc import Mapping
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path

import httpx
import pytest
from typer.testing import CliRunner, Result

from sheet_rag import cli
from sheet_rag.model.client import MistralClient
from sheet_rag.tests.builders import sample_database

FAKE_KEY = "mstrlK4vQ9xT2bLmFAKEFAKEFAKEp7RzW3nYc8HdJ5"
KA_1_QUESTION = "What was our total exposure to Acme Corp on 2026-12-31?"
ROUTE = {"tool": "lookup_exposures", "args": {"counterparty": "Acme Corp", "as_of": "2026-12-31"}}
DRAFT = {
    "explanation": "Acme Corp's exposure on 2026-12-31 is 1,750,000 USD.",
    "cited_source_ids": ["EXP-002", "EXP-003"],
    "supported": True,
}


def _reply(content: Mapping[str, object]) -> httpx.Response:
    message = {"role": "assistant", "content": json.dumps(content)}
    body = {
        "model": "mistral-medium-3-5",
        "choices": [{"index": 0, "message": message, "finish_reason": "stop"}],
        "usage": {"prompt_tokens": 50, "completion_tokens": 10, "total_tokens": 60},
    }
    return httpx.Response(200, json=body)


@dataclass
class _Mistral:
    """A mock Mistral API that plays back replies in order and records every request."""

    replies: list[httpx.Response]
    requests: list[httpx.Request] = field(default_factory=list)

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        return self.replies[len(self.requests) - 1]


@pytest.fixture
def mistral(monkeypatch: pytest.MonkeyPatch) -> _Mistral:
    api = _Mistral([_reply(ROUTE), _reply(DRAFT)])
    client = functools.partial(MistralClient, transport=httpx.MockTransport(api))
    monkeypatch.setattr(cli, "MistralClient", client)
    return api


@pytest.fixture
def project(pytestconfig: pytest.Config, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A tmp folder with the sample database and a traces folder, named by the settings."""
    sample_database(pytestconfig.rootpath, tmp_path / "sample.duckdb")
    monkeypatch.setenv("SHEET_RAG_DUCKDB_PATH", str(tmp_path / "sample.duckdb"))
    monkeypatch.setenv("SHEET_RAG_TRACES_DIR", str(tmp_path / "traces"))
    monkeypatch.setenv("SHEET_RAG_SOURCES", str(pytestconfig.rootpath / "sources.toml"))
    monkeypatch.setenv("MISTRAL_API_KEY", FAKE_KEY)
    return tmp_path


def _ask(*extra: str) -> Result:
    return CliRunner().invoke(cli.app, ["ask", KA_1_QUESTION, "--user", "sean", *extra])


@pytest.mark.usefixtures("project")
def test_ka_1_prints_the_value_and_both_citations(mistral: _Mistral) -> None:
    result = _ask()
    assert result.exit_code == 0, result.output
    answer = json.loads(result.stdout)
    assert answer["status"] == "answered"
    assert Decimal(answer["value"]) == Decimal(1_750_000)
    assert [c["source_id"] for c in answer["citations"]] == ["EXP-002", "EXP-003"]
    assert answer["model"] == "mistral-medium-3-5"
    assert len(mistral.requests) == 2
    assert mistral.requests[0].headers["authorization"] == f"Bearer {FAKE_KEY}"


def test_a_trace_line_is_written_without_the_key(project: Path, mistral: _Mistral) -> None:
    result = _ask()
    assert result.exit_code == 0, result.output
    [trace_file] = (project / "traces").glob("*.jsonl")
    [line] = trace_file.read_text(encoding="utf-8").splitlines()
    trace = json.loads(line)
    assert trace["run_id"] == json.loads(result.stdout)["run_id"]
    assert [call["total_tokens"] for call in trace["calls"]] == [60, 60]
    assert FAKE_KEY not in line
    assert list((project / "traces").glob("*.raw.json")) == []
    assert len(mistral.requests) == 2


def test_record_also_writes_the_raw_outputs(project: Path, mistral: _Mistral) -> None:
    result = _ask("--record")
    assert result.exit_code == 0, result.output
    [raw_file] = (project / "traces").glob("*.raw.json")
    outputs = json.loads(raw_file.read_text(encoding="utf-8"))
    assert [json.loads(output["raw_text"]) for output in outputs] == [ROUTE, DRAFT]
    assert len(mistral.requests) == 2


@pytest.mark.usefixtures("project")
def test_a_missing_key_stops_before_any_request(
    mistral: _Mistral, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("MISTRAL_API_KEY")
    result = _ask()
    assert result.exit_code == 1
    assert "~/.local/bin/with-mistral" in result.output
    assert mistral.requests == []


def test_a_missing_database_names_ingest(
    project: Path, mistral: _Mistral, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("SHEET_RAG_DUCKDB_PATH", str(project / "missing.duckdb"))
    result = _ask()
    assert result.exit_code == 1
    assert "run `sheet-rag ingest` first" in result.output
    assert mistral.requests == []
