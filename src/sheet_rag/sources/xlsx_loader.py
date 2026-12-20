"""Load one logical table from a workbook read by Docling (architecture §8.4).

The loader works on the `SheetTable` contracts from `sources.xlsx_reader`, never on Docling's
own objects. Cell ranges come from Step 43's coordinate rule (`docs/docling-findings.md`). Each
row carries `provenance_status="verified"`, which §7.2 allows because the openpyxl oracle in
`sources/tests/test_xlsx_oracle.py` re-reads every range the loader gives, for tables at A1 and
away from it (Decision 30). A change to the coordinate rule must keep that test passing.
"""

import re

from sheet_rag.contracts.models import Frozen, SourceRow, TableName, XlsxLocation
from sheet_rag.sources.errors import SourceError
from sheet_rag.sources.headers import check_header
from sheet_rag.sources.manifest import TableSpec
from sheet_rag.sources.xlsx_reader import SheetCell, SheetTable

A1_RANGE = re.compile(r"^([A-Z]{1,3})([1-9][0-9]*):([A-Z]{1,3})([1-9][0-9]*)$")


class CellBox(Frozen):
    """A rectangle of worksheet cells, 1-based and inclusive."""

    min_row: int
    min_col: int
    max_row: int
    max_col: int


class XlsxLoad(Frozen):
    """The rows of one logical table, and the worksheet rows skipped because they were blank."""

    sheet: str
    rows: list[SourceRow]
    blank_rows: list[int]


def column_letter(column: int) -> str:
    """The A1 letters of a 1-based column number: 1 is A, 27 is AA."""
    letters = ""
    while column > 0:
        column, remainder = divmod(column - 1, 26)
        letters = chr(ord("A") + remainder) + letters
    return letters


def column_number(letters: str) -> int:
    """The 1-based column number of A1 letters: A is 1, AA is 27."""
    number = 0
    for letter in letters:
        number = number * 26 + ord(letter) - ord("A") + 1
    return number


def parse_range(text: str, where: str) -> CellBox:
    """Parse an A1 range such as `B3:D7`; the first corner must be the top-left one."""
    match = A1_RANGE.match(text)
    if match is None:
        msg = f"{where}: range {text!r} is not an A1 range such as B3:D7"
        raise SourceError(msg)
    first_col, first_row, last_col, last_row = match.groups()
    box = CellBox(
        min_row=int(first_row),
        min_col=column_number(first_col),
        max_row=int(last_row),
        max_col=column_number(last_col),
    )
    if box.min_row > box.max_row or box.min_col > box.max_col:
        msg = f"{where}: range {text!r} must run from its top-left to its bottom-right cell"
        raise SourceError(msg)
    return box


def load_xlsx(
    workbook: list[SheetTable],
    *,
    table: TableName,
    spec: TableSpec,
    columns: tuple[str, ...],
) -> XlsxLoad:
    """Load one logical table: pick its sheet table, check the header, build one row per record."""
    if spec.sheet is None:
        msg = f"{spec.file}: an XLSX table needs `sheet` in the manifest"
        raise SourceError(msg)
    where = f"{spec.file}!{spec.sheet}"
    found = _pick_table(workbook, spec, spec.sheet, where)
    header_offset = 0 if spec.header_row is None else spec.header_row - 1 - found.top
    grid = _grid(found, where)
    header = grid[header_offset]
    header_row = found.top + header_offset + 1
    check_header(header, columns, f"{where} row {header_row}")
    rows: list[SourceRow] = []
    blank_rows: list[int] = []
    for offset in range(header_offset + 1, found.num_rows):
        worksheet_row = found.top + offset + 1
        texts = grid[offset]
        if not any(text.strip() for text in texts):
            blank_rows.append(worksheet_row)
            continue
        location = XlsxLocation(
            file=spec.file,
            sheet=spec.sheet,
            cell_range=_row_range(found, worksheet_row),
            cell_values=texts,
            provenance_status="verified",
        )
        values = dict(zip(header, texts, strict=True))
        rows.append(SourceRow(table=table, values=values, location=location))
    return XlsxLoad(sheet=spec.sheet, rows=rows, blank_rows=blank_rows)


def _pick_table(workbook: list[SheetTable], spec: TableSpec, sheet: str, where: str) -> SheetTable:
    on_sheet = [found for found in workbook if found.sheet == sheet]
    if not on_sheet:
        msg = f"{where}: the workbook has no table on sheet {sheet!r}"
        raise SourceError(msg)
    candidates = on_sheet
    if spec.cell_range is not None:
        box = parse_range(spec.cell_range, where)
        candidates = [found for found in candidates if _inside(_box(found), box)]
    if spec.header_row is not None:
        header_row = spec.header_row
        candidates = [
            found for found in candidates if found.top < header_row <= found.top + found.num_rows
        ]
    if len(candidates) != 1:
        narrowed = f"range {spec.cell_range!r}, header_row {spec.header_row!r}"
        msg = (
            f"{where}: expected one table ({narrowed}), found {len(candidates)}"
            f" of the sheet's {len(on_sheet)}; give `range` to choose one"
        )
        raise SourceError(msg)
    return candidates[0]


def _grid(found: SheetTable, where: str) -> list[list[str]]:
    """The table's texts by row and column; a merged cell is refused, never guessed."""
    grid = [[""] * found.num_cols for _ in range(found.num_rows)]
    for cell in found.cells:
        if cell.row_span > 1 or cell.col_span > 1:
            msg = f"{where}!{_cell_range(found, cell)}: merged cells cannot be loaded as data"
            raise SourceError(msg)
        grid[cell.row][cell.column] = cell.text
    return grid


def _box(found: SheetTable) -> CellBox:
    return CellBox(
        min_row=found.top + 1,
        min_col=found.left + 1,
        max_row=found.top + found.num_rows,
        max_col=found.left + found.num_cols,
    )


def _inside(inner: CellBox, outer: CellBox) -> bool:
    return (
        outer.min_row <= inner.min_row
        and outer.min_col <= inner.min_col
        and inner.max_row <= outer.max_row
        and inner.max_col <= outer.max_col
    )


def _row_range(found: SheetTable, worksheet_row: int) -> str:
    first = column_letter(found.left + 1)
    last = column_letter(found.left + found.num_cols)
    return f"{first}{worksheet_row}:{last}{worksheet_row}"


def _cell_range(found: SheetTable, cell: SheetCell) -> str:
    row, column = found.worksheet_position(cell)
    last_row, last_column = row + cell.row_span - 1, column + cell.col_span - 1
    return f"{column_letter(column)}{row}:{column_letter(last_column)}{last_row}"
