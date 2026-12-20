"""`sheet-rag inspect`: show what the loader sees in a source file (architecture §17).

For CSV it prints the header and every record with its line number. For XLSX it prints what
Docling reports, through `sources.xlsx_reader`: each sheet's tables with their cell ranges, the
header guess, every row with its worksheet row number, and any merged cells. It is the tool for
writing a manifest for a new workbook: the ranges it prints are the ones `range` and
`header_row` select. Formula cells cannot be listed, because Docling reads cached values only
(`docs/docling-findings.md`), so the XLSX view says so instead of showing none.
"""

from pathlib import Path
from typing import Annotated

import typer

from sheet_rag.sources.csv_loader import read_csv
from sheet_rag.sources.detect import detect_format
from sheet_rag.sources.errors import SourceError
from sheet_rag.sources.xlsx_loader import column_letter
from sheet_rag.sources.xlsx_reader import SheetCell, SheetTable, read_workbook

FORMULA_NOTE = (
    "formula cells: not shown; Docling reads cached values only, so a formula is its value"
    " and an uncached formula looks blank"
)


def inspect(
    file: Annotated[Path, typer.Argument(help="Source file to inspect.")],
    sheet: Annotated[str | None, typer.Option(help="XLSX sheet name.")] = None,
) -> None:
    """Show what the loader sees: CSV lines, or the sheets and tables Docling finds."""
    try:
        lines = (
            _xlsx_lines(file, sheet) if detect_format(file) == "xlsx" else _csv_lines(file, sheet)
        )
    except SourceError as error:
        typer.echo(str(error), err=True)
        raise typer.Exit(code=1) from error
    for line in lines:
        typer.echo(line)


def _csv_lines(file: Path, sheet: str | None) -> list[str]:
    if sheet is not None:
        msg = "--sheet applies only to XLSX files"
        raise SourceError(msg)
    csv_file = read_csv(file, str(file))
    lines = [
        f"{file}: csv, {len(csv_file.records)} records",
        f"  line 1 (header): {', '.join(csv_file.header)}",
    ]
    for record in csv_file.records:
        pairs = zip(csv_file.header, record.fields, strict=False)
        lines.append(f"  line {record.line}: " + " | ".join(f"{k}={v}" for k, v in pairs))
    lines += [f"  line {line}: blank (skipped)" for line in csv_file.blank_lines]
    return lines


def _xlsx_lines(file: Path, sheet: str | None) -> list[str]:
    tables = read_workbook(file, str(file))
    sheets = list(dict.fromkeys(table.sheet for table in tables))
    if sheet is not None:
        if sheet not in sheets:
            msg = f"{file}: no table on sheet {sheet!r}; sheets with tables: {', '.join(sheets)}"
            raise SourceError(msg)
        sheets = [sheet]
    shown = [table for table in tables if table.sheet in sheets]
    lines: list[str] = [
        f"{file}: xlsx, {_count(len(shown), 'table')} on {_count(len(sheets), 'sheet')}"
    ]
    for name in sheets:
        on_sheet = [table for table in shown if table.sheet == name]
        lines.append(f"sheet {name}: {_count(len(on_sheet), 'table')}")
        for number, table in enumerate(on_sheet, start=1):
            lines += _table_lines(number, table)
    lines.append(FORMULA_NOTE)
    return lines


def _count(number: int, noun: str) -> str:
    return f"{number} {noun}" if number == 1 else f"{number} {noun}s"


def _table_lines(number: int, table: SheetTable) -> list[str]:
    grid = [[""] * table.num_cols for _ in range(table.num_rows)]
    for cell in table.cells:
        grid[cell.row][cell.column] = cell.text
    header = [cell.text for cell in table.cells if cell.header]
    header_rows = sorted({cell.row for cell in table.cells if cell.header})
    lines = [
        f"  table {number}: {_span(table)} ({table.num_rows} rows x {table.num_cols} columns)",
        f"    header guess: {_header_guess(table, header_rows, header)}",
    ]
    for offset, texts in enumerate(grid):
        lines.append(f"    row {table.top + offset + 1}: " + " | ".join(texts))
    merged = [cell for cell in table.cells if cell.row_span > 1 or cell.col_span > 1]
    lines += [f"    merged: {_cell_span(table, cell)} = {cell.text!r}" for cell in merged]
    return lines


def _header_guess(table: SheetTable, header_rows: list[int], header: list[str]) -> str:
    if not header_rows:
        return "none"
    rows = ", ".join(str(table.top + row + 1) for row in header_rows)
    return f"row {rows}: {', '.join(header)}"


def _span(table: SheetTable) -> str:
    first = f"{column_letter(table.left + 1)}{table.top + 1}"
    last = f"{column_letter(table.left + table.num_cols)}{table.top + table.num_rows}"
    return f"{first}:{last}"


def _cell_span(table: SheetTable, cell: SheetCell) -> str:
    row, column = table.worksheet_position(cell)
    last_row, last_column = row + cell.row_span - 1, column + cell.col_span - 1
    return f"{column_letter(column)}{row}:{column_letter(last_column)}{last_row}"
