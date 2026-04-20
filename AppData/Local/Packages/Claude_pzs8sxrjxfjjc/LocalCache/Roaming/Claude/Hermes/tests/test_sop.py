"""Tests for the sop subcommand."""

import pytest
from unittest.mock import patch
from rich.console import Console
from io import StringIO

from hermes.sop import _SYSTEM

REQUIRED_SECTIONS = [
    "## SOP Objective",
    "## Preconditions",
    "## Required Inputs & Access",
    "## Step-by-Step Procedure",
    "## Validation Checks",
    "## Common Failure Points",
    "## Escalation & Next Action",
]

EYESPILOT_KEYWORDS = ["EyesPilot", "Doctolib", "n8n", "Brevo", "IMAP", "pilot"]


def test_system_prompt_contains_all_sections():
    for section in REQUIRED_SECTIONS:
        assert section in _SYSTEM, f"Missing section in system prompt: {section}"


def test_system_prompt_encodes_eyespilot_context():
    for kw in EYESPILOT_KEYWORDS:
        assert kw in _SYSTEM, f"Missing EyesPilot keyword in system prompt: {kw}"


def _silent_console() -> Console:
    return Console(file=StringIO(), highlight=False)


def _make_fake_sop() -> str:
    return "\n".join(f"{s}\n- bullet\n" for s in REQUIRED_SECTIONS)


def test_run_sop_missing_key_exits(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    from hermes.sop import run_sop
    with pytest.raises(SystemExit) as exc:
        run_sop("onboard a new ophthalmology clinic onto the n8n reminder workflow")
    assert exc.value.code == 1


def test_run_sop_streams_full_response(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    task = "set up the Doctolib IMAP trigger and Brevo SMS reminder workflow for a new clinic"

    def fake_stream(system, messages, **kwargs):
        assert messages[0]["content"] == task
        yield _make_fake_sop()

    with patch("hermes.sop.stream_message", side_effect=fake_stream):
        with patch("hermes.sop._console", _silent_console()):
            from hermes.sop import run_sop
            run_sop(task)


def test_run_sop_vague_input_does_not_raise(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    def fake_stream(system, messages, **kwargs):
        yield _make_fake_sop()

    with patch("hermes.sop.stream_message", side_effect=fake_stream):
        with patch("hermes.sop._console", _silent_console()):
            from hermes.sop import run_sop
            run_sop("reminder workflow")
