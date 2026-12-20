"""Tests for reading the Mistral key from the environment only."""

from pathlib import Path

import pytest

from sheet_rag.mistral_settings import MISSING_KEY_MESSAGE, require_mistral_key

# Fake key in Mistral's shape; FAKEFAKEFAKE lets it through the gitleaks hooks.
FAKE_KEY = "mstrlK4vQ9xT2bLmFAKEFAKEFAKEp7RzW3nYc8HdJ5"


def test_returns_the_key_the_wrapper_set(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MISTRAL_API_KEY", FAKE_KEY)
    key = require_mistral_key()
    assert key.get_secret_value() == FAKE_KEY
    assert str(key) == "**********"
    assert FAKE_KEY not in repr(key)


def test_exits_with_the_fix_when_the_key_is_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("MISTRAL_API_KEY", raising=False)
    with pytest.raises(SystemExit) as exc_info:
        require_mistral_key()
    assert exc_info.value.code == MISSING_KEY_MESSAGE
    assert "~/.local/bin/with-mistral" in MISSING_KEY_MESSAGE


@pytest.mark.parametrize("value", ["", "   "], ids=["empty", "spaces"])
def test_exits_with_the_fix_when_the_key_is_blank(
    monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    monkeypatch.setenv("MISTRAL_API_KEY", value)
    with pytest.raises(SystemExit) as exc_info:
        require_mistral_key()
    assert exc_info.value.code == MISSING_KEY_MESSAGE


def test_ignores_a_dotenv_file(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.delenv("MISTRAL_API_KEY", raising=False)
    (tmp_path / ".env").write_text(f"MISTRAL_API_KEY={FAKE_KEY}\n")
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit) as exc_info:
        require_mistral_key()
    assert exc_info.value.code == MISSING_KEY_MESSAGE
