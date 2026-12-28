"""Hand a plan to Core's Workflow Engine one dependency level at a time, watch it, check what came out, and record it."""
import time

from . import planner, quality, repair
from .config import ROOT, GameMasterError, path, read_json, write_json
from .core import Core

DONE = ("Completed", "Failed", "Cancelled", "PartiallyFailed", "NeedsReview", "WaitingForApproval", "Paused")


def store(name: str, kind: str = "plans"):
    if not name.replace("_", "").replace("-", "").isalnum():
        raise GameMasterError("INVALID_ID", f"not a valid id: {name!r}")
    return ROOT / "Workspace" / kind / f"{name}.json"


def load(name: str, kind: str = "plans") -> dict:
    p = store(name, kind)
    if not p.exists():
        raise GameMasterError("NOT_FOUND", f"no {kind[:-1]} '{name}'")
    return read_json(p)


def lookup(data, dotted: str):
    for part in dotted.split("."):
        data = data[int(part)] if isinstance(data, list) else (data or {}).get(part)
    return data


def execute(core: Core, plan: dict, project_id: str | None = None, on_event=lambda m: None, request_approvals: bool = False) -> dict:
    """Level by level: run, check the artifacts, and only then hand exact artifact ids to the next level.
    Calling it again for the same plan resumes: submitted levels are read again, not submitted twice."""
    if plan["intent"].get("autonomy_level", 2) < 2:
        raise GameMasterError("AUTONOMY_TOO_LOW", "autonomy level 0 and 1 plan only; raise it to 2 or more to execute")
    ready = {t["task_id"]: t for t in plan["tasks"] if t["state"] == "ready"}
    if not ready:
        raise GameMasterError("NOTHING_TO_RUN", "no task of this plan is ready", {t["task_id"]: t["reasons"] for t in plan["tasks"]})
    record = next((r for r in _runs() if r["plan_id"] == plan["plan_id"] and project_id in (None, r["project_id"])), None)
    if record is None:
        if project_id is None:
            project_id = core.post("/projects", {"name": plan["intent"]["goal"][:80], "target_platforms": plan["intent"]["platforms"], "target_engine": plan["intent"]["engine"]})["project_id"]
        record = {"run_id": f"gm_{plan['plan_id'][5:]}_{project_id[4:]}", "plan_id": plan["plan_id"], "project_id": project_id,
                  "levels": {}, "repair_rounds": 0, "status": "Running"}
        _save(record)
        for entry in plan["routing_log"]:
            _decision(core, project_id, entry)
    else:
        on_event(f"resuming {record['run_id']}")
    nodes, evaluations, artifacts, outputs, skipped, warnings, failures = {}, [], {}, {}, {}, {}, {}
    for index, level in enumerate(plan["order"]):
        batch, inputs = [], {}
        for tid in level:
            t = ready.get(tid)
            if t is None:
                continue
            bad = [d for d in t["dependencies"] if d in ready and not _usable(d, nodes, evaluations)]
            if bad:
                skipped[tid] = f"not started: {', '.join(bad)} did not deliver a result that passes the checks"
                on_event(f"  {tid}: skipped")
                continue
            batch.append(t)
            inputs[tid] = _resolve(t, artifacts, outputs)
        if not batch:
            continue
        run_id = record["levels"].get(str(index))
        if run_id is None:
            workflow = planner.level_workflow(plan, index, batch, inputs)
            check = core.post("/workflows/validate", workflow)
            if not check["runnable"]:
                raise GameMasterError("WORKFLOW_INVALID", "Core cannot run this workflow", check["problems"])
            saved = core.post("/workflows", {"workflow": workflow, "project_id": record["project_id"]})
            run_id = core.post(f"/workflows/{saved['workflow_id']}/run", {"project_id": record["project_id"]})["run_id"]
            record["levels"][str(index)] = run_id
            _save(record)
            on_event(f"level {index}: {', '.join(t['task_id'] for t in batch)} -> {run_id}")
        status = _wait(core, record, run_id, on_event)
        for n in status["nodes"]:
            nodes[n["node_id"]] = {"status": n["status"], "studio_id": n.get("studio_id"), "run_id": run_id}
        failures |= _diagnose(core, run_id)
        for node, r in core.get(f"/workflow-runs/{run_id}/result")["nodes"].items():
            artifacts[node] = []
            if r.get("job_id"):
                job = core.get(f"/jobs/{r['job_id']}/result")
                outputs[node] = job.get("output") or {}
                nodes[node]["is_mock"] = bool(job.get("is_mock"))
                if job.get("warnings"):
                    warnings[node] = job["warnings"]
            for a in r.get("artifacts", []):
                full = core.get(f"/artifacts/{a['artifact_id']}")
                file_status = core.post(f"/artifacts/{a['artifact_id']}/verify")["file_status"]
                evaluations.append(quality.evaluate_artifact(full, file_status) | {"task": node})
                artifacts[node].append({k: full.get(k) for k in ("artifact_id", "name", "artifact_type", "version", "file_path", "studio_id")})
            if r["status"] == "Completed" and not r.get("artifacts"):
                evaluations.append(quality.evaluate_output(node, outputs.get(node, {})))
    if request_approvals:
        _request_approvals(core, plan, record, nodes, evaluations, artifacts, outputs, on_event)
    gate = quality.gate(plan, nodes, evaluations)
    record |= {"status": gate["verdict"], "artifacts": artifacts, "tasks": {n: v["status"] for n, v in nodes.items()},
               "studios_used": sorted({v["studio_id"] for v in nodes.values() if v["status"] == "Completed" and v["studio_id"]}),
               "skipped": skipped, "not_run": {t["task_id"]: t["reasons"] + t["notes"] for t in plan["tasks"] if t["state"] != "ready"},
               "integration_gaps": sorted({n for t in plan["tasks"] for n in t["notes"] if n.startswith("integration gap")}),
               "failures": failures, "quality": gate, "evaluations": evaluations, "warnings": warnings,
               "contains_mock": any(v.get("is_mock") for v in nodes.values()),
               "approvals_waiting": core.items("/approvals", project_id=record["project_id"], status="pending")}
    _save(record)
    return record


def _request_approvals(core: Core, plan: dict, record: dict, nodes: dict, evaluations: list, artifacts: dict, outputs: dict, on_event) -> None:
    """Put work that needs the user in Core's approval queue. It starts only if the user approves; we cannot."""
    for t in plan["tasks"]:
        if t["state"] != "needs_approval" or any(not _usable(d, nodes, evaluations) for d in t["dependencies"]):
            continue
        given, refs = _resolve(t, artifacts, outputs)
        job = core.post("/jobs", {"project_id": record["project_id"], "capability_id": t["capability_id"], "studio_id": t["studio_id"], "input": given,
                        "input_artifacts": refs, "idempotency_key": f"{record['run_id']}:{t['task_id']}"})
        record.setdefault("approval_jobs", {})[t["task_id"]] = {"job_id": job["job_id"], "status": job["status"]}
        on_event(f"  {t['task_id']}: {job['status']} (job {job['job_id']}); only the user can approve it in Core")


def _save(record: dict) -> None:
    write_json(store(record["run_id"], "runs"), record)


def _runs() -> list:
    d = ROOT / "Workspace" / "runs"
    return [read_json(f) for f in sorted(d.glob("*.json"))] if d.exists() else []


def _decision(core: Core, project_id: str, entry: dict) -> None:
    core.post(f"/projects/{project_id}/decisions", {"title": f"studio for task '{entry['task']}'", "selected_option": f"{entry['studio']}:{entry['selected']}",
              "rationale": entry["rule"], "alternatives": entry["candidates"], "author": "agent:game-master"})


def _usable(task_id: str, nodes: dict, evaluations: list) -> bool:
    return nodes.get(task_id, {}).get("status") == "Completed" and not any(e["task"] == task_id and e["status"] == "failed" for e in evaluations)


def _resolve(task: dict, artifacts: dict, outputs: dict) -> tuple[dict, list]:
    """Fill a task's input from the registered results of earlier tasks."""
    given, refs = dict(task["input"]), []
    for k, v in list(given.items()):
        if isinstance(v, dict) and "$node" in v:                    # a value from an earlier job's output
            given[k] = lookup(outputs.get(v["$node"], {}), v["path"].removeprefix("output."))
    for b in task["bindings"]:
        found = [a for a in artifacts.get(b["from"], []) if a["artifact_type"] == b["artifact_type"]]
        if len(found) != 1:
            raise GameMasterError("MISSING_ARTIFACT", f"'{task['task_id']}' needs one {b['artifact_type']} of '{b['from']}', found {len(found)}")
        if b["mode"] == "artifact":
            refs.append({"artifact_id": found[0]["artifact_id"], "role": b["field"]})
        elif b["mode"] == "path":
            given[b["field"]] = found[0]["file_path"]
        else:
            given[b["field"]] = read_json(found[0]["file_path"])
    return given, refs


def _wait(core: Core, record: dict, run_id: str, on_event) -> dict:
    deadline = time.monotonic() + core.cfg["limits"]["run_timeout_seconds"]
    seen = {}
    while True:
        status = core.get(f"/workflow-runs/{run_id}")
        for n in status["nodes"]:
            if seen.get(n["node_id"]) != n["status"]:
                seen[n["node_id"]] = n["status"]
                on_event(f"  {n['node_id']}: {n['status']}")
        if status["status"] in DONE:
            again = repair.rerunnable(_diagnose(core, run_id), record["repair_rounds"], core.cfg["limits"]["max_repair_rounds"])
            if not again:
                return status
            record["repair_rounds"] += 1
            _save(record)
            on_event(f"repair round {record['repair_rounds']}: running again {', '.join(again)}")
            core.post(f"/workflow-runs/{run_id}/rerun", {"nodes": again})
            seen = {}
        if time.monotonic() > deadline:
            raise GameMasterError("WATCH_TIMEOUT", f"{run_id} is still {status['status']}; Core keeps running it. Execute the plan again to resume.")
        time.sleep(1)


def _diagnose(core: Core, run_id: str) -> dict:
    out = {}
    for node, r in core.get(f"/workflow-runs/{run_id}/result")["nodes"].items():
        if r["status"] != "Completed" and r.get("job_id"):
            out[node] = repair.diagnose(core.get(f"/jobs/{r['job_id']}/result")) | {"job_id": r["job_id"]}
    return out


def impact(core: Core, run_id: str, task_id: str) -> dict:
    """What a change of one task's results would touch: the plan's dependents and Core's artifact graph."""
    record = load(run_id, "runs")
    plan = load(record["plan_id"])
    if task_id not in {t["task_id"] for t in plan["tasks"]}:
        raise GameMasterError("NOT_FOUND", f"no task '{task_id}' in that plan")
    affected, changed = {task_id}, True
    while changed:
        changed = False
        for t in plan["tasks"]:
            if t["task_id"] not in affected and affected & set(t["dependencies"]):
                affected.add(t["task_id"])
                changed = True
    graph = {a["artifact_id"]: core.get(f"/artifacts/{a['artifact_id']}/impact") for a in record.get("artifacts", {}).get(task_id, [])}
    return {"changed_task": task_id, "affected_tasks": sorted(affected - {task_id}), "unaffected_tasks": sorted({t["task_id"] for t in plan["tasks"]} - affected),
            "affected_studios": sorted({t["studio_id"] for t in plan["tasks"] if t["task_id"] in affected - {task_id} and t["studio_id"]}),
            "core_artifact_impact": graph, "action": "nothing was changed or deleted; rerun the affected tasks after the change is approved"}
