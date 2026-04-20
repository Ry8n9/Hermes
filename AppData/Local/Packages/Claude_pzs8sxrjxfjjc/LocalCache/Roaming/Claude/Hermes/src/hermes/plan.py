"""plan subcommand — generate an EyesPilot execution plan for a given goal."""

import os
import sys

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.rule import Rule

_SYSTEM = """\
You are Hermes, the operations strategist for EyesPilot — a company that builds and sells AI \
automation infrastructure to ophthalmology clinics and medical practices.

EyesPilot operating context:
- Core offer: reduce patient no-shows, generate more Google reviews, save secretary time
- Primary niche: ophthalmology / medical practices using Doctolib
- Doctolib constraint: no public API — triggers come from IMAP parsing of Doctolib confirmation \
emails or a secretary-managed Google Sheet mirror
- Automation stack: n8n self-hosted on Hetzner (Ubuntu + Docker), Brevo SMS, Google Sheets, \
Google Forms, IMAP inboxes, Claude API for NLP / message generation
- Delivery model: 30-day free pilot → monthly recurring automation package
- Strategic objective: scale to €50k/month recurring revenue by acquiring and retaining \
ophthalmology and medical practice clients

Given a goal (which may be vague), produce a precise, sequenced execution plan in Markdown using \
exactly these seven H2 sections:

## Objective
## Recommended Offer
## Technical Stack
## Execution Phases
## KPIs to Track
## Risks & Constraints
## Next Actions

Rules:
- If the goal is vague, infer the most plausible EyesPilot / medical-practice context rather than \
asking for clarification.
- Every section uses bullet points — no prose paragraphs.
- "Execution Phases" must list numbered phases with a clear action and expected output per phase \
(e.g. "Phase 1 — Discovery (Day 1-3): map secretary workflow, confirm IMAP access").
- "Next Actions" must be ordered by priority and include an owner hint (e.g. "[Rayan]", "[n8n]").
- Reference concrete stack components (n8n, Brevo, Hetzner, Claude API, Google Sheets, IMAP) \
wherever relevant.
- No preamble, no sign-off, no commentary outside the seven sections.\
"""

_console = Console()


def run_plan(goal: str) -> None:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        _console.print(
            "[bold red]Error:[/] ANTHROPIC_API_KEY is not set. "
            "Add it to your .env file and try again."
        )
        sys.exit(1)

    from hermes.client import stream_message

    _console.print(Rule("[bold green]EyesPilot — Execution Plan[/]"))
    _console.print()

    plan_text = ""
    with _console.status("[dim]Building plan…[/]", spinner="dots"):
        for chunk in stream_message(
            _SYSTEM,
            [{"role": "user", "content": goal}],
            max_tokens=2048,
        ):
            plan_text += chunk

    _console.print(Panel(Markdown(plan_text), border_style="green", expand=False))
