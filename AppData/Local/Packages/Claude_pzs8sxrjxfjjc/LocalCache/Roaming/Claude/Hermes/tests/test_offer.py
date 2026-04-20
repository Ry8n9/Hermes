"""Tests for the offer subcommand."""

import pytest
from unittest.mock import patch
from rich.console import Console
from io import StringIO

from hermes.offer import _SYSTEM

REQUIRED_SECTIONS = [
    "## Prospect / Context",
    "## Problems Identified",
    "## Proposed Solution",
    "## Pilot Format",
    "## Expected ROI / KPIs",
    "## Why EyesPilot",
    "## Next Step",
]

EYESPILOT_KEYWORDS = ["EyesPilot", "Doctolib", "n8n", "Brevo", "no-show", "pilot"]


def test_system_prompt_contains_all_sections():
    for section in REQUIRED_SECTIONS:
        assert section in _SYSTEM, f"Missing section in system prompt: {section}"


def test_system_prompt_encodes_eyespilot_context():
    for kw in EYESPILOT_KEYWORDS:
        assert kw in _SYSTEM, f"Missing EyesPilot keyword in system prompt: {kw}"


def _silent_console() -> Console:
    return Console(file=StringIO(), highlight=False)


def _make_fake_offer() -> str:
    return "\n".join(f"{s}\n- bullet\n" for s in REQUIRED_SECTIONS)


def test_run_offer_missing_key_exits(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    from hermes.offer import run_offer
    with pytest.raises(SystemExit) as exc:
        run_offer("ophthalmology clinic in Lyon with high no-show rate")
    assert exc.value.code == 1


def test_run_offer_streams_full_response(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    prospect = "solo ophthalmologist in Paris, 20% no-show rate, uses Doctolib"

    def fake_stream(system, messages, **kwargs):
        assert messages[0]["content"] == prospect
        yield _make_fake_offer()

    with patch("hermes.offer.stream_message", side_effect=fake_stream):
        with patch("hermes.offer._console", _silent_console()):
            from hermes.offer import run_offer
            run_offer(prospect)


def test_run_offer_vague_input_does_not_raise(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    def fake_stream(system, messages, **kwargs):
        yield _make_fake_offer()

    with patch("hermes.offer.stream_message", side_effect=fake_stream):
        with patch("hermes.offer._console", _silent_console()):
            from hermes.offer import run_offer
            run_offer("eye clinic")
