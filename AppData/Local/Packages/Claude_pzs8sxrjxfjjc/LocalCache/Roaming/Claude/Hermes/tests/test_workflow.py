"""Tests for the workflow subcommand."""

import pytest
from unittest.mock import patch
from rich.console import Console
from io import StringIO

from hermes.workflow import _SYSTEM

REQUIRED_SECTIONS = [
    "## Workflow Goal",
    "## Trigger",
    "## Inputs & Data Sources",
    "## Processing Logic",
    "## Output Actions",
    "## Failure Checks & Edge Cases",
    "## KPIs to Monitor",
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


def _make_fake_workflow() -> str:
    return "\n".join(f"{s}\n- bullet\n" for s in REQUIRED_SECTIONS)


def test_run_workflow_missing_key_exits(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    from hermes.workflow import run_workflow
    with pytest.raises(SystemExit) as exc:
        run_workflow("appointment reminder SMS for a Doctolib ophthalmology clinic")
    assert exc.value.code == 1


def test_run_workflow_streams_full_response(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    use_case = "send a Brevo SMS reminder 48h before appointment using Doctolib IMAP trigger"

    def fake_stream(system, messages, **kwargs):
        assert messages[0]["content"] == use_case
        yield _make_fake_workflow()

    with patch("hermes.workflow.stream_message", side_effect=fake_stream):
        with patch("hermes.workflow._console", _silent_console()):
            from hermes.workflow import run_workflow
            run_workflow(use_case)


def test_run_workflow_vague_input_does_not_raise(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    def fake_stream(system, messages, **kwargs):
        yield _make_fake_workflow()

    with patch("hermes.workflow.stream_message", side_effect=fake_stream):
        with patch("hermes.workflow._console", _silent_console()):
            from hermes.workflow import run_workflow
            run_workflow("patient reminders")
