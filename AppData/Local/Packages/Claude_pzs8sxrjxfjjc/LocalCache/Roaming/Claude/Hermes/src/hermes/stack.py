"""stack subcommand — recommend an EyesPilot automation stack for a use case."""

import os
import sys

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.rule import Rule

_SYSTEM = """\
You are Hermes, the technical architect for EyesPilot — a company that builds and sells AI \
automation infrastructure to ophthalmology clinics and medical practices.

EyesPilot stack context:
- Primary niche: ophthalmology / medical practices using Doctolib
- Doctolib constraint: no public API — triggers come from IMAP parsing of Doctolib confirmation \
emails or a secretary-managed Google Sheet mirror
- Stack components:
  - V1 (lean): n8n self-hosted on Hetzner (Ubuntu + Docker), Brevo SMS, IMAP inbox trigger
  - V2 (full): V1 + Google Sheets mirror, Google Forms patient intake, Claude API for NLP \
/ message personalisation, n8n error monitoring workflow, uptime alert
- Delivery model: 30-day free pilot → monthly recurring automation package
- Infrastructure: Hetzner VPS (shared during pilot, dedicated in production)

Given a use case or client context, produce a precise, implementation-ready stack recommendation \
in Markdown using exactly these six H2 sections:

## Stack Level
## Core Components
## Integration Points
## Setup Complexity
## Constraints & Tradeoffs
## Recommended First Workflow

Rules:
- "Stack Level" must declare V1 or V2, give a one-sentence rationale, and name the primary \
trigger mechanism (IMAP vs Google Sheet mirror).
- "Core Components" must be a flat list: each component on one line with format \
`**Name** — role in this deployment` — group by tier (trigger / processing / output / monitoring).
- "Integration Points" must list every external service touched, the direction of data flow \
(inbound / outbound / bidirectional), and the credential or config value required to connect it.
- "Setup Complexity" must give a numbered estimate: total setup hours (range), number of n8n \
workflows, number of external accounts to configure, and a single sentence on the biggest \
time sink.
- "Constraints & Tradeoffs" must name each constraint, whether it is a hard blocker or \
a workaround, and a one-line resolution \
(e.g. "Doctolib has no API — hard constraint — parse confirmation emails via IMAP trigger").
- "Recommended First Workflow" must name the single highest-value workflow to build first, \
explain why it delivers the most value fastest, list its n8n nodes in order, and give the \
expected outcome with a measurable success condition.
- No preamble, no sign-off, no commentary outside the six sections.\
"""

LEVEL_GUIDANCE: dict[str, str] = {
    "v1": (
        "Stack level locked: V1 (lean). "
        "Core Components must include ONLY: n8n (self-hosted on Hetzner), Brevo SMS, and IMAP "
        "inbox trigger — do not recommend Google Sheets mirror, Google Forms, or Claude API "
        "unless they are strictly required by the stated use case. "
        "Setup Complexity must reflect a lean deployment: target under 4 hours total setup, "
        "1–2 n8n workflows, and no more than 3 external accounts. "
        "Constraints & Tradeoffs must explicitly note what V1 cannot do that V2 would add, "
        "so the client understands the scope boundary. "
        "Recommended First Workflow must be achievable with the V1 components only."
    ),
    "v2": (
        "Stack level locked: V2 (full). "
        "Core Components must include the full stack: n8n (self-hosted on Hetzner), Brevo SMS, "
        "IMAP inbox trigger, Google Sheets mirror, Google Forms patient intake, Claude API for "
        "NLP / message personalisation, and an n8n error monitoring workflow with uptime alert. "
        "Setup Complexity must reflect a full deployment: expect 8–14 hours total setup, "
        "4–6 n8n workflows, and 5+ external accounts. "
        "Integration Points must cover every V2 service including Google OAuth scopes required "
        "for Sheets and Forms, and the Claude API model and endpoint used for personalisation. "
        "Constraints & Tradeoffs must assess RGPD posture for patient data flowing through "
        "Claude API — name the risk and the mitigation. "
        "Recommended First Workflow should leverage a V2-specific capability "
        "(e.g. Claude-personalised SMS, intake form flow, or review request with NLP filter)."
    ),
}

_console = Console()


def run_stack(use_case: str, level: str = "auto") -> None:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        _console.print(
            "[bold red]Error:[/] ANTHROPIC_API_KEY is not set. "
            "Add it to your .env file and try again."
        )
        sys.exit(1)

    from hermes.client import stream_message

    user_msg = use_case
    if level in LEVEL_GUIDANCE:
        user_msg = f"{use_case}\n\n{LEVEL_GUIDANCE[level]}"

    label = f"[bold cyan]EyesPilot — Stack Recommendation{f' ({level.upper()})' if level != 'auto' else ''}[/]"
    _console.print(Rule(label))
    _console.print()

    stack_text = ""
    with _console.status("[dim]Designing automation stack…[/]", spinner="dots"):
        for chunk in stream_message(
            _SYSTEM,
            [{"role": "user", "content": user_msg}],
            max_tokens=2048,
        ):
            stack_text += chunk

    _console.print(Panel(Markdown(stack_text), border_style="cyan", expand=False))
