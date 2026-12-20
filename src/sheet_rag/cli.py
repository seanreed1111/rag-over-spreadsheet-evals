"""Command-line interface for sheet-rag.

Commands (ingest, inspect, ask, evaluate, fixtures, report) are added lesson by lesson.
"""

from enum import StrEnum
from pathlib import Path
from typing import Annotated

import typer

from sheet_rag.contracts.models import FormatRun, Request, SourceFormat
from sheet_rag.evaluation.cases import load_cases
from sheet_rag.evaluation.report import build_report, summarize, write_report
from sheet_rag.evaluation.scoring import score_case
from sheet_rag.harness.run import run_question

app = typer.Typer(
    name="sheet-rag",
    help="Evaluation-first RAG over spreadsheet and policy data, with citations.",
    no_args_is_help=True,
)


class FormatChoice(StrEnum):
    """Which source formats an eval run covers."""

    CSV = "csv"
    XLSX = "xlsx"
    BOTH = "both"


def _formats(choice: FormatChoice) -> list[SourceFormat]:
    if choice is FormatChoice.CSV:
        return ["csv"]
    if choice is FormatChoice.XLSX:
        return ["xlsx"]
    return ["csv", "xlsx"]


@app.callback()
def main() -> None:
    """Evaluation-first RAG over spreadsheet and policy data, with citations."""


@app.command()
def evaluate(
    run_format: Annotated[
        FormatChoice, typer.Option("--format", help="Source format to evaluate.")
    ] = FormatChoice.CSV,
    data_dir: Annotated[Path, typer.Option(help="Read-only sample data.")] = Path("data"),
    evals_dir: Annotated[Path, typer.Option(help="Extra cases and expectations.")] = Path("evals"),
    reports_dir: Annotated[Path, typer.Option(help="Where reports are written.")] = Path(
        "artifacts/reports"
    ),
) -> None:
    """Run every case, score each stage and write a JSON report per format."""
    cases = load_cases(
        data_dir / "known_answers.csv",
        evals_dir / "extra_cases.csv",
        evals_dir / "case_expectations.csv",
    )
    for source_format in _formats(run_format):
        run = FormatRun(format=source_format)
        results = [
            score_case(
                case,
                run_question(Request(question=case.question, user_id=case.user_id)),
                run_format=source_format,
                parse_ok=run.parse_ok,
            )
            for case in cases
        ]
        report = build_report(
            run, results, project_root=Path.cwd(), dataset_dirs=[data_dir, evals_dir]
        )
        path = write_report(report, reports_dir)
        typer.echo(summarize(report))
        typer.echo(f"report: {path}")
