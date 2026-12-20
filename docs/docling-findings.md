# Docling findings

These are answers to section 24's Docling questions. They come from the installed packages, not
from memory: **docling 2.159.1**, **docling-core 2.110.0** and **openpyxl 3.1.5**, probed on
2026-12-20 (Step 43). The XLSX loader (Steps 44 and 45) relies only on what is written here,
and each behavior it depends on cites this file. Re-run the probes after upgrading Docling.

## How the probes ran

Two throwaway scripts in the session scratchpad, never committed. They built small workbooks
with openpyxl, one per question, converted each with `DocumentConverter().convert(path)` and
printed the native `DoclingDocument`: its pages, groups, texts and tables, and for each table its
provenance and every `TableCell`. They ran the same way on `practice.xlsx` (built by `sheet-rag
fixtures build`) and on `data/snapshots.csv`. The workbooks:

- `blanks.xlsx`: a table split by a blank row and a blank column, and one empty cell inside a
  table.
- `title.xlsx`: a title in B2, a blank row 3, then a header on row 4 from column B.
- `merged.xlsx`: a title merged across A1:C1 above a header.
- `merged_data.xlsx`: a data cell merged across A2:B2 inside a table.
- `formulas.xlsx`: a column holding only formulas, with no cached value.
- `f_raw.xlsx` and `f_cached.xlsx`: the same formula next to plain text, without and with a
  cached value. openpyxl cannot write a cached value, so the probe added `<v>250</v>` to the
  sheet XML by hand.
- `typed.xlsx`: integers, floats, a date, a datetime, `#,##0.00`, a large float and text
  `"1,500,000"`.
- `hidden.xlsx`: a visible sheet and a hidden sheet.
- `offset_table.xlsx`: one table starting at C5.
- `odd.xlsx`: a padded string, an empty string, booleans and the text `"007"`.
- `bad.xlsx`: a text file with an `.xlsx` name, and a path that does not exist.

The scripts ran with networking switched off (`unshare -rn`), and every conversion succeeded.

## Answers

### No models and no network

Converting XLSX and CSV needs no model download and no network: every conversion succeeded
inside a network namespace with no interfaces. Each workbook converted in under 0.1 s.

### Sheets are groups and pages

Each worksheet becomes a group with `label == GroupLabel.SHEET` and `name` equal to the sheet
name. Its children are the sheet's tables, and any text items, in sheet order. Each sheet is
also a page: `doc.pages` has one page per sheet, numbered from 1 in workbook order. A sheet's
items carry that `page_no` in their provenance. The page's `size` is the used area in cells
(width = columns, height = rows). `practice.xlsx` gave four groups named `exposures`,
`counterparty_map`, `snapshots` and `user_desks`, on pages 1 to 4.

**Rule used by the loader:** find a sheet by its group `name`, never by page number, and take
the tables among that group's children.

### Tables are split by blank rows and blank columns

A sheet yields one table per block of non-empty cells. A fully blank row or a fully blank
column ends a table. In `blanks.xlsx`, a blank row 3 and a blank column C split the cells into
three tables. The rows below the blank row became a table of their own, whose first data row
was taken as its header. A lone title cell (`title.xlsx`, B2) also becomes a one-cell table.
Each sheet of `practice.xlsx` is a single table.

This bears on lesson 7: a table with blank rows inside it arrives as several tables (Decision
27).

### Cell offsets are zero-based and table-relative, and provenance places the table

Every `TableCell` has `start_row_offset_idx`, `end_row_offset_idx`, `start_col_offset_idx` and
`end_col_offset_idx`. They are zero-based, end-exclusive, and relative to the table's top-left
cell: in `offset_table.xlsx` the header in C5 has row 0 and column 0. Cells have no `bbox`.

The table's `prov[0]` holds the position on the sheet. `page_no` is the sheet. `bbox` has
`coord_origin == TOPLEFT`, and its values are zero-based cell indices on the worksheet:
`l` is the first column, `t` the first row, and `r` and `b` the column and row just past the
table. The table at C5:D6 gave `l=2, t=4, r=4, b=6`. Title cells and other text items carry the
same kind of `bbox`.

**Rule for worksheet coordinates.** A cell's 1-based worksheet row is
`int(bbox.t) + start_row_offset_idx + 1`, and its 1-based column is
`int(bbox.l) + start_col_offset_idx + 1`. For C5:D6 the header's first cell is row 4 + 0 + 1 = 5,
column 2 + 0 + 1 = 3, which is C5. For `practice.xlsx`, every table has `l = t = 0`, so EXP-002
(table row 2) is worksheet row 3 and the record spans `A3:E3`. Step 49 checks this rule against
openpyxl for every row before the loader may mark ranges `verified`.

### Blank cells are kept

An empty cell inside a table's block is kept as a `TableCell` with `text == ""`. This is true
in `blanks.xlsx`, `merged.xlsx` and `merged_data.xlsx`, and for an empty string in `odd.xlsx`.
Every grid position has a cell, so `data.grid` is always complete.

### Merged cells

A merged cell above a table (`merged.xlsx`, A1:C1) is not part of the table. It becomes a text
item (`label == text`) whose `bbox` covers the merged range (`l=0, t=0, r=3, b=1`). The table
starts on the next row with `t=1`.

A merged cell inside a table (`merged_data.xlsx`, A2:B2) becomes one `TableCell` with
`col_span == 2` and column offsets 0 to 2. In `data.grid`, both positions it covers point to that
one cell, so its text appears twice and both entries have `start_col_offset_idx == 0`.

**Rule used by the loader:** read `data.table_cells`, not `data.grid`, so that a spanned cell is
counted once. A data row with a span is a merged cell inside the data.

### Formulas: the cached value, or an empty cell

Docling opens workbooks with openpyxl's `data_only=True` (`msexcel_backend.py`, `_load_workbook`),
so a formula cell gives its cached value, never the formula. In `f_cached.xlsx`, `=250` with a
cached 250 came through as `"250"`.

A formula with no cached value comes through as an empty cell (`text == ""`), exactly like a
blank cell. If a whole column or row holds only such formulas, it is not part of the table at
all: in `formulas.xlsx` the table was just the header cell. Docling therefore cannot tell an
uncached formula from a blank cell. Section 15.4 expects `formula_uncached.xlsx` to fail with
the cell named, and that needs a check outside Docling (Decision 26).

### Numbers, dates and text

Cells come through as display text, never as Excel serial numbers. Strings are returned exactly
as stored, so `"1,500,000"`, `"007"` and `" padded "` are unchanged, padding included. An
integer comes back as `"1500000"`. A whole float comes back as `"250"`, so `250.0` loses its
`.0`. Other floats use Python's `str`, giving `"0.1"` and `"1.5e+16"`. A date cell came back as
`"2026-12-31"` and a datetime as `"2026-09-30 12:00:00"`. Booleans come back as `"True"` and
`"False"`.

The backend applies only the number formats it recognizes and falls back to `str(value)` for any
it does not. In this probe `1234.5` under `#,##0.00` came through as `"1234.5"`. For
`practice.xlsx` none of this matters: every cell is a string in the Text format, so every value
reads exactly as the CSV has it. Lesson 7's `typed_cells.xlsx` relies on the normalizers, not on
Docling's formatting.

### Hidden sheets are included and not marked

The hidden sheet in `hidden.xlsx` came through like a visible one: a group named `secret` on
page 2, with its table. Nothing in the group or the table marks it as hidden. The loader picks
tables only from sheets named in the manifest, so a hidden sheet is ignored unless the manifest
names it, as section 15.4 expects. Whether a named sheet is hidden can only be learned from
openpyxl.

### Header flags only mark the first row

Every table's first row has `column_header == True`, and every other cell has
`column_header == False` and `row_header == False`. Docling does not detect headers. It flags
row 0 even when that row is a title, as with `"Title here"`, or data, as with the `3, 4` row in
`blanks.xlsx`.

**Rule used by the loader:** the header is the first row of the chosen table, or the row given
by `header_row`. It is checked against the declared columns, never trusted because of the flag.

### Files that cannot be converted

A file that is not a workbook (`bad.xlsx`) makes `convert(path)` raise
`docling.exceptions.ConversionError` ("Conversion failed for: <path> with status: failure"). It
also logs "Input document … is not valid." at ERROR level. With `raises_on_error=False` it returns
a result whose `status` is `ConversionStatus.FAILURE`. A path that does not exist raises
`FileNotFoundError` either way. The reader catches both and raises `SourceError` naming the file.

### The CSV path, for comparison

Converting `data/snapshots.csv` gives one table parented to `#/body`, with no groups, no pages
and empty `prov`. Its offsets and `column_header` flags match the XLSX case (row 0 flagged). The
project keeps its own CSV loader, which gives exact line numbers that Docling's CSV path does
not.

## What this changes in the plan

Section 8.4's plan holds. Cells can be mapped to worksheet coordinates by a rule (above), so Step
45 builds real cell ranges, and Step 49 can verify them and switch the status to `verified`.
Two findings change lesson 7's expectations and are recorded as unresolved decisions:

- **Decision 26:** Docling cannot tell an uncached formula from a blank cell.
- **Decision 27:** blank rows split a table.
