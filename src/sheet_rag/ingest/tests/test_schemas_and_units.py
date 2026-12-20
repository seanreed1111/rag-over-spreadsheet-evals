"""Tests for declared-type parsing and the unit table."""

from datetime import date
from decimal import Decimal

import pytest

from sheet_rag.contracts.models import CsvLocation, SourceRow, TableName
from sheet_rag.ingest.schemas import (
    ExposureRecord,
    SchemaError,
    parse_date,
    parse_decimal,
    type_row,
)
from sheet_rag.ingest.units import UnknownUnitError, to_usd


def _row(table: TableName, **values: str) -> SourceRow:
    location = CsvLocation(file="t.csv", line=2, raw_text=",".join(values.values()))
    return SourceRow(table=table, values=values, location=location)


def _exposure(**overrides: str) -> SourceRow:
    values = {
        "row_id": "EXP-003",
        "cp_id": "CP-001",
        "as_of": "2026-12-31",
        "amount": "250",
        "unit": "USD_THOUSANDS",
    }
    return _row("exposures", **(values | overrides))


def test_exposure_is_typed_and_converted() -> None:
    record = type_row(_exposure())
    assert isinstance(record, ExposureRecord)
    assert record.as_of == date(2026, 12, 31)
    assert record.amount == Decimal(250)
    assert record.amount_usd == Decimal(250_000)
    assert record.conversion == "250 USD_THOUSANDS x 1000 = 250000 USD"


def test_plain_usd_has_no_conversion_text() -> None:
    assert to_usd(Decimal(1_500_000), "USD") == (Decimal(1_500_000), None)


def test_unknown_unit_fails() -> None:
    with pytest.raises(UnknownUnitError):
        to_usd(Decimal(1), "EUR")
    with pytest.raises(SchemaError, match="unknown unit"):
        type_row(_exposure(unit="EUR"))


@pytest.mark.parametrize("raw", ["1e6", "1,500,000", "NaN", "1500000.0.0", " ", "12abc"])
def test_amount_must_be_a_plain_decimal(raw: str) -> None:
    with pytest.raises(SchemaError):
        parse_decimal(raw, "amount")


def test_amount_is_decimal_never_float() -> None:
    value = parse_decimal("0.1", "amount")
    assert isinstance(value, Decimal)
    assert value == Decimal("0.1")


@pytest.mark.parametrize("raw", ["20261231", "2026-13-01", "31/12/2026", "2026-12-31T00:00"])
def test_date_must_be_a_real_iso_date(raw: str) -> None:
    with pytest.raises(SchemaError):
        parse_date(raw, "as_of")


def test_row_id_pattern_and_empty_values() -> None:
    with pytest.raises(SchemaError, match="EXP-NNN"):
        type_row(_exposure(row_id="X-1"))
    with pytest.raises(SchemaError, match="cp_id is empty"):
        type_row(_exposure(cp_id=" "))


def test_other_tables_are_typed() -> None:
    snapshot = type_row(_row("snapshots", as_of="2026-12-31", snapshot_id="SNAP-2026-12-31"))
    desk = type_row(_row("user_desks", user_id="sean", desk="credit"))
    mapping = type_row(_row("counterparty_map", cp_id="CP-1", name="Acme", desk="credit"))
    assert type(snapshot).__name__ == "SnapshotRecord"
    assert type(desk).__name__ == "UserDeskRecord"
    assert type(mapping).__name__ == "CounterpartyRecord"
