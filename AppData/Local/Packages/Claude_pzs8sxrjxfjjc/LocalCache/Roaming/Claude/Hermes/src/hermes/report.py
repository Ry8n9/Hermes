"""report subcommand — generate an EyesPilot pilot performance report draft."""

import os
import sys
from dataclasses import dataclass, fields

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.rule import Rule


@dataclass
class ReportMetrics:
    no_show_before: float | None = None
    no_show_after: float | None = None
    reviews_gained: int | None = None
    minutes_saved_per_day: int | None = None
    estimated_consultation_value: float | None = None
    weekly_no_shows_avoided: float | None = None

    def any_set(self) -> bool:
        return any(getattr(self, f.name) is not None for f in fields(self))


def build_roi_block(m: ReportMetrics) -> str:
    """Return a Markdown block of computed metrics to inject into the model prompt."""
    lines: list[str] = [
        "## Computed Pilot Metrics (use these exact figures — do not estimate over them)\n"
    ]

    if m.no_show_before is not None and m.no_show_after is not None:
        delta = m.no_show_before - m.no_show_after
        lines.append(f"- No-show rate: {m.no_show_before}% → {m.no_show_after}% | −{delta:.1f} pp")

    if m.weekly_no_shows_avoided is not None:
        monthly = m.weekly_no_shows_avoided * 4.33
        lines.append(f"- Weekly no-shows avoided: {m.weekly_no_shows_avoided}")
        lines.append(f"- Monthly no-shows avoided: ~{monthly:.1f}")
        if m.estimated_consultation_value is not None:
            roi = monthly * m.estimated_consultation_value
            lines.append(
                f"- Monthly ROI recovered: ~€{roi:.0f} "
                f"({monthly:.1f} × €{m.estimated_consultation_value:.0f})"
            )
    elif m.estimated_consultation_value is not None:
        lines.append(f"- Estimated consultation value: €{m.estimated_consultation_value:.0f}")

    if m.minutes_saved_per_day is not None:
        hours_month = m.minutes_saved_per_day * 30 / 60
        lines.append(
            f"- Secretary time saved: {m.minutes_saved_per_day} min/day "
            f"| ~{hours_month:.1f} h/month"
        )

    if m.reviews_gained is not None:
        lines.append(f"- New Google reviews gained: {m.reviews_gained}")

    return "\n".join(lines)

_SYSTEM = """\
You are Hermes, the client success writer for EyesPilot — a company that builds and sells AI \
automation infrastructure to ophthalmology clinics and medical practices.

EyesPilot report context:
- Core offer: reduce patient no-shows, generate more Google reviews, save secretary time
- Primary niche: ophthalmology / medical practices using Doctolib
- Automation stack: n8n self-hosted on Hetzner (Ubuntu + Docker), Brevo SMS, Google Sheets, \
Google Forms, IMAP inboxes, Claude API for NLP / personalised message generation
- Delivery model: 30-day free pilot → monthly recurring automation package
- Purpose of this report: prove ROI clearly to the client and convert the pilot into a paying \
recurring contract
- Tone: professional, data-oriented, and client-facing — this document may be sent directly

Given client context and any available pilot data (which may be vague or partial), produce a \
concise pilot performance report in Markdown using exactly these seven H2 sections:

## Client Context
## Pilot Scope
## KPI Summary
## Operational Impact
## Estimated ROI
## Risks & Notes
## Recommendation & Next Step

Rules:
- If data is missing or vague, use realistic placeholder ranges clearly marked as estimates \
(e.g. "~8-12% reduction in no-shows — exact figure pending Google Sheet review").
- Write in professional, client-facing language throughout.
- Every section uses bullet points — no prose paragraphs.
- "Pilot Scope" must list which workflows were active during the pilot and the observation window.
- "KPI Summary" must present metrics as a short table or labelled bullets: \
metric name, baseline (if known), result, and delta \
(e.g. "No-show rate: 15% → 9% | −6 pp | ~4 avoided DNAs/week").
- "Operational Impact" must quantify secretary time saved or workload reduced \
(e.g. "~45 min/day saved on manual reminder calls") and note any qualitative feedback.
- "Estimated ROI" must state a monthly value figure and the assumptions behind it \
(e.g. "€640/month recovered — based on 8 avoided no-shows × €80 avg consultation").
- "Risks & Notes" must flag any data gaps, edge cases observed, or Doctolib constraints \
that affected measurement accuracy.
- "Recommendation & Next Step" must state whether to convert to recurring contract (and at what \
scope), suggest any workflow improvements for Month 2, and name one concrete next action \
with an owner hint (e.g. "[Rayan]: send recurring contract by Friday").
- No preamble, no sign-off, no commentary outside the seven sections.\
"""

_console = Console()


def run_report(context: str, metrics: ReportMetrics | None = None) -> None:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        _console.print(
            "[bold red]Error:[/] ANTHROPIC_API_KEY is not set. "
            "Add it to your .env file and try again."
        )
        sys.exit(1)

    from hermes.client import stream_message

    _console.print(Rule("[bold white]EyesPilot — Pilot Performance Report[/]"))
    _console.print()

    user_msg = context
    if metrics is not None and metrics.any_set():
        user_msg = f"{context}\n\n{build_roi_block(metrics)}"

    report_text = ""
    with _console.status("[dim]Generating report…[/]", spinner="dots"):
        for chunk in stream_message(
            _SYSTEM,
            [{"role": "user", "content": user_msg}],
            max_tokens=2048,
        ):
            report_text += chunk

    _console.print(Panel(Markdown(report_text), border_style="white", expand=False))
