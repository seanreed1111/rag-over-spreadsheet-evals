"""Tests for format detection by content."""

from pathlib import Path

import pytest

from sheet_rag.sources import detect
from sheet_rag.sources.detect import detect_format
from sheet_rag.sources.errors import SourceError


def _file(tmp_path: Path, name: str, content: bytes) -> Path:
    path = tmp_path / name
    path.write_bytes(content)
    return path


def test_text_csv_is_csv(tmp_path: Path) -> None:
    assert detect_format(_file(tmp_path, "a.csv", b"x,y\n1,2\n")) == "csv"


def test_zip_container_named_xlsx_is_xlsx(tmp_path: Path) -> None:
    assert detect_format(_file(tmp_path, "a.xlsx", b"PK\x03\x04rest")) == "xlsx"


def test_extension_must_agree_with_content(tmp_path: Path) -> None:
    with pytest.raises(SourceError, match="content is xlsx but the extension says csv"):
        detect_format(_file(tmp_path, "a.csv", b"PK\x03\x04rest"))
    with pytest.raises(SourceError, match="content is csv but the extension says xlsx"):
        detect_format(_file(tmp_path, "b.xlsx", b"x,y\n"))


@pytest.mark.parametrize("name", ["a.xls", "a.xlsm", "A.XLSM"])
def test_legacy_and_macro_workbooks_are_rejected(tmp_path: Path, name: str) -> None:
    with pytest.raises(SourceError, match="not supported"):
        detect_format(_file(tmp_path, name, b"PK\x03\x04"))


def test_non_utf8_bytes_are_rejected(tmp_path: Path) -> None:
    with pytest.raises(SourceError, match="neither a zip container"):
        detect_format(_file(tmp_path, "a.csv", b"\xff\xfe\x00bad"))


def test_unknown_extension_and_missing_file(tmp_path: Path) -> None:
    with pytest.raises(SourceError, match="unknown extension"):
        detect_format(_file(tmp_path, "a.txt", b"x"))
    with pytest.raises(SourceError, match="file not found"):
        detect_format(tmp_path / "missing.csv")


def test_oversized_file_is_rejected(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(detect, "MAX_BYTES", 4)
    with pytest.raises(SourceError, match="over the 4-byte limit"):
        detect_format(_file(tmp_path, "a.csv", b"x,y\n1,2\n"))
