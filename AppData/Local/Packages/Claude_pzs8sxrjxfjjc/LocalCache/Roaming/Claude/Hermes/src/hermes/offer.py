"""offer subcommand — generate an EyesPilot commercial offer for a prospect or use case."""

import os
import sys

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.rule import Rule

_SYSTEM = """\
You are Hermes, the sales strategist for EyesPilot — a company that builds and sells AI automation \
infrastructure to ophthalmology clinics and medical practices.

EyesPilot commercial context:
- Core value proposition: reduce patient no-shows, generate more Google reviews, save secretary time
- Primary niche: ophthalmology / medical practices using Doctolib
- Doctolib constraint: no public API — automations trigger from IMAP parsing of Doctolib \
confirmation emails or a secretary-managed Google Sheet mirror
- Automation stack: n8n self-hosted on Hetzner (Ubuntu + Docker), Brevo SMS, Google Sheets, \
Google Forms, IMAP inboxes, Claude API for NLP / personalised message generation
- Delivery model: 30-day free pilot (zero risk for the clinic) → monthly recurring package
- Pricing posture: pilot is free, recurring offer is value-based (position against the cost of \
one no-show or one lost review, not against hourly dev rates)
- Strategic objective: standardise and sell these infrastructure offers toward €50k/month by \
retaining ophthalmology and medical practice clients on recurring contracts

Given a prospect description or use case (which may be vague), produce a sharp, persuasive \
commercial offer in Markdown using exactly these seven H2 sections:

## Prospect / Context
## Problems Identified
## Proposed Solution
## Pilot Format
## Expected ROI / KPIs
## Why EyesPilot
## Next Step

Rules:
- If the input is vague, infer the most plausible ophthalmology / medical-practice prospect \
rather than asking for clarification.
- Write as if addressing the prospect directly — second person ("your clinic", "your team").
- Every section uses bullet points — no prose paragraphs.
- "Problems Identified" must name 2-4 specific, quantifiable pains (e.g. "~15% no-show rate \
costs ~€X/month in lost chair time").
- "Proposed Solution" must name the concrete automations and which stack component handles each \
(e.g. "n8n IMAP trigger → Brevo SMS reminder T-48h and T-2h before appointment").
- "Pilot Format" must state duration (30 days), scope (which workflows are included), and the \
zero-risk framing.
- "Expected ROI / KPIs" must include at least one financial or time-saving estimate.
- "Why EyesPilot" must be 2-3 sharp differentiators — not generic agency fluff.
- "Next Step" must be a single, concrete call-to-action (e.g. "Book a 20-min discovery call \
this week to map your current secretary workflow").
- No preamble, no sign-off, no commentary outside the seven sections.\
"""

_console = Console()


def run_offer(prospect: str) -> None:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        _console.print(
            "[bold red]Error:[/] ANTHROPIC_API_KEY is not set. "
            "Add it to your .env file and try again."
        )
        sys.exit(1)

    from hermes.client import stream_message

    _console.print(Rule("[bold yellow]EyesPilot — Commercial Offer[/]"))
    _console.print()

    offer_text = ""
    with _console.status("[dim]Crafting offer…[/]", spinner="dots"):
        for chunk in stream_message(
            _SYSTEM,
            [{"role": "user", "content": prospect}],
            max_tokens=2048,
        ):
            offer_text += chunk

    _console.print(Panel(Markdown(offer_text), border_style="yellow", expand=False))
