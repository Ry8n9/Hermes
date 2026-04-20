# Hermes

Terminal-first integration layer between a custom shell environment and Claude Code. Wires together Claude's agentic capabilities, MCP servers, and reusable skills into a local dev assistant accessible from the terminal.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env   # add your ANTHROPIC_API_KEY
```

## Usage

```bash
hermes start                          # interactive REPL session
hermes skills                         # list available skills
hermes mcp                            # list registered MCP servers
hermes client "<client or prospect context>"  # generate a structured EyesPilot client profile
hermes brief "<goal>"                 # generate an EyesPilot automation brief
hermes plan "<goal>"                  # generate an EyesPilot execution plan
hermes offer "<prospect or use case>" # generate an EyesPilot commercial offer
hermes audit "<practice context>"     # generate an EyesPilot automation audit
hermes proposal "<prospect context>"  # generate a client-ready EyesPilot proposal
hermes deploy "<client or deployment context>" # generate an EyesPilot deployment plan
hermes kpi "<client or business context>"     # generate an EyesPilot KPI summary
hermes objection "<objection text>"       # generate an EyesPilot objection-handling response
hermes pitch "<prospect context>"     # generate an EyesPilot sales pitch
hermes workflow "<use case>"          # generate an EyesPilot automation workflow design
hermes sop "<task or workflow>"       # generate an EyesPilot standard operating procedure
hermes report "<client context>"      # generate an EyesPilot pilot performance report
hermes stack "<use case>"             # recommend an EyesPilot automation stack
```

### `hermes client`

Generates a structured, commercially actionable client profile for a prospect or existing client — covering a practice snapshot, inferred operational frictions, concrete automation opportunities with trigger→action→outcome chains, a V1/V2 stack recommendation with rationale, the 3–5 KPIs most likely to close the pilot conversion, the strongest sales hook with pre-handled objections, and a single precise next action.

```bash
hermes client "Dr. Martin, Paris, solo ophthalmologist, Doctolib, secretary overwhelmed"
hermes client "3-doctor eye clinic in Lyon, ~15% no-show rate, no review strategy" --mode prospect
hermes client "Dr. Fontaine, pilot week 2, SMS live, review workflow pending" --mode pilot
hermes client "Dr. Leclerc, paying client, no-show rate stable, wants intake forms" --mode active
```

Requires `ANTHROPIC_API_KEY` to be set in your `.env`.

### `hermes brief`

Generates a structured AI automation brief tailored to the EyesPilot niche — ophthalmology and medical practices on Doctolib. The brief covers business goal, ICP, pain points, proposed automation infrastructure (n8n, Brevo, IMAP, Claude API), delivery plan, KPIs, risks, and next actions.

```bash
hermes brief "set up no-show reminders for an ophthalmology clinic using Doctolib"
hermes brief "automate Google review requests after appointments"
hermes brief "reduce secretary workload at a Paris eye clinic"
```

Requires `ANTHROPIC_API_KEY` to be set in your `.env`.

### `hermes plan`

Generates a sequenced execution plan tailored to EyesPilot — including recommended offer, technical stack, numbered delivery phases, KPIs, risks, and prioritised next actions with owner hints.

```bash
hermes plan "onboard a new ophthalmology clinic onto the 30-day pilot"
hermes plan "build a Google review collection workflow post-appointment"
hermes plan "scale to 10 active clinic clients this quarter"
```

Requires `ANTHROPIC_API_KEY` to be set in your `.env`.

### `hermes offer`

Generates a concise, persuasive commercial offer addressed directly to a prospect — covering identified pain points, the proposed automation solution, pilot format, ROI estimates, and a single concrete next step.

```bash
hermes offer "solo ophthalmologist in Paris, 20% no-show rate, uses Doctolib"
hermes offer "ophthalmology group practice, wants more Google reviews"
hermes offer "medical secretary spending 2h/day on reminder calls"
```

Requires `ANTHROPIC_API_KEY` to be set in your `.env`.

### `hermes audit`

Runs a diagnostic audit on a practice — identifying observable pain points, mapping concrete automation opportunities with trigger→action→outcome chains, recommending only the stack components actually needed, and surfacing a single best next move with a time estimate.

```bash
hermes audit "solo ophthalmologist, Doctolib, ~15% no-show rate, secretary handles reminders manually"
hermes audit "3-doctor eye clinic, no Google review process, receptionist overwhelmed"
hermes audit "medical practice, wants to reduce admin workload, uses Doctolib"
```

Requires `ANTHROPIC_API_KEY` to be set in your `.env`.

### `hermes proposal`

Generates a client-ready proposal draft with professional tone — covering the client's observed problems, the proposed automation solution with stack details, a scoped 30-day pilot with setup timeline, concrete deliverables, ROI estimates, prerequisites, and a single low-friction next step.

```bash
hermes proposal "solo ophthalmologist in Lyon, uses Doctolib, secretary overwhelmed, no review strategy"
hermes proposal "3-doctor eye clinic in Paris, ~15% no-show rate, wants to automate patient comms"
hermes proposal "medical practice, Doctolib, looking to reduce admin workload"
```

Requires `ANTHROPIC_API_KEY` to be set in your `.env`.

### `hermes deploy`

Generates an implementation-ready deployment plan — listing every required credential grouped by system, a numbered server-setup sequence with exact commands, workflows ordered by dependency, pass/fail validation tests with input/expected-output/acceptance, a go-live checklist, and risks with likelihood and one-line mitigations.

```bash
hermes deploy "Dr. Fontaine, Paris, fresh Hetzner VPS, needs IMAP reminder + review workflows"
hermes deploy "new ophthalmology clinic, existing server, adding Google review request workflow"
hermes deploy "first EyesPilot client deployment, full stack from scratch"
```

Requires `ANTHROPIC_API_KEY` to be set in your `.env`.

### `hermes kpi`

Generates a decision-oriented KPI summary across three scopes — pilot performance, operational delivery, or agency sales/growth. Core metrics use a `name | value | target | status` format with ✓/⚠/✗ indicators; estimates are marked with `~` when exact values are missing. Includes warning signal thresholds and a single prioritised next action.

```bash
hermes kpi "Dr. Martin, Lyon, pilot week 4, no-show 14%→7%, 4 new Google reviews"
hermes kpi "EyesPilot overall — 3 active pilots, 1 conversion this month, 2 prospects in pipeline"
hermes kpi "operational — n8n workflows running, last deployment 3 days ago, no errors logged"
```

Requires `ANTHROPIC_API_KEY` to be set in your `.env`.

### `hermes objection`

Generates a calm, concise objection-handling response — categorising the objection, giving 2-4 spoken-sentence rebuttals that reframe it as a solved problem, adding a reassurance angle (pilot model, RGPD posture, zero-risk framing), and ending with a single open follow-up question that surfaces the real blocker. `max_tokens` capped at 768 to keep responses tight.

```bash
hermes objection "we're worried about patient data and RGPD compliance"
hermes objection "we already send reminders manually, it works fine"
hermes objection "it's not a priority right now"
```

Requires `ANTHROPIC_API_KEY` to be set in your `.env`.

### `hermes pitch`

Generates a short, prospect-specific sales pitch — identifying the single strongest hook, 3-5 bullets written to be spoken aloud, named objections with one-sentence reframes, and a single low-friction CTA. `max_tokens` is capped at 1024 to enforce brevity.

```bash
hermes pitch "solo ophthalmologist in Lyon, high no-show rate, uses Doctolib"
hermes pitch "3-doctor practice in Paris, secretary overwhelmed, no Google review strategy"
hermes pitch "medical practice wants to reduce admin workload"
```

Requires `ANTHROPIC_API_KEY` to be set in your `.env`.

### `hermes workflow`

Generates an implementation-ready workflow design — specifying the exact n8n trigger node, every field extracted with its source and method, a numbered processing logic sequence with node types, downstream output actions with expected results, named failure scenarios with fallbacks, and KPIs with measurement location and alert thresholds.

```bash
hermes workflow "send Brevo SMS reminder 48h before appointment using Doctolib IMAP trigger"
hermes workflow "request a Google review by SMS 2h after a completed consultation"
hermes workflow "send patient intake form via Google Forms after booking confirmation"
```

Requires `ANTHROPIC_API_KEY` to be set in your `.env`.

### `hermes sop`

Generates a reusable standard operating procedure for any EyesPilot deployment or management task — with preconditions, required credentials, numbered steps with exact tool references, observable validation checks, named failure modes with one-line fixes, and an escalation path with owner and review date.

```bash
hermes sop "set up Doctolib IMAP trigger and Brevo SMS reminder for a new clinic"
hermes sop "deploy n8n on a fresh Hetzner Ubuntu server with Docker"
hermes sop "onboard a new ophthalmology clinic onto the 30-day pilot"
```

Requires `ANTHROPIC_API_KEY` to be set in your `.env`.

### `hermes report`

Generates a client-facing pilot performance report — presenting KPIs with baseline vs. result deltas, secretary time saved, estimated monthly ROI with assumptions, data gaps flagged as estimates, and a clear recommendation on whether to convert to a recurring contract.

```bash
hermes report "Dr. Leclerc, Paris, pilot ran 30 days, no-show rate 15%→8%, 3 new Google reviews"
hermes report "3-doctor clinic in Lyon, pilot complete, secretary reports ~40 min/day saved"
hermes report "eye clinic, pilot done, not sure of exact numbers"
```

Requires `ANTHROPIC_API_KEY` to be set in your `.env`.

### `hermes stack`

Recommends which EyesPilot automation stack to use for a given clinic or use case — declaring V1 (lean: IMAP + n8n + Brevo) or V2 (full: adds Google Sheets mirror, Google Forms, Claude API NLP, error monitoring), listing every component with its role, mapping integration points with required credentials, estimating setup complexity, and naming the highest-value first workflow to build.

```bash
hermes stack "solo ophthalmologist in Lyon, Doctolib, needs reminder SMS"
hermes stack "3-doctor eye clinic, wants review requests and intake forms" --level v2
hermes stack "new clinic, tight timeline, minimal budget" --level v1
hermes stack "ophthalmology group, unclear scope"  # auto-infers V1 or V2
```

Requires `ANTHROPIC_API_KEY` to be set in your `.env`.

## Development

```bash
pytest            # run tests
ruff check src tests && ruff format src tests
mypy src/hermes
```

## Configuration

- **MCP servers**: `config/mcp/*.json` or `.mcp.json`
- **Skills**: `config/skills/<name>/SKILL.md`
- **Models**: set `HERMES_MODEL_INTERACTIVE` / `HERMES_MODEL_HEAVY` in `.env`
