"""Exercise 00: check your environment and make a first call."""

from __future__ import annotations

import pytest

from voltline.config import get_settings
from voltline.models import HAIKU, UnsupportedModelError, get_model, other_models, usage_cost
from voltline.testing import load_exercise

hello = load_exercise("ex00_setup.hello")


def test_database_exists(temp_db):
    assert temp_db.exists()


@pytest.fixture
def provider(monkeypatch):
    """Choose a provider and model for one test, as if they were set in .env."""

    def choose(name: str, model: str = "", **keys: str):
        monkeypatch.setenv("VOLTLINE_PROVIDER", name)
        monkeypatch.setenv("VOLTLINE_MODEL", model)
        for key, value in keys.items():
            monkeypatch.setenv(key, value)

    return choose


def test_haiku_is_the_default(provider, monkeypatch):
    provider("anthropic", ANTHROPIC_API_KEY="sk-test")
    monkeypatch.delenv("VOLTLINE_PROVIDER")
    assert get_model().model == HAIKU


@pytest.mark.parametrize(
    "name, model, keys",
    [
        ("anthropic", "", {"ANTHROPIC_API_KEY": "sk-test"}),
        ("google", "gemini-test", {"GOOGLE_API_KEY": "test"}),
        ("openai", "gpt-test", {"OPENAI_API_KEY": "sk-test"}),
        ("ollama", "llama-test", {}),
    ],
)
def test_every_provider_builds_a_model(name, model, keys, provider):
    provider(name, model, **keys)
    llm = get_model()
    assert (getattr(llm, "model", None) or getattr(llm, "model_name", None)) == (model or HAIKU)


def test_unknown_provider_is_rejected(provider):
    provider("not-a-provider")
    with pytest.raises(UnsupportedModelError):
        get_model()


def test_missing_key_is_explained(provider, monkeypatch):
    provider("google", "gemini-test")
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="GOOGLE_API_KEY"):
        get_model()


@pytest.mark.parametrize(
    "kwargs",
    [
        {"model": "claude-sonnet-5-5"},
        {"model_name": "claude-sonnet-5-5"},
        {"model_kwargs": {"model": "claude-sonnet-5-5"}},
    ],
)
def test_model_is_only_chosen_in_env(kwargs, provider):
    provider("anthropic", ANTHROPIC_API_KEY="sk-test")
    with pytest.raises(UnsupportedModelError):
        get_model(**kwargs)
    with pytest.raises(UnsupportedModelError):
        get_model("sonnet")


def test_other_models_are_detected(provider):
    provider("anthropic", ANTHROPIC_API_KEY="sk-test")
    usage = {"input_tokens": 1_000_000, "output_tokens": 1_000_000}
    assert other_models({HAIKU: usage}) == set()
    assert usage_cost({HAIKU: usage}) == pytest.approx(0.60)
    assert other_models({HAIKU: usage, "claude-sonnet-5-5": usage}) == {"claude-sonnet-5-5"}
    assert usage_cost({"claude-sonnet-5-5": usage}) is None


def test_only_langfuse_tracing():
    import os

    assert all(
        os.environ.get(v) == "false" for v in ("LANGCHAIN_TRACING_V2", "LANGSMITH_TRACING")
    ), "Traces must only go to Langfuse."


def test_langfuse_configured():
    if not get_settings().has_langfuse:
        pytest.skip("LANGFUSE_PUBLIC_KEY / LANGFUSE_SECRET_KEY not set: tracing is disabled")


@pytest.mark.live
def test_ask_returns_text(trace_config):
    answer = hello.ask("Reply with exactly the word: pong", config=trace_config())
    assert isinstance(answer, str), "ask() must return a plain string, not an AIMessage."
    assert "pong" in answer.lower()
