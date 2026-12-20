"""Tests for join grain, keys, units and snapshot checks across tables."""

from sheet_rag.contracts.models import CsvLocation, SourceRow, TableName
from sheet_rag.ingest.validate import validate

ROWS: dict[TableName, list[tuple[str, ...]]] = {
    "exposures": [
        ("EXP-001", "CP-001", "2026-09-30", "1200000", "USD"),
        ("EXP-002", "CP-001", "2026-12-31", "1500000", "USD"),
        ("EXP-003", "CP-001", "2026-12-31", "250", "USD_THOUSANDS"),
    ],
    "counterparty_map": [("CP-001", "Acme Corp", "credit"), ("CP-001", "Acme Corp", "credit")],
    "snapshots": [("2026-09-30", "SNAP-2026-09-30"), ("2026-12-31", "SNAP-2026-12-31")],
    "user_desks": [("sean", "credit")],
}
COLUMNS: dict[TableName, tuple[str, ...]] = {
    "exposures": ("row_id", "cp_id", "as_of", "amount", "unit"),
    "counterparty_map": ("cp_id", "name", "desk"),
    "snapshots": ("as_of", "snapshot_id"),
    "user_desks": ("user_id", "desk"),
}


def _with(
    changes: dict[TableName, list[tuple[str, ...]]],
) -> dict[TableName, list[tuple[str, ...]]]:
    merged = dict(ROWS)
    merged.update(changes)
    return merged


def _source(rows: dict[TableName, list[tuple[str, ...]]]) -> dict[TableName, list[SourceRow]]:
    return {
        table: [
            SourceRow(
                table=table,
                values=dict(zip(COLUMNS[table], values, strict=True)),
                location=CsvLocation(file=f"{table}.csv", line=n, raw_text=",".join(values)),
            )
            for n, values in enumerate(table_rows, start=2)
        ]
        for table, table_rows in rows.items()
    }


def test_exact_duplicate_mapping_row_is_dropped_with_its_location() -> None:
    outcome = validate(_source(ROWS))
    assert outcome.errors == []
    assert outcome.tables is not None
    assert len(outcome.tables.counterparties) == 1
    assert [location.label for location in outcome.dropped_duplicates] == ["counterparty_map.csv:3"]
    assert outcome.tables.row_counts()["counterparty_map"] == 1


def test_one_unit_conversion_is_reported() -> None:
    outcome = validate(_source(ROWS))
    assert outcome.unit_conversions == [
        "EXP-003 (exposures.csv:4): 250 USD_THOUSANDS x 1000 = 250000 USD"
    ]


def test_conflicting_mapping_fails_with_both_locations() -> None:
    rows = _with({"counterparty_map": [("CP-001", "Acme", "credit"), ("CP-001", "Acme", "rates")]})
    outcome = validate(_source(rows))
    assert outcome.tables is None
    assert outcome.errors == [
        (
            "CP-001 is mapped twice with different values: "
            "counterparty_map.csv:2 and counterparty_map.csv:3"
        )
    ]


def test_unknown_counterparty_and_duplicate_keys_fail() -> None:
    rows = _with(
        {
            "exposures": [
                ("EXP-001", "CP-404", "2026-12-31", "1", "USD"),
                ("EXP-001", "CP-001", "2026-12-31", "1", "USD"),
            ],
            "snapshots": [("2026-12-31", "S1"), ("2026-12-31", "S1")],
        }
    )
    errors = validate(_source(rows)).errors
    assert any("cp_id 'CP-404' is not in counterparty_map" in e for e in errors)
    assert any("duplicate row_id 'EXP-001'" in e for e in errors)
    assert any("duplicate snapshot as_of" in e for e in errors)
    assert any("duplicate snapshot_id 'S1'" in e for e in errors)


def test_exposure_date_without_complete_snapshot_is_a_warning() -> None:
    rows = _with({"snapshots": [("2026-12-31", "SNAP-2026-12-31")]})
    outcome = validate(_source(rows))
    assert outcome.tables is not None
    assert outcome.warnings[-1] == "exposures.csv:2: as_of 2026-09-30 is not a complete snapshot"


def test_type_errors_are_collected_not_raised() -> None:
    rows = _with({"exposures": [("EXP-001", "CP-001", "bad", "1", "USD")]})
    outcome = validate(_source(rows))
    assert outcome.tables is None
    assert outcome.errors == ["exposures.csv:2: as_of 'bad' is not an ISO date (YYYY-MM-DD)"]
