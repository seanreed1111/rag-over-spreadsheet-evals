"""The project's settings (architecture §18), apart from the Mistral key.

Every setting can be overridden by an environment variable with the `SHEET_RAG_` prefix, such as
`SHEET_RAG_MODEL`. No `.env` file is read, so the key cannot slip in through one; the key lives
in `mistral_settings.py` and comes only from the `with-mistral` wrapper (Decision 23).
"""

from pathlib import Path
from typing import Annotated

from pydantic import Field, HttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict

from sheet_rag.harness.run import RunLimits
from sheet_rag.tools.policy_search import Retrieval


class Settings(BaseSettings):
    """Model, paths, budgets and retrieval settings, each with the default of §18."""

    model_config = SettingsConfigDict(env_prefix="SHEET_RAG_", extra="ignore", frozen=True)

    model: Annotated[str, Field(min_length=1)] = "mistral-medium-3-5"  # Decision 25
    mistral_base_url: HttpUrl = HttpUrl("https://api.mistral.ai/v1")

    sources: Path = Path("sources.toml")
    duckdb_path: Path = Path("artifacts/duckdb/sheet_rag.duckdb")
    reports_dir: Path = Path("artifacts/reports")
    traces_dir: Path = Path("artifacts/traces")

    request_timeout_s: Annotated[float, Field(gt=0)] = 20.0
    max_retries: Annotated[int, Field(ge=0)] = 2
    max_model_calls: Annotated[int, Field(ge=1)] = 4
    max_repairs: Annotated[int, Field(ge=0)] = 1
    run_timeout_s: Annotated[float, Field(gt=0)] = 60.0

    policy_top_k: Annotated[int, Field(ge=1)] = 3
    policy_min_score: float = 0.5

    retrieval: Retrieval = Retrieval.BM25  # bm25, vector or hybrid: all kept (Decision 33)
    vector_min_similarity: float = 0.0  # untuned: no eval chooses it (Decision 33)
    embed_model: Annotated[str, Field(min_length=1)] = "mistral-embed"  # Step 70
    vector_index_dir: Path = Path("indexes/policies")  # committed, unlike artifacts/ (Decision 32)

    def vector_index_folder(self) -> Path:
        """Where the policy index built with `embed_model` is saved: one folder per model."""
        return self.vector_index_dir / self.embed_model

    def run_limits(self) -> RunLimits:
        """The run loop's bounds, from these settings."""
        return RunLimits(
            max_model_calls=self.max_model_calls,
            max_repairs=self.max_repairs,
            run_timeout_s=self.run_timeout_s,
        )
