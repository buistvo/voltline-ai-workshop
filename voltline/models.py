"""Chat model factory. Use any provider while you develop; solutions are graded on Claude Haiku.

    from voltline.models import get_model

    llm = get_model()                  # the model chosen in your .env
    llm = get_model(max_tokens=512)    # with extra options

Pick the provider and model in `.env` (see `.env.example`):

    VOLTLINE_PROVIDER=anthropic   # the default: Claude Haiku
    VOLTLINE_PROVIDER=google      # Gemini, needs GOOGLE_API_KEY and VOLTLINE_MODEL
    VOLTLINE_PROVIDER=openai      # OpenAI or any OpenAI-compatible API (OpenRouter, Groq, ...),
                                  # needs OPENAI_API_KEY, VOLTLINE_MODEL and maybe OPENAI_BASE_URL
    VOLTLINE_PROVIDER=ollama      # a local open-source model, needs VOLTLINE_MODEL

Always create models through this factory, never directly. Grading switches every solution to Claude
Haiku through it, so the scores compare your engineering, not the model you could afford.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

from langchain_core.language_models import BaseChatModel

from voltline.config import get_settings

HAIKU = "claude-haiku-5-5"

# USD per 1M tokens: (input, output). Costs are only shown for Haiku, the model used for grading.
PRICES: dict[str, tuple[float, float]] = {HAIKU: (0.10, 0.50)}


@dataclass(frozen=True)
class Provider:
    langchain_name: str  # model_provider for init_chat_model
    key_env: str | None  # the env var with the API key (None: no key needed)
    default_model: str | None  # None: VOLTLINE_MODEL is required


PROVIDERS: dict[str, Provider] = {
    "anthropic": Provider("anthropic", "ANTHROPIC_API_KEY", HAIKU),
    "google": Provider("google_genai", "GOOGLE_API_KEY", None),
    "openai": Provider("openai", "OPENAI_API_KEY", None),
    "ollama": Provider("ollama", None, None),
}


class UnsupportedModelError(ValueError):
    pass


def provider_name() -> str:
    """The provider chosen with VOLTLINE_PROVIDER (default: anthropic)."""
    name = (os.getenv("VOLTLINE_PROVIDER") or "anthropic").strip().lower()
    if name not in PROVIDERS:
        raise UnsupportedModelError(f"VOLTLINE_PROVIDER={name!r} is not supported. Use one of: {', '.join(PROVIDERS)}.")
    return name


def model_id() -> str:
    """The model chosen with VOLTLINE_MODEL, or the provider's default."""
    provider = PROVIDERS[provider_name()]
    model = (os.getenv("VOLTLINE_MODEL") or "").strip() or provider.default_model
    model = {"haiku": HAIKU}.get(model, model)  # short name, also used by earlier versions
    if not model:
        raise UnsupportedModelError(
            f"Set VOLTLINE_MODEL in .env: provider {provider_name()!r} has no default model (see .env.example)."
        )
    return model


def missing_key() -> str | None:
    """The env var with the API key the chosen provider needs, if it isn't set; otherwise None."""
    get_settings()  # loads .env
    key_env = PROVIDERS[provider_name()].key_env
    return key_env if key_env and not os.getenv(key_env) else None


def get_model(name: str | None = None, **kwargs: Any) -> BaseChatModel:
    """Return a chat model for the provider and model chosen in `.env`.

    Args:
        name: Leave it out. "haiku" is still accepted from earlier versions and means the same.
        **kwargs: Extra model options (e.g. max_tokens, timeout, max_retries).
            The model itself can only be changed in `.env`.
    """
    if name not in (None, "haiku"):
        raise UnsupportedModelError(f"Choose the model in .env (VOLTLINE_MODEL), not with get_model({name!r}).")
    if "model" in kwargs or "model_name" in kwargs or "model" in (kwargs.get("model_kwargs") or {}):
        raise UnsupportedModelError("The model can only be changed in .env (VOLTLINE_PROVIDER and VOLTLINE_MODEL).")
    if key_env := missing_key():
        raise RuntimeError(f"{key_env} is not set. Copy .env.example to .env and add your key.")

    from langchain.chat_models import init_chat_model

    provider = provider_name()
    kwargs.setdefault("max_tokens", 4096)
    kwargs.setdefault("max_retries", 3)
    kwargs.setdefault("timeout", 120)
    if provider == "ollama":
        # Ollama names these differently and has no retries or timeout options.
        kwargs["num_predict"] = kwargs.pop("max_tokens")
        kwargs.pop("max_retries")
        kwargs.pop("timeout")
        if base_url := os.getenv("OLLAMA_BASE_URL"):
            kwargs.setdefault("base_url", base_url)
    return init_chat_model(model_id(), model_provider=PROVIDERS[provider].langchain_name, **kwargs)


def _base(model: str) -> str:
    return model.removeprefix("models/")  # Gemini sometimes reports "models/<name>"


def other_models(usage_by_model: dict[str, Any], expected: str | None = None) -> set[str]:
    """Models in the usage collected by UsageMetadataCallbackHandler other than the one from get_model()."""
    expected = _base(expected or model_id())
    return {m for m in usage_by_model if not _base(m).startswith(expected)}


def usage_cost(usage_by_model: dict[str, Any]) -> float | None:
    """Cost in USD of the collected token usage, or None if a model other than Haiku was used."""
    if not usage_by_model and model_id() != HAIKU:
        return None
    if other_models(usage_by_model, expected=HAIKU):
        return None
    price_in, price_out = PRICES[HAIKU]
    return sum(
        (u.get("input_tokens", 0) * price_in + u.get("output_tokens", 0) * price_out) / 1e6
        for u in usage_by_model.values()
    )
