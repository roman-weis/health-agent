"""Tests für `llm.py`: ohne Netzwerk, ohne echten Key, ohne lokale `.env`."""

import pytest
from langchain_openai import ChatOpenAI
from pydantic import ValidationError

from health_agent import config
from health_agent.config import Settings
from health_agent.llm import get_chat_model

DUMMY_KEY = "dummy-key-123"


@pytest.fixture(autouse=True)
def env(monkeypatch):
    """Vollständige Dummy-Konfiguration; `get_settings` liest keine `.env`."""
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("OPENAI_API_KEY", DUMMY_KEY)
    monkeypatch.setenv("OPENAI_MODEL", "test-model")
    monkeypatch.setattr(config, "get_settings", lambda: Settings(_env_file=None))


def test_model_uses_settings():
    model = get_chat_model()

    assert isinstance(model, ChatOpenAI)
    assert model.model_name == "test-model"
    assert model.request_timeout == 60
    assert model.max_retries == 2


def test_api_key_comes_from_settings_not_environment(monkeypatch):
    # Wie im Betrieb: Der Key steht in den Settings (`.env`), aber nicht in
    # os.environ. ChatOpenAI darf ihn sich also nicht selbst holen können.
    settings = Settings(_env_file=None)
    monkeypatch.setattr(config, "get_settings", lambda: settings)
    monkeypatch.delenv("OPENAI_API_KEY")

    model = get_chat_model()

    assert model.openai_api_key.get_secret_value() == DUMMY_KEY
    assert DUMMY_KEY not in repr(model)


@pytest.mark.parametrize("name", ["OPENAI_API_KEY", "OPENAI_MODEL"])
def test_empty_setting_is_rejected(monkeypatch, name):
    monkeypatch.setenv(name, "")

    with pytest.raises(ValidationError, match=name.lower()):
        get_chat_model()


@pytest.mark.parametrize("name", ["OPENAI_API_KEY", "OPENAI_MODEL"])
def test_missing_setting_is_rejected(monkeypatch, name):
    monkeypatch.delenv(name)

    with pytest.raises(ValidationError, match=name.lower()):
        get_chat_model()
