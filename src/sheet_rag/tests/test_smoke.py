"""Smoke tests for the installed package and the CLI entry point."""

from pathlib import Path

from typer.testing import CliRunner

import sheet_rag
from sheet_rag.cli import app


def test_package_is_imported_from_src() -> None:
    assert sheet_rag.__file__ is not None
    assert Path(sheet_rag.__file__).parent.parent.name == "src"


def test_cli_help_runs() -> None:
    result = CliRunner().invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "sheet-rag" in result.output or "Usage" in result.output
