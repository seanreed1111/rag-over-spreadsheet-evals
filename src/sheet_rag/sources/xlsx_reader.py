"""Read a workbook's tables with Docling, as plain contracts (architecture §8.4).

This module is the only place that touches Docling's object model. The XLSX loader works with
the `SheetTable` and `SheetCell` contracts below, so a Docling upgrade changes one module. Every
Docling behavior relied on here is recorded in `docs/docling-findings.md` (Docling 2.159.1);
the section names in the comments point there.
"""

from pathlib import Path

from docling.datamodel.base_models import ConversionStatus, InputFormat
from docling.document_converter import DocumentConverter
from docling.exceptions import ConversionError
from docling_core.types.doc import DoclingDocument, GroupItem, GroupLabel, TableItem
from pydantic import Field

from sheet_rag.contracts.models import Frozen
from sheet_rag.sources.errors import SourceError


class SheetCell(Frozen):
    """One table cell: zero-based offsets within its table, its display text and its span."""

    row: int = Field(ge=0)
    column: int = Field(ge=0)
    text: str
    header: bool
    row_span: int = Field(ge=1)
    col_span: int = Field(ge=1)


class SheetTable(Frozen):
    """One block of cells on a named sheet, and where its top-left cell sits on the sheet.

    `top` and `left` are zero-based worksheet indices (row 0 is row 1, column 0 is column A).
    """

    sheet: str
    top: int = Field(ge=0)
    left: int = Field(ge=0)
    num_rows: int = Field(ge=0)
    num_cols: int = Field(ge=0)
    cells: list[SheetCell]

    def worksheet_position(self, cell: SheetCell) -> tuple[int, int]:
        """The 1-based worksheet (row, column) of a cell's top-left corner.

        "Cell offsets are zero-based and table-relative, and provenance places the table".
        """
        return self.top + cell.row + 1, self.left + cell.column + 1


def read_workbook(path: Path, display_path: str) -> list[SheetTable]:
    """Convert a workbook and return every table, sheet by sheet in workbook order."""
    converter = DocumentConverter(allowed_formats=[InputFormat.XLSX])
    try:
        result = converter.convert(path)
    except (ConversionError, FileNotFoundError) as error:
        # "Files that cannot be converted": ConversionError, or FileNotFoundError if missing.
        msg = f"{display_path}: Docling could not read the workbook ({type(error).__name__})"
        raise SourceError(msg) from error
    if result.status is not ConversionStatus.SUCCESS:
        msg = f"{display_path}: Docling could not read the whole workbook ({result.status.value})"
        raise SourceError(msg)
    return _tables(result.document, display_path)


def _tables(document: DoclingDocument, display_path: str) -> list[SheetTable]:
    tables: list[SheetTable] = []
    # "Sheets are groups and pages": a sheet is a SHEET group named after it, holding its tables.
    for group in document.groups:
        if group.label is not GroupLabel.SHEET:
            continue
        tables += [
            _sheet_table(item, group, display_path)
            for item in (child.resolve(document) for child in group.children)
            if isinstance(item, TableItem)
        ]
    return tables


def _sheet_table(item: TableItem, group: GroupItem, display_path: str) -> SheetTable:
    if not item.prov:
        msg = f"{display_path}: sheet {group.name!r} has a table with no position on the sheet"
        raise SourceError(msg)
    bbox = item.prov[0].bbox
    cells = [
        SheetCell(
            row=cell.start_row_offset_idx,
            column=cell.start_col_offset_idx,
            text=cell.text,
            header=cell.column_header,
            row_span=cell.row_span,
            col_span=cell.col_span,
        )
        # "Merged cells": table_cells holds a spanned cell once; data.grid repeats it.
        for cell in item.data.table_cells
    ]
    return SheetTable(
        sheet=group.name,
        top=int(bbox.t),
        left=int(bbox.l),
        num_rows=item.data.num_rows,
        num_cols=item.data.num_cols,
        cells=cells,
    )
