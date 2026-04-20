"""Tests for the proposal subcommand."""

import pytest
from unittest.mock import patch
from rich.console import Console
from io import StringIO

from hermes.proposal import _SYSTEM

REQUIRED_SECTIONS = [
    "## Client Context",
    "## Problems Observed",
    "## Proposed EyesPilot Solution",
    "## Pilot Scope (30 Days)",
    "## Deliverables",
    "## KPI / Expected ROI",
    "## Constraints & Assumptions",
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


def _make_fake_proposal() -> str:
    return "\n".join(f"{s}\n- bullet\n" for s in REQUIRED_SECTIONS)


def test_run_proposal_missing_key_exits(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    from hermes.proposal import run_proposal
    with pytest.raises(SystemExit) as exc:
        run_proposal("ophthalmology clinic in Bordeaux, 3 doctors, high no-show rate")
    assert exc.value.code == 1


def test_run_proposal_streams_full_response(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    context = "solo ophthalmologist in Lyon, uses Doctolib, secretary overwhelmed, no review strategy"

    def fake_stream(system, messages, **kwargs):
        assert messages[0]["content"] == context
        yield _make_fake_proposal()

    with patch("hermes.proposal.stream_message", side_effect=fake_stream):
        with patch("hermes.proposal._console", _silent_console()):
            from hermes.proposal import run_proposal
            run_proposal(context)


def test_run_proposal_vague_input_does_not_raise(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    def fake_stream(system, messages, **kwargs):
        yield _make_fake_proposal()

    with patch("hermes.proposal.stream_message", side_effect=fake_stream):
        with patch("hermes.proposal._console", _silent_console()):
            from hermes.proposal import run_proposal
            run_proposal("ophthalmology clinic")
