"""Tests for the objection subcommand."""

import pytest
from unittest.mock import patch
from rich.console import Console
from io import StringIO

import pytest

from hermes.objection import _SYSTEM, TYPE_GUIDANCE

REQUIRED_SECTIONS = [
    "## Objection Detected",
    "## Recommended Response",
    "## Reassurance Angle",
    "## Follow-up Question",
]

EYESPILOT_KEYWORDS = ["EyesPilot", "Doctolib", "no-show", "pilot", "RGPD"]


def test_system_prompt_contains_all_sections():
    for section in REQUIRED_SECTIONS:
        assert section in _SYSTEM, f"Missing section in system prompt: {section}"


def test_system_prompt_encodes_eyespilot_context():
    for kw in EYESPILOT_KEYWORDS:
        assert kw in _SYSTEM, f"Missing EyesPilot keyword in system prompt: {kw}"


def _silent_console() -> Console:
    return Console(file=StringIO(), highlight=False)


def _make_fake_response() -> str:
    return "\n".join(f"{s}\n- bullet\n" for s in REQUIRED_SECTIONS)


def test_run_objection_missing_key_exits(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    from hermes.objection import run_objection
    with pytest.raises(SystemExit) as exc:
        run_objection("we're worried about patient data and RGPD compliance")
    assert exc.value.code == 1


def test_run_objection_streams_full_response(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    obj = "we already send reminders manually, it works fine"

    def fake_stream(system, messages, **kwargs):
        assert messages[0]["content"] == obj
        yield _make_fake_response()

    with patch("hermes.objection.stream_message", side_effect=fake_stream):
        with patch("hermes.objection._console", _silent_console()):
            from hermes.objection import run_objection
            run_objection(obj)


def test_run_objection_vague_input_does_not_raise(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    def fake_stream(system, messages, **kwargs):
        yield _make_fake_response()

    with patch("hermes.objection.stream_message", side_effect=fake_stream):
        with patch("hermes.objection._console", _silent_console()):
            from hermes.objection import run_objection
            run_objection("not interested")


# ── TYPE_GUIDANCE ─────────────────────────────────────────────────────────────

def test_type_guidance_covers_all_types():
    for t in ("rgpd", "budget", "doctolib", "complexity", "timing", "trust"):
        assert t in TYPE_GUIDANCE, f"Missing TYPE_GUIDANCE entry for: {t}"
        assert len(TYPE_GUIDANCE[t]) > 20


@pytest.mark.parametrize("objection_type", ["rgpd", "budget", "doctolib", "complexity", "timing", "trust"])
def test_run_objection_injects_type_guidance(monkeypatch, objection_type):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    captured: list[str] = []

    def fake_stream(system, messages, **kwargs):
        captured.append(messages[0]["content"])
        yield _make_fake_response()

    with patch("hermes.objection.stream_message", side_effect=fake_stream):
        with patch("hermes.objection._console", _silent_console()):
            from hermes.objection import run_objection
            run_objection("I have concerns", objection_type)

    assert len(captured) == 1
    msg = captured[0]
    assert "I have concerns" in msg
    assert TYPE_GUIDANCE[objection_type][:30] in msg


def test_run_objection_no_type_sends_raw_text(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    captured: list[str] = []

    def fake_stream(system, messages, **kwargs):
        captured.append(messages[0]["content"])
        yield _make_fake_response()

    with patch("hermes.objection.stream_message", side_effect=fake_stream):
        with patch("hermes.objection._console", _silent_console()):
            from hermes.objection import run_objection
            run_objection("not sure about this")  # no type

    assert captured[0] == "not sure about this"
