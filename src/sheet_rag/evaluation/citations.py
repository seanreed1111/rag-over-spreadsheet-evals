"""Independent citation verifier (architecture §13.2).

Re-reads each cited location without the project's loaders, so a loader bug cannot vouch for
itself. CSV lines are counted the way `sed -n <line>p` counts them: split on newline, with a
trailing carriage return removed. A policy citation passes when its quote appears in the named
lines joined, with white space normalized. An XLSX citation is re-read with openpyxl
(`data_only=True`): the cited range must be one row whose cells, turned into text by this
module's own rule, equal the recorded cell values, and the quote must be those cells joined with
commas.

`CitationChecker` also names each citation's logical location, the form `expected_locations`
uses (`exposures:EXP-002`, `POL-001:3-4`), so one expectation file serves every format.
"""

from collections.abc import Iterable
from datetime import date, datetime, time
from decimal import Decimal
from pathlib import Path
from zipfile import BadZipFile

from openpyxl import load_workbook
from openpyxl.utils.cell import range_boundaries

from sheet_rag.contracts.models import (
    Citation,
    CsvLocation,
    Frozen,
    Location,
    PolicyLocation,
    RowLocation,
    TableName,
    XlsxLocation,
)
from sheet_rag.sources.manifest import Manifest


class LocationCheck(Frozen):
    """Whether one location matched its source file, and why not."""

    label: str
    passed: bool
    detail: str = ""


class CitationReport(Frozen):
    """One citation's logical location (None when it cannot be mapped) and independent check."""

    source_id: str
    logical: str | None
    check: LocationCheck


class CitationChecker(Frozen):
    """Checks citations against the files under `project_root`.

    `table_files` maps each table's source, as `table_map` names it, to its logical table.
    """

    project_root: Path
    table_files: dict[str, TableName]

    def check(self, citation: Citation) -> CitationReport:
        """The citation's logical location and the result of re-reading it."""
        return CitationReport(
            source_id=citation.source_id,
            logical=self.logical_location(citation),
            check=verify_citation(citation, self.project_root),
        )

    def logical_location(self, citation: Citation) -> str | None:
        """`<table>:<source id>` for a row, `<document>:<lines>` for a policy, else None."""
        location = citation.location
        if isinstance(location, PolicyLocation):
            return f"{Path(location.file).stem}:{location.line_start}-{location.line_end}"
        sheet = location.sheet if isinstance(location, XlsxLocation) else None
        table = self.table_files.get(source_key(location.file, sheet))
        return None if table is None else f"{table}:{citation.source_id}"

    def logical_locations(self, citations: Iterable[Citation]) -> set[str]:
        """An answer's logical locations, with each policy document's lines merged (Decision 21).

        All citations to one policy document map to one range, from the first cited line to the
        last, so POL-001 lines 3 and 4 give `POL-001:3-4`. The possible gap: if the cited lines
        were not next to each other (3 and 7), the range `3-7` would also cover lines no citation
        names. Each citation is still verified on its own, so the merge cannot hide a wrong quote.
        Unmapped citations are left out; `check` reports them.
        """
        rows: set[str] = set()
        ranges: dict[str, tuple[int, int]] = {}
        for citation in citations:
            location = citation.location
            if isinstance(location, PolicyLocation):
                document = Path(location.file).stem
                start, end = ranges.get(document, (location.line_start, location.line_end))
                ranges[document] = (
                    min(start, location.line_start),
                    max(end, location.line_end),
                )
            elif (logical := self.logical_location(citation)) is not None:
                rows.add(logical)
        return rows | {f"{doc}:{start}-{end}" for doc, (start, end) in ranges.items()}


def source_key(file: str, sheet: str | None) -> str:
    """Where a table lives: its file for CSV, `<file>!<sheet>` for XLSX."""
    return file if sheet is None else f"{file}!{sheet}"


def table_map(manifest: Manifest) -> dict[str, TableName]:
    """Each table's source key, for `CitationChecker.table_files`."""
    return {source_key(spec.file, spec.sheet): table for table, spec in manifest.tables.items()}


def verify_location(location: Location | RowLocation, project_root: Path) -> LocationCheck:
    """Check that the location's recorded text is really at that place in the file."""
    if isinstance(location, CsvLocation):
        return _verify_csv(location, project_root)
    if isinstance(location, XlsxLocation):
        return _verify_xlsx(location, project_root)
    return LocationCheck(
        label=location.label, passed=False, detail="a policy location needs its quote"
    )


def verify_citation(citation: Citation, project_root: Path) -> LocationCheck:
    """Check the location and its quote.

    The quote must be the cited line (CSV), the cells joined with commas (XLSX), or appear in the
    cited lines (policy).
    """
    location = citation.location
    if isinstance(location, PolicyLocation):
        return _verify_policy(location, citation.quote, project_root)
    check = verify_location(location, project_root)
    if not check.passed:
        return check
    if isinstance(location, CsvLocation) and citation.quote != location.raw_text:
        return LocationCheck(label=check.label, passed=False, detail="quote is not the cited line")
    if isinstance(location, XlsxLocation) and citation.quote != ",".join(location.cell_values):
        detail = "quote is not the cited cells joined with commas"
        return LocationCheck(label=check.label, passed=False, detail=detail)
    return check


def _verify_csv(location: CsvLocation, project_root: Path) -> LocationCheck:
    path = project_root / location.file
    try:
        text = path.read_bytes().decode("utf-8-sig")
    except (OSError, UnicodeDecodeError) as error:
        return LocationCheck(label=location.label, passed=False, detail=f"cannot read: {error}")
    lines = [line.removesuffix("\r") for line in text.split("\n")]
    wanted = location.raw_text.replace("\r\n", "\n").split("\n")
    first = location.line - 1
    actual = lines[first : first + len(wanted)]
    if actual != wanted:
        return LocationCheck(
            label=location.label,
            passed=False,
            detail=f"file has {actual!r}, citation has {wanted!r}",
        )
    return LocationCheck(label=location.label, passed=True)


def _verify_policy(location: PolicyLocation, quote: str, project_root: Path) -> LocationCheck:
    """The quote, white space normalized, must appear in lines `line_start` to `line_end`."""
    path = project_root / location.file
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as error:
        return LocationCheck(label=location.label, passed=False, detail=f"cannot read: {error}")
    if location.line_end > len(lines):
        detail = f"file has {len(lines)} lines, citation ends at line {location.line_end}"
        return LocationCheck(label=location.label, passed=False, detail=detail)
    cited = " ".join(" ".join(lines[location.line_start - 1 : location.line_end]).split())
    if " ".join(quote.split()) not in cited:
        detail = f"quote {quote!r} is not in the cited lines {cited!r}"
        return LocationCheck(label=location.label, passed=False, detail=detail)
    return LocationCheck(label=location.label, passed=True)


def _verify_xlsx(location: XlsxLocation, project_root: Path) -> LocationCheck:
    """Re-read `sheet!cell_range` with openpyxl and compare it cell by cell."""
    label = f"{location.file}!{location.sheet}!{location.cell_range}"  # always name the range
    try:
        min_col, min_row, max_col, max_row = range_boundaries(location.cell_range)
    except ValueError:
        return LocationCheck(label=label, passed=False, detail="not an A1 cell range")
    if min_col is None or min_row is None or max_col is None or max_row != min_row:
        return LocationCheck(label=label, passed=False, detail="a row citation covers one row")
    try:
        workbook = load_workbook(project_root / location.file, read_only=True, data_only=True)
    except (OSError, BadZipFile, KeyError, ValueError) as error:
        return LocationCheck(label=label, passed=False, detail=f"cannot read: {error}")
    try:
        if location.sheet not in workbook.sheetnames:
            return LocationCheck(label=label, passed=False, detail="the workbook has no such sheet")
        rows = workbook[location.sheet].iter_rows(
            min_row=min_row, max_row=max_row, min_col=min_col, max_col=max_col, values_only=True
        )
        actual = [_cell_text(value) for row in rows for value in row]
    finally:
        workbook.close()
    if actual != location.cell_values:
        detail = f"workbook has {actual!r}, citation has {location.cell_values!r}"
        return LocationCheck(label=label, passed=False, detail=detail)
    return LocationCheck(label=label, passed=True)


def _cell_text(value: object) -> str:
    """A cell value as text, by this module's own rule (it shares no code with the loaders).

    Text is kept as is, an empty cell is "", a whole number loses any `.0`, and a date (or a
    datetime at midnight) is ISO `YYYY-MM-DD`.
    """
    if value is None:
        return ""
    if isinstance(value, datetime) and value.time() == time():
        value = value.date()
    elif isinstance(value, float | Decimal) and _is_whole(value):
        value = int(value)
    if isinstance(value, datetime):
        return value.isoformat(sep=" ")
    if isinstance(value, date):
        return value.isoformat()
    return str(value)


def _is_whole(value: float | Decimal) -> bool:
    if isinstance(value, Decimal):
        return value.is_finite() and value == value.to_integral_value()
    return float(value).is_integer()
