"""Format parity: the same logical tables from CSV and from XLSX (architecture §15.3).

Both manifests go through the full ingestion, validation included, and the typed rows are
compared with their locations left out: same keys, same values, row by row in key order. Only
where a row came from may differ. Each difference names its table, key and column, so a parity
failure says exactly which cell to look at.
"""

from collections.abc import Sequence
from pathlib import Path

from sheet_rag.contracts.models import Frozen, TableName
from sheet_rag.ingest.pipeline import ingest
from sheet_rag.ingest.schemas import Record
from sheet_rag.ingest.validate import ValidatedTables

KEYS: dict[TableName, str] = {
    "exposures": "row_id",
    "counterparty_map": "cp_id",
    "snapshots": "as_of",
    "user_desks": "user_id",
}
MISSING = "(missing)"
SHOWN = 3  # differences spelled out in the one-line summary


class ParityDifference(Frozen):
    """One value that differs between the formats; column `*` means the whole row is missing."""

    table: TableName
    key: str
    column: str
    csv: str
    xlsx: str

    @property
    def label(self) -> str:
        """`table key column: csv <value>, xlsx <value>`."""
        return f"{self.table} {self.key} {self.column}: csv {self.csv}, xlsx {self.xlsx}"


class ParityResult(Frozen):
    """The comparison, or the reason it could not be made."""

    rows_compared: int
    differences: list[ParityDifference]
    errors: list[str]  # ingestion errors that stopped the comparison

    @property
    def ok(self) -> bool:
        """Parity holds: both formats ingested and every value matched."""
        return not self.errors and not self.differences

    @property
    def summary(self) -> str:
        """One line for the eval report's `parity` field."""
        if self.errors:
            return f"parity not checked: {'; '.join(self.errors)}"
        if not self.differences:
            return f"parity ok: {self.rows_compared} rows match"
        shown = "; ".join(difference.label for difference in self.differences[:SHOWN])
        more = len(self.differences) - SHOWN
        tail = f"; and {more} more" if more > 0 else ""
        return f"parity failed: {len(self.differences)} differences: {shown}{tail}"


def check_parity(csv_manifest: Path, xlsx_manifest: Path) -> ParityResult:
    """Ingest both manifests and compare their typed rows."""
    errors: list[str] = []
    loaded: list[ValidatedTables] = []
    for manifest in (csv_manifest, xlsx_manifest):
        result = ingest(manifest)
        if result.tables is None:
            errors.extend(f"{manifest.name}: {error}" for error in result.report.errors)
        else:
            loaded.append(result.tables)
    if errors:
        return ParityResult(rows_compared=0, differences=[], errors=errors)
    csv, xlsx = loaded
    return compare_tables(csv, xlsx)


def format_parity(csv: ValidatedTables | None, xlsx: ValidatedTables | None) -> ParityResult:
    """Compare the tables an eval run already ingested; a format that did not ingest is named."""
    if csv is not None and xlsx is not None:
        return compare_tables(csv, xlsx)
    errors = [
        f"{name} did not ingest"
        for name, tables in (("csv", csv), ("xlsx", xlsx))
        if tables is None
    ]
    return ParityResult(rows_compared=0, differences=[], errors=errors)


def compare_tables(csv: ValidatedTables, xlsx: ValidatedTables) -> ParityResult:
    """Compare two sets of validated tables, ignoring locations."""
    differences: list[ParityDifference] = []
    rows = 0
    for table, csv_rows, xlsx_rows in (
        ("exposures", csv.exposures, xlsx.exposures),
        ("counterparty_map", csv.counterparties, xlsx.counterparties),
        ("snapshots", csv.snapshots, xlsx.snapshots),
        ("user_desks", csv.user_desks, xlsx.user_desks),
    ):
        table_name: TableName = table
        csv_by_key = _by_key(table_name, csv_rows)
        xlsx_by_key = _by_key(table_name, xlsx_rows)
        for key in sorted(csv_by_key.keys() | xlsx_by_key.keys()):
            rows += 1
            differences.extend(
                _compare_row(table_name, key, csv_by_key.get(key), xlsx_by_key.get(key))
            )
    return ParityResult(rows_compared=rows, differences=differences, errors=[])


def _by_key(table: TableName, records: Sequence[Record]) -> dict[str, dict[str, str]]:
    """Each row's values as text, without its location, by the table's key."""
    rows: dict[str, dict[str, str]] = {}
    for record in records:
        values = {
            column: "" if value is None else str(value)
            for column, value in record.model_dump(mode="json", exclude={"location"}).items()
        }
        rows[values[KEYS[table]]] = values
    return rows


def _compare_row(
    table: TableName,
    key: str,
    csv: dict[str, str] | None,
    xlsx: dict[str, str] | None,
) -> list[ParityDifference]:
    if csv is None or xlsx is None:
        csv_text = MISSING if csv is None else "present"
        xlsx_text = MISSING if xlsx is None else "present"
        return [ParityDifference(table=table, key=key, column="*", csv=csv_text, xlsx=xlsx_text)]
    return [
        ParityDifference(table=table, key=key, column=column, csv=value, xlsx=xlsx[column])
        for column, value in csv.items()
        if xlsx[column] != value
    ]
