"""Tests for format parity between the CSV and XLSX manifests."""

import shutil
from pathlib import Path

import pytest
from openpyxl import load_workbook
from openpyxl.workbook.workbook import Workbook

from sheet_rag.evaluation.parity import (
    ParityDifference,
    ParityResult,
    check_parity,
    format_parity,
)
from sheet_rag.evaluation.xlsx_fixtures import build_practice
from sheet_rag.ingest.pipeline import ingest

WORKBOOK = "artifacts/fixtures/xlsx/practice.xlsx"


@pytest.fixture
def project(pytestconfig: pytest.Config, tmp_path: Path) -> Path:
    """A project copy with both manifests and the practice workbook built."""
    root = pytestconfig.rootpath
    shutil.copytree(root / "data", tmp_path / "data")
    for manifest in ("sources.toml", "sources.xlsx.toml"):
        shutil.copy(root / manifest, tmp_path / manifest)
    build_practice(tmp_path / "data", tmp_path / "artifacts/fixtures/xlsx")
    return tmp_path


def _parity(project: Path) -> ParityResult:
    return check_parity(project / "sources.toml", project / "sources.xlsx.toml")


def _open(path: Path) -> Workbook:
    book = load_workbook(path)
    assert isinstance(book, Workbook)
    return book


def test_the_practice_workbook_is_at_parity_with_the_csvs(project: Path) -> None:
    result = _parity(project)
    assert result.ok, result.summary
    assert result.rows_compared == 11
    assert result.summary == "parity ok: 11 rows match"


def test_a_changed_amount_and_a_missing_row_are_both_named(project: Path) -> None:
    path = project / WORKBOOK
    book = _open(path)
    sheet = book["exposures"]
    sheet["D3"] = "1600000"  # EXP-002's amount
    sheet.delete_rows(5)  # EXP-004
    book.save(path)

    result = _parity(project)

    assert not result.ok
    assert (
        ParityDifference(
            table="exposures", key="EXP-002", column="amount", csv="1500000", xlsx="1600000"
        )
        in result.differences
    )
    assert (
        ParityDifference(
            table="exposures", key="EXP-004", column="*", csv="present", xlsx="(missing)"
        )
        in result.differences
    )
    assert result.summary.startswith("parity failed: ")
    assert "exposures EXP-002 amount: csv 1500000, xlsx 1600000" in result.summary
    assert "exposures EXP-004 *: csv present, xlsx (missing)" in result.summary


def test_a_format_that_does_not_ingest_stops_the_comparison(project: Path) -> None:
    (project / WORKBOOK).write_text("not a workbook", encoding="utf-8")

    result = _parity(project)

    assert not result.ok
    assert result.rows_compared == 0
    assert result.errors
    assert all(error.startswith("sources.xlsx.toml: ") for error in result.errors)
    assert result.summary.startswith("parity not checked: sources.xlsx.toml: ")


def test_the_summary_shows_three_differences_and_counts_the_rest() -> None:
    differences = [
        ParityDifference(table="user_desks", key=f"u{n}", column="desk", csv="a", xlsx="b")
        for n in range(5)
    ]
    result = ParityResult(rows_compared=5, differences=differences, errors=[])
    assert result.summary.count("user_desks u") == 3
    assert result.summary.endswith("; and 2 more")


def test_format_parity_names_a_format_that_did_not_ingest(project: Path) -> None:
    tables = ingest(project / "sources.toml").tables
    assert tables is not None
    assert format_parity(tables, tables).ok
    missing = format_parity(tables, None)
    assert missing.errors == ["xlsx did not ingest"]
    assert missing.summary == "parity not checked: xlsx did not ingest"
