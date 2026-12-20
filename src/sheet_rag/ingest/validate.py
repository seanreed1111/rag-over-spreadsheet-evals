"""Type and check every row, regardless of format (architecture §9.2 to §9.4).

Every problem is collected, not raised, so one ingestion run reports all of them. Any error
means no tables are returned: a partly valid load is never used.
"""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field

from sheet_rag.contracts.models import Frozen, RowLocation, SourceRow, TableName
from sheet_rag.ingest.schemas import (
    CounterpartyRecord,
    ExposureRecord,
    Record,
    SchemaError,
    SnapshotRecord,
    UserDeskRecord,
    type_row,
)


class ValidatedTables(Frozen):
    """The typed, checked logical tables, ready to store."""

    exposures: list[ExposureRecord]
    counterparties: list[CounterpartyRecord]  # deduplicated: one row per cp_id
    snapshots: list[SnapshotRecord]
    user_desks: list[UserDeskRecord]

    def locations(self) -> list[RowLocation]:
        """The source location of every loaded row."""
        groups: list[Sequence[Record]] = [
            self.exposures,
            self.counterparties,
            self.snapshots,
            self.user_desks,
        ]
        return [record.location for group in groups for record in group]

    def row_counts(self) -> dict[str, int]:
        """Rows loaded per logical table."""
        return {
            "exposures": len(self.exposures),
            "counterparty_map": len(self.counterparties),
            "snapshots": len(self.snapshots),
            "user_desks": len(self.user_desks),
        }


class ValidationOutcome(Frozen):
    """The tables (None on any error) and everything the report needs to show."""

    tables: ValidatedTables | None
    dropped_duplicates: list[RowLocation]
    unit_conversions: list[str]
    warnings: list[str]
    errors: list[str]


@dataclass
class _Findings:
    dropped: list[RowLocation] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


def validate(rows: dict[TableName, list[SourceRow]]) -> ValidationOutcome:
    """Type every row, dedupe the counterparty map and check keys, grain and snapshots."""
    findings = _Findings()
    exposures = _typed(rows.get("exposures", []), ExposureRecord, findings)
    mapping = _typed(rows.get("counterparty_map", []), CounterpartyRecord, findings)
    snapshots = _typed(rows.get("snapshots", []), SnapshotRecord, findings)
    user_desks = _typed(rows.get("user_desks", []), UserDeskRecord, findings)
    counterparties = _dedupe_counterparties(mapping, findings)
    _check_unique(((e.row_id, e.location) for e in exposures), "row_id", findings)
    _check_unique(((str(s.as_of), s.location) for s in snapshots), "snapshot as_of", findings)
    _check_unique(((s.snapshot_id, s.location) for s in snapshots), "snapshot_id", findings)
    _check_counterparties_exist(exposures, counterparties, findings)
    _warn_incomplete_snapshot_dates(exposures, snapshots, findings)
    tables = None
    if not findings.errors:
        tables = ValidatedTables(
            exposures=exposures,
            counterparties=counterparties,
            snapshots=snapshots,
            user_desks=user_desks,
        )
    return ValidationOutcome(
        tables=tables,
        dropped_duplicates=findings.dropped,
        unit_conversions=[
            f"{e.row_id} ({e.location.label}): {e.conversion}"
            for e in exposures
            if e.conversion is not None
        ],
        warnings=findings.warnings,
        errors=findings.errors,
    )


def _typed[R: Record](rows: Iterable[SourceRow], kind: type[R], findings: _Findings) -> list[R]:
    typed: list[R] = []
    for row in rows:
        try:
            record = type_row(row)
        except SchemaError as error:
            findings.errors.append(f"{row.location.label}: {error}")
            continue
        if not isinstance(record, kind):
            msg = f"{row.table} row typed as {type(record).__name__}, expected {kind.__name__}"
            raise TypeError(msg)
        typed.append(record)
    return typed


def _dedupe_counterparties(
    mapping: list[CounterpartyRecord], findings: _Findings
) -> list[CounterpartyRecord]:
    kept: dict[str, CounterpartyRecord] = {}
    for record in mapping:
        first = kept.get(record.cp_id)
        if first is None:
            kept[record.cp_id] = record
        elif (first.name, first.desk) == (record.name, record.desk):
            findings.dropped.append(record.location)
            findings.warnings.append(
                f"{record.location.label}: exact duplicate of {first.location.label} "
                f"for {record.cp_id}; dropped"
            )
        else:
            findings.errors.append(
                f"{record.cp_id} is mapped twice with different values: "
                f"{first.location.label} and {record.location.label}"
            )
    return list(kept.values())


def _check_unique(keyed: Iterable[tuple[str, RowLocation]], what: str, findings: _Findings) -> None:
    seen: dict[str, RowLocation] = {}
    for key, location in keyed:
        if key in seen:
            findings.errors.append(
                f"duplicate {what} {key!r}: {seen[key].label} and {location.label}"
            )
        else:
            seen[key] = location


def _check_counterparties_exist(
    exposures: list[ExposureRecord],
    counterparties: list[CounterpartyRecord],
    findings: _Findings,
) -> None:
    known = {record.cp_id for record in counterparties}
    findings.errors.extend(
        f"{e.location.label}: cp_id {e.cp_id!r} is not in counterparty_map"
        for e in exposures
        if e.cp_id not in known
    )


def _warn_incomplete_snapshot_dates(
    exposures: list[ExposureRecord], snapshots: list[SnapshotRecord], findings: _Findings
) -> None:
    complete = {s.as_of for s in snapshots}
    findings.warnings.extend(
        f"{e.location.label}: as_of {e.as_of} is not a complete snapshot"
        for e in exposures
        if e.as_of not in complete
    )
