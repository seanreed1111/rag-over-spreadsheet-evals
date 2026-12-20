"""Load validated tables into DuckDB (architecture §10).

Every business row carries its provenance in separate columns. For an XLSX row, `src_range`
holds the cell range whatever its `src_status`, and `src_text` holds the cell values as a JSON
array, so the location reads back exactly (Decision 28). The business tables are
replaced as a whole inside one transaction, so a failed load leaves the previous data intact.
All SQL is fixed text with parameters.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Final

import duckdb

from sheet_rag.contracts.models import CsvLocation, Frozen, RowLocation, XlsxLocation
from sheet_rag.ingest.validate import ValidatedTables

PROVENANCE_DDL: Final = (
    "src_file VARCHAR NOT NULL, src_kind VARCHAR NOT NULL, src_line INTEGER, "
    "src_sheet VARCHAR, src_range VARCHAR, src_text VARCHAR NOT NULL, src_status VARCHAR"
)
TABLE_DDL: Final[dict[str, str]] = {
    "exposures": (
        "row_id VARCHAR PRIMARY KEY, cp_id VARCHAR NOT NULL, as_of DATE NOT NULL, "
        "amount DECIMAL(18,2) NOT NULL, unit VARCHAR NOT NULL, amount_usd DECIMAL(18,2) NOT NULL"
    ),
    "counterparties": "cp_id VARCHAR PRIMARY KEY, name VARCHAR NOT NULL, desk VARCHAR NOT NULL",
    "snapshots": "as_of DATE PRIMARY KEY, snapshot_id VARCHAR NOT NULL UNIQUE",
    "user_desks": "user_id VARCHAR NOT NULL, desk VARCHAR NOT NULL",
}
RUNS_DDL: Final = (
    "CREATE TABLE IF NOT EXISTS ingestion_runs (run_id VARCHAR PRIMARY KEY, "
    "started_at TIMESTAMPTZ NOT NULL, manifest VARCHAR NOT NULL, status VARCHAR NOT NULL, "
    "report_path VARCHAR)"
)
INSERT_SQL: Final[dict[str, str]] = {
    "exposures": "INSERT INTO exposures VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
    "counterparties": "INSERT INTO counterparties VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
    "snapshots": "INSERT INTO snapshots VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
    "user_desks": "INSERT INTO user_desks VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
}
INSERT_RUN_SQL: Final = "INSERT INTO ingestion_runs VALUES (?, ?, ?, ?, ?)"
RECREATE_SQL: Final[tuple[str, ...]] = tuple(
    statement
    for name, columns in TABLE_DDL.items()
    for statement in (
        f"DROP TABLE IF EXISTS {name}",
        f"CREATE TABLE {name} ({columns}, {PROVENANCE_DDL})",
    )
)

Cell = object  # a DuckDB parameter: str, int, Decimal, date, datetime or None


class IngestionRunRow(Frozen):
    """One row of `ingestion_runs`; the status is given when the row is written."""

    run_id: str
    started_at: datetime
    manifest: str
    report_path: str | None

    def values(self, status: str) -> list[Cell]:
        """Parameters for `INSERT_RUN_SQL`."""
        return [self.run_id, self.started_at, self.manifest, status, self.report_path]


def store_tables(db_path: Path, tables: ValidatedTables, run: IngestionRunRow) -> None:
    """Replace the business tables with `tables` and log the run, in one transaction."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(db_path)) as connection:
        connection.execute(RUNS_DDL)
        connection.execute("BEGIN TRANSACTION")
        try:
            for statement in RECREATE_SQL:
                connection.execute(statement)
            for name, rows in _table_rows(tables).items():
                if rows:
                    connection.executemany(INSERT_SQL[name], rows)
            connection.execute(INSERT_RUN_SQL, run.values("loaded"))
            connection.execute("COMMIT")
        except duckdb.Error:
            connection.execute("ROLLBACK")
            raise


def log_failed_run(db_path: Path, run: IngestionRunRow) -> None:
    """Record a run that did not load, leaving the business tables untouched."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(db_path)) as connection:
        connection.execute(RUNS_DDL)
        connection.execute(INSERT_RUN_SQL, run.values("failed"))


def _table_rows(tables: ValidatedTables) -> dict[str, list[list[Cell]]]:
    return {
        "exposures": [
            [e.row_id, e.cp_id, e.as_of, e.amount, e.unit, e.amount_usd, *_provenance(e.location)]
            for e in tables.exposures
        ],
        "counterparties": [
            [c.cp_id, c.name, c.desk, *_provenance(c.location)] for c in tables.counterparties
        ],
        "snapshots": [[s.as_of, s.snapshot_id, *_provenance(s.location)] for s in tables.snapshots],
        "user_desks": [[u.user_id, u.desk, *_provenance(u.location)] for u in tables.user_desks],
    }


def _provenance(location: RowLocation) -> list[Cell]:
    if isinstance(location, CsvLocation):
        return [location.file, "csv", location.line, None, None, location.raw_text, None]
    if isinstance(location, XlsxLocation):
        cells = json.dumps(location.cell_values, ensure_ascii=False)
        return [
            location.file,
            "xlsx",
            None,
            location.sheet,
            location.cell_range,
            cells,
            location.provenance_status,
        ]
    msg = f"unsupported row location {type(location).__name__}"
    raise TypeError(msg)
