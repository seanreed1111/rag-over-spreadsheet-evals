"""The committed policy index (Step 73) must match the policies in `data/`.

The index under `indexes/policies/mistral-embed/` is a checked copy, not a second source of
truth: when a policy sentence changes without a rebuild, these tests fail and name the sentence.
They read files only; no embedding call is made.
"""

import shutil
from pathlib import Path

import pytest

from sheet_rag.config import Settings
from sheet_rag.sources.policy_loader import load_policies
from sheet_rag.tools.vector_index import PolicyVectorIndex, StaleIndexError

MISTRAL_EMBED_DIMENSION = 1024


def _committed_folder(root: Path) -> Path:
    settings = Settings()
    return root / settings.vector_index_folder()


def test_the_committed_index_is_current(pytestconfig: pytest.Config) -> None:
    root = pytestconfig.rootpath
    chunks = load_policies(root, "data/policies")
    index = PolicyVectorIndex.load(_committed_folder(root), chunks, Settings().embed_model)
    assert len(index) == len(chunks)
    assert index.dimension == MISTRAL_EMBED_DIMENSION


def test_a_changed_sentence_makes_it_stale(pytestconfig: pytest.Config, tmp_path: Path) -> None:
    root = pytestconfig.rootpath
    shutil.copytree(root / "data/policies", tmp_path / "data/policies")
    policy = tmp_path / "data/policies/POL-003.md"
    policy.write_text(
        policy.read_text("utf-8").replace("watchlist only", "watchlist first"), "utf-8"
    )
    chunks = load_policies(tmp_path, "data/policies")
    with pytest.raises(StaleIndexError, match=r"sentences changed in POL-003#s1; rebuild it"):
        PolicyVectorIndex.load(_committed_folder(root), chunks, Settings().embed_model)
