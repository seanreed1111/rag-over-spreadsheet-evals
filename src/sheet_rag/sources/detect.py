"""Detect a source file's format from its bytes (architecture §8.2, §20)."""

from pathlib import Path
from typing import Final

from sheet_rag.contracts.models import SourceFormat
from sheet_rag.sources.errors import SourceError

MAX_BYTES: Final = 10 * 1024 * 1024
ZIP_MAGIC: Final = b"PK\x03\x04"
FORMAT_BY_SUFFIX: Final[dict[str, SourceFormat]] = {".csv": "csv", ".xlsx": "xlsx"}
REJECTED_SUFFIXES: Final = {
    ".xls": "legacy binary Excel files are not supported",
    ".xlsm": "macro-enabled workbooks are not supported",
}


def detect_format(path: Path) -> SourceFormat:
    """Return the file's format; fail if it is rejected, too big or disagrees with its name."""
    suffix = path.suffix.lower()
    if suffix in REJECTED_SUFFIXES:
        msg = f"{path}: {REJECTED_SUFFIXES[suffix]}"
        raise SourceError(msg)
    if suffix not in FORMAT_BY_SUFFIX:
        msg = f"{path}: unknown extension {suffix!r}; expected .csv or .xlsx"
        raise SourceError(msg)
    if not path.is_file():
        msg = f"{path}: file not found"
        raise SourceError(msg)
    size = path.stat().st_size
    if size > MAX_BYTES:
        msg = f"{path}: {size} bytes is over the {MAX_BYTES}-byte limit"
        raise SourceError(msg)
    detected = _format_from_bytes(path, path.read_bytes())
    expected = FORMAT_BY_SUFFIX[suffix]
    if detected != expected:
        msg = f"{path}: content is {detected} but the extension says {expected}"
        raise SourceError(msg)
    return detected


def _format_from_bytes(path: Path, content: bytes) -> SourceFormat:
    if content.startswith(ZIP_MAGIC):
        return "xlsx"
    try:
        content.decode("utf-8")
    except UnicodeDecodeError as error:
        msg = f"{path}: neither a zip container (XLSX) nor UTF-8 text (CSV)"
        raise SourceError(msg) from error
    return "csv"
