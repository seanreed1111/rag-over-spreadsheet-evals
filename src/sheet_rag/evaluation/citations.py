"""Independent citation verifier (architecture §13.2).

Re-reads each cited location without the project's loaders, so a loader bug cannot vouch for
itself. CSV lines are counted the way `sed -n <line>p` counts them: split on newline, with a
trailing carriage return removed. XLSX (lesson 6) and policy (lesson 4) checks come later.

`CitationChecker` also names each citation's logical location, the form `expected_locations`
uses (`exposures:EXP-002`, `POL-001:3-4`), so one expectation file serves every format.
"""

from pathlib import Path

from sheet_rag.contracts.models import (
    Citation,
    CsvLocation,
    Frozen,
    Location,
    PolicyLocation,
    RowLocation,
    TableName,
)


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

    `table_files` maps each source file, as the manifest names it, to its logical table.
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
        if isinstance(location, CsvLocation):
            table = self.table_files.get(location.file)
            return None if table is None else f"{table}:{citation.source_id}"
        if isinstance(location, PolicyLocation):
            return f"{Path(location.file).stem}:{location.line_start}-{location.line_end}"
        return None  # XLSX locations are mapped in lesson 6


def verify_location(location: Location | RowLocation, project_root: Path) -> LocationCheck:
    """Check that the location's recorded text is really at that place in the file."""
    if isinstance(location, CsvLocation):
        return _verify_csv(location, project_root)
    return LocationCheck(
        label=location.label, passed=False, detail=f"no verifier for {location.kind} yet"
    )


def verify_citation(citation: Citation, project_root: Path) -> LocationCheck:
    """Check the location, and for CSV that the quote is the cited line itself."""
    check = verify_location(citation.location, project_root)
    location = citation.location
    if check.passed and isinstance(location, CsvLocation) and citation.quote != location.raw_text:
        return LocationCheck(label=check.label, passed=False, detail="quote is not the cited line")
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
