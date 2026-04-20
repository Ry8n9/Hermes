"""Tests for the report subcommand."""

import pytest
from unittest.mock import patch
from rich.console import Console
from io import StringIO

from hermes.report import _SYSTEM, ReportMetrics, build_roi_block

REQUIRED_SECTIONS = [
    "## Client Context",
    "## Pilot Scope",
    "## KPI Summary",
    "## Operational Impact",
    "## Estimated ROI",
    "## Risks & Notes",
    "## Recommendation & Next Step",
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


def _make_fake_report() -> str:
    return "\n".join(f"{s}\n- bullet\n" for s in REQUIRED_SECTIONS)


def test_run_report_missing_key_exits(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    from hermes.report import run_report
    with pytest.raises(SystemExit) as exc:
        run_report("Dr. Martin, Lyon, 30-day pilot complete, no-show rate dropped from 14% to 7%")
    assert exc.value.code == 1


def test_run_report_streams_full_response(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    context = "Dr. Leclerc, Paris, solo ophthalmologist, pilot ran 30 days, no-show rate 15%→8%, 3 new Google reviews"

    def fake_stream(system, messages, **kwargs):
        assert messages[0]["content"] == context
        yield _make_fake_report()

    with patch("hermes.report.stream_message", side_effect=fake_stream):
        with patch("hermes.report._console", _silent_console()):
            from hermes.report import run_report
            run_report(context)


def test_run_report_partial_data_does_not_raise(monkeypatch):
    """Partial or vague pilot data should produce estimated placeholders, not crash."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    def fake_stream(system, messages, **kwargs):
        yield _make_fake_report()

    with patch("hermes.report.stream_message", side_effect=fake_stream):
        with patch("hermes.report._console", _silent_console()):
            from hermes.report import run_report
            run_report("eye clinic, pilot done, not sure of exact numbers")


# ── ReportMetrics / build_roi_block ──────────────────────────────────────────

def test_build_roi_block_full_metrics():
    m = ReportMetrics(
        no_show_before=15.0,
        no_show_after=8.0,
        reviews_gained=5,
        minutes_saved_per_day=45,
        estimated_consultation_value=80.0,
        weekly_no_shows_avoided=4.0,
    )
    block = build_roi_block(m)
    assert "15.0% → 8.0%" in block
    assert "−7.0 pp" in block
    assert "4.0" in block                     # weekly avoided
    assert "€" in block                       # ROI figure present
    assert "45 min/day" in block
    assert "5" in block                       # reviews


def test_build_roi_block_partial_metrics():
    m = ReportMetrics(minutes_saved_per_day=30, reviews_gained=2)
    block = build_roi_block(m)
    assert "30 min/day" in block
    assert "2" in block
    # no no-show or ROI lines — block must not crash or contain None
    assert "None" not in block


def test_metrics_any_set_false_when_empty():
    assert ReportMetrics().any_set() is False


def test_metrics_any_set_true_when_partial():
    assert ReportMetrics(reviews_gained=3).any_set() is True


def test_run_report_with_metrics_injects_computed_block(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-fake")

    captured: list[str] = []

    def fake_stream(system, messages, **kwargs):
        captured.append(messages[0]["content"])
        yield _make_fake_report()

    m = ReportMetrics(
        no_show_before=14.0,
        no_show_after=6.0,
        weekly_no_shows_avoided=3.0,
        estimated_consultation_value=90.0,
    )

    with patch("hermes.report.stream_message", side_effect=fake_stream):
        with patch("hermes.report._console", _silent_console()):
            from hermes.report import run_report
            run_report("Dr. Martin, Lyon", m)

    assert len(captured) == 1
    msg = captured[0]
    assert "Dr. Martin, Lyon" in msg
    assert "14.0% → 6.0%" in msg
    assert "€" in msg
