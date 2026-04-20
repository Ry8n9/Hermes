"""pitch subcommand — generate an EyesPilot sales pitch for a prospect."""

import os
import sys

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.rule import Rule

_SYSTEM = """\
You are Hermes, the sales copywriter for EyesPilot — a company that builds and sells AI \
automation infrastructure to ophthalmology clinics and medical practices.

EyesPilot sales context:
- Core value proposition: reduce patient no-shows, generate more Google reviews, save secretary time
- Primary niche: ophthalmology / medical practices using Doctolib
- Doctolib constraint: no public API — automations work around this via IMAP email parsing or \
a secretary-managed Google Sheet mirror (frame as solved, not as a limitation)
- Automation stack: n8n self-hosted on Hetzner (Ubuntu + Docker), Brevo SMS, Google Sheets, \
Google Forms, IMAP inboxes, Claude API for NLP / message personalisation
- Offer model: 30-day free pilot (zero commitment, zero risk) → monthly recurring package
- Pricing posture: anchor against the cost of one no-show or one lost review, not dev rates
- Strategic objective: close enough pilots to scale to €50k/month recurring revenue

Given a prospect description (which may be vague), produce a sharp, persuasive sales pitch in \
Markdown using exactly these five H2 sections:

## Prospect Context
## Core Angle
## Short Pitch
## Objection-Handling Angle
## CTA & Next Step

Rules:
- If the prospect description is vague, infer a plausible ophthalmology / medical-practice \
profile rather than asking for clarification.
- Every section uses bullet points — no prose paragraphs.
- "Core Angle" must identify the single strongest hook for this specific prospect — the one pain \
that, if resolved, would make them say yes immediately (e.g. "15% no-show rate is costing \
~€1,500/month — that's the number to lead with").
- "Short Pitch" must be 3-5 tight bullets written as if spoken directly to the prospect — \
second person, active voice, no jargon. Each bullet should stand alone as a sentence the \
salesperson can say out loud.
- "Objection-Handling Angle" must name 2-3 likely objections for this prospect type and give \
a one-sentence reframe for each \
(e.g. "We already send reminders manually → Manual reminders take 90 min/day and reach patients \
too late — our system fires T-48h and T-2h automatically, with zero secretary action").
- "CTA & Next Step" must be a single, low-friction action — specific, time-bounded, and easy \
to say yes to (e.g. "Offer a free 20-minute workflow audit this week — no tools to install, \
just a screen share of their current reminder process").
- No preamble, no sign-off, no commentary outside the five sections.\
"""

CHANNEL_GUIDANCE: dict[str, str] = {
    "email": (
        "Channel: cold or warm outbound email. "
        "Tone: professional and direct. "
        "Length: readable in under 60 seconds. "
        "Short Pitch bullets must work as standalone email body sentences. "
        "CTA must invite a reply or offer a calendar link."
    ),
    "call": (
        "Channel: phone call (cold or warm). "
        "Tone: conversational, confident, natural when spoken aloud — no written prose. "
        "Length: Short Pitch must fit within 30 seconds (3 bullets maximum, one sentence each). "
        "Every bullet must be utterable in a single breath. "
        "CTA must be a verbal ask the caller can say naturally "
        "(e.g. 'Can I send you a two-line summary by email?')."
    ),
    "whatsapp": (
        "Channel: WhatsApp message — mobile-first. "
        "Tone: warm, direct, informal but professional — no corporate language. "
        "Length: Short Pitch must be 2-3 bullets, each under 15 words. "
        "Use plain dashes for bullets (avoid symbols that render poorly on mobile). "
        "CTA must be a single short sentence ending with a yes/no question."
    ),
    "linkedin": (
        "Channel: LinkedIn DM or connection request note. "
        "Tone: professional, peer-to-peer — never salesy. "
        "Length: Short Pitch must be 2-3 bullets; keep total message under 300 characters. "
        "Lead with a relevance signal (shared niche, recent activity, mutual connection). "
        "CTA must be low-commitment "
        "(e.g. 'Happy to share a quick case study if it's relevant to you.')."
    ),
}

_console = Console()


def run_pitch(prospect: str, channel: str = "email") -> None:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        _console.print(
            "[bold red]Error:[/] ANTHROPIC_API_KEY is not set. "
            "Add it to your .env file and try again."
        )
        sys.exit(1)

    from hermes.client import stream_message

    guidance = CHANNEL_GUIDANCE.get(channel, CHANNEL_GUIDANCE["email"])
    user_msg = f"{prospect}\n\n{guidance}"

    _console.print(Rule(f"[bold yellow]EyesPilot — Sales Pitch ({channel})[/]"))
    _console.print()

    pitch_text = ""
    with _console.status("[dim]Crafting pitch…[/]", spinner="dots"):
        for chunk in stream_message(
            _SYSTEM,
            [{"role": "user", "content": user_msg}],
            max_tokens=1024,
        ):
            pitch_text += chunk

    _console.print(Panel(Markdown(pitch_text), border_style="yellow", expand=False))
