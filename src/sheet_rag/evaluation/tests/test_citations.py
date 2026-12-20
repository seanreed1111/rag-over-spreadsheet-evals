"""Tests for the independent citation verifier."""

from pathlib import Path

import pytest

from sheet_rag.contracts.models import (
    Citation,
    CsvLocation,
    PolicyLocation,
    TableName,
    XlsxLocation,
)
from sheet_rag.evaluation.citations import CitationChecker, verify_citation, verify_location
from sheet_rag.ingest.pipeline import ingest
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


def test_missing_file_and_unsupported_kinds_fail(tmp_path: Path) -> None:
    missing = CsvLocation(file="gone.csv", line=2, raw_text="x")
    assert "cannot read" in verify_location(missing, tmp_path).detail
    policy = Citation(
        source_id="POL-001",
        location=PolicyLocation(file="data/policies/POL-001.md", line_start=3, line_end=4),
        quote="Exposure is reported in US dollars as of the snapshot date.",
    )
    assert verify_citation(policy, tmp_path).detail == "no verifier for policy yet"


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
