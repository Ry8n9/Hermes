"""Tests for the client subcommand."""

import pytest
from unittest.mock import patch
from rich.console import Console
from io import StringIO

from hermes.client_profile import _SYSTEM, MODE_GUIDANCE

REQUIRED_SECTIONS = [
    "## Client Snapshot",
    "## Operational Frictions",
    "## Automation Opportunities",
    "## Stack Recommendation",
    "## KPI Focus",
    "## Sales Angle & Likely Objections",
    "## Recommended Next Action",
]

EYESPILOT_KEYWORDS = ["EyesPilot", "Doctolib", "no-show", "Brevo", "n8n", "pilot"]


def test_system_prompt_contains_all_sections():
    for section in REQUIRED_SECTIONS:
        assert section in _SYSTEM, f"Missing section in system prompt: {section}"


def test_system_prompt_encodes_eyespilot_context():
    for kw in EYESPILOT_KEYWORDS:
        assert kw in _SYSTEM, f"Missing EyesPilot keyword in system prompt: {kw}"


def _silent_console() -> Console:
    return Console(file=StringIO(), highlight=False)


def _make_fake_profile() -> str:
    return "\n".join(f"{s}\n- bullet\n" for s in REQUIRED_SECTIONS)


def test_run_client_missing_key_exits(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    from hermes.client_profile import run_client
    with pytest.raises(SystemExit) as exc:
        run_client("solo ophthalmologist in Lyon, Doctolib, ~15% no-show rate")
    assert exc.value.code == 1


def test_run_client_streams_full_response(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    context = "Dr. Martin, Paris, solo ophthalmologist, Doctolib, secretary spends 2h/day on reminder calls"

    def fake_stream(system, messages, **kwargs):
        assert messages[0]["content"] == context
        yield _make_fake_profile()

    with patch("hermes.client_profile.stream_message", side_effect=fake_stream):
        with patch("hermes.client_profile._console", _silent_console()):
            from hermes.client_profile import run_client
            run_client(context)


def test_run_client_vague_input_does_not_raise(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    def fake_stream(system, messages, **kwargs):
        yield _make_fake_profile()

    with patch("hermes.client_profile.stream_message", side_effect=fake_stream):
        with patch("hermes.client_profile._console", _silent_console()):
            from hermes.client_profile import run_client
            run_client("eye clinic in France")


def test_run_client_sends_raw_context(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    captured: list[str] = []

    def fake_stream(system, messages, **kwargs):
        captured.append(messages[0]["content"])
        yield _make_fake_profile()

    with patch("hermes.client_profile.stream_message", side_effect=fake_stream):
        with patch("hermes.client_profile._console", _silent_console()):
            from hermes.client_profile import run_client
            run_client("3-doctor clinic, Lyon, no review strategy")

    assert captured[0] == "3-doctor clinic, Lyon, no review strategy"


# ── MODE_GUIDANCE ─────────────────────────────────────────────────────────────

def test_mode_guidance_covers_all_modes():
    for mode in ("prospect", "pilot", "active"):
        assert mode in MODE_GUIDANCE, f"Missing MODE_GUIDANCE entry for: {mode}"
        assert len(MODE_GUIDANCE[mode]) > 20


@pytest.mark.parametrize("mode", ["prospect", "pilot", "active"])
def test_run_client_injects_mode_guidance(monkeypatch, mode):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    captured: list[str] = []

    def fake_stream(system, messages, **kwargs):
        captured.append(messages[0]["content"])
        yield _make_fake_profile()

    with patch("hermes.client_profile.stream_message", side_effect=fake_stream):
        with patch("hermes.client_profile._console", _silent_console()):
            from hermes.client_profile import run_client
            run_client("Dr. Fontaine, Lyon, solo ophthalmologist", mode)

    assert len(captured) == 1
    msg = captured[0]
    assert "Dr. Fontaine, Lyon, solo ophthalmologist" in msg
    assert MODE_GUIDANCE[mode][:30] in msg


def test_run_client_no_mode_sends_raw_context(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    captured: list[str] = []

    def fake_stream(system, messages, **kwargs):
        captured.append(messages[0]["content"])
        yield _make_fake_profile()

    with patch("hermes.client_profile.stream_message", side_effect=fake_stream):
        with patch("hermes.client_profile._console", _silent_console()):
            from hermes.client_profile import run_client
            run_client("new clinic onboarding")  # no mode

    assert captured[0] == "new clinic onboarding"
