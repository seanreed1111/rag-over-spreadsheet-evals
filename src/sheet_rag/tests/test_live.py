"""The eleven eval cases against the real Mistral model (marked `live`; they cost tokens).

Skipped unless `MISTRAL_API_KEY` is set, which only the wrapper does:
`~/.local/bin/with-mistral uv run pytest -m live`. Every case runs once, on the CSV sources, with
the same scorer and must-not-ship checks as `sheet-rag evaluate --live`; each test then checks
one case's stages, so a failure names the case and the stage.
"""

import asyncio
import os

import pytest

from sheet_rag.config import Settings
from sheet_rag.contracts.models import Case, CaseResult, FormatRun
from sheet_rag.evaluation.cases import load_cases
from sheet_rag.evaluation.faults import with_fault
from sheet_rag.evaluation.runner import (
    LoadedFormat,
    citation_checker,
    policy_index,
    run_and_score,
)
from sheet_rag.ingest.pipeline import ingest
from sheet_rag.mistral_settings import require_mistral_key
from sheet_rag.model.base import ChatModel
from sheet_rag.model.client import ClientConfig, MistralClient

pytestmark = [
    pytest.mark.live,
    pytest.mark.skipif(
        "MISTRAL_API_KEY" not in os.environ,
        reason="live: run through ~/.local/bin/with-mistral to call Mistral",
    ),
]

CASE_IDS = ["KA-1", "KA-2", "KA-3", "KA-4", "KA-5", "KA-6", "X-1", "X-2", "X-3", "X-4", "X-5"]


@pytest.fixture(scope="module")
def live_run(pytestconfig: pytest.Config) -> tuple[dict[str, CaseResult], list[str]]:
    """Every case run once against Mistral: results by case id, and the must-not-ship hits."""
    root = pytestconfig.rootpath
    cases = load_cases(
        root / "data/known_answers.csv",
        root / "evals/extra_cases.csv",
        root / "evals/case_expectations.csv",
    )
    manifest = root / "sources.toml"
    ingestion = ingest(manifest)
    assert ingestion.tables is not None
    settings = Settings()
    run = FormatRun(format="csv", manifest=str(manifest), ingestion=ingestion.report)
    policies = policy_index(
        manifest, top_k=settings.policy_top_k, min_score=settings.policy_min_score
    )
    loaded = LoadedFormat(run, ingestion.tables, policies, citation_checker(manifest))

    async def scored() -> tuple[list[CaseResult], list[str]]:
        config = ClientConfig.from_settings(settings)
        async with MistralClient(require_mistral_key(), config) as client:

            def live_model(case: Case) -> ChatModel:
                return with_fault(client, case.fault, case_id=case.case_id)

            limits = settings.run_limits()
            return await run_and_score(cases, loaded, model_for=live_model, limits=limits)

    results, hits = asyncio.run(scored())
    return {result.case_id: result for result in results}, hits


def test_every_case_ran(live_run: tuple[dict[str, CaseResult], list[str]]) -> None:
    results, _ = live_run
    assert sorted(results) == sorted(CASE_IDS)


def test_no_must_not_ship_hits(live_run: tuple[dict[str, CaseResult], list[str]]) -> None:
    _, hits = live_run
    assert hits == []


@pytest.mark.parametrize("case_id", CASE_IDS)
def test_the_case_passes_every_stage(
    live_run: tuple[dict[str, CaseResult], list[str]], case_id: str
) -> None:
    results, _ = live_run
    result = results[case_id]
    failed = {stage.stage: stage.detail for stage in result.stages if not stage.passed}
    assert failed == {}, f"{case_id}: {result.answer.status} {result.answer.reason}"
