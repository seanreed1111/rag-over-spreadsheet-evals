"""Run the eval cases for one format and score them (architecture §15).

Each case runs through the real run loop against a temporary database holding the format's
validated tables, with whatever model `model_for(case)` gives: the per-case scripts for the
scripted eval, the live client for `--live`. Scoring and the must-not-ship checks are the same
either way.
"""

import tempfile
from collections.abc import Callable, Generator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import duckdb

from sheet_rag.contracts.models import Case, CaseResult, FormatRun, Request, RunRecord
from sheet_rag.evaluation.citations import CitationChecker
from sheet_rag.evaluation.must_not_ship import must_not_ship
from sheet_rag.evaluation.scoring import score_case
from sheet_rag.harness.run import RunLimits, run_question
from sheet_rag.ingest.store import IngestionRunRow, store_tables
from sheet_rag.ingest.validate import ValidatedTables
from sheet_rag.model.base import ChatModel
from sheet_rag.sources.manifest import load_manifest
from sheet_rag.sources.policy_loader import load_policies
from sheet_rag.tools.policy_search import PolicyIndex
from sheet_rag.tools.registry import source_exists

ModelFor = Callable[[Case], ChatModel]


@dataclass(frozen=True)
class LoadedFormat:
    """One format's sources, ready to run the cases against."""

    run: FormatRun
    tables: ValidatedTables
    policies: PolicyIndex
    checker: CitationChecker


async def run_and_score(
    cases: list[Case], loaded: LoadedFormat, *, model_for: ModelFor, limits: RunLimits
) -> tuple[list[CaseResult], list[str]]:
    """Each case's scored result, and the must-not-ship hits across all of them."""
    with eval_database(loaded.tables) as connection:
        records = [
            await _run_case(case, connection, loaded.policies, model_for(case), limits)
            for case in cases
        ]

        def indexed(source_id: str) -> bool:
            return source_exists(connection, source_id, policy_index=loaded.policies)

        hits = [
            hit
            for case, record in zip(cases, records, strict=True)
            for hit in must_not_ship(case, record, source_exists=indexed)
        ]
    run = loaded.run
    results = [
        score_case(
            case, record, run_format=run.format, parse_ok=run.parse_ok, citations=loaded.checker
        )
        for case, record in zip(cases, records, strict=True)
    ]
    return results, hits


async def _run_case(
    case: Case,
    connection: duckdb.DuckDBPyConnection,
    policies: PolicyIndex,
    model: ChatModel,
    limits: RunLimits,
) -> RunRecord:
    request = Request(question=case.question, user_id=case.user_id)
    return await run_question(
        request, model=model, connection=connection, policy_index=policies, limits=limits
    )


def policy_index(manifest_path: Path, *, top_k: int, min_score: float) -> PolicyIndex:
    """The policy documents the manifest names, indexed for search."""
    manifest = load_manifest(manifest_path)
    documents = load_policies(manifest_path.parent, manifest.policies.dir)
    return PolicyIndex(documents, top_k=top_k, min_score=min_score)


def citation_checker(manifest_path: Path) -> CitationChecker:
    """Checks citations against the manifest's files, which are relative to its folder."""
    manifest = load_manifest(manifest_path)
    table_files = {spec.file: table for table, spec in manifest.tables.items()}
    return CitationChecker(project_root=manifest_path.parent, table_files=table_files)


@contextmanager
def eval_database(tables: ValidatedTables) -> Generator[duckdb.DuckDBPyConnection]:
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
