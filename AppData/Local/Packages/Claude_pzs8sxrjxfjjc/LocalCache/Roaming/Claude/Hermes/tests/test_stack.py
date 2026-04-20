"""Tests for the stack subcommand."""

import pytest
from unittest.mock import patch
from rich.console import Console
from io import StringIO

from hermes.stack import _SYSTEM, LEVEL_GUIDANCE

REQUIRED_SECTIONS = [
    "## Stack Level",
    "## Core Components",
    "## Integration Points",
    "## Setup Complexity",
    "## Constraints & Tradeoffs",
    "## Recommended First Workflow",
]

EYESPILOT_KEYWORDS = ["EyesPilot", "n8n", "Hetzner", "Brevo", "IMAP", "Doctolib"]


def test_system_prompt_contains_all_sections():
    for section in REQUIRED_SECTIONS:
        assert section in _SYSTEM, f"Missing section in system prompt: {section}"


def test_system_prompt_encodes_eyespilot_context():
    for kw in EYESPILOT_KEYWORDS:
        assert kw in _SYSTEM, f"Missing EyesPilot keyword in system prompt: {kw}"


def _silent_console() -> Console:
    return Console(file=StringIO(), highlight=False)


def _make_fake_stack() -> str:
    return "\n".join(f"{s}\n- bullet\n" for s in REQUIRED_SECTIONS)


def test_run_stack_missing_key_exits(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    from hermes.stack import run_stack
    with pytest.raises(SystemExit) as exc:
        run_stack("solo ophthalmologist in Lyon, Doctolib, needs reminder SMS")
    assert exc.value.code == 1


def test_run_stack_streams_full_response(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    use_case = "3-doctor eye clinic, Doctolib, wants reminder SMS and Google review requests"

    def fake_stream(system, messages, **kwargs):
        assert messages[0]["content"] == use_case
        yield _make_fake_stack()

    with patch("hermes.stack.stream_message", side_effect=fake_stream):
        with patch("hermes.stack._console", _silent_console()):
            from hermes.stack import run_stack
            run_stack(use_case)


def test_run_stack_vague_input_does_not_raise(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    def fake_stream(system, messages, **kwargs):
        yield _make_fake_stack()

    with patch("hermes.stack.stream_message", side_effect=fake_stream):
        with patch("hermes.stack._console", _silent_console()):
            from hermes.stack import run_stack
            run_stack("new clinic onboarding")


# ── LEVEL_GUIDANCE ─────────────────────────────────────────────────────────────

def test_level_guidance_covers_v1_and_v2():
    for level in ("v1", "v2"):
        assert level in LEVEL_GUIDANCE, f"Missing LEVEL_GUIDANCE entry for: {level}"
        assert len(LEVEL_GUIDANCE[level]) > 20


def test_level_guidance_does_not_contain_auto():
    assert "auto" not in LEVEL_GUIDANCE


@pytest.mark.parametrize("level", ["v1", "v2"])
def test_run_stack_injects_level_guidance(monkeypatch, level):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    captured: list[str] = []

    def fake_stream(system, messages, **kwargs):
        captured.append(messages[0]["content"])
        yield _make_fake_stack()

    with patch("hermes.stack.stream_message", side_effect=fake_stream):
        with patch("hermes.stack._console", _silent_console()):
            from hermes.stack import run_stack
            run_stack("solo ophthalmologist in Paris", level)

    assert len(captured) == 1
    msg = captured[0]
    assert "solo ophthalmologist in Paris" in msg
    assert LEVEL_GUIDANCE[level][:30] in msg


def test_run_stack_auto_sends_raw_context(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    captured: list[str] = []

    def fake_stream(system, messages, **kwargs):
        captured.append(messages[0]["content"])
        yield _make_fake_stack()

    with patch("hermes.stack.stream_message", side_effect=fake_stream):
        with patch("hermes.stack._console", _silent_console()):
            from hermes.stack import run_stack
            run_stack("new clinic onboarding")  # default level=auto

    assert captured[0] == "new clinic onboarding"


def test_run_stack_explicit_auto_sends_raw_context(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    captured: list[str] = []

    def fake_stream(system, messages, **kwargs):
        captured.append(messages[0]["content"])
        yield _make_fake_stack()

    with patch("hermes.stack.stream_message", side_effect=fake_stream):
        with patch("hermes.stack._console", _silent_console()):
            from hermes.stack import run_stack
            run_stack("new clinic onboarding", "auto")

    assert captured[0] == "new clinic onboarding"
