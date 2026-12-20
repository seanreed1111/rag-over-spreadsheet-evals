"""Tests for the XLSX loader: practice.xlsx against the CSVs, and hand-built sheet tables."""

import re

import pytest

from sheet_rag.contracts.models import TableName, XlsxLocation
from sheet_rag.evaluation.xlsx_fixtures import PRACTICE_TABLES, build_practice
from sheet_rag.ingest.schemas import COLUMNS
from sheet_rag.sources.csv_loader import load_csv
from sheet_rag.sources.errors import SourceError
from sheet_rag.sources.manifest import TableSpec
from sheet_rag.sources.xlsx_loader import column_letter, column_number, load_xlsx, parse_range
from sheet_rag.sources.xlsx_reader import SheetCell, SheetTable, read_workbook

WORKBOOK = "artifacts/fixtures/xlsx/practice.xlsx"


@pytest.fixture(scope="module")
def practice(
    pytestconfig: pytest.Config, tmp_path_factory: pytest.TempPathFactory
) -> list[SheetTable]:
    path = build_practice(pytestconfig.rootpath / "data", tmp_path_factory.mktemp("xlsx"))
    return read_workbook(path, WORKBOOK)


def _spec(sheet: str | None = "s", **options: object) -> TableSpec:
    return TableSpec.model_validate({"file": "book.xlsx", "sheet": sheet, **options})


def _table(
    records: list[list[str]], *, sheet: str = "s", top: int = 0, left: int = 0
) -> SheetTable:
    cells = [
        SheetCell(row=r, column=c, text=text, header=r == 0, row_span=1, col_span=1)
        for r, record in enumerate(records)
        for c, text in enumerate(record)
    ]
    return SheetTable(
        sheet=sheet,
        top=top,
        left=left,
        num_rows=len(records),
        num_cols=len(records[0]),
        cells=cells,
    )


DESKS = [["user_id", "desk"], ["sean", "credit"], ["rates_analyst", "rates"]]


def _load(workbook: list[SheetTable], spec: TableSpec) -> list[dict[str, str]]:
    load = load_xlsx(workbook, table="user_desks", spec=spec, columns=COLUMNS["user_desks"])
    return [row.values for row in load.rows]


@pytest.mark.parametrize("table", PRACTICE_TABLES)
def test_practice_gives_the_csv_values(
    practice: list[SheetTable], pytestconfig: pytest.Config, table: TableName
) -> None:
    spec = TableSpec(file=WORKBOOK, sheet=table)
    xlsx = load_xlsx(practice, table=table, spec=spec, columns=COLUMNS[table])
    csv = load_csv(
        pytestconfig.rootpath / "data" / f"{table}.csv",
        table=table,
        columns=COLUMNS[table],
        display_path=f"data/{table}.csv",
    )
    assert [row.values for row in xlsx.rows] == [row.values for row in csv.rows]
    assert xlsx.blank_rows == []


def test_exp_002_has_its_cell_range(practice: list[SheetTable]) -> None:
    spec = TableSpec(file=WORKBOOK, sheet="exposures")
    load = load_xlsx(practice, table="exposures", spec=spec, columns=COLUMNS["exposures"])
    assert load.rows[1].location == XlsxLocation(
        file=WORKBOOK,
        sheet="exposures",
        cell_range="A3:E3",
        cell_values=["EXP-002", "CP-001", "2026-12-31", "1500000", "USD"],
        provenance_status="table_level",
    )


@pytest.mark.parametrize(
    ("header", "problem"),
    [(["user_id"], "missing ['desk']"), (["user_id", "desk", "x"], "extra ['x']")],
)
def test_a_header_mismatch_names_the_sheet_and_row(header: list[str], problem: str) -> None:
    records = [header, ["sean", "credit", "y"][: len(header)]]
    with pytest.raises(SourceError, match=r"^book\.xlsx!s row 1: header .*" + re.escape(problem)):
        _load([_table(records)], _spec())


def test_a_table_away_from_a1_gets_its_own_ranges() -> None:
    load = load_xlsx(
        [_table(DESKS, top=4, left=2)],
        table="user_desks",
        spec=_spec(),
        columns=COLUMNS["user_desks"],
    )
    ranges = [
        row.location.cell_range for row in load.rows if isinstance(row.location, XlsxLocation)
    ]
    assert ranges == ["C6:D6", "C7:D7"]


def test_header_row_skips_title_rows_inside_the_table() -> None:
    table = _table([["Desk list", ""], *DESKS], top=1)
    assert _load([table], _spec(header_row=3)) == [
        {"user_id": "sean", "desk": "credit"},
        {"user_id": "rates_analyst", "desk": "rates"},
    ]


def test_range_chooses_one_of_two_tables_on_a_sheet() -> None:
    other = _table([["as_of", "snapshot_id"], ["2026-09-30", "SNAP-2026-09-30"]], left=3)
    workbook = [other, _table(DESKS)]
    assert _load(workbook, _spec(range="A1:B3"))[0] == {"user_id": "sean", "desk": "credit"}
    with pytest.raises(SourceError, match="found 2 of the sheet's 2; give `range`"):
        _load(workbook, _spec())


def test_blank_rows_are_reported_not_loaded() -> None:
    load = load_xlsx(
        [_table([*DESKS[:2], [" ", ""], DESKS[2]])],
        table="user_desks",
        spec=_spec(),
        columns=COLUMNS["user_desks"],
    )
    assert len(load.rows) == 2
    assert load.blank_rows == [3]


def test_a_merged_data_cell_is_refused_with_its_range() -> None:
    table = _table(DESKS)
    merged = SheetCell(row=1, column=0, text="sean", header=False, row_span=1, col_span=2)
    cells = [cell for cell in table.cells if cell.row != 1] + [merged]
    with pytest.raises(SourceError, match=r"book\.xlsx!s!A2:B2: merged cells"):
        _load([table.model_copy(update={"cells": cells})], _spec())


def test_a_missing_sheet_or_no_sheet_is_an_error() -> None:
    with pytest.raises(SourceError, match="no table on sheet 'desks'"):
        _load([_table(DESKS)], _spec("desks"))
    with pytest.raises(SourceError, match="needs `sheet`"):
        _load([_table(DESKS)], _spec(None))


def test_a1_helpers() -> None:
    assert [column_letter(n) for n in (1, 5, 26, 27, 52, 703)] == ["A", "E", "Z", "AA", "AZ", "AAA"]
    assert [column_number(s) for s in ("A", "E", "Z", "AA", "AZ", "AAA")] == [1, 5, 26, 27, 52, 703]
    box = parse_range("B3:D7", "w")
    assert (box.min_row, box.min_col, box.max_row, box.max_col) == (3, 2, 7, 4)
    for bad in ("B3", "b3:d7", "D7:B3"):
        with pytest.raises(SourceError, match=r"^w: range"):
            parse_range(bad, "w")
