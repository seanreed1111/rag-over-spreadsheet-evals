"""Read CSV files with exact line provenance (architecture §8.3)."""

import csv
import io
from pathlib import Path

from sheet_rag.contracts.models import CsvLocation, Frozen, SourceRow, TableName
from sheet_rag.sources.errors import SourceError


class CsvRecord(Frozen):
    """One data record: where it starts, its raw text and its fields."""

    line: int
    raw_text: str
    fields: list[str]


class CsvFile(Frozen):
    """A whole CSV file as read: header, data records and skipped blank lines."""

    header: list[str]
    records: list[CsvRecord]
    blank_lines: list[int]


class CsvLoad(Frozen):
    """The rows of one logical table, and the blank lines skipped on the way."""

    rows: list[SourceRow]
    blank_lines: list[int]


def read_csv(path: Path, display_path: str) -> CsvFile:
    """Read every record with its start line and the raw text of its physical lines."""
    with path.open(encoding="utf-8-sig", newline="") as handle:
        lines = list(io.StringIO(handle.read(), newline=""))
    reader = csv.reader(lines)
    header = next(reader, None)
    if header is None or not any(name.strip() for name in header):
        msg = f"{display_path}: the file is empty or has no header"
        raise SourceError(msg)
    records: list[CsvRecord] = []
    blank_lines: list[int] = []
    while True:
        start = reader.line_num + 1
        fields = next(reader, None)
        if fields is None:
            break
        if not any(field.strip() for field in fields):
            blank_lines.append(start)
            continue
        raw_text = "".join(lines[start - 1 : reader.line_num]).rstrip("\r\n")
        records.append(CsvRecord(line=start, raw_text=raw_text, fields=fields))
    return CsvFile(header=header, records=records, blank_lines=blank_lines)


def load_csv(
    path: Path, *, table: TableName, columns: tuple[str, ...], display_path: str
) -> CsvLoad:
    """Load one logical table; the header must hold exactly the declared columns."""
    csv_file = read_csv(path, display_path)
    _check_header(csv_file.header, columns, display_path)
    rows = [
        _row(record, csv_file.header, table=table, display_path=display_path)
        for record in csv_file.records
    ]
    return CsvLoad(rows=rows, blank_lines=csv_file.blank_lines)


def _check_header(header: list[str], columns: tuple[str, ...], display_path: str) -> None:
    duplicates = sorted({name for name in header if header.count(name) > 1})
    missing = sorted(set(columns) - set(header))
    extra = sorted(set(header) - set(columns))
    if duplicates or missing or extra:
        msg = (
            f"{display_path}:1: header does not match the declared columns: "
            f"missing {missing}, extra {extra}, duplicated {duplicates}"
        )
        raise SourceError(msg)


def _row(record: CsvRecord, header: list[str], *, table: TableName, display_path: str) -> SourceRow:
    if len(record.fields) != len(header):
        msg = (
            f"{display_path}:{record.line}: expected {len(header)} fields, got {len(record.fields)}"
        )
        raise SourceError(msg)
    location = CsvLocation(file=display_path, line=record.line, raw_text=record.raw_text)
    values = dict(zip(header, record.fields, strict=True))
    return SourceRow(table=table, values=values, location=location)
