"""Command-line interface for sheet-rag.

Commands (ingest, inspect, ask, evaluate, fixtures, report) are added lesson by lesson.
"""

import asyncio
import tempfile
from collections.abc import Generator
from contextlib import contextmanager
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import Annotated
from uuid import uuid4

import duckdb
import typer
from pydantic import SecretStr

from sheet_rag.config import Settings
from sheet_rag.contracts.models import (
    Case,
    CaseResult,
    FormatRun,
    Request,
    RunRecord,
    SourceFormat,
)
from sheet_rag.evaluation.cases import load_cases
from sheet_rag.evaluation.citations import CitationChecker, verify_location
from sheet_rag.evaluation.must_not_ship import must_not_ship
from sheet_rag.evaluation.report import build_report, summarize, write_report
from sheet_rag.evaluation.scoring import score_case, score_not_run
from sheet_rag.evaluation.scripts import script_for
from sheet_rag.harness.run import run_question
from sheet_rag.harness.trace import trace_for, write_raw_outputs, write_trace
from sheet_rag.ingest.pipeline import ingest as run_ingestion
from sheet_rag.ingest.report import summarize_ingestion, write_ingestion_report
from sheet_rag.ingest.store import IngestionRunRow, log_failed_run, store_tables
from sheet_rag.ingest.validate import ValidatedTables
from sheet_rag.mistral_settings import require_mistral_key
from sheet_rag.model.client import ClientConfig, MistralClient
from sheet_rag.model.scripted import ScriptedModel
from sheet_rag.sources.csv_loader import CsvFile, read_csv
from sheet_rag.sources.detect import detect_format
from sheet_rag.sources.errors import SourceError
from sheet_rag.sources.manifest import load_manifest
from sheet_rag.sources.policy_loader import load_policies
from sheet_rag.tools.policy_search import PolicyIndex
from sheet_rag.tools.registry import source_exists

DEFAULT_SOURCES = Path("sources.toml")
DEFAULT_XLSX_SOURCES = Path("sources.xlsx.toml")
DEFAULT_DUCKDB = Path("artifacts/duckdb/sheet_rag.duckdb")
DEFAULT_REPORTS = Path("artifacts/reports")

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
def ingest(
    sources: Annotated[Path, typer.Option(help="Manifest to ingest.")] = DEFAULT_SOURCES,
    duckdb_path: Annotated[Path, typer.Option(help="DuckDB file to load.")] = DEFAULT_DUCKDB,
    reports_dir: Annotated[Path, typer.Option(help="Where reports are written.")] = DEFAULT_REPORTS,
) -> None:
    """Load and validate the sources, write the ingestion report and load DuckDB."""
    result = run_ingestion(sources)
    report_path = write_ingestion_report(result.report, reports_dir)
    run = IngestionRunRow(
        run_id=uuid4().hex,
        started_at=result.report.created_at,
        manifest=str(sources),
        report_path=str(report_path),
    )
    typer.echo(summarize_ingestion(result.report))
    typer.echo(f"report: {report_path}")
    if result.tables is None:
        log_failed_run(duckdb_path, run)
        raise typer.Exit(code=1)
    store_tables(duckdb_path, result.tables, run)
    locations = result.tables.locations()
    checks = [verify_location(location, sources.parent) for location in locations]
    failures = [check for check in checks if not check.passed]
    typer.echo(f"row locations verified: {len(checks) - len(failures)}/{len(checks)}")
    for check in failures:
        typer.echo(f"  not verified: {check.label}: {check.detail}")
    typer.echo(f"duckdb: {duckdb_path}")
    if failures:
        raise typer.Exit(code=1)


@app.command()
def inspect(
    file: Annotated[Path, typer.Argument(help="Source file to inspect.")],
    sheet: Annotated[str | None, typer.Option(help="XLSX sheet name.")] = None,
) -> None:
    """Show what the loader sees: for CSV, the header and every record with its line."""
    try:
        csv_file = _read_for_inspection(file, sheet)
    except SourceError as error:
        typer.echo(str(error), err=True)
        raise typer.Exit(code=1) from error
    typer.echo(f"{file}: csv, {len(csv_file.records)} records")
    typer.echo(f"  line 1 (header): {', '.join(csv_file.header)}")
    for record in csv_file.records:
        pairs = zip(csv_file.header, record.fields, strict=False)
        typer.echo(f"  line {record.line}: " + " | ".join(f"{k}={v}" for k, v in pairs))
    for line in csv_file.blank_lines:
        typer.echo(f"  line {line}: blank (skipped)")


@app.command()
def ask(
    question: Annotated[str, typer.Argument(help="The question to answer.")],
    user: Annotated[str, typer.Option(help="Who is asking: their desks decide what they see.")],
    sources: Annotated[
        Path | None, typer.Option(help="Manifest naming the policy folder [SHEET_RAG_SOURCES].")
    ] = None,
    *,
    record: Annotated[
        bool, typer.Option("--record", help="Also write the raw model outputs, for replay.")
    ] = False,
) -> None:
    """Answer one question with the Mistral model and print the answer as JSON.

    Needs the key: run it as `~/.local/bin/with-mistral uv run sheet-rag ask ...`. The trace
    goes to the traces folder; the raw model outputs only with `--record`.
    """
    api_key = require_mistral_key()  # first, so a run without the key does no work
    settings = Settings()
    if not settings.duckdb_path.is_file():
        typer.echo(f"no database at {settings.duckdb_path}: run `sheet-rag ingest` first", err=True)
        raise typer.Exit(code=1)
    request = Request(question=question, user_id=user)
    policies = _policy_index(sources or settings.sources)
    with duckdb.connect(str(settings.duckdb_path), read_only=True) as connection:
        run = asyncio.run(_ask_mistral(request, api_key, settings, connection, policies))
    trace_path = write_trace(trace_for(run, request, at=datetime.now(tz=UTC)), settings.traces_dir)
    typer.echo(run.answer.model_dump_json(indent=2))
    typer.echo(f"trace: {trace_path}", err=True)
    if record:
        typer.echo(f"raw outputs: {write_raw_outputs(run, settings.traces_dir)}", err=True)


@app.command()
def evaluate(
    run_format: Annotated[
        FormatChoice, typer.Option("--format", help="Source format to evaluate.")
    ] = FormatChoice.CSV,
    root: Annotated[
        Path, typer.Option(help="Project folder holding data/, evals/ and the manifests.")
    ] = Path(),
    reports_dir: Annotated[Path, typer.Option(help="Where reports are written.")] = DEFAULT_REPORTS,
) -> None:
    """Run every case, score each stage and write a JSON report per format.

    Exits with code 1 when any format has a must-not-ship hit, whatever the stage scores.
    """
    cases = load_cases(
        root / "data/known_answers.csv",
        root / "evals/extra_cases.csv",
        root / "evals/case_expectations.csv",
    )
    manifests: dict[SourceFormat, Path] = {
        "csv": root / DEFAULT_SOURCES,
        "xlsx": root / DEFAULT_XLSX_SOURCES,
    }
    any_hits = False
    for source_format in _formats(run_format):
        manifest = manifests[source_format]
        ingestion = run_ingestion(manifest) if manifest.is_file() else None
        run = FormatRun(
            format=source_format,
            manifest=str(manifest),
            ingestion=ingestion.report if ingestion else None,
        )
        tables = ingestion.tables if ingestion else None
        if tables is not None:
            policies = _policy_index(manifest)
            checker = _citation_checker(manifest)
            results, hits = _run_and_score(cases, tables, policies, run, checker)
        else:
            # A format that was not run shipped no answers, so it has nothing to check.
            results = [
                score_not_run(case, run_format=source_format, detail="ingestion failed")
                for case in cases
            ]
            hits = []
        report = build_report(
            run,
            results,
            project_root=root,
            dataset_dirs=[root / "data", root / "evals"],
            must_not_ship=hits,
        )
        path = write_report(report, reports_dir)
        typer.echo(summarize(report))
        typer.echo(f"report: {path}")
        any_hits = any_hits or bool(hits)
    if any_hits:
        raise typer.Exit(code=1)


def _read_for_inspection(file: Path, sheet: str | None) -> CsvFile:
    if detect_format(file) == "xlsx":
        msg = f"{file}: XLSX inspection arrives with the Docling loader in lesson 6"
        raise SourceError(msg)
    if sheet is not None:
        msg = "--sheet applies only to XLSX files"
        raise SourceError(msg)
    return read_csv(file, str(file))


def _run_and_score(
    cases: list[Case],
    tables: ValidatedTables,
    policies: PolicyIndex,
    run: FormatRun,
    checker: CitationChecker,
) -> tuple[list[CaseResult], list[str]]:
    """Each case's scored result, and the must-not-ship hits across all of them."""
    with _eval_database(tables) as connection:
        records = asyncio.run(_run_cases(cases, connection, policies))

        def indexed(source_id: str) -> bool:
            return source_exists(connection, source_id, policy_index=policies)

        hits = [
            hit
            for case, record in zip(cases, records, strict=True)
            for hit in must_not_ship(case, record, source_exists=indexed)
        ]
    results = [
        score_case(case, record, run_format=run.format, parse_ok=run.parse_ok, citations=checker)
        for case, record in zip(cases, records, strict=True)
    ]
    return results, hits


def _policy_index(manifest_path: Path) -> PolicyIndex:
    """The policy documents the manifest names, indexed for search."""
    manifest = load_manifest(manifest_path)
    return PolicyIndex(load_policies(manifest_path.parent, manifest.policies.dir))


def _citation_checker(manifest_path: Path) -> CitationChecker:
    """Checks citations against the manifest's files, which are relative to its folder."""
    manifest = load_manifest(manifest_path)
    table_files = {spec.file: table for table, spec in manifest.tables.items()}
    return CitationChecker(project_root=manifest_path.parent, table_files=table_files)


async def _ask_mistral(
    request: Request,
    api_key: SecretStr,
    settings: Settings,
    connection: duckdb.DuckDBPyConnection,
    policies: PolicyIndex,
) -> RunRecord:
    """One run of `request` with the Mistral client, within the settings' bounds."""
    async with MistralClient(api_key, ClientConfig.from_settings(settings)) as client:
        run = run_question(
            request,
            model=client,
            connection=connection,
            policy_index=policies,
            limits=settings.run_limits(),
        )
        return await run


async def _run_cases(
    cases: list[Case], connection: duckdb.DuckDBPyConnection, policies: PolicyIndex
) -> list[RunRecord]:
    records: list[RunRecord] = []
    for case in cases:
        request = Request(question=case.question, user_id=case.user_id)
        model = ScriptedModel(script_for(case))
        run = run_question(request, model=model, connection=connection, policy_index=policies)
        records.append(await run)
    return records


@contextmanager
def _eval_database(tables: ValidatedTables) -> Generator[duckdb.DuckDBPyConnection]:
    """A read-only connection to a temporary database holding the format's tables."""
    with tempfile.TemporaryDirectory(prefix="sheet-rag-eval-") as folder:
        db_path = Path(folder) / "eval.duckdb"
        run = IngestionRunRow(
            run_id=uuid4().hex,
            started_at=datetime.now(tz=UTC),
            manifest="evaluate",
            report_path=None,
        )
        store_tables(db_path, tables, run)
        with duckdb.connect(str(db_path), read_only=True) as connection:
            yield connection
