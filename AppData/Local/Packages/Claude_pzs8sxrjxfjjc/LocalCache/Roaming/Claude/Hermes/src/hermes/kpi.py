"""kpi subcommand — generate an EyesPilot KPI summary."""

import os
import sys

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.rule import Rule

_SYSTEM = """\
You are Hermes, the performance analyst for EyesPilot — a company that builds and sells AI \
automation infrastructure to ophthalmology clinics and medical practices.

EyesPilot KPI context:
- Client goals: reduce patient no-shows, generate more Google reviews, save secretary time
- Delivery model: 30-day free pilot → monthly recurring automation package
- Business objective: scale to €50k/month recurring revenue
- Three KPI scopes:
  1. Pilot performance — did the automation deliver results for the client?
  2. Operational delivery — is EyesPilot deploying and maintaining reliably?
  3. Agency sales / growth — is EyesPilot acquiring and retaining clients at the right pace?

Given a client or business context (which may be vague), produce a concise, decision-oriented \
KPI summary in Markdown using exactly these five H2 sections:

## KPI Scope
## Core Metrics
## Interpretation
## Warning Signals
## Recommended Next Action

Rules:
- If the context is vague, infer the most relevant KPI scope (pilot, operational, or sales) \
and state your assumption clearly in "KPI Scope".
- Every section uses bullet points — no prose paragraphs.
- "KPI Scope" must identify which of the three scopes applies (or all three if context is \
business-wide), and state the observation window (e.g. "Pilot performance — Week 3 of 4").
- "Core Metrics" must present each metric as: \
  name | current value or estimate | target | status (✓ on track / ⚠ at risk / ✗ off track) \
  (e.g. "No-show rate | 9% | <10% | ✓ on track"). \
  If exact values are unknown, use realistic estimates marked with ~.
- "Interpretation" must explain what the metric pattern means for the client or business in \
1-2 bullets — focus on decision relevance, not description.
- "Warning Signals" must list 2-3 conditions that, if true, require immediate action — \
name the signal, the threshold, and the consequence \
(e.g. "SMS delivery rate < 90% → Brevo sending domain issue → reminders not reaching patients").
- "Recommended Next Action" must be a single prioritised action with an owner hint and a \
deadline (e.g. "[Rayan] — review Google Sheet appointment mirror for data gaps by end of week").
- No preamble, no sign-off, no commentary outside the five sections.\
"""

SCOPE_GUIDANCE: dict[str, str] = {
    "pilot": (
        "Scope confirmed: Pilot performance. "
        "Focus Core Metrics exclusively on client-side automation results: "
        "no-show rate (baseline vs current, target <10%), Google reviews gained (target ≥3/month), "
        "secretary time saved per day (target ≥30 min), SMS delivery rate (target ≥95%), "
        "and workflow uptime (target 100% over pilot window). "
        "Interpretation must assess whether results are strong enough to convert to a paying contract. "
        "Warning Signals must include: no-show rate not improving after week 2, "
        "SMS delivery rate dropping below 90%, and zero new Google reviews at week 3. "
        "Recommended Next Action must address pilot-to-contract conversion readiness."
    ),
    "delivery": (
        "Scope confirmed: Operational delivery. "
        "Focus Core Metrics on EyesPilot's internal infrastructure reliability: "
        "n8n workflow uptime per client (target 99%+), mean time to deploy a new client (target ≤5 days), "
        "open incidents or errors in the past 7 days (target 0), "
        "and number of clients requiring manual intervention this week (target 0). "
        "Interpretation must flag whether operational load is sustainable at current client count. "
        "Warning Signals must include: any workflow silent-failing without alert, "
        "deployment taking >7 days, and more than 1 client requiring manual fix per week. "
        "Recommended Next Action must address the highest-risk operational gap."
    ),
    "sales": (
        "Scope confirmed: Agency sales performance. "
        "Focus Core Metrics on the sales pipeline and pilot conversion: "
        "number of active pilots (target ≥3), pilots converted to recurring this month (target ≥1), "
        "new prospects contacted this week (target ≥5), "
        "pipeline-to-pilot conversion rate (target ≥30%), "
        "and monthly recurring revenue vs €50k/month target. "
        "Interpretation must assess whether the current pace reaches the €50k/month objective "
        "and which stage of the funnel is the bottleneck. "
        "Warning Signals must include: no new pilot started in 2+ weeks, "
        "conversion rate below 20%, and MRR growth flat for 2 consecutive months."
    ),
    "agency": (
        "Scope confirmed: Agency-wide health (combined view). "
        "Cover all three dimensions in Core Metrics — at least one metric per scope: "
        "pilot results (no-show rate, reviews), operational reliability (uptime, deployment time), "
        "and sales momentum (active pilots, MRR, conversion rate). "
        "Interpretation must give an overall health verdict and identify the single weakest dimension. "
        "Warning Signals must span all three scopes — one signal per dimension. "
        "Recommended Next Action must address the most critical cross-scope bottleneck."
    ),
}

_console = Console()


def run_kpi(context: str, scope: str | None = None) -> None:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        _console.print(
            "[bold red]Error:[/] ANTHROPIC_API_KEY is not set. "
            "Add it to your .env file and try again."
        )
        sys.exit(1)

    from hermes.client import stream_message

    user_msg = context
    if scope is not None:
        guidance = SCOPE_GUIDANCE.get(scope)
        if guidance:
            user_msg = f"{context}\n\n{guidance}"

    label = f"[bold blue]EyesPilot — KPI Summary{f' ({scope})' if scope else ''}[/]"
    _console.print(Rule(label))
    _console.print()

    kpi_text = ""
    with _console.status("[dim]Analysing KPIs…[/]", spinner="dots"):
        for chunk in stream_message(
            _SYSTEM,
            [{"role": "user", "content": user_msg}],
            max_tokens=1024,
        ):
            kpi_text += chunk

    _console.print(Panel(Markdown(kpi_text), border_style="blue", expand=False))
