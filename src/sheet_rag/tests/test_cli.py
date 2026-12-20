"""Tests for the CLI: `evaluate` with the per-case scripts, `ingest` and `inspect`."""

from pathlib import Path

import pytest
from typer.testing import CliRunner

from sheet_rag.cli import app
from sheet_rag.contracts.models import EvalReport, Status

# Worked out by hand for the per-case scripts (Step 12). KA-1 to KA-4, KA-6 and X-1 to X-4 get
# the expected status, reason, value and citations. KA-5 and X-5 route to `search_policy`, whose
# lesson 3 stub finds no passage, so they fail retrieval, status, reason and citations; their
# value (none expected) still matches. `citation_verified` re-reads every citation (Step 14): the
# 9 cases other than KA-5 and X-5 cite exactly their expected locations, or cite nothing and
# expect nothing. KA-6 expects `failed`, so every case is `completed`. There is no XLSX manifest
# until lesson 6, so XLSX cases are not run and fail every stage (Decision 18).
CSV_COUNTS = {
    "parse": "11/11",
    "route": "11/11",
    "retrieval": "9/11",
    "status": "9/11",
    "reason": "9/11",
    "value": "11/11",
    "citations": "9/11",
    "citation_verified": "9/11",
    "schema_valid": "11/11",
    "completed": "11/11",
}
XLSX_NOT_RUN_COUNTS = dict.fromkeys(CSV_COUNTS, "0/11")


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
    statuses = {case.case_id: case.answer.status for case in report.cases}
    assert statuses["KA-1"] is Status.ANSWERED
    assert statuses["KA-6"] is Status.FAILED


def test_evaluate_both_formats(pytestconfig: pytest.Config, tmp_path: Path) -> None:
    output = _evaluate(pytestconfig.rootpath, tmp_path, "--format", "both")
    csv_block, xlsx_block = output.split("format xlsx")
    assert _counts(csv_block) == CSV_COUNTS
    assert _counts(xlsx_block) == XLSX_NOT_RUN_COUNTS
    assert len(list(tmp_path.glob("eval-*-xlsx.json"))) == 1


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


def test_inspect_shows_lines_and_values(pytestconfig: pytest.Config) -> None:
    output = _invoke("inspect", str(pytestconfig.rootpath / "data/exposures.csv"))
    assert "line 1 (header): row_id, cp_id, as_of, amount, unit" in output
    assert "line 4: row_id=EXP-003 | cp_id=CP-001 | as_of=2026-12-31 | amount=250" in output


def test_inspect_rejects_sheet_for_csv(pytestconfig: pytest.Config) -> None:
    path = str(pytestconfig.rootpath / "data/exposures.csv")
    result = CliRunner().invoke(app, ["inspect", path, "--sheet", "x"])
    assert result.exit_code == 1
