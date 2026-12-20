"""Tests for reading CSV files with exact line provenance."""

from pathlib import Path

import pytest

from sheet_rag.contracts.models import CsvLocation
from sheet_rag.sources.csv_loader import load_csv, read_csv
from sheet_rag.sources.errors import SourceError

COLUMNS = ("row_id", "amount")


def _csv(tmp_path: Path, content: str) -> Path:
    path = tmp_path / "t.csv"
    path.write_bytes(content.encode("utf-8"))
    return path


def test_exposures_rows_keep_line_numbers_and_raw_text(pytestconfig: pytest.Config) -> None:
    path = pytestconfig.rootpath / "data/exposures.csv"
    load = load_csv(
        path,
        table="exposures",
        columns=("row_id", "cp_id", "as_of", "amount", "unit"),
        display_path="data/exposures.csv",
    )
    third = load.rows[2]
    assert isinstance(third.location, CsvLocation)
    assert third.location.line == 4
    assert third.location.raw_text == "EXP-003,CP-001,2026-12-31,250,USD_THOUSANDS"
    assert third.values["unit"] == "USD_THOUSANDS"


def test_quoted_field_spanning_lines_keeps_its_start_line(tmp_path: Path) -> None:
    path = _csv(tmp_path, 'row_id,amount\nA,"1\n2"\nB,3\n')
    records = read_csv(path, "t.csv").records
    assert [record.line for record in records] == [2, 4]
    assert records[0].raw_text == 'A,"1\n2"'
    assert records[0].fields == ["A", "1\n2"]


def test_blank_lines_are_skipped_and_recorded(tmp_path: Path) -> None:
    csv_file = read_csv(_csv(tmp_path, "row_id,amount\nA,1\n\n  \nB,2\n"), "t.csv")
    assert [record.line for record in csv_file.records] == [2, 5]
    assert csv_file.blank_lines == [3, 4]


def test_bom_is_stripped_and_crlf_is_not_part_of_raw_text(tmp_path: Path) -> None:
    path = _csv(tmp_path, "\ufeffrow_id,amount\r\nA,1\r\n")
    load = load_csv(path, table="exposures", columns=COLUMNS, display_path="t.csv")
    assert load.rows[0].values == {"row_id": "A", "amount": "1"}
    assert isinstance(load.rows[0].location, CsvLocation)
    assert load.rows[0].location.raw_text == "A,1"


@pytest.mark.parametrize(
    "header",
    [
        pytest.param("row_id\n", id="missing"),
        pytest.param("row_id,amount,extra\n", id="extra"),
        pytest.param("row_id,amount,amount\n", id="duplicated"),
    ],
)
def test_header_must_match_declared_columns(tmp_path: Path, header: str) -> None:
    with pytest.raises(SourceError, match="header does not match"):
        load_csv(_csv(tmp_path, header), table="exposures", columns=COLUMNS, display_path="t.csv")


def test_wrong_field_count_names_the_line(tmp_path: Path) -> None:
    path = _csv(tmp_path, "row_id,amount\nA,1\nB\n")
    with pytest.raises(SourceError, match=r"t\.csv:3: expected 2 fields, got 1"):
        load_csv(path, table="exposures", columns=COLUMNS, display_path="t.csv")


def test_empty_file_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(SourceError, match="no header"):
        read_csv(_csv(tmp_path, ""), "t.csv")
