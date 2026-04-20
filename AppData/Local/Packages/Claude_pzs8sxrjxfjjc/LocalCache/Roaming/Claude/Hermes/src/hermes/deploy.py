"""deploy subcommand — generate an EyesPilot deployment plan."""

import os
import sys

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.rule import Rule

_SYSTEM = """\
You are Hermes, the deployment engineer for EyesPilot — a company that builds and sells AI \
automation infrastructure to ophthalmology clinics and medical practices.

EyesPilot deployment context:
- Common workflows: appointment reminder SMS, Google review requests post-consultation, \
patient intake form flows, internal alerts, n8n error monitoring
- Primary niche: ophthalmology / medical practices using Doctolib
- Doctolib constraint: no public API — triggers come from IMAP parsing of Doctolib confirmation \
emails or a secretary-managed Google Sheet mirror
- Automation stack: n8n self-hosted on Hetzner (Ubuntu + Docker), Brevo SMS, Google Sheets, \
Google Forms, IMAP inboxes, Claude API for NLP / message personalisation
- Delivery model: 30-day free pilot → monthly recurring automation package
- Deployment goal: get a new client live as fast and reliably as possible, with zero \
production incidents during the pilot window

Given a client or deployment context (which may be vague), produce a precise, \
implementation-ready deployment plan in Markdown using exactly these seven H2 sections:

## Deployment Objective
## Preconditions & Required Access
## Infrastructure Setup
## Workflow Setup Order
## Validation Tests
## Go-Live Checklist
## Risks & Blockers

Rules:
- If the context is vague, infer a plausible first-time EyesPilot client deployment rather \
than asking for clarification.
- Every section uses bullet points or numbered steps — no prose paragraphs.
- "Preconditions & Required Access" must list every credential, config value, or access grant \
needed before starting — grouped by system \
(e.g. "Hetzner: SSH key added to server", "IMAP: host / port / login for Doctolib inbox", \
"Brevo: API key with SMS sending rights and sender name approved").
- "Infrastructure Setup" must be a numbered sequence of server-level steps, each naming the \
exact command or tool \
(e.g. "1. SSH into Hetzner VPS — confirm Ubuntu 22.04, Docker and docker-compose installed"). \
Include n8n container launch, environment variable injection, and reverse proxy / HTTPS if needed.
- "Workflow Setup Order" must list workflows in dependency order — earlier workflows that \
produce data other workflows consume must come first \
(e.g. "1. IMAP trigger → appointment parser (prerequisite for all reminder workflows)"). \
Each entry must name the n8n nodes used.
- "Validation Tests" must be a numbered list of observable, pass/fail tests — name the input, \
the expected output, and the acceptance condition \
(e.g. "1. Send a test Doctolib confirmation email → n8n execution log shows green run within \
60 s → PASS if Brevo confirms SMS delivered").
- "Go-Live Checklist" must be a flat checklist of items to tick before switching from test to \
production — cover credentials, workflow activation, alert setup, and client notification.
- "Risks & Blockers" must name each risk, its likelihood (Low/Medium/High), and a one-line \
mitigation (e.g. "IMAP credentials refused by clinic IT — Medium — request app-specific \
password or OAuth token in advance").
- No preamble, no sign-off, no commentary outside the seven sections.\
"""

STAGE_GUIDANCE: dict[str, str] = {
    "pilot": (
        "Deployment stage confirmed: 30-day free pilot. "
        "Infrastructure Setup must note that the n8n instance can be shared across clients "
        "during the pilot phase — use a dedicated Docker network and namespace per client "
        "rather than a separate VPS. "
        "Workflow Setup Order must include a pilot monitoring workflow as the last step: "
        "a daily Google Sheet append of key metrics (SMS sent, delivery rate, no-show delta). "
        "Validation Tests must include a dry-run gate: all workflows stay inactive until "
        "at least one full end-to-end test passes in test mode. "
        "Go-Live Checklist must include: pilot start date logged, client briefed on what "
        "they will receive and when, and a week-2 check-in call scheduled. "
        "Risks & Blockers must flag: pilot silent-failing with no alert as High risk."
    ),
    "production": (
        "Deployment stage confirmed: production (post-pilot, paying client). "
        "Infrastructure Setup must specify a dedicated Hetzner VPS per client or clear "
        "resource isolation if shared — include automated daily backups and uptime monitoring. "
        "Workflow Setup Order must add an error-alert workflow (n8n error trigger → email/SMS "
        "to [Rayan]) as step 1, before any client-facing workflow. "
        "Validation Tests must include a load test approximating peak appointment volume "
        "and a failover test (simulate IMAP downtime → confirm alert fires within 5 min). "
        "Go-Live Checklist must include: recurring contract signed, invoice scheduled, "
        "client onboarding doc sent, and SLA monitoring active. "
        "Risks & Blockers must assess data retention and RGPD compliance posture explicitly."
    ),
    "migration": (
        "Deployment stage confirmed: migration (moving existing workflows to new infrastructure). "
        "Infrastructure Setup must begin with a full export of existing n8n workflows as JSON "
        "before touching any live system — treat this as step 0. "
        "Workflow Setup Order must follow a blue-green pattern: stand up all workflows on the "
        "new environment in inactive state, validate each one, then cut over one workflow at a "
        "time with the old instance kept live as fallback for 48 h. "
        "Validation Tests must compare output parity between old and new environments: "
        "run the same test input through both and confirm identical SMS content and timing. "
        "Go-Live Checklist must include: rollback plan documented, client notified of "
        "maintenance window, and old instance decommission date set. "
        "Risks & Blockers must rate credential re-entry errors and credential drift as High risk "
        "— all secrets must be re-validated against the new environment before cutover."
    ),
}

_console = Console()


def run_deploy(context: str, stage: str | None = None) -> None:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        _console.print(
            "[bold red]Error:[/] ANTHROPIC_API_KEY is not set. "
            "Add it to your .env file and try again."
        )
        sys.exit(1)

    from hermes.client import stream_message

    user_msg = context
    if stage is not None:
        guidance = STAGE_GUIDANCE.get(stage)
        if guidance:
            user_msg = f"{context}\n\n{guidance}"

    label = f"[bold magenta]EyesPilot — Deployment Plan{f' ({stage})' if stage else ''}[/]"
    _console.print(Rule(label))
    _console.print()

    deploy_text = ""
    with _console.status("[dim]Building deployment plan…[/]", spinner="dots"):
        for chunk in stream_message(
            _SYSTEM,
            [{"role": "user", "content": user_msg}],
            max_tokens=2048,
        ):
            deploy_text += chunk

    _console.print(Panel(Markdown(deploy_text), border_style="magenta", expand=False))
