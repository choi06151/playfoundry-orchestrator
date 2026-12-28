"""game-master command line. Output is JSON; progress goes to stderr. Exit: 0 ok, 1 failed, 2 bad input, 3 needs a person."""
import argparse
import json
import sys

from . import api
from .config import GameMasterError


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="game-master", description="AI Game Master Orchestrator")
    g = p.add_subparsers(dest="group", required=True)
    g.add_parser("doctor")
    g.add_parser("server").add_argument("action", choices=["start"])
    s = g.add_parser("studios")
    s.add_argument("action", choices=["discover", "health"])
    pl = g.add_parser("plan", help="game-master plan --request '...' [--spec game_spec.json]; game-master plan review --id PLAN_ID")
    pl.add_argument("action", nargs="?", choices=["create", "review"], default="create")
    pl.add_argument("--request")
    pl.add_argument("--spec")
    pl.add_argument("--id")
    pl.add_argument("--autonomy", type=int, choices=range(5), default=2)
    pl.add_argument("--provider", choices=["keywords", "claude"], default="keywords")
    w = g.add_parser("workflow")
    w.add_argument("action", choices=["execute", "status", "replan", "cancel"])
    w.add_argument("--plan")
    w.add_argument("--id")
    w.add_argument("--project")
    w.add_argument("--request-approvals", action="store_true", help="queue work that needs the user's approval in Core")
    pr = g.add_parser("project")
    pr.add_argument("action", choices=["impact", "context"])
    pr.add_argument("--id", required=True, help="run id (impact) or plan id (context)")
    pr.add_argument("--task", required=True)
    g.add_parser("portfolio").add_argument("action", choices=["overview"])
    g.add_parser("usage")
    return p


def need(value, flag):
    if not value:
        raise GameMasterError("MISSING_ARGUMENT", f"{flag} is required")
    return value


def dispatch(a) -> dict:
    say = lambda m: print(m, file=sys.stderr, flush=True)  # noqa: E731
    if a.group == "doctor":
        return api.doctor()
    if a.group == "server":
        return api.server_start()
    if a.group == "studios":
        return api.discover(health=a.action == "health")
    if a.group == "plan":
        if a.action == "review":
            return api.review(need(a.id, "--id"))
        return api.plan(need(a.request, "--request"), spec_file=a.spec, autonomy=a.autonomy, provider=a.provider)
    if a.group == "workflow":
        if a.action == "execute":
            return api.execute(need(a.plan, "--plan"), a.project, say, a.request_approvals)
        return {"status": api.status, "replan": api.replan, "cancel": api.cancel}[a.action](need(a.id, "--id"))
    if a.group == "project":
        return api.impact(a.id, a.task) if a.action == "impact" else api.context(a.id, a.task)
    return api.portfolio() if a.group == "portfolio" else api.usage()


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    args = parser().parse_args(argv)
    try:
        out = dispatch(args)
    except GameMasterError as e:
        print(json.dumps(e.to_dict(), ensure_ascii=False, indent=1))
        return 2 if e.code in ("MISSING_ARGUMENT", "EMPTY_REQUEST", "INVALID_ID", "NOT_FOUND") else 1
    except (OSError, ValueError) as e:
        print(json.dumps({"error": {"code": "BAD_INPUT", "message": str(e)}}, ensure_ascii=False))
        return 2
    print(json.dumps(out, ensure_ascii=False, indent=1))
    verdict = (out.get("quality") or {}).get("verdict") if args.group == "workflow" else None
    if verdict == "FAIL" or out.get("ok") is False:
        return 1
    return 3 if verdict in ("NEEDS_HUMAN_REVIEW", "INCOMPLETE") else 0


if __name__ == "__main__":
    sys.exit(main())
