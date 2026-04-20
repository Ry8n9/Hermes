"""Tests for the kpi subcommand."""

import pytest
from unittest.mock import patch
from rich.console import Console
from io import StringIO

import pytest

from hermes.kpi import _SYSTEM, SCOPE_GUIDANCE

REQUIRED_SECTIONS = [
    "## KPI Scope",
    "## Core Metrics",
    "## Interpretation",
    "## Warning Signals",
    "## Recommended Next Action",
]

EYESPILOT_KEYWORDS = ["EyesPilot", "no-show", "pilot", "recurring", "Google"]


def test_system_prompt_contains_all_sections():
    for section in REQUIRED_SECTIONS:
        assert section in _SYSTEM, f"Missing section in system prompt: {section}"


def test_system_prompt_encodes_eyespilot_context():
    for kw in EYESPILOT_KEYWORDS:
        assert kw in _SYSTEM, f"Missing EyesPilot keyword in system prompt: {kw}"


def _silent_console() -> Console:
    return Console(file=StringIO(), highlight=False)


def _make_fake_kpi() -> str:
    return "\n".join(f"{s}\n- bullet\n" for s in REQUIRED_SECTIONS)


def test_run_kpi_missing_key_exits(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    from hermes.kpi import run_kpi
    with pytest.raises(SystemExit) as exc:
        run_kpi("Dr. Leclerc pilot, week 3, no-show rate down from 15% to 8%")
    assert exc.value.code == 1


def test_run_kpi_streams_full_response(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    context = "Dr. Martin, Lyon, pilot week 4, no-show 14%→7%, 4 new Google reviews, secretary time saved ~40 min/day"

    def fake_stream(system, messages, **kwargs):
        assert messages[0]["content"] == context
        yield _make_fake_kpi()

    with patch("hermes.kpi.stream_message", side_effect=fake_stream):
        with patch("hermes.kpi._console", _silent_console()):
            from hermes.kpi import run_kpi
            run_kpi(context)


def test_run_kpi_vague_input_does_not_raise(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    def fake_stream(system, messages, **kwargs):
        yield _make_fake_kpi()

    with patch("hermes.kpi.stream_message", side_effect=fake_stream):
        with patch("hermes.kpi._console", _silent_console()):
            from hermes.kpi import run_kpi
            run_kpi("EyesPilot overall business performance")


# ── SCOPE_GUIDANCE ────────────────────────────────────────────────────────────

def test_scope_guidance_covers_all_scopes():
    for s in ("pilot", "delivery", "sales", "agency"):
        assert s in SCOPE_GUIDANCE, f"Missing SCOPE_GUIDANCE entry for: {s}"
        assert len(SCOPE_GUIDANCE[s]) > 20


@pytest.mark.parametrize("scope", ["pilot", "delivery", "sales", "agency"])
def test_run_kpi_injects_scope_guidance(monkeypatch, scope):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    captured: list[str] = []

    def fake_stream(system, messages, **kwargs):
        captured.append(messages[0]["content"])
        yield _make_fake_kpi()

    with patch("hermes.kpi.stream_message", side_effect=fake_stream):
        with patch("hermes.kpi._console", _silent_console()):
            from hermes.kpi import run_kpi
            run_kpi("Dr. Leclerc, Lyon, pilot week 3", scope)

    assert len(captured) == 1
    msg = captured[0]
    assert "Dr. Leclerc, Lyon, pilot week 3" in msg
    assert SCOPE_GUIDANCE[scope][:30] in msg


def test_run_kpi_no_scope_sends_raw_context(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    captured: list[str] = []

    def fake_stream(system, messages, **kwargs):
        captured.append(messages[0]["content"])
        yield _make_fake_kpi()

    with patch("hermes.kpi.stream_message", side_effect=fake_stream):
        with patch("hermes.kpi._console", _silent_console()):
            from hermes.kpi import run_kpi
            run_kpi("some clinic context")  # no scope

    assert captured[0] == "some clinic context"
