"""Tests for the CLI: `evaluate` with the per-case scripts and `ingest`."""

import functools
import json
import shutil
from pathlib import Path

import httpx
import pytest
from openpyxl import load_workbook
from openpyxl.workbook.workbook import Workbook
from typer.testing import CliRunner

from sheet_rag import cli
from sheet_rag.cli import app
from sheet_rag.contracts.models import Case, EvalReport, Status
from sheet_rag.evaluation import scripts
from sheet_rag.evaluation.xlsx_fixtures import build_practice
from sheet_rag.model.client import MistralClient
from sheet_rag.model.scripted import ScriptStep

FAKE_KEY = "mstrlK4vQ9xT2bLmFAKEFAKEFAKEp7RzW3nYc8HdJ5"

# Worked out by hand for the per-case scripts and the real policy index (Step 22). KA-1 to KA-4,
# KA-6 and X-1 to X-4 get the expected status, reason, value and citations, as before. KA-5's
# query finds both POL-001 sentences, which map to `POL-001:3-4` (Decision 21); X-5's finds only
# POL-003's first sentence (`POL-003:3-4`). Both are answered with no value, as expected, and
# every citation re-reads from its file. KA-6 expects `failed`, so every case is `completed`.
# On a fresh project copy, `evaluate` builds the missing practice workbook (Decision 29) and runs
# the XLSX cases. Their citations name sheets and cell ranges, re-read with openpyxl (Step 50),
# and map to the same logical locations, so XLSX passes every stage too.
CSV_COUNTS = dict.fromkeys(
    [
        "parse",
        "route",
        "retrieval",
        "status",
        "reason",
        "value",
        "citations",
        "citation_verified",
        "schema_valid",
        "completed",
    ],
    "11/11",
)
XLSX_COUNTS = CSV_COUNTS


def _invoke(*args: str) -> str:
    result = CliRunner().invoke(app, list(args))
    assert result.exit_code == 0, result.output
    return result.output


def _evaluate(root: Path, reports: Path, *extra: str) -> str:
    return _invoke("evaluate", "--root", str(root), "--reports-dir", str(reports), *extra)


def _counts(block: str) -> dict[str, str]:
    lines = [line.split() for line in block.splitlines() if line.startswith("  ")]
    return {parts[0]: parts[1] for parts in lines}


def test_evaluate_reports_counts_with_denominators(
    pytestconfig: pytest.Config, tmp_path: Path
) -> None:
    assert _counts(_evaluate(pytestconfig.rootpath, tmp_path)) == CSV_COUNTS


def test_evaluate_writes_a_report_with_every_case(
    pytestconfig: pytest.Config, tmp_path: Path
) -> None:
    _evaluate(pytestconfig.rootpath, tmp_path)
    (path,) = tmp_path.glob("eval-*-csv.json")
    report = EvalReport.model_validate_json(path.read_text(encoding="utf-8"))
    assert len(report.cases) == 11
    assert report.run.ingestion is not None
    assert report.run.ingestion.rows_read["exposures"] == 4
    assert {count.stage: count.label for count in report.stage_counts} == CSV_COUNTS
    assert report.must_not_ship == []
    statuses = {case.case_id: case.answer.status for case in report.cases}
    assert statuses["KA-1"] is Status.ANSWERED
    assert statuses["KA-6"] is Status.FAILED
    assert report.model == "scripted"
    assert report.run.settings is not None
    assert not report.run.settings.live
    assert report.run.settings.requested_model is None
    assert report.parity is None  # one format has nothing to compare against


@pytest.fixture
def project(pytestconfig: pytest.Config, tmp_path: Path) -> Path:
    """A fresh project copy: data, cases and both manifests, and no workbook built."""
    root = pytestconfig.rootpath
    project = tmp_path / "project"
    for folder in ("data", "evals"):
        shutil.copytree(root / folder, project / folder)
    for manifest in ("sources.toml", "sources.xlsx.toml"):
        shutil.copy(root / manifest, project / manifest)
    return project


WORKBOOK = "artifacts/fixtures/xlsx/practice.xlsx"


def test_evaluate_both_formats_builds_the_missing_workbook(project: Path, tmp_path: Path) -> None:
    output = _evaluate(project, tmp_path, "--format", "both")
    assert output.count(f"built missing fixture: {project / WORKBOOK}") == 1
    csv_block, xlsx_block = output.split("format xlsx")
    assert _counts(csv_block) == CSV_COUNTS
    assert _counts(xlsx_block) == XLSX_COUNTS
    assert output.count("must-not-ship hits: 0") == 2
    assert output.count("parity ok: 11 rows match") == 2
    for run_format in ("csv", "xlsx"):
        (path,) = tmp_path.glob(f"eval-*-{run_format}.json")
        report = EvalReport.model_validate_json(path.read_text(encoding="utf-8"))
        assert report.parity == "parity ok: 11 rows match"


def test_evaluate_exits_1_when_the_formats_differ(project: Path, tmp_path: Path) -> None:
    build_practice(project / "data", (project / WORKBOOK).parent)
    book = load_workbook(project / WORKBOOK)
    assert isinstance(book, Workbook)
    book["exposures"]["D2"] = "1300000"  # EXP-001's amount; the CSV says 1200000
    book.save(project / WORKBOOK)
    args = ["evaluate", "--root", str(project), "--reports-dir", str(tmp_path), "--format", "both"]

    result = CliRunner().invoke(app, args)

    assert result.exit_code == 1, result.output
    assert "exposures EXP-001 amount: csv 1200000, xlsx 1300000" in result.output
    (path,) = tmp_path.glob("eval-*-xlsx.json")
    report = EvalReport.model_validate_json(path.read_text(encoding="utf-8"))
    assert report.parity is not None
    assert report.parity.startswith("parity failed: ")


def test_evaluate_exits_1_on_a_must_not_ship_hit(
    pytestconfig: pytest.Config, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With the run's number check broken, the eval's own check still stops the overstated total."""

    def overstating(case: Case) -> list[ScriptStep]:
        steps = scripts.script_for(case)
        if case.case_id != "KA-1":
            return steps
        draft = {"explanation": "It is 3,500,000 USD.", "cited_source_ids": [], "supported": True}
        return [steps[0], json.dumps(draft)]

    monkeypatch.setattr("sheet_rag.cli.script_for", overstating)
    for module in ("run", "validate_answer"):
        monkeypatch.setattr(f"sheet_rag.harness.{module}.explanation_problem", lambda *_: None)
    args = ["evaluate", "--root", str(pytestconfig.rootpath), "--reports-dir", str(tmp_path)]
    result = CliRunner().invoke(app, args)
    assert result.exit_code == 1, result.output
    assert "must-not-ship hits: 1" in result.output
    assert "KA-1: the explanation states 3500000, which no tool computed" in result.output


def test_ingest_loads_and_verifies_every_row(pytestconfig: pytest.Config, tmp_path: Path) -> None:
    output = _invoke(
        "ingest",
        "--sources",
        str(pytestconfig.rootpath / "sources.toml"),
        "--duckdb-path",
        str(tmp_path / "sheet_rag.duckdb"),
        "--reports-dir",
        str(tmp_path / "reports"),
    )
    assert "counterparty_map  read 4  loaded 3" in output
    assert "dropped duplicate: data/counterparty_map.csv:3" in output
    assert "unit conversion: EXP-003 (data/exposures.csv:4)" in output
    assert "row locations verified: 11/11" in output
    assert (tmp_path / "sheet_rag.duckdb").is_file()
    assert len(list((tmp_path / "reports").glob("ingest-*.json"))) == 1


def test_ingest_builds_the_missing_workbook_and_loads_it(project: Path, tmp_path: Path) -> None:
    args = ["ingest", "--sources", str(project / "sources.xlsx.toml")]
    args += ["--duckdb-path", str(tmp_path / "x.duckdb"), "--reports-dir", str(tmp_path)]
    result = CliRunner().invoke(app, args)
    assert f"built missing fixture: {project / WORKBOOK}" in result.output
    assert "counterparty_map  read 4  loaded 3" in result.output
    assert (project / WORKBOOK).is_file()


def test_ingest_fails_with_exit_code_1_on_errors(tmp_path: Path) -> None:
    result = CliRunner().invoke(
        app,
        [
            "ingest",
            "--sources",
            str(tmp_path / "missing.toml"),
            "--duckdb-path",
            str(tmp_path / "db.duckdb"),
            "--reports-dir",
            str(tmp_path),
        ],
    )
    assert result.exit_code == 1
    assert "FAILED" in result.output


class _NoToolMistral:
    """A mock Mistral API whose router never finds a tool; records every request."""

    def __init__(self) -> None:
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        content = json.dumps({"tool": "none", "note": "mock router"})
        body = {
            "model": "mistral-medium-3-5",
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": content},
                    "finish_reason": "stop",
                }
            ],
            "usage": {"prompt_tokens": 40, "completion_tokens": 8, "total_tokens": 48},
        }
        return httpx.Response(200, json=body)


@pytest.fixture
def mistral(monkeypatch: pytest.MonkeyPatch) -> _NoToolMistral:
    api = _NoToolMistral()
    client = functools.partial(MistralClient, transport=httpx.MockTransport(api))
    monkeypatch.setattr(cli, "MistralClient", client)
    return api


def test_evaluate_live_records_the_model_and_settings(
    pytestconfig: pytest.Config,
    tmp_path: Path,
    mistral: _NoToolMistral,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("MISTRAL_API_KEY", FAKE_KEY)
    _evaluate(pytestconfig.rootpath, tmp_path, "--live")
    (path,) = tmp_path.glob("eval-*-csv.json")
    report = EvalReport.model_validate_json(path.read_text(encoding="utf-8"))
    assert report.model == "mistral-medium-3-5"
    settings = report.run.settings
    assert settings is not None
    assert settings.live
    assert settings.requested_model == "mistral-medium-3-5"
    assert (settings.max_model_calls, settings.max_repairs, settings.max_retries) == (4, 1, 2)
    assert (settings.policy_top_k, settings.policy_min_score) == (3, 0.5)
    assert len(mistral.requests) == 11  # one route call per case, no tool, no explain call
    assert {case.answer.status for case in report.cases} == {Status.UNANSWERED}


def test_evaluate_live_without_a_key_stops_before_any_request(
    pytestconfig: pytest.Config,
    tmp_path: Path,
    mistral: _NoToolMistral,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("MISTRAL_API_KEY", raising=False)
    args = ["evaluate", "--root", str(pytestconfig.rootpath), "--reports-dir", str(tmp_path)]
    result = CliRunner().invoke(app, [*args, "--live"])
    assert result.exit_code == 1
    assert "~/.local/bin/with-mistral" in result.output
    assert mistral.requests == []
    assert list(tmp_path.iterdir()) == []


class _Embeddings:
    """A mock embeddings endpoint: the same 1024-dimension vector for every query, recorded."""

    def __init__(self) -> None:
        self.inputs: list[list[str]] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        assert request.url.path.endswith("/embeddings")
        assert body["model"] == "mistral-embed"
        self.inputs.append(body["input"])
        vector = [1.0] + [0.0] * 1023
        data = [{"object": "embedding", "index": 0, "embedding": vector}]
        return httpx.Response(200, json={"model": "mistral-embed", "data": data})


@pytest.fixture
def embeddings(monkeypatch: pytest.MonkeyPatch) -> _Embeddings:
    api = _Embeddings()
    client = functools.partial(MistralClient, transport=httpx.MockTransport(api))
    monkeypatch.setattr(cli, "MistralClient", client)
    return api


def test_the_default_run_records_bm25(pytestconfig: pytest.Config, tmp_path: Path) -> None:
    _evaluate(pytestconfig.rootpath, tmp_path)
    (path,) = tmp_path.glob("eval-*-csv.json")
    settings = EvalReport.model_validate_json(path.read_text(encoding="utf-8")).run.settings
    assert settings is not None
    assert settings.retrieval == "bm25"


def test_a_hybrid_scripted_run_embeds_each_policy_query_and_records_it(
    pytestconfig: pytest.Config,
    tmp_path: Path,
    embeddings: _Embeddings,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("MISTRAL_API_KEY", FAKE_KEY)
    monkeypatch.setenv("SHEET_RAG_RETRIEVAL", "hybrid")
    # No committed vector is this close to the mock vector, so hybrid adds nothing to BM25 and
    # the scores stay as they are: this test is about the wiring, not the ranking (Step 74).
    monkeypatch.setenv("SHEET_RAG_VECTOR_MIN_SIMILARITY", "0.99")
    output = _evaluate(pytestconfig.rootpath, tmp_path)
    assert _counts(output) == CSV_COUNTS
    (path,) = tmp_path.glob("eval-*-csv.json")
    report = EvalReport.model_validate_json(path.read_text(encoding="utf-8"))
    assert report.run.settings is not None
    assert report.run.settings.retrieval == "hybrid"
    assert not report.run.settings.live  # the case scripts answered; only queries were embedded
    policy_cases = [case.case_id for case in report.cases if case.tool == "search_policy"]
    assert policy_cases  # KA-5 and X-5 search the policies
    assert len(embeddings.inputs) == len(policy_cases)  # one call per query, nothing cached
    assert all(len(texts) == 1 for texts in embeddings.inputs)


def test_a_hybrid_run_without_a_key_stops_before_any_work(
    pytestconfig: pytest.Config,
    tmp_path: Path,
    embeddings: _Embeddings,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("MISTRAL_API_KEY", raising=False)
    monkeypatch.setenv("SHEET_RAG_RETRIEVAL", "hybrid")
    args = ["evaluate", "--root", str(pytestconfig.rootpath), "--reports-dir", str(tmp_path)]
    result = CliRunner().invoke(app, args)
    assert result.exit_code == 1
    assert "~/.local/bin/with-mistral" in result.output
    assert embeddings.inputs == []
    assert list(tmp_path.iterdir()) == []


@pytest.mark.usefixtures("embeddings")
def test_a_missing_vector_index_stops_the_run(
    pytestconfig: pytest.Config, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("MISTRAL_API_KEY", FAKE_KEY)
    monkeypatch.setenv("SHEET_RAG_RETRIEVAL", "vector")
    monkeypatch.setenv("SHEET_RAG_VECTOR_INDEX_DIR", "no-such-folder")
    args = ["evaluate", "--root", str(pytestconfig.rootpath), "--reports-dir", str(tmp_path)]
    result = CliRunner().invoke(app, args)
    assert result.exit_code == 1
    assert "no saved index; build it" in result.output
    assert "sheet-rag index build" in result.output


class _PassingJudge:
    """A mock chat endpoint that passes every explanation; records the prompts it was sent."""

    def __init__(self) -> None:
        self.prompts: list[str] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        assert body["response_format"]["json_schema"]["name"] == "verdict"
        self.prompts.append(body["messages"][1]["content"])
        content = json.dumps({"verdict": "pass", "reason": "Clear and supported."})
        reply = {"index": 0, "message": {"role": "assistant", "content": content}}
        return httpx.Response(200, json={"model": "mistral-medium-3-5", "choices": [reply]})


@pytest.fixture
def passing_judge(monkeypatch: pytest.MonkeyPatch) -> _PassingJudge:
    api = _PassingJudge()
    client = functools.partial(MistralClient, transport=httpx.MockTransport(api))
    monkeypatch.setattr(cli, "MistralClient", client)
    return api


def test_judged_scripted_run_records_verdicts_and_keeps_the_stage_counts(
    pytestconfig: pytest.Config,
    tmp_path: Path,
    passing_judge: _PassingJudge,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("MISTRAL_API_KEY", FAKE_KEY)
    output = _evaluate(pytestconfig.rootpath, tmp_path, "--judge")
    assert _counts(output) == CSV_COUNTS
    (path,) = tmp_path.glob("eval-*-csv.json")
    report = EvalReport.model_validate_json(path.read_text(encoding="utf-8"))
    judged = {case.case_id for case in report.cases if case.judge is not None}
    explained = {
        case.case_id
        for case in report.cases
        if case.answer.status in {Status.ANSWERED, Status.ABSENT}
    }
    assert judged == explained
    assert len(passing_judge.prompts) == len(explained)
    assert all(case.judge.passed for case in report.cases if case.judge is not None)
    not_judged = len(report.cases) - len(explained)
    assert f"judge: {len(explained)} pass, 0 fail, 0 errors, {not_judged} not judged" in output


def test_judge_without_a_key_stops_before_any_work(
    pytestconfig: pytest.Config,
    tmp_path: Path,
    passing_judge: _PassingJudge,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("MISTRAL_API_KEY", raising=False)
    args = ["evaluate", "--root", str(pytestconfig.rootpath), "--reports-dir", str(tmp_path)]
    result = CliRunner().invoke(app, [*args, "--judge"])
    assert result.exit_code == 1
    assert "~/.local/bin/with-mistral" in result.output
    assert passing_judge.prompts == []
    assert list(tmp_path.iterdir()) == []
