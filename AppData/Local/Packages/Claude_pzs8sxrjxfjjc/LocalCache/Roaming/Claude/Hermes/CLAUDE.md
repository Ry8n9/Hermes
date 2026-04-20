# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Goal

Hermes is a terminal-first integration layer between a custom shell environment and Claude Code. It wires together Claude's agentic capabilities, MCP servers, and reusable skills into a cohesive local dev assistant accessible from the terminal.

Hermes is the internal tool for **EyesPilot** — a business that sells AI automation infrastructure to ophthalmology clinics and medical practices (primary niche: Doctolib users). The goal is to use Hermes to build, manage, standardise, and sell these automation systems toward €50k/month. Core offer: reduce patient no-shows, generate Google reviews, and save secretary time. Typical stack: n8n on Hetzner, Brevo SMS, Google Sheets, IMAP email parsing of Doctolib confirmations, Claude API.

## Repository Layout

```
src/hermes/         Python package — all runtime logic
  __init__.py       Package version
  main.py           CLI entry point (argparse, dispatches to submodules)
  client.py         Anthropic API wrapper — ALL Claude calls go here
  session.py        Interactive REPL loop
  skills.py         Skill loader (reads config/skills/)
  mcp.py            MCP server registry (reads config/mcp/ + .mcp.json)
scripts/
  hermes            Bash wrapper: activates venv, loads .env, runs hermes.main
config/
  mcp/              Per-server JSON configs (mcpServers key); merged at startup
  skills/           Each skill is a directory with SKILL.md + optional assets
docs/               Architecture diagrams and design decisions (plain Markdown)
tests/              pytest unit tests
.mcp.json           Root MCP config — merged last, takes precedence over config/mcp/
.env.example        Template for local .env (copy and fill ANTHROPIC_API_KEY)
pyproject.toml      Build config, dependencies, tool settings (hatchling)
```

## Commands

```bash
# Set up
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

# Run Hermes
hermes start                        # interactive REPL session
hermes skills                       # list available skills
hermes mcp                          # list registered MCP servers
hermes brief "<goal>"               # EyesPilot automation brief (requires ANTHROPIC_API_KEY)
hermes plan "<goal>"                # EyesPilot execution plan (requires ANTHROPIC_API_KEY)
hermes offer "<prospect>"           # EyesPilot commercial offer (requires ANTHROPIC_API_KEY)
hermes audit "<practice context>"   # EyesPilot automation audit (requires ANTHROPIC_API_KEY)
hermes proposal "<prospect context>" # client-ready proposal draft (requires ANTHROPIC_API_KEY)
hermes deploy "<client or deployment context>" # deployment plan (requires ANTHROPIC_API_KEY)
hermes kpi "<client or business context>"     # KPI summary (requires ANTHROPIC_API_KEY)
hermes objection "<objection text>"       # objection-handling response (requires ANTHROPIC_API_KEY)
hermes pitch "<prospect context>"   # sales pitch (requires ANTHROPIC_API_KEY)
hermes workflow "<use case>"        # automation workflow design (requires ANTHROPIC_API_KEY)
hermes sop "<task or workflow>"     # standard operating procedure (requires ANTHROPIC_API_KEY)
hermes report "<client context>"    # pilot performance report (requires ANTHROPIC_API_KEY)
hermes stack "<use case>"           # automation stack recommendation (requires ANTHROPIC_API_KEY)
hermes client "<client context>"    # structured client profile (requires ANTHROPIC_API_KEY)

# Or via the shell script (handles venv + .env automatically)
./scripts/hermes start
./scripts/hermes brief "reduce no-shows for an ophthalmology clinic"
./scripts/hermes plan "onboard a new clinic onto the 30-day pilot"
./scripts/hermes offer "solo ophthalmologist in Paris, 20% no-show rate"
./scripts/hermes audit "3-doctor eye clinic, no review process, Doctolib"
./scripts/hermes proposal "solo ophthalmologist in Lyon, secretary overwhelmed, no review strategy"
./scripts/hermes deploy "Dr. Fontaine, Paris, fresh Hetzner VPS, IMAP reminder + review workflows"
./scripts/hermes kpi "Dr. Martin, Lyon, pilot week 4, no-show 14%→7%, 4 new Google reviews"
./scripts/hermes objection "we already send reminders manually, it works fine"
./scripts/hermes pitch "solo ophthalmologist in Lyon, high no-show rate, uses Doctolib"
./scripts/hermes workflow "send Brevo SMS reminder 48h before appointment using Doctolib IMAP"
./scripts/hermes sop "set up Doctolib IMAP trigger and Brevo SMS reminder for a new clinic"
./scripts/hermes report "Dr. Leclerc, Paris, pilot done, no-show rate 15%→8%"
./scripts/hermes stack "solo ophthalmologist in Lyon, Doctolib, needs reminder SMS"
./scripts/hermes client "Dr. Martin, Paris, solo ophthalmologist, Doctolib, secretary overwhelmed"

# Run all tests
pytest

# Run a single test file
pytest tests/test_skills.py

# Lint + format
ruff check src tests
ruff format src tests

# Type check
mypy src/hermes
```

## Architecture Notes

- **`src/hermes/client.py`**: Single module for every Anthropic API call. Swap models or add features (batch, tools, thinking) here only. Always uses `cache_control: ephemeral` on system prompts to reduce latency and cost.
- **`src/hermes/session.py`**: REPL loop. Maintains conversation history. Delegates rendering to `rich` when added.
- **`src/hermes/skills.py`**: Reads `config/skills/<name>/SKILL.md`. Skills are loaded on demand and can be injected into the system prompt.
- **`src/hermes/mcp.py`**: Merges JSON configs from `config/mcp/*.json` then `.mcp.json`. Never hard-code server lists in `src/`.
- **`scripts/hermes`**: Shell-only wrapper, zero business logic.
- **`docs/`**: One Markdown file per subsystem or workflow. No auto-generated docs.

## Claude Integration

- Interactive model: `claude-sonnet-4-6`; heavy reasoning: `claude-opus-4-7`
- All API calls go through `client.py` — model swaps are one-line changes there.
- Prompt caching is always enabled on system prompts (ephemeral cache_control blocks).
- MCP servers are declared in `config/mcp/` or `.mcp.json` — never in Python source.

## Post-Edit Validation Hook

`.claude/settings.json` registers a `PostToolUse` hook on `Edit|Write` that runs `python -m compileall src` asynchronously after every file edit. It catches syntax errors immediately without blocking Claude.

## Claude Code Custom Commands

Project-level slash commands live in `.claude/commands/` and are available inside any Claude Code session opened in this repo:

| Command | What it does |
|---|---|
| `/hermes-start` | Start the Hermes interactive REPL (`./scripts/hermes start`) |
| `/hermes-skills` | List available Hermes skills (`./scripts/hermes skills`) |
| `/hermes-mcp` | Show configured MCP servers (`./scripts/hermes mcp`) |

## userEmail
The user's email address is yazid.benbrahim94@gmail.com.
