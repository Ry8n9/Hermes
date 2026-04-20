"""CLI entry point for Hermes."""

import argparse
import sys
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).resolve().parents[2] / ".env", override=False)

def main() -> None:
    parser = argparse.ArgumentParser(
        prog="hermes",
        description="Terminal-first Claude Code integration layer",
    )
    parser.add_argument("--version", action="version", version="%(prog)s 0.1.0")
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("start", help="Start a Hermes session")
    subparsers.add_parser("skills", help="List available skills")
    subparsers.add_parser("mcp", help="Show registered MCP servers")

    client_parser = subparsers.add_parser("client", help="Generate a structured EyesPilot client profile")
    client_parser.add_argument("context", help="The client, prospect, or practice context")
    client_parser.add_argument(
        "--mode",
        choices=["prospect", "pilot", "active"],
        default=None,
        help="Client stage — tailors the profile focus (inferred from context if omitted)",
    )

    brief_parser = subparsers.add_parser("brief", help="Generate a structured brief for a goal")
    brief_parser.add_argument("goal", help="The goal or task to brief")

    plan_parser = subparsers.add_parser("plan", help="Generate an EyesPilot execution plan for a goal")
    plan_parser.add_argument("goal", help="The goal or task to plan")

    offer_parser = subparsers.add_parser("offer", help="Generate an EyesPilot commercial offer for a prospect")
    offer_parser.add_argument("prospect", help="The prospect description or use case")

    audit_parser = subparsers.add_parser("audit", help="Generate an EyesPilot automation audit for a practice")
    audit_parser.add_argument("context", help="The practice description or prospect context")

    proposal_parser = subparsers.add_parser("proposal", help="Generate a client-ready EyesPilot proposal draft")
    proposal_parser.add_argument("context", help="The prospect description or practice context")

    sop_parser = subparsers.add_parser("sop", help="Generate an EyesPilot standard operating procedure")
    sop_parser.add_argument("task", help="The task or workflow to document")

    workflow_parser = subparsers.add_parser("workflow", help="Generate an EyesPilot automation workflow design")
    workflow_parser.add_argument("use_case", help="The automation use case to design")

    stack_parser = subparsers.add_parser("stack", help="Recommend an EyesPilot automation stack for a use case")
    stack_parser.add_argument("use_case", help="The use case or client context to design a stack for")
    stack_parser.add_argument(
        "--level",
        choices=["v1", "v2", "auto"],
        default="auto",
        help="Stack level — v1 (lean), v2 (full), or auto to infer from context (default: auto)",
    )

    deploy_parser = subparsers.add_parser("deploy", help="Generate an EyesPilot deployment plan")
    deploy_parser.add_argument("context", help="The client or deployment context")
    deploy_parser.add_argument(
        "--stage",
        choices=["pilot", "production", "migration"],
        default=None,
        help="Deployment stage — adapts the plan (inferred from context if omitted)",
    )

    kpi_parser = subparsers.add_parser("kpi", help="Generate an EyesPilot KPI summary")
    kpi_parser.add_argument("context", help="The client or business context to analyse")
    kpi_parser.add_argument(
        "--scope",
        choices=["pilot", "delivery", "sales", "agency"],
        default=None,
        help="KPI scope — tailors metrics and thresholds (inferred from context if omitted)",
    )

    objection_parser = subparsers.add_parser("objection", help="Generate an EyesPilot objection-handling response")
    objection_parser.add_argument("objection", help="The prospect objection to handle")
    objection_parser.add_argument(
        "--type",
        dest="objection_type",
        choices=["rgpd", "budget", "doctolib", "complexity", "timing", "trust"],
        default=None,
        help="Objection type — sharpens the response (inferred from text if omitted)",
    )

    pitch_parser = subparsers.add_parser("pitch", help="Generate an EyesPilot sales pitch for a prospect")
    pitch_parser.add_argument("prospect", help="The prospect description or context")
    pitch_parser.add_argument(
        "--channel",
        choices=["email", "call", "whatsapp", "linkedin"],
        default="email",
        help="Sales channel — adapts tone and length (default: email)",
    )

    report_parser = subparsers.add_parser("report", help="Generate an EyesPilot pilot performance report")
    report_parser.add_argument("context", help="The client context and available pilot data")
    report_parser.add_argument("--no-show-before", type=float, metavar="PCT", help="No-show rate before pilot (%%)")
    report_parser.add_argument("--no-show-after", type=float, metavar="PCT", help="No-show rate after pilot (%%)")
    report_parser.add_argument("--reviews-gained", type=int, metavar="N", help="New Google reviews gained")
    report_parser.add_argument("--minutes-saved-per-day", type=int, metavar="MIN", help="Secretary minutes saved per day")
    report_parser.add_argument("--estimated-consultation-value", type=float, metavar="EUR", help="Average consultation value in euros")
    report_parser.add_argument("--weekly-no-shows-avoided", type=float, metavar="N", help="Average weekly no-shows avoided")

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(0)

    if args.command == "client":
        from hermes.client_profile import run_client
        run_client(args.context, args.mode)
    elif args.command == "start":
        from hermes.session import Session
        Session().run()
    elif args.command == "skills":
        from hermes.skills import list_skills
        list_skills()
    elif args.command == "mcp":
        from hermes.mcp import list_servers
        list_servers()
    elif args.command == "brief":
        from hermes.brief import run_brief
        run_brief(args.goal)
    elif args.command == "plan":
        from hermes.plan import run_plan
        run_plan(args.goal)
    elif args.command == "offer":
        from hermes.offer import run_offer
        run_offer(args.prospect)
    elif args.command == "audit":
        from hermes.audit import run_audit
        run_audit(args.context)
    elif args.command == "proposal":
        from hermes.proposal import run_proposal
        run_proposal(args.context)
    elif args.command == "sop":
        from hermes.sop import run_sop
        run_sop(args.task)
    elif args.command == "workflow":
        from hermes.workflow import run_workflow
        run_workflow(args.use_case)
    elif args.command == "stack":
        from hermes.stack import run_stack
        run_stack(args.use_case, args.level)
    elif args.command == "deploy":
        from hermes.deploy import run_deploy
        run_deploy(args.context, args.stage)
    elif args.command == "kpi":
        from hermes.kpi import run_kpi
        run_kpi(args.context, args.scope)
    elif args.command == "objection":
        from hermes.objection import run_objection
        run_objection(args.objection, args.objection_type)
    elif args.command == "pitch":
        from hermes.pitch import run_pitch
        run_pitch(args.prospect, args.channel)
    elif args.command == "report":
        from hermes.report import ReportMetrics, run_report
        metrics = ReportMetrics(
            no_show_before=args.no_show_before,
            no_show_after=args.no_show_after,
            reviews_gained=args.reviews_gained,
            minutes_saved_per_day=args.minutes_saved_per_day,
            estimated_consultation_value=args.estimated_consultation_value,
            weekly_no_shows_avoided=args.weekly_no_shows_avoided,
        )
        run_report(args.context, metrics)


if __name__ == "__main__":
    main()
