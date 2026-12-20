"""A FAISS index over policy-chunk vectors, saved as two files (Decision 32).

Adapted from `agent-setup/vectorstore.py`: an `IndexFlatIP` over L2-normalized vectors, so the
inner product ranks by cosine similarity, sized by the first vectors it gets, and saved as
`index.faiss` plus a JSON sidecar. Unlike that store it has no LangChain base class, and it takes
vectors rather than texts: embedding is the Mistral client's job (Step 70), so this module never
calls an API and its tests run offline.

The sidecar, `chunks.json`, records the model id, the dimension, and for each row the chunk id
and the SHA-256 of the chunk's sentence, never the sentence itself. `load` compares it with the
current chunks and refuses a stale index: a changed sentence, a chunk added or removed, or vectors
from another model. A stale index is never searched.
"""

import hashlib
from collections.abc import Sequence
from pathlib import Path
from typing import Self

import faiss
import numpy as np
from pydantic import ValidationError

from sheet_rag.contracts.models import Frozen, PolicyChunk

INDEX_FILE = "index.faiss"
CHUNKS_FILE = "chunks.json"


class StaleIndexError(Exception):
    """A saved index that does not match the current chunks or model."""


class IndexedChunk(Frozen):
    """One row of the index: which chunk it is, and a hash of the sentence it was built from."""

    chunk_id: str
    text_sha256: str


class IndexSidecar(Frozen):
    """What `chunks.json` holds: enough to check an index, and no document text."""

    model: str
    dimension: int
    chunks: list[IndexedChunk]


def text_sha256(chunk: PolicyChunk) -> str:
    """The SHA-256 of a chunk's sentence, as hex."""
    return hashlib.sha256(chunk.citation.quote.encode("utf-8")).hexdigest()


def _unit_rows(vectors: Sequence[Sequence[float]]) -> np.ndarray:
    array = np.asarray(vectors, dtype="float32")
    faiss.normalize_L2(array)
    return array


class PolicyVectorIndex:
    """Policy chunks and their vectors, searched by cosine similarity."""

    def __init__(self, model: str, chunks: Sequence[PolicyChunk], index: faiss.Index) -> None:
        if index.ntotal != len(chunks):
            msg = f"the index has {index.ntotal} vectors for {len(chunks)} chunks"
            raise ValueError(msg)
        self.model = model
        self._chunks = tuple(chunks)
        self._index = index

    @classmethod
    def build(
        cls, model: str, chunks: Sequence[PolicyChunk], vectors: Sequence[Sequence[float]]
    ) -> Self:
        """An index of `vectors`, one per chunk, in the same order."""
        if not chunks or len(vectors) != len(chunks):
            msg = f"need one vector per chunk, got {len(vectors)} for {len(chunks)} chunks"
            raise ValueError(msg)
        rows = _unit_rows(vectors)
        index = faiss.IndexFlatIP(rows.shape[1])
        index.add(rows)
        return cls(model, chunks, index)

    @property
    def dimension(self) -> int:
        """The length of every vector in the index."""
        return int(self._index.d)

    def __len__(self) -> int:
        """How many chunks the index holds."""
        return len(self._chunks)

    def search(self, query_vector: Sequence[float], k: int) -> list[tuple[PolicyChunk, float]]:
        """The `k` nearest chunks with their cosine similarity, closest first."""
        if len(query_vector) != self.dimension:
            msg = f"query vector has {len(query_vector)} dimensions, the index {self.dimension}"
            raise ValueError(msg)
        scores, positions = self._index.search(_unit_rows([query_vector]), min(k, len(self)))
        return [
            (self._chunks[int(position)], float(score))
            for score, position in zip(scores[0], positions[0], strict=True)
            if position != -1
        ]

    def save(self, folder: Path) -> None:
        """Write `index.faiss` and `chunks.json` to `folder`, created if missing."""
        folder.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self._index, str(folder / INDEX_FILE))
        sidecar = IndexSidecar(
            model=self.model,
            dimension=self.dimension,
            chunks=[
                IndexedChunk(chunk_id=chunk.chunk_id, text_sha256=text_sha256(chunk))
                for chunk in self._chunks
            ],
        )
        (folder / CHUNKS_FILE).write_text(sidecar.model_dump_json(indent=2) + "\n", "utf-8")

    @classmethod
    def load(cls, folder: Path, chunks: Sequence[PolicyChunk], model: str) -> Self:
        """Load a saved index, refusing it unless it was built from `chunks` with `model`."""
        sidecar = read_sidecar(folder)
        problem = stale_reason(sidecar, chunks, model)
        if problem is not None:
            msg = f"{folder}: the index is stale: {problem}; rebuild it"
            raise StaleIndexError(msg)
        index = faiss.read_index(str(folder / INDEX_FILE))
        if index.ntotal != len(chunks) or index.d != sidecar.dimension:
            msg = f"{folder}: {INDEX_FILE} does not match {CHUNKS_FILE}; rebuild it"
            raise StaleIndexError(msg)
        return cls(model, chunks, index)


def read_sidecar(folder: Path) -> IndexSidecar:
    """The saved index's sidecar; a missing or unreadable one is a stale index."""
    path = folder / CHUNKS_FILE
    try:
        return IndexSidecar.model_validate_json(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        msg = f"{folder}: no saved index; build it"
        raise StaleIndexError(msg) from None
    except ValidationError as error:
        msg = f"{path}: not an index sidecar ({error.error_count()} problems); rebuild it"
        raise StaleIndexError(msg) from None


def stale_reason(sidecar: IndexSidecar, chunks: Sequence[PolicyChunk], model: str) -> str | None:
    """Why a saved index does not fit the current chunks and model, or None if it does."""
    if sidecar.model != model:
        return f"built with {sidecar.model}, not {model}"
    saved = [chunk.chunk_id for chunk in sidecar.chunks]
    current = [chunk.chunk_id for chunk in chunks]
    if saved != current:
        added = sorted(set(current) - set(saved))
        removed = sorted(set(saved) - set(current))
        return f"chunks differ (added {added}, removed {removed})"
    changed = [
        chunk.chunk_id
        for chunk, row in zip(chunks, sidecar.chunks, strict=True)
        if text_sha256(chunk) != row.text_sha256
    ]
    if changed:
        return f"sentences changed in {', '.join(changed)}"
    return None
