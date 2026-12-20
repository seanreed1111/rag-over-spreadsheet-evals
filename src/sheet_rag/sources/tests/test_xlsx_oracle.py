"""The openpyxl oracle for the XLSX loader's cell ranges (architecture §7.2, Step 51).

A loaded row may claim `provenance_status="verified"` only because these tests re-read every
range the loader gives with openpyxl, through the citation check in `sheet_rag.evaluation`, and
find the row's cells there. `practice.xlsx` puts every table at A1, so a second workbook places
tables away from A1, below a title and beside another table, where an offset error would show.
"""

import shutil
from pathlib import Path

import pytest
from openpyxl import Workbook

from sheet_rag.contracts.models import TableName, XlsxLocation
from sheet_rag.evaluation.citations import verify_location
from sheet_rag.evaluation.xlsx_fixtures import build_practice
from sheet_rag.ingest.pipeline import ingest
from sheet_rag.sources.manifest import TableSpec
from sheet_rag.sources.xlsx_loader import load_xlsx
from sheet_rag.sources.xlsx_reader import read_workbook

OFFSET_BOOK = "offset.xlsx"
DESKS = [["user_id", "desk"], ["sean", "credit"], ["rates_analyst", "rates"]]
SNAPSHOTS = [
    ["as_of", "snapshot_id"],
    ["2026-09-30", "SNAP-2026-09-30"],
    ["2026-12-31", "SNAP-2026-12-31"],
]


def _assert_all_verified(locations: list[XlsxLocation], root: Path) -> None:
    failures = [
        f"{check.label}: {check.detail}"
        for check in (verify_location(location, root) for location in locations)
        if not check.passed
    ]
    assert not failures, failures


def test_every_practice_row_is_where_the_loader_says(
    pytestconfig: pytest.Config, tmp_path: Path
) -> None:
    root = pytestconfig.rootpath
    shutil.copytree(root / "data", tmp_path / "data")
    shutil.copy(root / "sources.xlsx.toml", tmp_path / "sources.xlsx.toml")
    build_practice(tmp_path / "data", tmp_path / "artifacts/fixtures/xlsx")

    result = ingest(tmp_path / "sources.xlsx.toml")

    assert result.tables is not None, result.report.errors
    loaded = result.tables.locations()
    dropped = result.report.dropped_duplicates
    locations = [loc for loc in [*loaded, *dropped] if isinstance(loc, XlsxLocation)]
    assert len(loaded) == 11
    assert len(locations) == 12  # every row read: the 11 loaded and the dropped duplicate
    _assert_all_verified(locations, tmp_path)


def _write_offset_book(path: Path) -> None:
    """A title on row 1, `user_desks` at C3, and `snapshots` at G3 past a blank column."""
    book = Workbook()
    sheet = book.active
    assert sheet is not None
    sheet.title = "lists"
    sheet["A1"] = "Reference lists"
    for row_index, (desks, snapshots) in enumerate(zip(DESKS, SNAPSHOTS, strict=True), start=3):
        for column, text in enumerate(desks, start=3):
            sheet.cell(row=row_index, column=column, value=text)
        for column, text in enumerate(snapshots, start=7):
            sheet.cell(row=row_index, column=column, value=text)
    book.save(path)


@pytest.mark.parametrize(
    ("table", "cell_range", "columns", "first_range"),
    [
        ("user_desks", "C3:D5", ("user_id", "desk"), "C4:D4"),
        ("snapshots", "G3:H5", ("as_of", "snapshot_id"), "G4:H4"),
    ],
)
def test_ranges_away_from_a1_are_where_the_loader_says(
    tmp_path: Path,
    table: TableName,
    cell_range: str,
    columns: tuple[str, ...],
    first_range: str,
) -> None:
    _write_offset_book(tmp_path / OFFSET_BOOK)
    workbook = read_workbook(tmp_path / OFFSET_BOOK, OFFSET_BOOK)
    spec = TableSpec.model_validate({"file": OFFSET_BOOK, "sheet": "lists", "range": cell_range})

    load = load_xlsx(workbook, table=table, spec=spec, columns=columns)

    locations = [row.location for row in load.rows]
    assert all(isinstance(location, XlsxLocation) for location in locations)
    xlsx = [location for location in locations if isinstance(location, XlsxLocation)]
    assert len(xlsx) == 2
    assert xlsx[0].cell_range == first_range
    _assert_all_verified(xlsx, tmp_path)
