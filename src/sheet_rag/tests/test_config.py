"""Tests for the project's settings."""

from pathlib import Path

import pytest

from sheet_rag.config import Settings
from sheet_rag.harness.run import RunLimits

FAKE_KEY = "mstrlK4vQ9xT2bLmFAKEFAKEFAKEp7RzW3nYc8HdJ5"
OVERRIDABLE = ("MODEL", "SOURCES", "MAX_RETRIES", "RUN_TIMEOUT_S", "POLICY_TOP_K")


@pytest.fixture(autouse=True)
def _clean_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in OVERRIDABLE:
        monkeypatch.delenv(f"SHEET_RAG_{name}", raising=False)


def test_defaults_follow_the_architecture() -> None:
    settings = Settings()
    assert settings.model == "mistral-medium-3-5"
    assert str(settings.mistral_base_url) == "https://api.mistral.ai/v1"
    assert settings.sources == Path("sources.toml")
    assert settings.traces_dir == Path("artifacts/traces")
    assert (settings.request_timeout_s, settings.max_retries) == (20.0, 2)
    assert (settings.policy_top_k, settings.policy_min_score) == (3, 0.5)


def test_sheet_rag_variables_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SHEET_RAG_MODEL", "mistral-large-latest")
    monkeypatch.setenv("SHEET_RAG_MAX_RETRIES", "0")
    monkeypatch.setenv("SHEET_RAG_SOURCES", "sources.xlsx.toml")
    settings = Settings()
    assert settings.model == "mistral-large-latest"
    assert settings.max_retries == 0
    assert settings.sources == Path("sources.xlsx.toml")


def test_an_invalid_override_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SHEET_RAG_POLICY_TOP_K", "0")
    with pytest.raises(ValueError, match="policy_top_k"):
        Settings()


def test_a_dotenv_file_is_not_read(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    (tmp_path / ".env").write_text("SHEET_RAG_MODEL=from-dotenv\n")
    monkeypatch.chdir(tmp_path)
    assert Settings().model == "mistral-medium-3-5"


def test_the_key_is_not_a_setting(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MISTRAL_API_KEY", FAKE_KEY)
    settings = Settings()
    assert FAKE_KEY not in repr(settings)
    assert FAKE_KEY not in settings.model_dump_json()


def test_run_limits_come_from_the_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SHEET_RAG_RUN_TIMEOUT_S", "30")
    assert Settings().run_limits() == RunLimits(
        max_model_calls=4, max_repairs=1, run_timeout_s=30.0
    )
