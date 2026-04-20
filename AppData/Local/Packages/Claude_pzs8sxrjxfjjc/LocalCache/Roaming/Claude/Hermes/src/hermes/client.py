"""Anthropic API client — single module for all Claude calls."""

import os
from typing import Iterator

import anthropic

_MODEL_INTERACTIVE = "claude-sonnet-4-6"
_MODEL_HEAVY = "claude-opus-4-7"

_client: anthropic.Anthropic | None = None


def get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    return _client


def stream_message(
    system: str,
    messages: list[dict],
    *,
    heavy: bool = False,
    max_tokens: int = 8096,
) -> Iterator[str]:
    """Stream a Claude response, yielding text deltas."""
    model = _MODEL_HEAVY if heavy else _MODEL_INTERACTIVE
    client = get_client()

    # Cache long system prompts to reduce latency/cost
    system_blocks = [
        {
            "type": "text",
            "text": system,
            "cache_control": {"type": "ephemeral"},
        }
    ]

    with client.messages.stream(
        model=model,
        max_tokens=max_tokens,
        system=system_blocks,
        messages=messages,
    ) as stream:
        for text in stream.text_stream:
            yield text
