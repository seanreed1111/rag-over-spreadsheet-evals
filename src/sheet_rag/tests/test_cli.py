"""Tests for the `sheet-rag evaluate` command with the lesson 1 stub harness."""

from pathlib import Path

import pytest
from typer.testing import CliRunner

from sheet_rag.cli import app
from sheet_rag.contracts.models import EvalReport

# Worked out by hand for a stub that answers `failed` (reason model_error) with no value, no
# citations and no routing. An empty answer meets an empty expectation: KA-6 expects `failed`
# (status, completed); 8 cases expect no value; 5 expect no sources or locations.
STUB_COUNTS = {
    "parse": "0/11",
    "route": "0/11",
    "retrieval": "0/11",
    "status": "1/11",
    "reason": "0/11",
    "value": "8/11",
    "citations": "5/11",
    "citation_verified": "5/11",
    "schema_valid": "11/11",
    "completed": "1/11",
}


def _evaluate(root: Path, reports: Path, *extra: str) -> str:
    args = [
        "evaluate",
        "--data-dir",
        str(root / "data"),
        "--evals-dir",
        str(root / "evals"),
        "--reports-dir",
        str(reports),
        *extra,
    ]
    result = CliRunner().invoke(app, args)
    assert result.exit_code == 0, result.output
    return result.output


def test_evaluate_reports_stub_counts_with_denominators(
    pytestconfig: pytest.Config, tmp_path: Path
) -> None:
    output = _evaluate(pytestconfig.rootpath, tmp_path)
    lines = dict(line.split() for line in output.splitlines()[1:-1])
    assert lines == STUB_COUNTS


def test_evaluate_writes_a_report_with_every_case(
    pytestconfig: pytest.Config, tmp_path: Path
) -> None:
    _evaluate(pytestconfig.rootpath, tmp_path)
    (path,) = tmp_path.glob("eval-*-csv.json")
    report = EvalReport.model_validate_json(path.read_text(encoding="utf-8"))
    assert len(report.cases) == 11
    assert report.run.format == "csv"
    assert {count.stage: count.label for count in report.stage_counts} == STUB_COUNTS


def test_evaluate_both_formats_writes_two_reports(
    pytestconfig: pytest.Config, tmp_path: Path
) -> None:
    _evaluate(pytestconfig.rootpath, tmp_path, "--format", "both")
    assert len(list(tmp_path.glob("eval-*-csv.json"))) == 1
    assert len(list(tmp_path.glob("eval-*-xlsx.json"))) == 1
