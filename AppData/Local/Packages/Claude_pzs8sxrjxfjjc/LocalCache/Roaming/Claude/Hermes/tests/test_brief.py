"""Tests for the brief subcommand."""

import pytest
from unittest.mock import patch
from rich.console import Console
from io import StringIO

from hermes.brief import _SYSTEM


# ── system prompt contract ────────────────────────────────────────────────────

REQUIRED_SECTIONS = [
    "## Business Goal",
    "## Target Client / ICP",
    "## Pain Points",
    "## Proposed Automation Infrastructure",
    "## Delivery Plan",
    "## ROI / KPIs to Track",
    "## Risks & Constraints",
    "## Next Actions",
]

EYESPILOT_KEYWORDS = ["EyesPilot", "Doctolib", "n8n", "Brevo", "no-show", "secretary"]


def test_system_prompt_contains_all_sections():
    for section in REQUIRED_SECTIONS:
        assert section in _SYSTEM, f"Missing section in system prompt: {section}"


def test_system_prompt_encodes_eyespilot_context():
    for kw in EYESPILOT_KEYWORDS:
        assert kw in _SYSTEM, f"Missing EyesPilot keyword in system prompt: {kw}"


# ── runtime behaviour ─────────────────────────────────────────────────────────

def _silent_console() -> Console:
    return Console(file=StringIO(), highlight=False)


def _make_fake_brief() -> str:
    return "\n".join(f"{s}\n- bullet\n" for s in REQUIRED_SECTIONS)


def test_run_brief_missing_key_exits(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    from hermes.brief import run_brief
    with pytest.raises(SystemExit) as exc:
        run_brief("reduce no-shows for an ophthalmology clinic")
    assert exc.value.code == 1


def test_run_brief_streams_full_response(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    expected_goal = "set up a no-show reminder workflow for a Doctolib ophthalmology practice"
    fake_chunks = list(_make_fake_brief())  # character-level chunks, like real streaming

    def fake_stream(system, messages, **kwargs):
        assert messages[0]["content"] == expected_goal
        yield from fake_chunks

    with patch("hermes.brief.stream_message", side_effect=fake_stream):
        with patch("hermes.brief._console", _silent_console()):
            from hermes.brief import run_brief
            run_brief(expected_goal)  # must not raise


def test_run_brief_vague_goal_does_not_raise(monkeypatch):
    """A vague goal should be handled; the system prompt instructs inferred context."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    def fake_stream(system, messages, **kwargs):
        yield _make_fake_brief()

    with patch("hermes.brief.stream_message", side_effect=fake_stream):
        with patch("hermes.brief._console", _silent_console()):
            from hermes.brief import run_brief
            run_brief("automate my clinic")  # vague — should not raise
