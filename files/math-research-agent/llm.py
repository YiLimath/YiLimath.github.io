"""A minimal, provider-agnostic wrapper around the OpenAI, Anthropic and Gemini SDKs.

Every exercise in the series imports only `complete` and a few text helpers from
this file, so you can switch providers with two environment variables:

    LLM_PROVIDER = openai | anthropic | google      (default: openai)
    LLM_MODEL    = any model id your account can use (default: see DEFAULT_MODELS)

API keys are read by the SDKs themselves from OPENAI_API_KEY, ANTHROPIC_API_KEY
or GEMINI_API_KEY.  Install only the SDK you need:

    pip install openai        # or: anthropic, google-genai

Model ids change several times a year.  The defaults below were current in
December 2026; check your provider's model page and override with LLM_MODEL.
"""

from __future__ import annotations

import os
import re
import time
from typing import Callable, Optional

DEFAULT_MODELS = {
    "openai": "gpt-6.2-sol",
    "anthropic": "claude-opus-5-5",
    "google": "gemini-4-carbon",
}

# Tests (and readers without an API key) can install a fake model here.
_MOCK: Optional[Callable[[str, Optional[str]], str]] = None


def set_mock(fn: Optional[Callable[[str, Optional[str]], str]]) -> None:
    """Route all calls to `fn(prompt, system)`; pass None to disable."""
    global _MOCK
    _MOCK = fn


def complete(
    prompt: str,
    system: Optional[str] = None,
    *,
    provider: Optional[str] = None,
    model: Optional[str] = None,
    temperature: Optional[float] = None,
    max_tokens: int = 32000,
    retries: int = 3,
) -> str:
    """Send one user message (plus optional system prompt) and return the text reply.

    `temperature` is only sent when given: several reasoning models reject it.
    """
    if _MOCK is not None:
        return _MOCK(prompt, system)

    provider = (provider or os.environ.get("LLM_PROVIDER", "openai")).lower()
    if provider not in DEFAULT_MODELS:
        raise ValueError(f"Unknown provider {provider!r}; use one of {list(DEFAULT_MODELS)}")
    model = model or os.environ.get("LLM_MODEL") or DEFAULT_MODELS[provider]
    call = {"openai": _openai, "anthropic": _anthropic, "google": _google}[provider]

    for attempt in range(retries):
        try:
            return call(prompt, system, model, temperature, max_tokens)
        except Exception:  # rate limits, transient network errors, ...
            if attempt == retries - 1:
                raise
            time.sleep(5 * 2**attempt)
    raise RuntimeError("unreachable")


def _openai(prompt, system, model, temperature, max_tokens):
    from openai import OpenAI

    kwargs = {"model": model, "input": prompt, "max_output_tokens": max_tokens}
    if system:
        kwargs["instructions"] = system
    if temperature is not None:
        kwargs["temperature"] = temperature
    return OpenAI().responses.create(**kwargs).output_text


def _anthropic(prompt, system, model, temperature, max_tokens):
    from anthropic import Anthropic

    kwargs = {
        "model": model,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
    }
    if system:
        kwargs["system"] = system
    if temperature is not None:
        kwargs["temperature"] = temperature
    # Long requests should stream; the SDK assembles the final message for us.
    with Anthropic().messages.stream(**kwargs) as stream:
        message = stream.get_final_message()
    return "".join(block.text for block in message.content if block.type == "text")


def _google(prompt, system, model, temperature, max_tokens):
    from google import genai
    from google.genai import types

    config = types.GenerateContentConfig(
        system_instruction=system,
        temperature=temperature,
        max_output_tokens=max_tokens,
    )
    response = genai.Client().models.generate_content(model=model, contents=prompt, config=config)
    return response.text or ""


# ---------------------------------------------------------------- text helpers


def extract_tag(text: str, tag: str) -> Optional[str]:
    """Return the contents of the LAST <tag>...</tag> block, or None."""
    matches = re.findall(rf"<{tag}>(.*?)</{tag}>", text, flags=re.DOTALL | re.IGNORECASE)
    return matches[-1].strip() if matches else None


def extract_code(text: str, language: str = "python") -> Optional[str]:
    """Return the LAST fenced code block in `language` (or any fenced block)."""
    blocks = re.findall(rf"```(?:{language})?[ \t]*\n(.*?)```", text, flags=re.DOTALL)
    return blocks[-1].strip() if blocks else None
