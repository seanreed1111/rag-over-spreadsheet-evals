"""Tests for the independent citation verifier."""

from datetime import date, datetime
from pathlib import Path

import pytest
from openpyxl import Workbook, load_workbook

from sheet_rag.contracts.models import (
    Citation,
    CsvLocation,
    PolicyLocation,
    TableName,
    XlsxLocation,
)
from sheet_rag.evaluation.citations import (
    CitationChecker,
    table_map,
    verify_citation,
    verify_location,
)
from sheet_rag.evaluation.xlsx_fixtures import build_practice
from sheet_rag.ingest.pipeline import ingest
from sheet_rag.sources.manifest import load_manifest
from sheet_rag.sources.policy_loader import load_policies
from sheet_rag.tests.builders import EXP_002_LINE, csv_citation


def test_every_loaded_row_location_verifies(pytestconfig: pytest.Config) -> None:
    root = pytestconfig.rootpath
    tables = ingest(root / "sources.toml").tables
    assert tables is not None
    checks = [verify_location(location, root) for location in tables.locations()]
    assert len(checks) == 11
    assert all(check.passed for check in checks), [c.detail for c in checks if not c.passed]


def test_wrong_line_or_text_fails(pytestconfig: pytest.Config) -> None:
    root = pytestconfig.rootpath
    moved = CsvLocation(file="data/exposures.csv", line=4, raw_text=EXP_002_LINE)
    assert not verify_location(moved, root).passed
    past_end = CsvLocation(file="data/exposures.csv", line=99, raw_text=EXP_002_LINE)
    assert not verify_location(past_end, root).passed


def test_multiline_record_and_crlf(tmp_path: Path) -> None:
    (tmp_path / "t.csv").write_bytes(b'id,note\r\nA,"one\r\ntwo"\r\n')
    location = CsvLocation(file="t.csv", line=2, raw_text='A,"one\r\ntwo"')
    assert verify_location(location, tmp_path).passed


def test_citation_quote_must_be_the_cited_line(pytestconfig: pytest.Config) -> None:
    root = pytestconfig.rootpath
    assert verify_citation(csv_citation(), root).passed
    tampered = csv_citation().model_copy(update={"quote": "EXP-002 ... 0 USD"})
    assert verify_citation(tampered, root).detail == "quote is not the cited line"


def test_missing_files_fail(tmp_path: Path) -> None:
    missing = CsvLocation(file="gone.csv", line=2, raw_text="x")
    assert "cannot read" in verify_location(missing, tmp_path).detail
    assert "cannot read" in verify_citation(_policy("Any.", 3, 3), tmp_path).detail


def _policy(quote: str, line_start: int, line_end: int, doc: str = "POL-001") -> Citation:
    location = PolicyLocation(
        file=f"data/policies/{doc}.md", line_start=line_start, line_end=line_end
    )
    return Citation(source_id=doc, location=location, quote=quote)


def test_every_policy_chunk_verifies(pytestconfig: pytest.Config) -> None:
    root = pytestconfig.rootpath
    chunks = load_policies(root, "data/policies")
    assert [verify_citation(c.citation, root).passed for c in chunks] == [True] * len(chunks)


def test_a_sentence_split_across_lines_verifies(pytestconfig: pytest.Config) -> None:
    quote = (
        "A counterparty with no rows in a complete snapshot has no reported exposure for that date."
    )
    assert verify_citation(_policy(quote, 3, 4, "POL-002"), pytestconfig.rootpath).passed


def test_a_policy_quote_not_in_its_lines_fails(pytestconfig: pytest.Config) -> None:
    thousands = "Amounts stored in thousands must be multiplied by 1,000."
    check = verify_citation(_policy(thousands, 3, 3), pytestconfig.rootpath)
    assert not check.passed
    assert "is not in the cited lines 'Exposure is reported in US dollars" in check.detail


def test_a_policy_range_past_the_end_fails(pytestconfig: pytest.Config) -> None:
    check = verify_citation(_policy("Any.", 4, 9), pytestconfig.rootpath)
    assert check.detail == "file has 4 lines, citation ends at line 9"


def test_a_policy_location_alone_cannot_be_verified(pytestconfig: pytest.Config) -> None:
    location = PolicyLocation(file="data/policies/POL-001.md", line_start=3, line_end=3)
    assert verify_location(location, pytestconfig.rootpath).detail == (
        "a policy location needs its quote"
    )


TABLE_FILES: dict[str, TableName] = {
    "data/exposures.csv": "exposures",
    "data/snapshots.csv": "snapshots",
}
SNAP_LINE = "2026-12-31,SNAP-2026-12-31"


@pytest.fixture
def checker(pytestconfig: pytest.Config) -> CitationChecker:
    return CitationChecker(project_root=pytestconfig.rootpath, table_files=TABLE_FILES)


def test_a_row_citation_maps_to_its_table_and_passes(checker: CitationChecker) -> None:
    report = checker.check(csv_citation())
    assert report.logical == "exposures:EXP-002"
    assert report.check.passed


def test_the_snapshot_citation_maps_to_the_snapshots_table(checker: CitationChecker) -> None:
    location = CsvLocation(file="data/snapshots.csv", line=3, raw_text=SNAP_LINE)
    citation = Citation(source_id="SNAP-2026-12-31", location=location, quote=SNAP_LINE)
    report = checker.check(citation)
    assert report.logical == "snapshots:SNAP-2026-12-31"
    assert report.check.passed


def test_a_policy_citation_maps_to_its_document_and_lines(checker: CitationChecker) -> None:
    location = PolicyLocation(file="data/policies/POL-001.md", line_start=3, line_end=3)
    citation = Citation(source_id="POL-001", location=location, quote="Any sentence.")
    assert checker.logical_location(citation) == "POL-001:3-3"


def test_files_outside_the_manifest_and_xlsx_are_unmapped(checker: CitationChecker) -> None:
    elsewhere = csv_citation().model_copy(
        update={"location": CsvLocation(file="data/other.csv", line=3, raw_text=EXP_002_LINE)}
    )
    assert checker.logical_location(elsewhere) is None
    xlsx = XlsxLocation(
        file="book.xlsx",
        sheet="Exposures",
        cell_range="A3:E3",
        cell_values=EXP_002_LINE.split(","),
        provenance_status="verified",
    )
    citation = Citation(source_id="EXP-002", location=xlsx, quote=EXP_002_LINE)
    assert checker.logical_location(citation) is None


def test_a_quote_that_is_not_the_line_fails_the_check(checker: CitationChecker) -> None:
    citation = csv_citation().model_copy(update={"quote": "EXP-002 was 0"})
    report = checker.check(citation)
    assert report.logical == "exposures:EXP-002"
    assert not report.check.passed
    assert report.check.detail == "quote is not the cited line"


def test_one_documents_policy_lines_merge_into_one_location(checker: CitationChecker) -> None:
    ka5 = [
        _policy("Amounts stored in thousands must be multiplied by 1,000.", 4, 4),
        _policy("Exposure is reported in US dollars as of the snapshot date.", 3, 3),
    ]
    assert checker.logical_locations(ka5) == {"POL-001:3-4"}
    x5 = [_policy("Collateral haircuts apply to the watchlist only.", 3, 4, "POL-003")]
    assert checker.logical_locations(x5) == {"POL-003:3-4"}


def test_rows_and_two_documents_each_keep_their_own_location(checker: CitationChecker) -> None:
    citations = [
        csv_citation(),
        _policy("Any.", 3, 3),
        _policy("Any.", 3, 4, "POL-002"),
        csv_citation(line=3).model_copy(
            update={"location": CsvLocation(file="elsewhere.csv", line=3, raw_text="x")}
        ),
    ]
    assert checker.logical_locations(citations) == {
        "exposures:EXP-002",
        "POL-001:3-3",
        "POL-002:3-4",
    }


# --- XLSX: re-read with openpyxl -------------------------------------------------------------

EXP_002_CELLS = EXP_002_LINE.split(",")


@pytest.fixture
def book(pytestconfig: pytest.Config, tmp_path: Path) -> Path:
    """A project folder holding practice.xlsx as `book.xlsx`."""
    built = build_practice(pytestconfig.rootpath / "data", tmp_path)
    built.rename(tmp_path / "book.xlsx")
    return tmp_path


def _xlsx(
    cell_range: str = "A3:E3", sheet: str = "exposures", cells: list[str] | None = None
) -> Citation:
    location = XlsxLocation(
        file="book.xlsx",
        sheet=sheet,
        cell_range=cell_range,
        cell_values=EXP_002_CELLS if cells is None else cells,
        provenance_status="table_level",
    )
    return Citation(source_id="EXP-002", location=location, quote=",".join(location.cell_values))


def test_an_xlsx_citation_maps_to_its_table_and_passes(book: Path) -> None:
    checker = CitationChecker(project_root=book, table_files={"book.xlsx!exposures": "exposures"})
    report = checker.check(_xlsx())
    assert report.logical == "exposures:EXP-002"
    assert report.check.passed, report.check.detail
    assert report.check.label == "book.xlsx!exposures!A3:E3"


@pytest.mark.parametrize(
    ("citation", "detail"),
    [
        (_xlsx("A4:E4"), "workbook has ['EXP-003'"),
        (_xlsx(sheet="Exposures"), "the workbook has no such sheet"),
        (_xlsx("A3:E4"), "a row citation covers one row"),
        (_xlsx("not a range"), "not an A1 cell range"),
        (_xlsx(cells=["EXP-002", "CP-001", "2026-12-31", "1500001", "USD"]), "workbook has"),
    ],
)
def test_a_wrong_xlsx_citation_fails_with_a_clear_detail(
    book: Path, citation: Citation, detail: str
) -> None:
    check = verify_citation(citation, book)
    assert not check.passed
    assert detail in check.detail


def test_a_changed_cell_fails(book: Path) -> None:
    workbook = load_workbook(book / "book.xlsx")
    workbook["exposures"]["D3"] = "1600000"
    workbook.save(book / "book.xlsx")
    check = verify_citation(_xlsx(), book)
    assert not check.passed
    assert "'1600000'" in check.detail


def test_an_xlsx_quote_must_be_the_cells_joined(book: Path) -> None:
    citation = _xlsx().model_copy(update={"quote": "EXP-002 was 1500000"})
    check = verify_citation(citation, book)
    assert check.detail == "quote is not the cited cells joined with commas"


def test_a_missing_workbook_cannot_be_read(tmp_path: Path) -> None:
    check = verify_citation(_xlsx(), tmp_path)
    assert not check.passed
    assert check.detail.startswith("cannot read:")


def test_typed_cells_compare_as_text(tmp_path: Path) -> None:
    workbook = Workbook()
    sheet = workbook.active
    assert sheet is not None
    sheet.title = "t"
    midnight = datetime.fromisoformat("2026-09-30T00:00")
    sheet.append([1500000, 250.0, 0.5, date(2026, 12, 31), midnight, None, "x"])
    workbook.save(tmp_path / "book.xlsx")
    cells = ["1500000", "250", "0.5", "2026-12-31", "2026-09-30", "", "x"]
    assert verify_citation(_xlsx("A1:G1", "t", cells), tmp_path).passed


def test_table_map_keys_xlsx_tables_by_file_and_sheet(pytestconfig: pytest.Config) -> None:
    root = pytestconfig.rootpath
    xlsx = table_map(load_manifest(root / "sources.xlsx.toml"))
    assert xlsx["artifacts/fixtures/xlsx/practice.xlsx!exposures"] == "exposures"
    assert len(xlsx) == 4
    assert table_map(load_manifest(root / "sources.toml"))["data/exposures.csv"] == "exposures"
