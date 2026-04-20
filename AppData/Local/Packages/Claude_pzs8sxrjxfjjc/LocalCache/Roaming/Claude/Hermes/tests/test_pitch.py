"""Tests for the pitch subcommand."""

import pytest
from unittest.mock import patch
from rich.console import Console
from io import StringIO

import pytest

from hermes.pitch import _SYSTEM, CHANNEL_GUIDANCE

REQUIRED_SECTIONS = [
    "## Prospect Context",
    "## Core Angle",
    "## Short Pitch",
    "## Objection-Handling Angle",
    "## CTA & Next Step",
]

EYESPILOT_KEYWORDS = ["EyesPilot", "Doctolib", "no-show", "pilot", "Brevo"]


def test_system_prompt_contains_all_sections():
    for section in REQUIRED_SECTIONS:
        assert section in _SYSTEM, f"Missing section in system prompt: {section}"


def test_system_prompt_encodes_eyespilot_context():
    for kw in EYESPILOT_KEYWORDS:
        assert kw in _SYSTEM, f"Missing EyesPilot keyword in system prompt: {kw}"


def _silent_console() -> Console:
    return Console(file=StringIO(), highlight=False)


def _make_fake_pitch() -> str:
    return "\n".join(f"{s}\n- bullet\n" for s in REQUIRED_SECTIONS)


def test_run_pitch_missing_key_exits(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    from hermes.pitch import run_pitch
    with pytest.raises(SystemExit) as exc:
        run_pitch("solo ophthalmologist in Lyon, high no-show rate, uses Doctolib")
    assert exc.value.code == 1


def test_run_pitch_streams_full_response(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    prospect = "3-doctor ophthalmology practice in Paris, ~18% no-show rate, secretary overwhelmed"

    def fake_stream(system, messages, **kwargs):
        assert messages[0]["content"] == prospect
        yield _make_fake_pitch()

    with patch("hermes.pitch.stream_message", side_effect=fake_stream):
        with patch("hermes.pitch._console", _silent_console()):
            from hermes.pitch import run_pitch
            run_pitch(prospect)


def test_run_pitch_vague_input_does_not_raise(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    def fake_stream(system, messages, **kwargs):
        yield _make_fake_pitch()

    with patch("hermes.pitch.stream_message", side_effect=fake_stream):
        with patch("hermes.pitch._console", _silent_console()):
            from hermes.pitch import run_pitch
            run_pitch("eye doctor")


# ── channel guidance ──────────────────────────────────────────────────────────

def test_channel_guidance_covers_all_channels():
    for ch in ("email", "call", "whatsapp", "linkedin"):
        assert ch in CHANNEL_GUIDANCE, f"Missing channel guidance for: {ch}"
        assert len(CHANNEL_GUIDANCE[ch]) > 20


@pytest.mark.parametrize("channel", ["email", "call", "whatsapp", "linkedin"])
def test_run_pitch_injects_channel_guidance(monkeypatch, channel):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    captured: list[str] = []

    def fake_stream(system, messages, **kwargs):
        captured.append(messages[0]["content"])
        yield _make_fake_pitch()

    with patch("hermes.pitch.stream_message", side_effect=fake_stream):
        with patch("hermes.pitch._console", _silent_console()):
            from hermes.pitch import run_pitch
            run_pitch("ophthalmology clinic in Bordeaux", channel)

    assert len(captured) == 1
    msg = captured[0]
    assert "ophthalmology clinic in Bordeaux" in msg
    assert CHANNEL_GUIDANCE[channel][:30] in msg


def test_run_pitch_default_channel_is_email(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    captured: list[str] = []

    def fake_stream(system, messages, **kwargs):
        captured.append(messages[0]["content"])
        yield _make_fake_pitch()

    with patch("hermes.pitch.stream_message", side_effect=fake_stream):
        with patch("hermes.pitch._console", _silent_console()):
            from hermes.pitch import run_pitch
            run_pitch("eye clinic")  # no channel arg

    assert CHANNEL_GUIDANCE["email"][:30] in captured[0]
