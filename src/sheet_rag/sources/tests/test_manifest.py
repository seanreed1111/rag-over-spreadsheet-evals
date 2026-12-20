"""Tests for parsing the sources manifest."""

from pathlib import Path

import pytest

from sheet_rag.sources.errors import SourceError
from sheet_rag.sources.manifest import load_manifest

TABLES = """
[tables.exposures]
file = "e.csv"
[tables.counterparty_map]
file = "c.csv"
[tables.snapshots]
file = "s.csv"
[tables.user_desks]
file = "u.csv"
[policies]
dir = "policies"
"""


def _manifest(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "sources.toml"
    path.write_text(text, encoding="utf-8")
    return path


def test_project_manifest_declares_every_table(pytestconfig: pytest.Config) -> None:
    manifest = load_manifest(pytestconfig.rootpath / "sources.toml")
    assert manifest.tables["exposures"].file == "data/exposures.csv"
    assert manifest.policies.dir == "data/policies"
    assert set(manifest.tables) == {"exposures", "counterparty_map", "snapshots", "user_desks"}


def test_xlsx_entry_may_name_sheet_header_row_and_range(tmp_path: Path) -> None:
    text = TABLES.replace(
        'file = "c.csv"', 'file = "b.xlsx"\nsheet = "map"\nheader_row = 3\nrange = "B3:D7"'
    )
    spec = load_manifest(_manifest(tmp_path, text)).tables["counterparty_map"]
    assert (spec.sheet, spec.header_row, spec.cell_range) == ("map", 3, "B3:D7")


def test_csv_entry_rejects_sheet_options(tmp_path: Path) -> None:
    text = TABLES.replace('file = "e.csv"', 'file = "e.csv"\nsheet = "exposures"')
    with pytest.raises(SourceError, match="apply only to XLSX"):
        load_manifest(_manifest(tmp_path, text))


def test_missing_table_is_an_error(tmp_path: Path) -> None:
    text = TABLES.replace('[tables.user_desks]\nfile = "u.csv"\n', "")
    with pytest.raises(SourceError, match="does not declare tables"):
        load_manifest(_manifest(tmp_path, text))


def test_unknown_table_or_key_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(SourceError, match="invalid manifest"):
        load_manifest(_manifest(tmp_path, TABLES + '[tables.trades]\nfile = "t.csv"\n'))


def test_bad_toml_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(SourceError, match="invalid manifest"):
        load_manifest(_manifest(tmp_path, "[tables\n"))
