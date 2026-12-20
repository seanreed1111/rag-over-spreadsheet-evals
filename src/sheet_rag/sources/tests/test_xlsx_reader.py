"""Tests for the Docling reader, on practice.xlsx and small workbooks built with openpyxl."""

from pathlib import Path

import pytest
from openpyxl import Workbook

from sheet_rag.evaluation.xlsx_fixtures import PRACTICE_TABLES, build_practice, read_records
from sheet_rag.sources.errors import SourceError
from sheet_rag.sources.xlsx_reader import SheetCell, SheetTable, read_workbook


@pytest.fixture(scope="module")
def data_dir(pytestconfig: pytest.Config) -> Path:
    return pytestconfig.rootpath / "data"


@pytest.fixture(scope="module")
def practice(data_dir: Path, tmp_path_factory: pytest.TempPathFactory) -> list[SheetTable]:
    path = build_practice(data_dir, tmp_path_factory.mktemp("xlsx"))
    return read_workbook(path, "practice.xlsx")


def _rows(table: SheetTable) -> list[list[str]]:
    rows = [[""] * table.num_cols for _ in range(table.num_rows)]
    for cell in table.cells:
        rows[cell.row][cell.column] = cell.text
    return rows


def _save(workbook: Workbook, path: Path) -> Path:
    workbook.save(path)
    return path


def test_practice_gives_one_table_per_named_sheet(practice: list[SheetTable]) -> None:
    assert [table.sheet for table in practice] == list(PRACTICE_TABLES)
    assert all((table.top, table.left) == (0, 0) for table in practice)


@pytest.mark.parametrize("index", range(len(PRACTICE_TABLES)))
def test_practice_cells_match_the_csv(
    practice: list[SheetTable], data_dir: Path, index: int
) -> None:
    table = practice[index]
    assert _rows(table) == read_records(data_dir / f"{table.sheet}.csv")


def test_only_the_first_row_is_flagged_as_header(practice: list[SheetTable]) -> None:
    exposures = practice[0]
    assert {cell.row for cell in exposures.cells if cell.header} == {0}


def test_exp_002_sits_on_worksheet_row_3(practice: list[SheetTable]) -> None:
    exposures = practice[0]
    row = [cell for cell in exposures.cells if cell.row == 2]  # header, EXP-001, EXP-002
    assert row[0].text == "EXP-002"
    positions = [exposures.worksheet_position(cell) for cell in row]
    assert positions == [(3, column) for column in range(1, 6)]  # A3:E3


def test_a_table_away_from_a1_keeps_its_place(tmp_path: Path) -> None:
    workbook = Workbook()
    sheet = workbook.active
    assert sheet is not None
    sheet.title = "s"
    sheet["C5"], sheet["D5"], sheet["C6"], sheet["D6"] = "h1", "h2", "v1", "v2"
    (table,) = read_workbook(_save(workbook, tmp_path / "offset.xlsx"), "offset.xlsx")
    assert (table.top, table.left) == (4, 2)
    first = table.cells[0]
    assert first.text == "h1"
    assert table.worksheet_position(first) == (5, 3)  # C5


def test_a_merged_data_cell_appears_once_with_its_span(tmp_path: Path) -> None:
    workbook = Workbook()
    sheet = workbook.active
    assert sheet is not None
    for record in [["h1", "h2", "h3"], ["a", None, "c"]]:
        sheet.append(record)
    sheet.merge_cells("A2:B2")
    (table,) = read_workbook(_save(workbook, tmp_path / "merged.xlsx"), "merged.xlsx")
    data = [cell for cell in table.cells if cell.row == 1]
    assert data == [
        SheetCell(row=1, column=0, text="a", header=False, row_span=1, col_span=2),
        SheetCell(row=1, column=2, text="c", header=False, row_span=1, col_span=1),
    ]


def test_a_file_that_is_not_a_workbook_fails_with_its_name(tmp_path: Path) -> None:
    path = tmp_path / "bad.xlsx"
    path.write_text("not a workbook")
    with pytest.raises(SourceError, match=r"^data/bad\.xlsx: Docling could not read"):
        read_workbook(path, "data/bad.xlsx")


def test_a_missing_file_fails_with_its_name(tmp_path: Path) -> None:
    with pytest.raises(SourceError, match=r"^data/missing\.xlsx: .*FileNotFoundError"):
        read_workbook(tmp_path / "missing.xlsx", "data/missing.xlsx")
