"""Tests for the plan subcommand."""

import pytest
from unittest.mock import patch
from rich.console import Console
from io import StringIO

from hermes.plan import _SYSTEM

REQUIRED_SECTIONS = [
    "## Objective",
    "## Recommended Offer",
    "## Technical Stack",
    "## Execution Phases",
    "## KPIs to Track",
    "## Risks & Constraints",
    "## Next Actions",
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


def _make_fake_plan() -> str:
    return "\n".join(f"{s}\n- bullet\n" for s in REQUIRED_SECTIONS)


def test_run_plan_missing_key_exits(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    from hermes.plan import run_plan
    with pytest.raises(SystemExit) as exc:
        run_plan("launch a no-show pilot for an ophthalmology clinic")
    assert exc.value.code == 1


def test_run_plan_streams_full_response(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    goal = "onboard a new ophthalmology clinic onto the 30-day pilot"

    def fake_stream(system, messages, **kwargs):
        assert messages[0]["content"] == goal
        yield _make_fake_plan()

    with patch("hermes.plan.stream_message", side_effect=fake_stream):
        with patch("hermes.plan._console", _silent_console()):
            from hermes.plan import run_plan
            run_plan(goal)


def test_run_plan_vague_goal_does_not_raise(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    def fake_stream(system, messages, **kwargs):
        yield _make_fake_plan()

    with patch("hermes.plan.stream_message", side_effect=fake_stream):
        with patch("hermes.plan._console", _silent_console()):
            from hermes.plan import run_plan
            run_plan("grow my business")
