"""`sheet-rag index`: build the FAISS policy index, or check that a saved one is current.

`build` embeds every policy sentence the manifest names in one call to the embeddings API
(Step 70) and saves the index to `indexes/policies/<model>/` (Step 71), a folder that is
committed (Decision 32). It needs the key, so it runs through `with-mistral`. `check` compares a
saved index with the current sentences and never calls the API: it exits 1 when the index is
stale, naming why.
"""

import asyncio
from pathlib import Path
from typing import Annotated, Protocol

import typer
from pydantic import SecretStr

from sheet_rag.config import Settings
from sheet_rag.contracts.models import PolicyChunk
from sheet_rag.mistral_settings import require_mistral_key
from sheet_rag.model.client import ClientConfig, Embeddings, MistralClient
from sheet_rag.sources.manifest import load_manifest
from sheet_rag.sources.policy_loader import load_policies
from sheet_rag.tools.vector_index import (
    PolicyVectorIndex,
    StaleIndexError,
    read_sidecar,
    stale_reason,
)

app = typer.Typer(help="Build or check the policy vector index.", no_args_is_help=True)

SourcesOption = Annotated[
    Path | None, typer.Option(help="Manifest naming the policy folder [SHEET_RAG_SOURCES].")
]
IndexDirOption = Annotated[
    Path | None,
    typer.Option(help="Folder holding one index folder per model [SHEET_RAG_VECTOR_INDEX_DIR]."),
]


class Embedder(Protocol):
    """Anything that embeds texts in one call, as `MistralClient.embed` does."""

    async def embed(self, texts: list[str], *, model: str) -> Embeddings:
        """The vectors for `texts`, in order."""
        ...


@app.callback()
def main() -> None:
    """Build or check the policy vector index."""


@app.command()
def build(sources: SourcesOption = None, index_dir: IndexDirOption = None) -> None:
    """Embed every policy sentence and save the index (needs the key: use `with-mistral`)."""
    api_key = require_mistral_key()  # first, so a run without the key does no work
    settings = _settings(sources, index_dir)
    chunks = policy_chunks(settings.sources)
    index = asyncio.run(_embed_with_mistral(chunks, api_key, settings))
    folder = settings.vector_index_folder()
    index.save(folder)
    typer.echo(f"indexed {len(index)} policy sentences with {index.model} ({index.dimension} dims)")
    typer.echo(f"index: {folder}")


@app.command()
def check(sources: SourcesOption = None, index_dir: IndexDirOption = None) -> None:
    """Say whether the saved index matches the current policy sentences; exit 1 if stale."""
    settings = _settings(sources, index_dir)
    chunks = policy_chunks(settings.sources)
    folder = settings.vector_index_folder()
    try:
        problem = stale_reason(read_sidecar(folder), chunks, settings.embed_model)
    except StaleIndexError as error:
        problem = str(error)
    if problem is not None:
        typer.echo(f"{folder}: stale: {problem}", err=True)
        typer.echo("rebuild it with `~/.local/bin/with-mistral uv run sheet-rag index build`")
        raise typer.Exit(code=1)
    typer.echo(f"{folder}: current ({len(chunks)} policy sentences, {settings.embed_model})")


def policy_chunks(manifest_path: Path) -> list[PolicyChunk]:
    """The policy sentences the manifest names, in the order the index stores them."""
    manifest = load_manifest(manifest_path)
    return load_policies(manifest_path.parent, manifest.policies.dir)


async def build_index(
    chunks: list[PolicyChunk], embedder: Embedder, model: str
) -> PolicyVectorIndex:
    """An index of every chunk, embedded in one call, labeled with the model the API reported."""
    embeddings = await embedder.embed([chunk.text for chunk in chunks], model=model)
    if embeddings.model != model:
        # The API may answer with a dated alias; the folder and the check use the name asked for.
        typer.echo(f"note: the API reported model {embeddings.model} for {model}")
    return PolicyVectorIndex.build(model, chunks, embeddings.vectors)


async def _embed_with_mistral(
    chunks: list[PolicyChunk], api_key: SecretStr, settings: Settings
) -> PolicyVectorIndex:
    async with MistralClient(api_key, ClientConfig.from_settings(settings)) as client:
        return await build_index(chunks, client, settings.embed_model)


def _settings(sources: Path | None, index_dir: Path | None) -> Settings:
    """The settings, with the command's options taking precedence."""
    settings = Settings()
    updates: dict[str, Path] = {}
    if sources is not None:
        updates["sources"] = sources
    if index_dir is not None:
        updates["vector_index_dir"] = index_dir
    return settings.model_copy(update=updates)
