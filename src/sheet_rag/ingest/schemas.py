"""Declared columns and types per logical table (architecture §9.1). Nothing is inferred.

Both formats go through these functions: raw strings in, typed records out. Amounts become
`Decimal` (never float) and dates must be ISO `YYYY-MM-DD`.
"""

import re
from collections.abc import Callable
from datetime import date
from decimal import Decimal
from typing import Final

from sheet_rag.contracts.models import Frozen, RowLocation, SourceRow, TableName
from sheet_rag.ingest.units import to_usd

COLUMNS: Final[dict[TableName, tuple[str, ...]]] = {
    "exposures": ("row_id", "cp_id", "as_of", "amount", "unit"),
    "counterparty_map": ("cp_id", "name", "desk"),
    "snapshots": ("as_of", "snapshot_id"),
    "user_desks": ("user_id", "desk"),
}

ROW_ID: Final = re.compile(r"EXP-\d{3}")
ISO_DATE: Final = re.compile(r"\d{4}-\d{2}-\d{2}")
PLAIN_DECIMAL: Final = re.compile(r"-?\d+(\.\d+)?")


class SchemaError(ValueError):
    """A raw value does not match its declared type or rule."""


class ExposureRecord(Frozen):
    """A typed exposure row, with its amount converted to USD."""

    row_id: str
    cp_id: str
    as_of: date
    amount: Decimal
    unit: str
    amount_usd: Decimal
    conversion: str | None
    location: RowLocation


class CounterpartyRecord(Frozen):
    """A typed counterparty mapping row."""

    cp_id: str
    name: str
    desk: str
    location: RowLocation


class SnapshotRecord(Frozen):
    """A typed complete-snapshot row."""

    as_of: date
    snapshot_id: str
    location: RowLocation


class UserDeskRecord(Frozen):
    """A typed user-to-desk permission row."""

    user_id: str
    desk: str
    location: RowLocation


Record = ExposureRecord | CounterpartyRecord | SnapshotRecord | UserDeskRecord


def type_row(row: SourceRow) -> Record:
    """Type one raw row by its table's declared schema; raise SchemaError on a bad value."""
    return _TYPERS[row.table](row)


def parse_date(raw: str, column: str) -> date:
    """An ISO `YYYY-MM-DD` date, nothing looser."""
    if not ISO_DATE.fullmatch(raw):
        msg = f"{column} {raw!r} is not an ISO date (YYYY-MM-DD)"
        raise SchemaError(msg)
    try:
        return date.fromisoformat(raw)
    except ValueError as error:
        msg = f"{column} {raw!r} is not a real date"
        raise SchemaError(msg) from error


def parse_decimal(raw: str, column: str) -> Decimal:
    """A plain decimal number: digits, optional sign and fraction; no exponent or separators."""
    if not PLAIN_DECIMAL.fullmatch(raw):
        msg = f"{column} {raw!r} is not a plain decimal number"
        raise SchemaError(msg)
    return Decimal(raw)


def _text(row: SourceRow, column: str) -> str:
    value = row.values[column].strip()
    if not value:
        msg = f"{column} is empty"
        raise SchemaError(msg)
    return value


def _exposure(row: SourceRow) -> ExposureRecord:
    row_id = _text(row, "row_id")
    if not ROW_ID.fullmatch(row_id):
        msg = f"row_id {row_id!r} does not match EXP-NNN"
        raise SchemaError(msg)
    amount = parse_decimal(_text(row, "amount"), "amount")
    unit = _text(row, "unit")
    try:
        amount_usd, conversion = to_usd(amount, unit)
    except ValueError as error:
        raise SchemaError(str(error)) from error
    return ExposureRecord(
        row_id=row_id,
        cp_id=_text(row, "cp_id"),
        as_of=parse_date(_text(row, "as_of"), "as_of"),
        amount=amount,
        unit=unit,
        amount_usd=amount_usd,
        conversion=conversion,
        location=row.location,
    )


def _counterparty(row: SourceRow) -> CounterpartyRecord:
    return CounterpartyRecord(
        cp_id=_text(row, "cp_id"),
        name=_text(row, "name"),
        desk=_text(row, "desk"),
        location=row.location,
    )


def _snapshot(row: SourceRow) -> SnapshotRecord:
    return SnapshotRecord(
        as_of=parse_date(_text(row, "as_of"), "as_of"),
        snapshot_id=_text(row, "snapshot_id"),
        location=row.location,
    )


def _user_desk(row: SourceRow) -> UserDeskRecord:
    return UserDeskRecord(
        user_id=_text(row, "user_id"), desk=_text(row, "desk"), location=row.location
    )


_TYPERS: Final[dict[TableName, Callable[[SourceRow], Record]]] = {
    "exposures": _exposure,
    "counterparty_map": _counterparty,
    "snapshots": _snapshot,
    "user_desks": _user_desk,
}
