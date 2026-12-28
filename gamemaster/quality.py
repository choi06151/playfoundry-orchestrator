"""Acceptance of artifacts. A file that exists is not an accepted result.

Everything here is automatic. Whether something looks, sounds or plays well is a person's judgement and is reported as
'needs_human_review', never as passed.
"""
import array
import json
import wave
import xml.etree.ElementTree as ET
from pathlib import Path

HUMAN = {"audio", "image", "model_3d", "build", "prototype", "ui-studio.wireframes", "game_specification", "game_design_document"}


def check_file(p: Path) -> list:
    """Problems of one file or folder, found by reading it."""
    if not p.exists():
        return ["file is missing"]
    if p.is_dir():
        return [] if any(f.is_file() and f.stat().st_size for f in p.rglob("*")) else ["folder has no file with content"]
    if not p.stat().st_size:
        return ["file is empty"]
    suffix = p.suffix.lower()
    try:
        if suffix == ".json":
            if not json.loads(p.read_text(encoding="utf-8-sig")):
                return ["JSON holds nothing"]
        elif suffix == ".svg":
            ET.parse(p)
        elif suffix == ".wav":
            with wave.open(str(p)) as w:
                frames, width = w.readframes(w.getnframes()), w.getsampwidth()
            if not frames:
                return ["no audio frames"]
            if width == 2:
                if not any(array.array("h", frames)):
                    return ["audio is completely silent"]
            elif not any(frames):
                return ["audio is completely silent"]
    except (ValueError, ET.ParseError, wave.Error, EOFError) as e:
        return [f"cannot be read as {suffix}: {e}"]
    return []


def evaluate_artifact(artifact: dict, file_status: str | None = None) -> dict:
    problems, notes = [], []
    if artifact.get("is_mock"):
        problems.append("result of a mock, not of a studio")
    if artifact.get("stale"):
        problems.append("stale: its inputs changed after it was made")
    if file_status in ("missing", "modified"):
        problems.append(f"file is {file_status} compared with Core's registry")
    if artifact.get("file_path"):
        problems += check_file(Path(artifact["file_path"]))
    elif not artifact.get("uri"):
        problems.append("neither a file nor a URI")
    if artifact.get("qa_status") == "failed":
        problems.append("the producing studio's QA failed")
    if artifact.get("artifact_type") == "qa_report" and not problems and artifact.get("file_path", "").endswith(".json"):
        report = json.loads(Path(artifact["file_path"]).read_text(encoding="utf-8-sig"))
        verdict = str(report.get("verdict") or report.get("status") or "").upper()
        if verdict in ("FAIL", "FAILED"):
            problems.append("QA report verdict is FAIL")
        elif verdict:
            notes.append(f"QA report verdict: {verdict}")
    status = "failed" if problems else "needs_human_review" if artifact.get("artifact_type") in HUMAN else "passed_automatic_checks"
    return {"artifact_id": artifact.get("artifact_id"), "name": artifact.get("name"), "artifact_type": artifact.get("artifact_type"),
            "status": status, "problems": problems, "notes": notes}


def evaluate_output(task_id: str, output: dict) -> dict:
    """For a task that only answers (no artifact): an empty answer is not a result."""
    problems = [] if output else ["completed without any output"]
    if str(output.get("verdict", "")).upper() == "FAIL":
        problems.append("the studio's verdict is FAIL")
    return {"artifact_id": None, "name": f"output of {task_id}", "artifact_type": "output", "task": task_id,
            "status": "failed" if problems else "passed_automatic_checks", "problems": problems, "notes": []}


def gate(plan: dict, nodes: dict, evaluations: list) -> dict:
    """PASS needs every planned task to have completed and no artifact to have failed."""
    unfinished = {t["task_id"]: nodes.get(t["task_id"], {}).get("status", t["state"]) for t in plan["tasks"]
                  if nodes.get(t["task_id"], {}).get("status") != "Completed"}
    failed = [e for e in evaluations if e["status"] == "failed"]
    review = [e for e in evaluations if e["status"] == "needs_human_review"]
    verdict = "FAIL" if failed or any(s in ("Failed", "TimedOut") for s in unfinished.values()) else "INCOMPLETE" if unfinished else "NEEDS_HUMAN_REVIEW" if review else "PASS"
    return {"verdict": verdict, "failed_artifacts": failed, "unfinished_tasks": unfinished, "awaiting_human_review": len(review), "checked": len(evaluations),
            "not_checked_automatically": {t["task_id"]: t["acceptance_criteria"] for t in plan["tasks"] if t["task_id"] in nodes}}
