"""Run one ingestion: manifest, format detection, loading and validation.

The result is the ingestion report plus the validated tables (None when anything failed). Storing
the tables in DuckDB is a separate step (`sheet_rag.ingest.store`).
"""

import hashlib
from datetime import UTC, datetime
from pathlib import Path

from sheet_rag.contracts.models import Frozen, IngestionReport, SourceFormat, SourceRow, TableName
from sheet_rag.ingest.schemas import COLUMNS
from sheet_rag.ingest.validate import ValidatedTables, validate
from sheet_rag.sources.csv_loader import load_csv
from sheet_rag.sources.detect import detect_format
from sheet_rag.sources.errors import SourceError
from sheet_rag.sources.manifest import TableSpec, load_manifest
from sheet_rag.sources.xlsx_loader import load_xlsx
from sheet_rag.sources.xlsx_reader import SheetTable, read_workbook


class IngestionResult(Frozen):
    """The report, and the tables when ingestion succeeded."""

    report: IngestionReport
    tables: ValidatedTables | None


class _Loaded(Frozen):
    rows: dict[TableName, list[SourceRow]]
    formats: dict[str, SourceFormat]
    hashes: dict[str, str]
    blank_lines: list[str]
    errors: list[str]


class _TableLoad(Frozen):
    """One table's rows, and its skipped blank lines or rows as report labels."""

    rows: list[SourceRow]
    blanks: list[str]


def ingest(manifest_path: Path) -> IngestionResult:
    """Load and validate every table the manifest declares."""
    created_at = datetime.now(tz=UTC)
    try:
        manifest = load_manifest(manifest_path)
    except SourceError as error:
        report = IngestionReport(
            created_at=created_at, manifest=str(manifest_path), errors=[str(error)]
        )
        return IngestionResult(report=report, tables=None)
    loaded = _load_tables(manifest.tables, manifest_path.parent)
    outcome = validate(loaded.rows)
    errors = loaded.errors + outcome.errors
    report = IngestionReport(
        created_at=created_at,
        manifest=str(manifest_path),
        detected_formats=loaded.formats,
        rows_read={table: len(rows) for table, rows in loaded.rows.items()},
        rows_loaded=outcome.tables.row_counts() if outcome.tables and not errors else {},
        dropped_duplicates=outcome.dropped_duplicates,
        blank_lines=loaded.blank_lines,
        unit_conversions=outcome.unit_conversions,
        warnings=outcome.warnings,
        errors=errors,
        file_hashes=loaded.hashes,
    )
    return IngestionResult(report=report, tables=outcome.tables if not errors else None)


def _load_tables(tables: dict[TableName, TableSpec], base: Path) -> _Loaded:
    rows: dict[TableName, list[SourceRow]] = {}
    formats: dict[str, SourceFormat] = {}
    hashes: dict[str, str] = {}
    blank_lines: list[str] = []
    errors: list[str] = []
    workbooks: dict[Path, list[SheetTable]] = {}  # each workbook is converted once
    for table, spec in tables.items():
        path = base / spec.file
        try:
            formats[spec.file] = detect_format(path)
            hashes[spec.file] = hashlib.sha256(path.read_bytes()).hexdigest()
            load = _load_table(path, table, spec, formats[spec.file], workbooks)
        except SourceError as error:
            errors.append(str(error))
            continue
        rows[table] = load.rows
        blank_lines += load.blanks
    return _Loaded(
        rows=rows, formats=formats, hashes=hashes, blank_lines=blank_lines, errors=errors
    )


def _load_table(
    path: Path,
    table: TableName,
    spec: TableSpec,
    source_format: SourceFormat,
    workbooks: dict[Path, list[SheetTable]],
) -> _TableLoad:
    if source_format == "xlsx":
        if path not in workbooks:
            workbooks[path] = read_workbook(path, spec.file)
        xlsx = load_xlsx(workbooks[path], table=table, spec=spec, columns=COLUMNS[table])
        blanks = [f"{spec.file}!{xlsx.sheet} row {row}" for row in xlsx.blank_rows]
        return _TableLoad(rows=xlsx.rows, blanks=blanks)
    csv = load_csv(path, table=table, columns=COLUMNS[table], display_path=spec.file)
    return _TableLoad(rows=csv.rows, blanks=[f"{spec.file}:{line}" for line in csv.blank_lines])
