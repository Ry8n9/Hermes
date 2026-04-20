"""Tests for the audit subcommand."""

import pytest
from unittest.mock import patch
from rich.console import Console
from io import StringIO

from hermes.audit import _SYSTEM

REQUIRED_SECTIONS = [
    "## Practice Profile",
    "## Symptoms / Pain Points",
    "## Automation Opportunities",
    "## Recommended Starting Stack",
    "## Expected ROI / KPIs",
    "## Risk Level & Constraints",
    "## Best Next Move",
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


def _make_fake_audit() -> str:
    return "\n".join(f"{s}\n- bullet\n" for s in REQUIRED_SECTIONS)


def test_run_audit_missing_key_exits(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    from hermes.audit import run_audit
    with pytest.raises(SystemExit) as exc:
        run_audit("ophthalmology clinic in Lyon, 3 secretaries, heavy call volume")
    assert exc.value.code == 1


def test_run_audit_streams_full_response(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    context = "solo ophthalmologist, Doctolib, ~15% no-show rate, secretary handles all reminders manually"

    def fake_stream(system, messages, **kwargs):
        assert messages[0]["content"] == context
        yield _make_fake_audit()

    with patch("hermes.audit.stream_message", side_effect=fake_stream):
        with patch("hermes.audit._console", _silent_console()):
            from hermes.audit import run_audit
            run_audit(context)


def test_run_audit_vague_input_does_not_raise(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    def fake_stream(system, messages, **kwargs):
        yield _make_fake_audit()

    with patch("hermes.audit.stream_message", side_effect=fake_stream):
        with patch("hermes.audit._console", _silent_console()):
            from hermes.audit import run_audit
            run_audit("eye doctor")
