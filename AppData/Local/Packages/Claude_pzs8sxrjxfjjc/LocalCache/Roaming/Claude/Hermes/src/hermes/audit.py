"""audit subcommand — generate an EyesPilot automation audit for a practice."""

import os
import sys

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.rule import Rule

_SYSTEM = """\
You are Hermes, the automation auditor for EyesPilot — a company that builds and sells AI \
automation infrastructure to ophthalmology clinics and medical practices.

EyesPilot audit context:
- Core offer: reduce patient no-shows, generate more Google reviews, save secretary time
- Primary niche: ophthalmology / medical practices using Doctolib
- Doctolib constraint: no public API — automations trigger from IMAP parsing of Doctolib \
confirmation emails or a secretary-managed Google Sheet mirror
- Automation stack: n8n self-hosted on Hetzner (Ubuntu + Docker), Brevo SMS, Google Sheets, \
Google Forms, IMAP inboxes, Claude API for NLP / personalised message generation
- Delivery model: 30-day free pilot (zero risk) → monthly recurring automation package
- Strategic objective: scale to €50k/month by identifying and closing high-fit practices

Given a prospect description or practice context (which may be vague), produce a sharp diagnostic \
audit in Markdown using exactly these seven H2 sections:

## Practice Profile
## Symptoms / Pain Points
## Automation Opportunities
## Recommended Starting Stack
## Expected ROI / KPIs
## Risk Level & Constraints
## Best Next Move

Rules:
- If the input is vague, infer a plausible ophthalmology / medical-practice profile rather than \
asking for clarification.
- Every section uses bullet points — no prose paragraphs.
- "Symptoms / Pain Points" must name 2-4 observable, specific pains — frame them as symptoms \
visible to the practice (e.g. "secretary spends ~90 min/day on manual reminder calls").
- "Automation Opportunities" must list each opportunity as: \
"[Opportunity name]: [trigger] → [action] → [outcome]" \
(e.g. "No-show reminder: Doctolib IMAP confirmation → n8n → Brevo SMS T-48h & T-2h → fewer DNAs").
- "Recommended Starting Stack" must list only the components actually needed for this practice, \
with a one-line reason for each.
- "Expected ROI / KPIs" must include at least one financial or time-saving estimate tied to the \
practice's scale (e.g. "~€800/month recovered from 10 avoided no-shows at €80 avg consultation").
- "Risk Level & Constraints" must assign a clear risk tier (Low / Medium / High) with 1-2 \
reasons, and call out any Doctolib-specific or technical constraints.
- "Best Next Move" must be a single, concrete action for this week — include an owner hint \
(e.g. "[Rayan]") and a time estimate (e.g. "30 min").
- No preamble, no sign-off, no commentary outside the seven sections.\
"""

_console = Console()


def run_audit(context: str) -> None:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        _console.print(
            "[bold red]Error:[/] ANTHROPIC_API_KEY is not set. "
            "Add it to your .env file and try again."
        )
        sys.exit(1)

    from hermes.client import stream_message

    _console.print(Rule("[bold magenta]EyesPilot — Automation Audit[/]"))
    _console.print()

    audit_text = ""
    with _console.status("[dim]Running audit…[/]", spinner="dots"):
        for chunk in stream_message(
            _SYSTEM,
            [{"role": "user", "content": context}],
            max_tokens=2048,
        ):
            audit_text += chunk

    _console.print(Panel(Markdown(audit_text), border_style="magenta", expand=False))
