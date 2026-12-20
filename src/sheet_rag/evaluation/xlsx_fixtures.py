"""Build the XLSX fixtures from the CSV sample data (architecture §15.4).

This is the one application module besides the citation check that writes or reads workbooks
with openpyxl. Every fixture is generated from `data/` (read-only), so a fixture never drifts
from the CSVs it mirrors. `FIXTURES` is the table of fixtures: lesson 7's trap workbooks are new
entries in it, not new entry points.
"""

import csv
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path

from openpyxl import Workbook

from sheet_rag.contracts.models import TableName
from sheet_rag.sources.errors import SourceError
from sheet_rag.sources.manifest import load_manifest

PRACTICE_TABLES: tuple[TableName, ...] = (
    "exposures",
    "counterparty_map",
    "snapshots",
    "user_desks",
)
DATA_DIR = "data"  # the CSV sample data, next to the manifest
TEXT_FORMAT = "@"  # Excel's "Text" number format: the cell holds the string as typed


@dataclass(frozen=True)
class FixtureSpec:
    """One fixture: its file name and the function that builds its workbook from `data/`."""

    name: str
    build: Callable[[Path], Workbook]


def read_records(path: Path) -> list[list[str]]:
    """Every record of a CSV file, header first, fields exactly as written."""
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.reader(handle))


def _number(text: str) -> int | Decimal:
    """A CSV amount as a real number: whole amounts as int, so Excel shows no decimals."""
    value = Decimal(text)
    return int(value) if value == value.to_integral_value() else value


Converter = Callable[[str], object]
# typed_cells.xlsx: the columns a hand-made workbook would hold as numbers and dates.
TYPED_COLUMNS: dict[str, Converter] = {"amount": _number, "as_of": date.fromisoformat}


def write_text_sheet(
    workbook: Workbook,
    title: str,
    records: list[list[str]],
    typed: Mapping[str, Converter] | None = None,
) -> None:
    """Add a sheet holding `records` from A1, every cell a string in the Text format.

    A data cell in a column named in `typed` is converted instead and keeps openpyxl's default
    format (a date shows as yyyy-mm-dd). A value starting with `=` stays text: setting the data
    type after the value stops openpyxl from reading it as a formula.
    """
    converters = typed or {}
    sheet = workbook.create_sheet(title)
    header = records[0]
    for row_number, record in enumerate(records, start=1):
        for column_number, text in enumerate(record, start=1):
            convert = converters.get(header[column_number - 1]) if row_number > 1 else None
            if convert is not None:
                sheet.cell(row=row_number, column=column_number, value=convert(text))
                continue
            cell = sheet.cell(row=row_number, column=column_number, value=text)
            cell.data_type = "s"
            cell.number_format = TEXT_FORMAT


def _sheet_per_table(data_dir: Path, typed: Mapping[str, Converter] | None) -> Workbook:
    workbook = Workbook()
    default = workbook.active
    if default is not None:
        workbook.remove(default)
    for table in PRACTICE_TABLES:
        write_text_sheet(workbook, table, read_records(data_dir / f"{table}.csv"), typed)
    return workbook


def practice_workbook(data_dir: Path) -> Workbook:
    """One sheet per CSV table, named after the table, header on row 1, all cells as text."""
    return _sheet_per_table(data_dir, None)


def typed_cells_workbook(data_dir: Path) -> Workbook:
    """`practice.xlsx` with `amount` as real numbers and `as_of` as real dates (§15.4)."""
    return _sheet_per_table(data_dir, TYPED_COLUMNS)


FIXTURES: tuple[FixtureSpec, ...] = (
    FixtureSpec("practice.xlsx", practice_workbook),
    FixtureSpec("typed_cells.xlsx", typed_cells_workbook),
)


def build_fixture(spec: FixtureSpec, data_dir: Path, out_dir: Path) -> Path:
    """Build one fixture into `out_dir` (created if missing) and return its path."""
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / spec.name
    spec.build(data_dir).save(path)
    return path


def build_all(data_dir: Path, out_dir: Path) -> list[Path]:
    """Build every fixture into `out_dir`, in table order."""
    return [build_fixture(spec, data_dir, out_dir) for spec in FIXTURES]


def build_practice(data_dir: Path, out_dir: Path) -> Path:
    """Build `practice.xlsx` alone, the workbook lesson 6 loads."""
    return build_fixture(FIXTURES[0], data_dir, out_dir)


def build_missing(manifest_path: Path) -> list[Path]:
    """Build each known fixture the manifest names that does not exist yet (Decision 29).

    The data comes from `data/` next to the manifest. An existing file is never rebuilt, and a
    manifest that cannot be read builds nothing: ingestion reports it.
    """
    try:
        manifest = load_manifest(manifest_path)
    except SourceError:
        return []
    base = manifest_path.parent
    specs = {spec.name: spec for spec in FIXTURES}
    paths = sorted({base / table.file for table in manifest.tables.values()})
    return [
        build_fixture(specs[path.name], base / DATA_DIR, path.parent)
        for path in paths
        if path.name in specs and not path.exists()
    ]
