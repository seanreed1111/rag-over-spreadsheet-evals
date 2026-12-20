"""Independent citation verifier (architecture §13.2).

Re-reads each cited location without the project's loaders, so a loader bug cannot vouch for
itself. CSV lines are counted the way `sed -n <line>p` counts them: split on newline, with a
trailing carriage return removed. XLSX (lesson 6) and policy (lesson 4) checks come later.
"""

from pathlib import Path

from sheet_rag.contracts.models import Citation, CsvLocation, Frozen, Location, RowLocation


class LocationCheck(Frozen):
    """Whether one location matched its source file, and why not."""

    label: str
    passed: bool
    detail: str = ""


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
