"""Tests for the XLSX fixture builder, reading the built workbooks back with openpyxl."""

import shutil
from datetime import datetime
from pathlib import Path

import pytest
from openpyxl import Workbook, load_workbook

from sheet_rag.evaluation.xlsx_fixtures import (
    FIXTURES,
    PRACTICE_TABLES,
    TEXT_FORMAT,
    build_all,
    build_fixture,
    build_missing,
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


@pytest.fixture(scope="module")
def typed_cells(data_dir: Path, tmp_path_factory: pytest.TempPathFactory) -> Workbook:
    (spec,) = (spec for spec in FIXTURES if spec.name == "typed_cells.xlsx")
    workbook = load_workbook(build_fixture(spec, data_dir, tmp_path_factory.mktemp("typed")))
    assert isinstance(workbook, Workbook)
    return workbook


@pytest.mark.parametrize("table", PRACTICE_TABLES)
def test_typed_cells_holds_numbers_and_dates_with_the_csv_values(
    typed_cells: Workbook, data_dir: Path, table: str
) -> None:
    records = read_records(data_dir / f"{table}.csv")
    header = records[0]
    rows = list(typed_cells[table].iter_rows())
    assert [cell.value for cell in rows[0]] == header
    for row, record in zip(rows[1:], records[1:], strict=True):
        for column, cell, text in zip(header, row, record, strict=True):
            if column == "amount":
                assert cell.data_type == "n"
                assert str(cell.value) == text
            elif column == "as_of":
                assert isinstance(cell.value, datetime)  # openpyxl reads a date back this way
                assert cell.value.date().isoformat() == text
                assert cell.is_date
            else:
                assert (cell.value, cell.data_type) == (text, "s")


def test_build_all_writes_every_fixture(data_dir: Path, tmp_path: Path) -> None:
    paths = build_all(data_dir, tmp_path / "out")
    assert [path.name for path in paths] == [spec.name for spec in FIXTURES]
    assert all(path.is_file() for path in paths)


@pytest.fixture
def project(pytestconfig: pytest.Config, tmp_path: Path) -> Path:
    """A project copy holding the data and both manifests, with no workbook built."""
    root = pytestconfig.rootpath
    shutil.copytree(root / "data", tmp_path / "data")
    for manifest in ("sources.toml", "sources.xlsx.toml"):
        shutil.copy(root / manifest, tmp_path / manifest)
    return tmp_path


def test_build_missing_builds_the_workbook_the_manifest_names(project: Path) -> None:
    workbook = project / "artifacts/fixtures/xlsx/practice.xlsx"
    assert build_missing(project / "sources.xlsx.toml") == [workbook]
    assert load_workbook(workbook).sheetnames == list(PRACTICE_TABLES)


def test_build_missing_leaves_an_existing_workbook_alone(project: Path) -> None:
    (workbook,) = build_missing(project / "sources.xlsx.toml")
    before = (workbook.read_bytes(), workbook.stat().st_mtime_ns)
    assert build_missing(project / "sources.xlsx.toml") == []
    assert (workbook.read_bytes(), workbook.stat().st_mtime_ns) == before


def test_build_missing_ignores_csv_manifests_and_unknown_workbooks(project: Path) -> None:
    assert build_missing(project / "sources.toml") == []
    manifest = project / "sources.xlsx.toml"
    manifest.write_text(manifest.read_text().replace("practice.xlsx", "other.xlsx"))
    assert build_missing(manifest) == []
    assert not (project / "artifacts").exists()


def test_build_missing_leaves_a_bad_manifest_to_ingestion(project: Path) -> None:
    assert build_missing(project / "missing.toml") == []
    bad = project / "bad.toml"
    bad.write_text("not [toml")
    assert build_missing(bad) == []
