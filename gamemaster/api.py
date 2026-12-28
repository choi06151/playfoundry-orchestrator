"""The operations, once. CLI and MCP server only call these."""
from . import ecosystem, intent, planner, repair, runner
from .config import GameMasterError, load, path, read_json, write_json
from .core import Core


def core() -> Core:
    return Core(load())


def doctor() -> dict:
    c = core()
    env = ecosystem.environment(c)
    missing = [s["root_path"] for s in c.cfg["studios"] if not path(s["root_path"]).is_dir()]
    warnings = ([f"only {env['disk_free_gb']} GB disk free: engine builds may fail"] if env["disk_free_gb"] < 10 else []) + [f"studio folder not found: {m}" for m in missing]
    return env | {"ok": env["core_installed"] and not missing, "warnings": warnings}


def server_start() -> dict:
    c = core()
    state = c.start_server()
    return {"core": state, "url": c.base, "home": str(c.home)}


def discover(health: bool = False) -> dict:
    return ecosystem.discover(core(), health)


def analyze(request: str, autonomy: int = 2, provider: str = "keywords") -> dict:
    if provider == "claude":
        return intent.analyze_with_claude(request, autonomy)
    if provider != "keywords":
        raise GameMasterError("UNKNOWN_PROVIDER", f"provider must be keywords or claude, not {provider!r}")
    return intent.analyze(request, autonomy)


def plan(request: str, spec_file: str | None = None, spec: dict | None = None, autonomy: int = 2, provider: str = "keywords") -> dict:
    if spec_file:
        spec = read_json(spec_file)
    p = planner.build_plan(analyze(request, autonomy, provider), ecosystem.capabilities(core()), spec, bridges=read_json(path("config/bridges.json")))
    write_json(runner.store(p["plan_id"]), p)
    return p


def review(plan_id: str) -> dict:
    """Mechanical critique of a plan. It does not judge fun or market."""
    p = runner.load(plan_id)
    by_state = {}
    for t in p["tasks"]:
        by_state.setdefault(t["state"], []).append(t["task_id"])
    findings = [f"{t['task_id']}: {r}" for t in p["tasks"] for r in t["reasons"] + t["notes"]]
    findings += [f"unconfirmed assumption: {a['assumption']}" for a in p["intent"]["assumptions"] if a["requires_confirmation"]]
    days = p["intent"].get("development_duration_days")
    if days and days <= 30 and len(p["intent"]["platforms"]) > 2:
        findings.append(f"scope: {len(p['intent']['platforms'])} platforms in {days} days")
    if "playable_prototype" in p["intent"]["expected_deliverables"] and p["intent"]["expected_deliverables"].count("art_assets"):
        findings.append("validate the core mechanic with placeholders before making final art")
    return {"plan_id": plan_id, "tasks_by_state": by_state, "parallel_levels": p["order"], "findings": findings}


def execute(plan_id: str, project_id: str | None = None, on_event=lambda m: None, request_approvals: bool = False) -> dict:
    return runner.execute(core(), runner.load(plan_id), project_id, on_event, request_approvals)


def status(run_id: str) -> dict:
    record = runner.load(run_id, "runs")
    c = core()
    tasks = {n["node_id"]: n["status"] for wf in record["levels"].values() for n in c.get(f"/workflow-runs/{wf}")["nodes"]}
    return {"run_id": run_id, "project_id": record["project_id"], "status": record["status"], "tasks": tasks, "workflow_runs": record["levels"], "quality": record.get("quality")}


def cancel(run_id: str) -> dict:
    c = core()
    for wf in runner.load(run_id, "runs")["levels"].values():
        if c.get(f"/workflow-runs/{wf}")["status"] not in runner.DONE:
            c.post(f"/workflow-runs/{wf}/cancel")
    return status(run_id)


def replan(run_id: str) -> dict:
    """Diagnose a run; repeat only what can succeed on a second try, within the limit. Then execute the plan again to continue."""
    record = runner.load(run_id, "runs")
    c = core()
    diagnoses, again = {}, []
    for wf in record["levels"].values():
        d = runner._diagnose(c, wf)
        diagnoses |= d
        nodes = repair.rerunnable(d, record["repair_rounds"], c.cfg["limits"]["max_repair_rounds"])
        if nodes:
            record["repair_rounds"] += 1
            runner._save(record)
            c.post(f"/workflow-runs/{wf}/rerun", {"nodes": nodes})
            again += nodes
    return {"run_id": run_id, "diagnoses": diagnoses, "rerun": again}


def impact(run_id: str, task: str) -> dict:
    return runner.impact(core(), run_id, task)


def context(plan_id: str, task: str) -> dict:
    p = runner.load(plan_id)
    record = next((r for r in runner._runs() if r["plan_id"] == plan_id), {})
    try:
        return planner.context_package(p, task, record)
    except KeyError:
        raise GameMasterError("NOT_FOUND", f"no task '{task}' in {plan_id}") from None


def portfolio() -> dict:
    c = core()
    runs = runner._runs()
    rows = []
    for p in c.items("/projects"):
        mine = [r for r in runs if r["project_id"] == p["project_id"]]
        rows.append({"project_id": p["project_id"], "name": p["name"], "status": p["status"], "platforms": p["target_platforms"],
                     "runs": [{"run_id": r["run_id"], "status": r["status"], "quality": (r.get("quality") or {}).get("verdict")} for r in mine],
                     "pending_approvals": len(c.items("/approvals", project_id=p["project_id"], status="pending"))})
    return {"projects": rows}


def usage() -> dict:
    return core().get("/budgets/usage")
