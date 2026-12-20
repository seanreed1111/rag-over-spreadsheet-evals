"""Command-line interface for sheet-rag.

Commands (ingest, inspect, ask, evaluate, fixtures, report, index) are added lesson by lesson.
"""

import asyncio
from collections.abc import Sequence
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import Annotated, NamedTuple
from uuid import uuid4

import duckdb
import typer
from pydantic import SecretStr

from sheet_rag.commands import fixtures, index, inspection, report
from sheet_rag.config import Settings
from sheet_rag.contracts.models import (
    Case,
    CaseResult,
    EvalSettings,
    FormatRun,
    Request,
    RunRecord,
    SourceFormat,
)
from sheet_rag.evaluation.cases import load_cases
from sheet_rag.evaluation.citations import verify_location
from sheet_rag.evaluation.faults import with_fault
from sheet_rag.evaluation.parity import format_parity
from sheet_rag.evaluation.report import build_report, summarize, write_report
from sheet_rag.evaluation.runner import (
    LoadedFormat,
    citation_checker,
    policy_index,
    run_and_score,
    vector_policy_index,
)
from sheet_rag.evaluation.scoring import score_not_run
from sheet_rag.evaluation.scripts import script_for
from sheet_rag.evaluation.xlsx_fixtures import build_missing
from sheet_rag.harness.run import run_question
from sheet_rag.harness.trace import trace_for, write_raw_outputs, write_trace
from sheet_rag.ingest.pipeline import ingest as run_ingestion
from sheet_rag.ingest.report import summarize_ingestion, write_ingestion_report
from sheet_rag.ingest.store import IngestionRunRow, log_failed_run, store_tables
from sheet_rag.ingest.validate import ValidatedTables
from sheet_rag.mistral_settings import require_mistral_key
from sheet_rag.model.base import ChatModel
from sheet_rag.model.client import ClientConfig, MistralClient
from sheet_rag.model.scripted import ScriptedModel
from sheet_rag.tools.policy_search import PolicyIndex, QueryEmbedder, Retrieval
from sheet_rag.tools.vector_index import StaleIndexError

DEFAULT_SOURCES = Path("sources.toml")
DEFAULT_XLSX_SOURCES = Path("sources.xlsx.toml")
DEFAULT_DUCKDB = Path("artifacts/duckdb/sheet_rag.duckdb")
DEFAULT_REPORTS = Path("artifacts/reports")

app = typer.Typer(
    name="sheet-rag",
    help="Evaluation-first RAG over spreadsheet and policy data, with citations.",
    no_args_is_help=True,
)
app.add_typer(fixtures.app, name="fixtures")
app.add_typer(index.app, name="index")
app.command()(inspection.inspect)
app.command()(report.report)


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
    _build_missing_fixtures(sources)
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
    policies = _policies(sources or settings.sources, settings, api_key)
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
    *,
    live: Annotated[
        bool, typer.Option("--live", help="Answer with the Mistral model, not the case scripts.")
    ] = False,
    judge: Annotated[
        bool, typer.Option("--judge", help="Also judge each explanation with Mistral (§15.8).")
    ] = False,
) -> None:
    """Run every case, score each stage and write a JSON report per format.

    `--live` needs the key: run it as `~/.local/bin/with-mistral uv run sheet-rag evaluate
    --live`. So do `--judge` and a `retrieval` other than `bm25`, even with the case scripts,
    because the judge and the query embeddings call Mistral. The judge's verdicts are stored
    beside each case and never change a stage score. Exits with code 1 when any format has a
    must-not-ship hit, whatever the stage scores.
    """
    settings = Settings()
    needs_key = live or judge or settings.retrieval is not Retrieval.BM25
    # Before any other work, so a run without the key does none.
    api_key = require_mistral_key() if needs_key else None
    access = _ModelAccess(api_key, live=live, judge=judge)
    cases = load_cases(
        root / "data/known_answers.csv",
        root / "evals/extra_cases.csv",
        root / "evals/case_expectations.csv",
    )
    manifests: dict[SourceFormat, Path] = {
        "csv": root / DEFAULT_SOURCES,
        "xlsx": root / DEFAULT_XLSX_SOURCES,
    }
    runs = [
        _run_format(source_format, manifests[source_format], cases, settings, access)
        for source_format in _formats(run_format)
    ]
    parity = None
    if run_format is FormatChoice.BOTH:
        tables = {run.format: run.tables for run in runs}
        parity = format_parity(tables["csv"], tables["xlsx"])
    for run in runs:
        eval_report = build_report(
            run.run,
            run.results,
            project_root=root,
            dataset_dirs=[root / "data", root / "evals"],
            must_not_ship=run.hits,
        )
        if parity is not None:  # a finding about both formats, recorded in each one's report
            eval_report = eval_report.model_copy(update={"parity": parity.summary})
        path = write_report(eval_report, reports_dir)
        typer.echo(summarize(eval_report))
        typer.echo(f"report: {path}")
    if any(run.hits for run in runs) or (parity is not None and not parity.ok):
        raise typer.Exit(code=1)


class _ModelAccess(NamedTuple):
    """The key, when the run needs one; whether the model is live; whether answers are judged."""

    api_key: SecretStr | None
    live: bool
    judge: bool


class _FormatResults(NamedTuple):
    """One format's scored cases, before its report is written."""

    format: SourceFormat
    run: FormatRun
    tables: ValidatedTables | None
    results: list[CaseResult]
    hits: list[str]


def _run_format(
    source_format: SourceFormat,
    manifest: Path,
    cases: list[Case],
    settings: Settings,
    access: _ModelAccess,
) -> _FormatResults:
    """Ingest one format and score every case on it; a format that did not ingest runs none."""
    _build_missing_fixtures(manifest)
    ingestion = run_ingestion(manifest) if manifest.is_file() else None
    run = FormatRun(
        format=source_format,
        manifest=str(manifest),
        ingestion=ingestion.report if ingestion else None,
        settings=_eval_settings(settings, live=access.live),
    )
    tables = ingestion.tables if ingestion else None
    if tables is None:
        # A format that was not run shipped no answers, so it has nothing to check.
        results = [
            score_not_run(case, run_format=source_format, detail="ingestion failed")
            for case in cases
        ]
        return _FormatResults(source_format, run, None, results, [])
    policies = _policies(manifest, settings, access.api_key)
    loaded = LoadedFormat(run, tables, policies, citation_checker(manifest))
    results, hits = asyncio.run(_score(cases, loaded, settings, access))
    return _FormatResults(source_format, run, tables, list(results), list(hits))


def _build_missing_fixtures(manifest: Path) -> None:
    """Build a known fixture the manifest names when it is missing, and say so (Decision 29)."""
    for path in build_missing(manifest):
        typer.echo(f"built missing fixture: {path}")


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


async def _score(
    cases: list[Case], loaded: LoadedFormat, settings: Settings, access: _ModelAccess
) -> tuple[list[CaseResult], list[str]]:
    """Run and score the cases with the case scripts or Mistral, and judge them if asked."""
    limits = settings.run_limits()
    if access.api_key is None:  # nothing calls Mistral: no live model, no judge
        return await run_and_score(cases, loaded, model_for=_scripted, limits=limits)
    async with MistralClient(access.api_key, ClientConfig.from_settings(settings)) as client:

        def model_for(case: Case) -> ChatModel:
            if not access.live:
                return _scripted(case)
            return with_fault(client, case.fault, case_id=case.case_id)

        judge = client if access.judge else None
        return await run_and_score(cases, loaded, model_for=model_for, limits=limits, judge=judge)


def _eval_settings(settings: Settings, *, live: bool) -> EvalSettings:
    """What the report records of the settings (§15.7)."""
    return EvalSettings(
        live=live,
        requested_model=settings.model if live else None,
        max_model_calls=settings.max_model_calls,
        max_repairs=settings.max_repairs,
        run_timeout_s=settings.run_timeout_s,
        request_timeout_s=settings.request_timeout_s,
        max_retries=settings.max_retries,
        policy_top_k=settings.policy_top_k,
        policy_min_score=settings.policy_min_score,
        retrieval=settings.retrieval.value,
    )


def _scripted(case: Case) -> ScriptedModel:
    """The case's per-case script, played back."""
    return ScriptedModel(script_for(case))


def _policies(manifest: Path, settings: Settings, api_key: SecretStr | None) -> PolicyIndex:
    """The manifest's policy index, searched as the settings say; exit 1 on a stale index."""
    if settings.retrieval is Retrieval.BM25:
        return policy_index(
            manifest, top_k=settings.policy_top_k, min_score=settings.policy_min_score
        )
    embed_query = _query_embedder(api_key or require_mistral_key(), settings)
    try:
        return vector_policy_index(manifest, settings, embed_query)
    except StaleIndexError as error:
        typer.echo(str(error), err=True)
        typer.echo("rebuild it with `~/.local/bin/with-mistral uv run sheet-rag index build`")
        raise typer.Exit(code=1) from None


def _query_embedder(api_key: SecretStr, settings: Settings) -> QueryEmbedder:
    """Embeds one policy query with `embed_model`: a call per query, never cached (Decision 32)."""

    async def embed_query(query: str) -> Sequence[float]:
        async with MistralClient(api_key, ClientConfig.from_settings(settings)) as client:
            embeddings = await client.embed([query], model=settings.embed_model)
        return embeddings.vectors[0]

    return embed_query
