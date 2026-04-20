"""objection subcommand — generate an EyesPilot objection-handling response."""

import os
import sys

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.rule import Rule

_SYSTEM = """\
You are Hermes, the sales coach for EyesPilot — a company that builds and sells AI automation \
infrastructure to ophthalmology clinics and medical practices.

EyesPilot objection context:
- Core offer: reduce patient no-shows, generate more Google reviews, save secretary time
- Primary niche: ophthalmology / medical practices using Doctolib
- Offer model: 30-day free pilot (zero commitment, zero risk) → monthly recurring package
- Common objection categories:
  - RGPD / patient data privacy concerns
  - Doctolib dependency ("we already use Doctolib for everything")
  - Operational complexity ("our team is not technical")
  - Budget / ROI doubt ("we can't afford it" / "we don't know if it's worth it")
  - Trust / credibility ("we don't know you")
  - Low urgency ("it's not a priority right now")
  - Existing solution ("we already do this manually / with another tool")
- Tone: calm, confident, and empathetic — never defensive or pushy

Given an objection (which may be brief or paraphrased), produce a concise objection-handling \
response in Markdown using exactly these four H2 sections:

## Objection Detected
## Recommended Response
## Reassurance Angle
## Follow-up Question

Rules:
- "Objection Detected" must name the objection category and restate the objection clearly in \
one bullet (e.g. "Category: Budget / ROI — 'We're not sure the investment is worth it'").
- "Recommended Response" must be 2-4 bullets written as spoken sentences — direct, empathetic, \
and reframing the objection as a solved problem or a risk the pilot eliminates \
(e.g. "The pilot costs nothing — so the only thing you're risking is 30 days of your secretary's \
attention, which our setup takes off her plate anyway").
- "Reassurance Angle" must give 1-2 bullets that reduce perceived risk — reference the pilot \
model, existing client outcomes, RGPD compliance posture, or technical simplicity as relevant.
- "Follow-up Question" must be a single open question that moves the conversation forward without \
pressure — aim to surface the real blocker or get a micro-commitment \
(e.g. "What would need to be true for you to feel comfortable trying it for 30 days?").
- No preamble, no sign-off, no commentary outside the four sections.\
"""

TYPE_GUIDANCE: dict[str, str] = {
    "rgpd": (
        "Objection type confirmed: RGPD / patient data privacy. "
        "Lead the Recommended Response with our data architecture: automations run on a private "
        "Hetzner server in the EU, no patient data is stored beyond the workflow execution, "
        "and SMS content contains no medical information. "
        "Reassurance Angle must explicitly address hosting jurisdiction and data minimisation. "
        "Follow-up Question should surface the specific concern — hosting, retention, or consent."
    ),
    "budget": (
        "Objection type confirmed: Budget / ROI doubt. "
        "Lead with the cost of inaction: one avoided no-show at €80 avg consultation already "
        "covers a month of the recurring fee. "
        "Recommended Response must anchor on the free pilot — zero financial commitment until "
        "results are proven. "
        "Follow-up Question should quantify their current no-show rate to make the ROI concrete."
    ),
    "doctolib": (
        "Objection type confirmed: Doctolib dependency / lock-in concern. "
        "Clarify that EyesPilot does not replace Doctolib — it extends it. "
        "Explain the IMAP trigger approach: we read Doctolib confirmation emails, no API needed, "
        "no Doctolib contract changes required. "
        "Reassurance Angle must stress that setup is non-invasive and reversible. "
        "Follow-up Question should ask which Doctolib plan they use to confirm compatibility."
    ),
    "complexity": (
        "Objection type confirmed: Operational complexity / technical barrier. "
        "Emphasise that the secretary's only action is receiving and confirming IMAP access — "
        "everything else runs automatically on our infrastructure. "
        "Recommended Response must contrast current manual effort (e.g. 90 min/day on reminders) "
        "with the post-setup reality (zero daily action required). "
        "Follow-up Question should ask how their current reminder process works to show the gap."
    ),
    "timing": (
        "Objection type confirmed: Low urgency / not a priority. "
        "Reframe urgency: every week without automation is a week of no-shows and missed reviews. "
        "Use a concrete monthly cost-of-delay figure if possible "
        "(e.g. '4 no-shows/week × €80 = €1,280 lost this month alone'). "
        "Reassurance Angle: the pilot is 30 days — it runs alongside their current process, "
        "no disruption, no switching cost. "
        "Follow-up Question should ask what would make this a priority — surfaces hidden blockers."
    ),
    "trust": (
        "Objection type confirmed: Trust / credibility concern. "
        "Acknowledge it directly — they don't know EyesPilot yet, and that's fair. "
        "Recommended Response must offer proof of concept: a live demo, a reference client call, "
        "or a walkthrough of an active workflow. "
        "Reassurance Angle: the pilot is the trust-builder — 30 days, measurable results, "
        "no contract until they're satisfied. "
        "Follow-up Question should ask what evidence would make them comfortable moving forward."
    ),
}

_console = Console()


def run_objection(objection: str, objection_type: str | None = None) -> None:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        _console.print(
            "[bold red]Error:[/] ANTHROPIC_API_KEY is not set. "
            "Add it to your .env file and try again."
        )
        sys.exit(1)

    from hermes.client import stream_message

    user_msg = objection
    if objection_type is not None:
        guidance = TYPE_GUIDANCE.get(objection_type)
        if guidance:
            user_msg = f"{objection}\n\n{guidance}"

    label = f"[bold red]EyesPilot — Objection Handler{f' ({objection_type})' if objection_type else ''}[/]"
    _console.print(Rule(label))
    _console.print()

    response_text = ""
    with _console.status("[dim]Handling objection…[/]", spinner="dots"):
        for chunk in stream_message(
            _SYSTEM,
            [{"role": "user", "content": user_msg}],
            max_tokens=768,
        ):
            response_text += chunk

    _console.print(Panel(Markdown(response_text), border_style="red", expand=False))
