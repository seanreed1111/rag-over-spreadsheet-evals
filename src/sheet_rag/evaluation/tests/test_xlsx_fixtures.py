"""Tests for the XLSX fixture builder, reading the built workbooks back with openpyxl."""

from pathlib import Path

import pytest
from openpyxl import Workbook, load_workbook

from sheet_rag.evaluation.xlsx_fixtures import (
    FIXTURES,
    PRACTICE_TABLES,
    TEXT_FORMAT,
    build_all,
    build_practice,
    read_records,
    write_text_sheet,
)


@pytest.fixture(scope="module")
def data_dir(pytestconfig: pytest.Config) -> Path:
    return pytestconfig.rootpath / "data"


@pytest.fixture(scope="module")
def practice(data_dir: Path, tmp_path_factory: pytest.TempPathFactory) -> Workbook:
    path = build_practice(data_dir, tmp_path_factory.mktemp("xlsx") / "fixtures")
    workbook = load_workbook(path)
    assert isinstance(workbook, Workbook)
    return workbook


def test_practice_has_one_visible_sheet_per_table(practice: Workbook) -> None:
    assert practice.sheetnames == list(PRACTICE_TABLES)
    assert all(sheet.sheet_state == "visible" for sheet in practice.worksheets)


@pytest.mark.parametrize("table", PRACTICE_TABLES)
def test_each_sheet_holds_its_csv_cell_for_cell_as_text(
    practice: Workbook, data_dir: Path, table: str
) -> None:
    sheet = practice[table]
    records = read_records(data_dir / f"{table}.csv")
    assert sheet.max_row == len(records)
    assert sheet.max_column == len(records[0])
    for row, record in zip(sheet.iter_rows(), records, strict=True):
        assert [cell.value for cell in row] == record
        assert all(cell.data_type == "s" for cell in row)
        assert all(cell.number_format == TEXT_FORMAT for cell in row)


def test_duplicate_counterparty_row_is_kept(practice: Workbook) -> None:
    ids = [row[0] for row in practice["counterparty_map"].iter_rows(min_row=2, values_only=True)]
    assert ids.count("CP-001") == 2


def test_numbers_and_dates_stay_text(practice: Workbook) -> None:
    sheet = practice["exposures"]
    assert sheet["D2"].value == "1200000"
    assert sheet["C2"].value == "2026-09-30"


def test_a_value_starting_with_equals_is_text_not_a_formula(tmp_path: Path) -> None:
    workbook = Workbook()
    write_text_sheet(workbook, "t", [["note"], ["=1+1"]])
    path = tmp_path / "t.xlsx"
    workbook.save(path)
    cell = load_workbook(path)["t"]["A2"]
    assert cell.value == "=1+1"
    assert cell.data_type == "s"


def test_build_all_writes_every_fixture(data_dir: Path, tmp_path: Path) -> None:
    paths = build_all(data_dir, tmp_path / "out")
    assert [path.name for path in paths] == [spec.name for spec in FIXTURES]
    assert all(path.is_file() for path in paths)
