"""`sheet-rag report`: summarize one eval report or compare two (architecture §15.7, §17).

With no file it summarizes the newest report in `--reports-dir`; with one it summarizes that
report; with two it lists what changed from the first to the second, case by case
(`evaluation/compare.py`).
"""

from pathlib import Path
from typing import Annotated, NoReturn

import typer
from pydantic import ValidationError

from sheet_rag.contracts.models import EvalReport
from sheet_rag.evaluation.compare import compare_reports
from sheet_rag.evaluation.report import summarize

DEFAULT_REPORTS = Path("artifacts/reports")
MAX_REPORTS = 2


def report(
    files: Annotated[
        list[Path] | None, typer.Argument(help="One report to summarize, or OLD and NEW.")
    ] = None,
    reports_dir: Annotated[
        Path, typer.Option(help="Where to find the newest report when no file is given.")
    ] = DEFAULT_REPORTS,
) -> None:
    """Summarize an eval report, or compare two and list what changed."""
    paths = files or _newest(reports_dir)
    if len(paths) > MAX_REPORTS:
        _fail(f"give one report to summarize or two to compare, not {len(paths)}")
    reports = [_read(path) for path in paths]
    if len(reports) == 1:
        (only,) = reports
        typer.echo(f"{paths[0]}: {only.created_at.isoformat()}, model {only.model}")
        typer.echo(summarize(only))
        return
    old, new = reports
    typer.echo(f"old: {paths[0]} ({old.run.format}, {old.model})")
    typer.echo(f"new: {paths[1]} ({new.run.format}, {new.model})")
    for line in compare_reports(old, new).lines():
        typer.echo(line)


def _newest(reports_dir: Path) -> list[Path]:
    found = sorted(reports_dir.glob("eval-*.json"))
    if not found:
        _fail(f"{reports_dir}: no eval reports; run `sheet-rag evaluate` first")
    return found[-1:]


def _read(path: Path) -> EvalReport:
    try:
        return EvalReport.model_validate_json(path.read_text(encoding="utf-8"))
    except OSError as error:
        _fail(f"{path}: cannot read ({error.strerror})")
    except ValidationError as error:
        _fail(f"{path}: not an eval report ({error.error_count()} problems)")


def _fail(message: str) -> NoReturn:
    typer.echo(message, err=True)
    raise typer.Exit(code=1)
