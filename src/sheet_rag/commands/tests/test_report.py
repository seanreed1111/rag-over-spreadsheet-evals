"""Tests for `sheet-rag report`: one report summarized, two compared."""

from pathlib import Path

import pytest
from typer.testing import CliRunner

from sheet_rag.cli import app
from sheet_rag.contracts.models import EvalReport, FormatRun, RunRecord
from sheet_rag.evaluation.citations import CitationChecker
from sheet_rag.evaluation.report import build_report
from sheet_rag.evaluation.scoring import score_case
from sheet_rag.tests.builders import failed_answer, make_case


def _write(report: EvalReport, path: Path) -> Path:
    path.write_text(report.model_dump_json(), encoding="utf-8")
    return path


@pytest.fixture
def report(tmp_path: Path) -> EvalReport:
    """A one-case report, small enough to write and change by hand."""
    checker = CitationChecker(project_root=tmp_path, table_files={})
    result = score_case(
        make_case(),
        RunRecord(answer=failed_answer()),
        run_format="csv",
        parse_ok=False,
        citations=checker,
    )
    return build_report(
        FormatRun(format="csv"), [result], project_root=tmp_path, dataset_dirs=[tmp_path]
    )


def _report(*args: str, exit_code: int = 0) -> str:
    result = CliRunner().invoke(app, ["report", *args])
    assert result.exit_code == exit_code, result.output
    return result.output


def test_one_report_is_summarized(report: EvalReport, tmp_path: Path) -> None:
    path = _write(report, tmp_path / "eval-a-csv.json")
    output = _report(str(path))
    assert output.startswith(f"{path}: ")
    assert "format csv: 1 cases" in output
    assert "must-not-ship hits: 0" in output


def test_with_no_file_the_newest_report_is_summarized(report: EvalReport, tmp_path: Path) -> None:
    _write(report, tmp_path / "eval-20261219T000000000000Z-csv.json")
    newest = _write(report, tmp_path / "eval-20261220T000000000000Z-csv.json")
    output = _report("--reports-dir", str(tmp_path))
    assert output.startswith(f"{newest}: ")


def test_two_reports_are_compared(report: EvalReport, tmp_path: Path) -> None:
    old = _write(report, tmp_path / "old.json")
    new = _write(report.model_copy(update={"model": "m2"}), tmp_path / "new.json")
    output = _report(str(old), str(new))
    assert f"old: {old} (csv, None)" in output
    assert "model: None -> m2" in output
    assert _report(str(old), str(old)).endswith("no changes\n")


@pytest.mark.parametrize(
    ("setup", "message"),
    [
        ("none", "no eval reports; run `sheet-rag evaluate` first"),
        ("bad", "not an eval report"),
        ("three", "give one report to summarize or two to compare, not 3"),
    ],
)
def test_bad_input_exits_1_with_a_message(
    report: EvalReport, tmp_path: Path, setup: str, message: str
) -> None:
    good = _write(report, tmp_path / "good.json")
    bad = tmp_path / "bad.json"
    bad.write_text("{}", encoding="utf-8")
    args = {
        "none": ["--reports-dir", str(tmp_path / "empty")],
        "bad": [str(bad)],
        "three": [str(good)] * 3,
    }[setup]
    assert message in _report(*args, exit_code=1)
