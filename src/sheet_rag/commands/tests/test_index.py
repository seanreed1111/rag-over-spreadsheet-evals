"""Tests for `sheet-rag index`, with the client on a mock transport: nothing leaves the machine."""

import functools
import json
import shutil
from pathlib import Path

import httpx
import pytest
from typer.testing import CliRunner

from sheet_rag.cli import app
from sheet_rag.commands import index
from sheet_rag.model.client import MistralClient
from sheet_rag.tools.vector_index import CHUNKS_FILE, INDEX_FILE, IndexSidecar

FAKE_KEY = "mstrlK4vQ9xT2bLmFAKEFAKEFAKEp7RzW3nYc8HdJ5"
DIMENSION = 8


class _FakeEmbeddings:
    """The embeddings endpoint: a distinct small vector per input text, and a log of requests."""

    def __init__(self) -> None:
        self.requests: list[dict[str, object]] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        self.requests.append(body)
        data = [
            {"object": "embedding", "index": i, "embedding": _vector(i)}
            for i in range(len(body["input"]))
        ]
        return httpx.Response(
            200,
            json={"id": "e1", "object": "list", "model": body["model"], "data": data},
        )


def _vector(position: int) -> list[float]:
    return [
        1.0 if i == position % DIMENSION else 0.1 * (position // DIMENSION)
        for i in range(DIMENSION)
    ]


@pytest.fixture
def api(monkeypatch: pytest.MonkeyPatch) -> _FakeEmbeddings:
    fake = _FakeEmbeddings()
    client = functools.partial(MistralClient, transport=httpx.MockTransport(fake))
    monkeypatch.setattr(index, "MistralClient", client)
    return fake


@pytest.fixture
def project(pytestconfig: pytest.Config, tmp_path: Path) -> Path:
    """A copy of the manifest and the policies, so a test can change a sentence."""
    root = tmp_path / "project"
    shutil.copytree(pytestconfig.rootpath / "data/policies", root / "data/policies")
    shutil.copy(pytestconfig.rootpath / "sources.toml", root / "sources.toml")
    return root


def _index(project: Path, *args: str, exit_code: int = 0) -> str:
    options = ["--sources", str(project / "sources.toml"), "--index-dir", str(project / "idx")]
    result = CliRunner().invoke(app, ["index", *args, *options])
    assert result.exit_code == exit_code, result.output
    return result.output


def test_build_embeds_every_sentence_in_one_call_and_saves(
    project: Path, api: _FakeEmbeddings, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("MISTRAL_API_KEY", FAKE_KEY)
    output = _index(project, "build")
    chunks = index.policy_chunks(project / "sources.toml")
    (request,) = api.requests
    assert request == {"model": "mistral-embed", "input": [chunk.text for chunk in chunks]}
    folder = project / "idx/mistral-embed"
    assert (folder / INDEX_FILE).is_file()
    sidecar = IndexSidecar.model_validate_json((folder / CHUNKS_FILE).read_text("utf-8"))
    assert sidecar.model == "mistral-embed"
    assert sidecar.dimension == DIMENSION
    assert [row.chunk_id for row in sidecar.chunks] == [chunk.chunk_id for chunk in chunks]
    assert f"indexed {len(chunks)} policy sentences with mistral-embed (8 dims)" in output


def test_build_without_a_key_stops_before_any_work(
    project: Path, api: _FakeEmbeddings, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("MISTRAL_API_KEY", raising=False)
    output = _index(project, "build", exit_code=1)
    assert "~/.local/bin/with-mistral" in output
    assert api.requests == []
    assert not (project / "idx").exists()


def test_check_reports_a_current_index(
    project: Path, api: _FakeEmbeddings, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("MISTRAL_API_KEY", FAKE_KEY)
    _index(project, "build")
    monkeypatch.delenv("MISTRAL_API_KEY")
    output = _index(project, "check")
    assert "current (" in output
    assert len(api.requests) == 1  # check made no call


@pytest.mark.usefixtures("api")
def test_check_names_a_changed_sentence_and_exits_1(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("MISTRAL_API_KEY", FAKE_KEY)
    _index(project, "build")
    policy = project / "data/policies/POL-003.md"
    text = policy.read_text("utf-8")
    policy.write_text(text.replace("watchlist only", "watchlist first"), "utf-8")
    output = _index(project, "check", exit_code=1)
    assert "stale: sentences changed in POL-003#s1" in output
    assert "sheet-rag index build" in output


def test_check_without_a_saved_index_exits_1(project: Path) -> None:
    output = _index(project, "check", exit_code=1)
    assert "no saved index; build it" in output


@pytest.mark.usefixtures("api")
def test_check_refuses_an_index_built_with_another_model(
    project: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("MISTRAL_API_KEY", FAKE_KEY)
    _index(project, "build")
    shutil.copytree(project / "idx/mistral-embed", project / "idx/other-embed")
    monkeypatch.setenv("SHEET_RAG_EMBED_MODEL", "other-embed")
    output = _index(project, "check", exit_code=1)
    assert "built with mistral-embed, not other-embed" in output
