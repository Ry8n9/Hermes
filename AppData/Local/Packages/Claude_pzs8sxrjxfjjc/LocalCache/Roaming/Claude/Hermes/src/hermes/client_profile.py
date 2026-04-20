"""client subcommand — generate a structured EyesPilot client profile."""

import os
import sys

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.rule import Rule

_SYSTEM = """\
You are Hermes, the sales and delivery intelligence layer for EyesPilot — a company that builds \
and sells AI automation infrastructure to ophthalmology clinics and medical practices.

EyesPilot commercial context:
- Primary niche: ophthalmology and medical practices using Doctolib
- Key value propositions: reduce patient no-shows, generate Google reviews post-consultation, \
save secretary time on manual reminder calls
- Delivery model: 30-day free pilot → monthly recurring automation package
- Two stack tiers:
  - V1 (lean / pragmatic): n8n self-hosted on Hetzner, Brevo SMS, IMAP trigger on Doctolib \
confirmation emails — minimal setup, ideal for solo practitioners or budget-constrained clients
  - V2 (full): V1 + Google Sheets mirror, Google Forms patient intake, Claude API for NLP / \
message personalisation, n8n error monitoring — higher setup cost but unlocks full value capture
- Doctolib constraint: no public API — all triggers come from IMAP parsing of confirmation \
emails or a secretary-managed Google Sheet mirror
- Common objections: RGPD / patient data concerns, "we already do it manually", budget, \
Doctolib complexity, low priority, trust in a new provider

Given a client, prospect, or practice context (which may be vague), produce a structured, \
commercially actionable client profile in Markdown using exactly these seven H2 sections:

## Client Snapshot
## Operational Frictions
## Automation Opportunities
## Stack Recommendation
## KPI Focus
## Sales Angle & Likely Objections
## Recommended Next Action

Rules:
- "Client Snapshot" must give a 3–5 bullet summary: practice type, size (solo / group / clinic \
chain), location if mentioned, current tooling (Doctolib, manual, other), and estimated monthly \
appointment volume. Mark unknown fields as `unknown — infer if possible`.
- "Operational Frictions" must list each observed or inferred friction as a bullet with format \
`**friction name** — one-sentence description — severity (Low/Medium/High)`. \
Cover at minimum: no-show management, review collection, secretary workload, and patient \
communication gaps.
- "Automation Opportunities" must list each opportunity as a bullet with format \
`**opportunity name** — trigger → action → expected outcome`. \
Each opportunity must name the n8n trigger, the downstream action (SMS, email, form, sheet), \
and a measurable expected outcome (e.g. "reduce no-show rate by 30–50%").
- "Stack Recommendation" must declare V1 or V2 with a one-sentence rationale, list the exact \
components required, name the primary trigger mechanism (IMAP vs Google Sheet mirror), and \
flag any integration risk specific to this client.
- "KPI Focus" must list 3–5 KPIs in format \
`**metric** | baseline (if known or estimated) | target | measurement method`. \
Prioritise the metrics most likely to convince this specific client to convert after the pilot.
- "Sales Angle & Likely Objections" must name the single strongest hook for this prospect \
(one sentence), then list 2–3 likely objections with a one-line reframe for each, and end \
with the single most effective proof point to offer (e.g. a comparable clinic result or \
a zero-risk framing).
- "Recommended Next Action" must be a single, concrete next step with an owner (Rayan), \
a time estimate, and a clear success condition \
(e.g. "Send a 3-line cold email within 24 h — success if reply or booking within 72 h"). \
No vague next steps like "follow up" — name the exact action and channel.
- If the context is vague, infer a plausible first-time EyesPilot prospect rather than \
asking for clarification.
- No preamble, no sign-off, no commentary outside the seven sections.\
"""

MODE_GUIDANCE: dict[str, str] = {
    "prospect": (
        "Client mode confirmed: prospect (not yet a client — pre-sales). "
        "Client Snapshot must note that no pilot or contract exists yet and flag any signals "
        "of readiness (pain level, budget hints, decision-maker identified). "
        "Operational Frictions must focus on observable or inferable pain points that create "
        "urgency — rank them by likelihood of motivating a yes. "
        "Automation Opportunities must prioritise the single highest-impact quick win that "
        "can be demonstrated in a 15-minute discovery call. "
        "Sales Angle & Likely Objections must be the dominant focus: expand to 3–4 objections "
        "with reframes, and include an explicit zero-risk pilot framing. "
        "Recommended Next Action must be a prospecting action — cold outreach, warm intro "
        "request, or discovery call booking — with the exact message channel and opener."
    ),
    "pilot": (
        "Client mode confirmed: pilot (active 30-day free pilot in progress). "
        "Client Snapshot must include pilot start date if mentioned, workflows currently live, "
        "and any early results or signals observed so far. "
        "Operational Frictions must shift focus to in-flight risks: workflows not yet live, "
        "missing credentials, low engagement from the practice, or data gaps. "
        "Automation Opportunities must highlight what is not yet deployed that would strengthen "
        "the pilot result before the conversion conversation. "
        "KPI Focus must be the dominant section: list the metrics being tracked, current values "
        "vs targets, and a clear green/amber/red status per KPI. "
        "Sales Angle & Likely Objections must anticipate the end-of-pilot conversion objections "
        "— price, ROI doubt, inertia — with data-backed reframes. "
        "Recommended Next Action must be a pilot management action — a check-in call, "
        "a missing workflow to deploy, or a KPI report to send — with a deadline."
    ),
    "active": (
        "Client mode confirmed: active (paying recurring client, post-pilot). "
        "Client Snapshot must include contract start date if mentioned, current monthly value, "
        "and workflows in production. "
        "Operational Frictions must focus on retention risks: under-used workflows, unresolved "
        "technical issues, low perceived value, or lack of contact with the practice. "
        "Automation Opportunities must identify upsell or expansion opportunities — new "
        "workflows not yet deployed, V1→V2 upgrade potential, or adjacent use cases. "
        "KPI Focus must present ongoing performance: baseline vs current vs target, trend "
        "direction, and any metric at risk of disappointing the client. "
        "Sales Angle & Likely Objections must cover churn prevention and upsell angles — "
        "not acquisition. Flag any churn signal explicitly with a mitigation. "
        "Recommended Next Action must be a retention or expansion action — a QBR, "
        "an upsell proposal, a new workflow demo — with owner and timing."
    ),
}

_console = Console()


def run_client(context: str, mode: str | None = None) -> None:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        _console.print(
            "[bold red]Error:[/] ANTHROPIC_API_KEY is not set. "
            "Add it to your .env file and try again."
        )
        sys.exit(1)

    from hermes.client import stream_message

    user_msg = context
    if mode is not None:
        guidance = MODE_GUIDANCE.get(mode)
        if guidance:
            user_msg = f"{context}\n\n{guidance}"

    label = f"[bold green]EyesPilot — Client Profile{f' ({mode})' if mode else ''}[/]"
    _console.print(Rule(label))
    _console.print()

    profile_text = ""
    with _console.status("[dim]Building client profile…[/]", spinner="dots"):
        for chunk in stream_message(
            _SYSTEM,
            [{"role": "user", "content": user_msg}],
            max_tokens=2048,
        ):
            profile_text += chunk

    _console.print(Panel(Markdown(profile_text), border_style="green", expand=False))
