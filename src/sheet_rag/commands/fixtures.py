"""`sheet-rag fixtures`: build the XLSX fixtures for inspection by hand (architecture §17).

Tests and evals build their own fixtures into temporary folders; this command writes the same
workbooks to `artifacts/fixtures/xlsx/` so they can be opened in a spreadsheet program.
"""

from pathlib import Path
from typing import Annotated

import typer

from sheet_rag.evaluation.xlsx_fixtures import build_all

DEFAULT_DATA = Path("data")
DEFAULT_OUT = Path("artifacts/fixtures/xlsx")

app = typer.Typer(help="Build the XLSX fixtures from the CSV sample data.", no_args_is_help=True)


@app.callback()
def main() -> None:
    """Build the XLSX fixtures from the CSV sample data."""


@app.command()
def build(
    data: Annotated[Path, typer.Option(help="Folder holding the CSV sample data.")] = DEFAULT_DATA,
    out: Annotated[Path, typer.Option(help="Folder the workbooks are written to.")] = DEFAULT_OUT,
) -> None:
    """Write every fixture workbook to OUT, one line per file."""
    for path in build_all(data, out):
        typer.echo(f"wrote {path}")
