"""Tests for `sheet-rag fixtures build`, run through the top-level app."""

from pathlib import Path

import pytest
from openpyxl import Workbook, load_workbook
from typer.testing import CliRunner

from sheet_rag.cli import app
from sheet_rag.evaluation.xlsx_fixtures import FIXTURES, PRACTICE_TABLES


def test_build_writes_every_fixture(pytestconfig: pytest.Config, tmp_path: Path) -> None:
    out = tmp_path / "xlsx"
    data = pytestconfig.rootpath / "data"
    result = CliRunner().invoke(app, ["fixtures", "build", "--data", str(data), "--out", str(out)])
    assert result.exit_code == 0, result.output
    assert result.output.splitlines() == [f"wrote {out / spec.name}" for spec in FIXTURES]
    workbook = load_workbook(out / "practice.xlsx")
    assert isinstance(workbook, Workbook)
    assert workbook.sheetnames == list(PRACTICE_TABLES)


def test_fixtures_without_a_command_shows_help() -> None:
    result = CliRunner().invoke(app, ["fixtures"])
    assert "build" in result.output


def test_top_level_help_lists_fixtures() -> None:
    result = CliRunner().invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "fixtures" in result.output
