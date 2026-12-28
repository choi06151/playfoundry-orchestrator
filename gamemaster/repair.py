"""Failure -> class -> what to do. Only a failure that can change on its own is run again, and only a bounded number of times."""

BY_CATEGORY = {   # Core error category -> (failure type, strategy, automatic rerun allowed)
    "validation": ("Invalid Input", "fix the input; the same request will fail again", False),
    "not_found": ("Missing Artifact", "run or repeat the producing task", False),
    "artifact": ("Missing Artifact", "check the producing studio's output", False),
    "unsupported": ("Unsupported Capability", "choose another capability or reduce scope", False),
    "unavailable": ("Tool Failure", "check the studio health, then run again", True),
    "transient": ("External API Failure", "run again", True),
    "resource": ("Resource Conflict", "run again when the resource is free", True),
    "timeout": ("Timeout", "split the work or raise the time limit; one retry", True),
    "tool_failure": ("Tool Failure", "read the job log before retrying", False),
    "budget": ("Budget Exceeded", "ask the user for a larger budget or reduce scope", False),
    "permission": ("Human Review Required", "needs the user", False),
    "approval_required": ("Human Review Required", "needs the user's approval", False),
    "conflict": ("Schema Mismatch", "align versions or input", False),
    "cancelled": ("Cancelled", "nothing; it was stopped on purpose", False),
    "internal": ("Unknown", "diagnose with the job log first", False),
}


def diagnose(job: dict) -> dict:
    status, error = job.get("status"), job.get("error") or {}
    category = error.get("category") or {"TimedOut": "timeout", "WaitingForApproval": "approval_required", "NeedsReview": "permission", "Interrupted": "transient"}.get(status, "internal")
    kind, strategy, auto = BY_CATEGORY.get(category, BY_CATEGORY["internal"])
    if category == "validation" and "compile" in (error.get("code", "") + error.get("message", "")).lower():
        kind, strategy = "Compilation Failure", "fix the code; diagnose with the engine log"
    return {"status": status, "failure_type": kind, "code": error.get("code"), "message": error.get("message") or job.get("status_reason"),
            "strategy": strategy, "auto_rerun": auto}


def rerunnable(diagnoses: dict, rounds_done: int, max_rounds: int) -> list:
    if rounds_done >= max_rounds:
        return []
    return sorted(n for n, d in diagnoses.items() if d["auto_rerun"] and d["status"] in ("Failed", "TimedOut", "Interrupted"))
