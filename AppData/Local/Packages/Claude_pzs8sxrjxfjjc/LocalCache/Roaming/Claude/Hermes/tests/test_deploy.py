"""Tests for the deploy subcommand."""

import pytest
from unittest.mock import patch
from rich.console import Console
from io import StringIO

import pytest

from hermes.deploy import _SYSTEM, STAGE_GUIDANCE

REQUIRED_SECTIONS = [
    "## Deployment Objective",
    "## Preconditions & Required Access",
    "## Infrastructure Setup",
    "## Workflow Setup Order",
    "## Validation Tests",
    "## Go-Live Checklist",
    "## Risks & Blockers",
]

EYESPILOT_KEYWORDS = ["EyesPilot", "Doctolib", "n8n", "Brevo", "Hetzner", "IMAP"]


def test_system_prompt_contains_all_sections():
    for section in REQUIRED_SECTIONS:
        assert section in _SYSTEM, f"Missing section in system prompt: {section}"


def test_system_prompt_encodes_eyespilot_context():
    for kw in EYESPILOT_KEYWORDS:
        assert kw in _SYSTEM, f"Missing EyesPilot keyword in system prompt: {kw}"


def _silent_console() -> Console:
    return Console(file=StringIO(), highlight=False)


def _make_fake_deploy() -> str:
    return "\n".join(f"{s}\n- bullet\n" for s in REQUIRED_SECTIONS)


def test_run_deploy_missing_key_exits(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    from hermes.deploy import run_deploy
    with pytest.raises(SystemExit) as exc:
        run_deploy("new ophthalmology clinic in Lyon, reminder SMS + review request workflows")
    assert exc.value.code == 1


def test_run_deploy_streams_full_response(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    context = "Dr. Fontaine, Paris, fresh Hetzner VPS, needs IMAP reminder + Google review workflows"

    def fake_stream(system, messages, **kwargs):
        assert messages[0]["content"] == context
        yield _make_fake_deploy()

    with patch("hermes.deploy.stream_message", side_effect=fake_stream):
        with patch("hermes.deploy._console", _silent_console()):
            from hermes.deploy import run_deploy
            run_deploy(context)


def test_run_deploy_vague_input_does_not_raise(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    def fake_stream(system, messages, **kwargs):
        yield _make_fake_deploy()

    with patch("hermes.deploy.stream_message", side_effect=fake_stream):
        with patch("hermes.deploy._console", _silent_console()):
            from hermes.deploy import run_deploy
            run_deploy("new clinic onboarding")


# ── STAGE_GUIDANCE ────────────────────────────────────────────────────────────

def test_stage_guidance_covers_all_stages():
    for s in ("pilot", "production", "migration"):
        assert s in STAGE_GUIDANCE, f"Missing STAGE_GUIDANCE entry for: {s}"
        assert len(STAGE_GUIDANCE[s]) > 20


@pytest.mark.parametrize("stage", ["pilot", "production", "migration"])
def test_run_deploy_injects_stage_guidance(monkeypatch, stage):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    captured: list[str] = []

    def fake_stream(system, messages, **kwargs):
        captured.append(messages[0]["content"])
        yield _make_fake_deploy()

    with patch("hermes.deploy.stream_message", side_effect=fake_stream):
        with patch("hermes.deploy._console", _silent_console()):
            from hermes.deploy import run_deploy
            run_deploy("Dr. Fontaine, Paris, fresh VPS", stage)

    assert len(captured) == 1
    msg = captured[0]
    assert "Dr. Fontaine, Paris, fresh VPS" in msg
    assert STAGE_GUIDANCE[stage][:30] in msg


def test_run_deploy_no_stage_sends_raw_context(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    captured: list[str] = []

    def fake_stream(system, messages, **kwargs):
        captured.append(messages[0]["content"])
        yield _make_fake_deploy()

    with patch("hermes.deploy.stream_message", side_effect=fake_stream):
        with patch("hermes.deploy._console", _silent_console()):
            from hermes.deploy import run_deploy
            run_deploy("new clinic onboarding")  # no stage

    assert captured[0] == "new clinic onboarding"
