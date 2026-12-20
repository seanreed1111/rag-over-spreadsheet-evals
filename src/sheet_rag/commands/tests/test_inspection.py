"""Tests for `sheet-rag inspect` on CSV files and on workbooks read by Docling."""

from pathlib import Path

import pytest
from openpyxl import Workbook
from typer.testing import CliRunner

from sheet_rag.cli import app
from sheet_rag.evaluation.xlsx_fixtures import build_practice


@pytest.fixture(scope="module")
def practice(pytestconfig: pytest.Config, tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The practice workbook, built once for these tests."""
    out = tmp_path_factory.mktemp("xlsx")
    return build_practice(pytestconfig.rootpath / "data", out)


def _inspect(*args: str, exit_code: int = 0) -> str:
    result = CliRunner().invoke(app, ["inspect", *args])
    assert result.exit_code == exit_code, result.output
    return result.output


def test_a_csv_shows_its_lines_and_values(pytestconfig: pytest.Config) -> None:
    output = _inspect(str(pytestconfig.rootpath / "data/exposures.csv"))
    assert "line 1 (header): row_id, cp_id, as_of, amount, unit" in output
    assert "line 4: row_id=EXP-003 | cp_id=CP-001 | as_of=2026-12-31 | amount=250" in output


def test_sheet_is_refused_for_a_csv(pytestconfig: pytest.Config) -> None:
    _inspect(str(pytestconfig.rootpath / "data/exposures.csv"), "--sheet", "x", exit_code=1)


def test_the_practice_workbook_lists_its_sheets_and_tables(practice: Path) -> None:
    output = _inspect(str(practice))
    assert f"{practice}: xlsx, 4 tables on 4 sheets" in output
    for sheet in ("exposures", "counterparty_map", "snapshots", "user_desks"):
        assert f"sheet {sheet}: 1 table\n" in output
    assert "  table 1: A1:E5 (5 rows x 5 columns)" in output
    assert "    header guess: row 1: row_id, cp_id, as_of, amount, unit" in output
    assert "    row 4: EXP-003 | CP-001 | 2026-12-31 | 250 | USD_THOUSANDS" in output
    assert output.rstrip().endswith("an uncached formula looks blank")


def test_sheet_narrows_the_view_to_one_sheet(practice: Path) -> None:
    output = _inspect(str(practice), "--sheet", "snapshots")
    assert f"{practice}: xlsx, 1 table on 1 sheet" in output
    assert "sheet snapshots: 1 table" in output
    assert "sheet exposures" not in output
    assert "  table 1: A1:B3 (3 rows x 2 columns)" in output


def test_an_unknown_sheet_names_the_sheets_there_are(practice: Path) -> None:
    output = _inspect(str(practice), "--sheet", "nope", exit_code=1)
    assert "no table on sheet 'nope'; sheets with tables: exposures, counterparty_map" in output


def test_offsets_and_merged_cells_are_shown(tmp_path: Path) -> None:
    """A table at B3 with a merged data cell: its ranges are worksheet ranges, not offsets."""
    book = Workbook()
    sheet = book.active
    assert sheet is not None
    sheet.title = "desks"
    rows = [["user_id", "desk"], ["sean", "credit"], ["kim", ""], ["lee", "rates"]]
    for row_index, row in enumerate(rows, start=3):
        for column, text in enumerate(row, start=2):
            sheet.cell(row=row_index, column=column, value=text)
    sheet.merge_cells("C4:C5")
    path = tmp_path / "offset.xlsx"
    book.save(path)

    output = _inspect(str(path))

    assert "  table 1: B3:C6 (4 rows x 2 columns)" in output
    assert "    header guess: row 3: user_id, desk" in output
    assert "    merged: C4:C5 = 'credit'" in output
