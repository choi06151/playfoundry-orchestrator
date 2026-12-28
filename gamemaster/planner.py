"""Intent -> tasks -> validated plan -> Core workflow.

A task asks for a *capability*; the studio that offers it comes from Core's registry. Nothing here executes anything.
"""
import hashlib
import json
import re

# id, deliverable, capability candidates (first that exists wins), dependencies, artifacts to pass {role: task}, input, objective, criteria
TEMPLATES = [
    ("research", "market_report", ["research.analyze_market", "research.search_games"], [], {}, {"markets": "$markets"}, "시장과 경쟁작 조사", ["출처와 수집 시점이 있다"]),
    ("ideas", "game_spec", ["design.generate_game_ideas"], [], {}, {"request": "$goal"}, "게임 아이디어 생성과 검토", ["사람이 방향을 고른다"]),
    ("spec", "game_spec", ["design.create_game_spec"], [], {}, {"spec": "$spec"}, "구조화된 게임 명세 등록", ["game_specification 결과물이 있다", "MVP 범위가 계산되어 있다"]),
    ("scope", "game_spec", ["design.estimate_development_scope"], ["spec"], {}, {"project_id": {"$node": "spec", "path": "output.project_id"}}, "개발 규모 추정", ["범위와 추정 기간이 있다"]),
    ("ui_spec", "ui", ["ui.create_ui_specification"], ["spec"], {"game_spec": "spec"}, {}, "게임 명세에서 UI 명세 작성", ["UI 명세 결과물이 있다"]),
    ("wireframe", "ui", ["ui.generate_wireframe"], ["ui_spec"], {"ui_spec": "ui_spec"}, {}, "화면 배치안 생성", ["와이어프레임 파일이 있다"]),
    ("audio_spec", "audio", ["audio.create_specification"], ["spec"], {"design_spec": "spec"}, {"brief": "$brief"}, "오디오 명세 작성", ["오디오 명세 결과물이 있다"]),
    ("audio_set", "audio", ["audio.generate_audio_set"], ["audio_spec"], {"spec": "audio_spec"}, {}, "효과음과 음악 제작", ["재생 가능한 오디오 파일", "자동 QA가 실패가 아니다"]),
    ("art", "art_assets", ["art.generate_model", "art.generate_sprite_sheet"], ["spec"], {}, {}, "아트 에셋 제작", ["실제 파일", "사람의 시각 검토"]),
    ("level", "level", ["world.generate_dungeon"], ["spec"], {}, {}, "레벨 제작", ["연결성과 이동 가능성 검사"]),
    ("dev_check", "playable_prototype", ["development.analyze_game_spec"], ["spec"], {"spec": "spec"}, {}, "명세의 구현 가능성 확인", ["요구 사항과 모듈 대응표가 있다"]),
    ("dev_plan", "playable_prototype", ["development.create_implementation_plan"], ["dev_check"], {"spec": "spec"}, {}, "구현 작업 계획", ["작업과 의존성이 있다"]),
    ("prototype", "playable_prototype", ["development.build_prototype"], ["dev_plan"], {"spec": "spec"}, {"project": "$project_name"}, "실제 빌드되는 프로토타입", ["컴파일과 빌드 성공", "테스트 통과", "사람의 플레이테스트"]),
    ("qa", "qa_report", ["qa.run_tests", "qa.playtest"], ["prototype"], {}, {}, "독립 QA", ["실행 결과와 재현 조건"]),
    ("marketing", "marketing_assets", ["marketing.generate_store_assets"], ["prototype"], {}, {}, "마케팅 자료", ["실제 게임과 일치"]),
]
PHASE_GATE = {"prototype": "Gate 2 — Prototype Validation", "spec": "Gate 1 — Concept Validation", "qa": "Gate 6 — Release Candidate"}


def _input_problem(cap: dict, given: dict) -> list:
    schema = cap.get("input_schema")
    required = schema.get("required", []) if isinstance(schema, dict) else []
    return [k for k in required if k not in given]


def slug(title: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "", title.title()) or "Game"


def build_plan(intent: dict, caps: dict, spec: dict | None = None, bridges: dict | None = None) -> dict:
    """caps: capability_id -> offer (ecosystem.capabilities)."""
    project_name = slug((spec or {}).get("title", ""))
    wanted = set(intent["expected_deliverables"])
    level = intent.get("autonomy_level", 2)
    tasks, log = {}, []
    for tid, deliverable, candidates, deps, arts, inputs, objective, criteria in TEMPLATES:
        if deliverable not in wanted and not (tid in ("spec", "ideas") and wanted & {"ui", "audio", "playable_prototype"}):
            continue
        if tid == "ideas" and spec is not None:
            continue                                                  # a specification is already given
        if tid == "research" and not intent["target_markets"]:
            candidates, inputs = ["research.search_games"], {}      # market analysis needs named markets
        offers = [caps[c] for c in candidates if c in caps and caps[c]["implementation_status"] in ("implemented", "partial")]
        usable = [o for o in offers if o["studio_status"] == "Available"]
        cap = (usable or offers or [None])[0]
        given = {}
        for k, v in inputs.items():
            if v == "$goal":
                given[k] = intent["goal"]
            elif v == "$spec":
                if spec is not None:
                    given[k] = spec
            elif v == "$markets":
                given[k] = intent["target_markets"]
            elif v == "$brief":                                   # Audio requires words even when it gets the files
                given[k] = (spec or {}).get("vision", {}).get("pitch") or intent["goal"]
            elif v == "$project_name":
                given[k] = project_name
            else:
                given[k] = v
        task = {"task_id": tid, "objective": objective, "deliverable": deliverable, "required_capabilities": candidates,
                "capability_id": cap["capability_id"] if cap else None, "studio_id": cap["studio_id"] if cap else None,
                "dependencies": list(deps), "artifact_inputs": dict(arts), "input": given, "acceptance_criteria": criteria,
                "expected_outputs": cap.get("produces", []) if cap else [], "side_effects": cap.get("side_effects") if cap else None,
                "estimated_cost": cap.get("estimated_cost") if cap else None, "quality_gate": PHASE_GATE.get(tid),
                "state": "ready", "reasons": [], "notes": []}
        if cap is None:
            task["state"] = "blocked"
            task["reasons"].append(f"no registered studio offers {' or '.join(candidates)}")
        else:
            if cap["studio_status"] != "Available":
                task["state"] = "blocked"
                task["reasons"].append(f"studio '{cap['studio_id']}' is {cap['studio_status']}")
            if missing := _input_problem(cap, given):
                task["state"] = "needs_input"
                task["reasons"].append(f"missing input: {', '.join(missing)}" + (" (give --spec, or run the design step with a person choosing)" if "spec" in missing else ""))
            if cap["side_effects"] in ("external_or_destructive", "project_modification") or cap["approval_policy"] == "always":
                task["notes"].append("Core will not start this without the user's approval")
                if task["state"] == "ready":
                    task["state"] = "needs_approval"
            log.append({"task": tid, "selected": cap["capability_id"], "studio": cap["studio_id"],
                        "candidates": [{"capability_id": c, "offered": c in caps, "status": caps[c]["studio_status"] if c in caps else None} for c in candidates],
                        "rule": "first implemented capability of an Available studio, in the listed order"})
        tasks[tid] = task
    _bind(tasks, caps, bridges or {})
    _propagate(tasks)
    if level <= 1:
        for t in tasks.values():
            if t["state"] == "ready":
                t["notes"].append(f"autonomy level {level}: planned only, not executed")
    plan = {"intent": intent, "tasks": list(tasks.values()), "routing_log": log}
    plan["order"] = order(plan["tasks"])
    plan["plan_id"] = "plan_" + hashlib.sha256(json.dumps(plan, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]
    return plan


def _bind(tasks: dict, caps: dict, bridges: dict) -> None:
    """Decide, before anything runs, how each result reaches the next task. Core would only find a wrong type at submit."""
    for t in tasks.values():
        cid = t["capability_id"]
        t["bindings"] = []
        if not cid:
            continue
        roles = {a["role"]: a for a in caps[cid].get("input_artifacts", [])}
        for b in bridges.get(cid, []):
            produced = tasks.get(b["from"], {}).get("expected_outputs", [])
            if b["artifact_type"] in produced:
                t["bindings"].append(dict(b))
                t["notes"].append("integration gap: " + b["gap"])
        bridged = {b["field"] for b in t["bindings"]}
        for role, source in t["artifact_inputs"].items():
            if role in bridged:
                continue
            produced = tasks.get(source, {}).get("expected_outputs", [])
            declared = roles.get(role)
            # 'data' is any JSON file: matching on it would hand over an arbitrary one, so it never counts
            match = [a for a in (declared or {}).get("artifact_types", []) if a in produced and a != "data"]
            if match:
                t["bindings"].append({"field": role, "from": source, "artifact_type": match[0], "mode": "artifact"})
                continue
            why = f"'{source}' produces {produced or 'nothing'}, but role '{role}' of {cid} accepts {(declared or {}).get('artifact_types', 'no such role')}"
            t["notes"].append("integration gap: " + why)
            if t["state"] == "ready":
                t["state"] = "blocked"
                t["reasons"].append(why)


def _propagate(tasks: dict) -> None:
    changed = True
    while changed:
        changed = False
        for t in tasks.values():
            if t["state"] != "ready":
                continue
            bad = [d for d in t["dependencies"] if d in tasks and tasks[d]["state"] != "ready"]
            if bad:
                t["state"], changed = "waiting", True
                t["reasons"].append(f"depends on {', '.join(bad)}, which will not run")


def order(tasks: list) -> list:
    """Topological levels; tasks of one level are independent. A dependency on a task that is not in the plan is dropped."""
    deps = {t["task_id"]: set(t["dependencies"]) for t in tasks}
    for v in deps.values():
        v &= set(deps)
    levels, done = [], set()
    while len(done) < len(deps):
        level = sorted(k for k, v in deps.items() if k not in done and v <= done)
        if not level:
            raise ValueError(f"dependency cycle among: {', '.join(sorted(set(deps) - done))}")
        levels.append(level)
        done |= set(level)
    return levels


def level_workflow(plan: dict, index: int, tasks: list, inputs: dict) -> dict:
    """One dependency level as a Core workflow. Core runs its nodes in parallel where resources allow.
    inputs: task_id -> (input, input_artifacts), resolved from the results of earlier levels."""
    nodes = [{"id": t["task_id"], "name": t["objective"], "capability_id": t["capability_id"], "studio_id": t["studio_id"],
              "input": inputs[t["task_id"]][0], "input_artifacts": inputs[t["task_id"]][1]} for t in tasks]
    return {"name": f"gm-{plan['plan_id']}-L{index}", "version": "1.0.0", "description": plan["intent"]["goal"][:300], "nodes": nodes, "failure_policy": "continue"}


def context_package(plan: dict, task_id: str, project: dict) -> dict:
    """Only what one task needs: no chat history and no other studios."""
    t = next((x for x in plan["tasks"] if x["task_id"] == task_id), None)
    if t is None:
        raise KeyError(task_id)
    spec = next((x["input"].get("spec") for x in plan["tasks"] if x["task_id"] == "spec"), None) or {}
    vision = spec.get("vision", {})
    return {"project_id": project.get("project_id"), "task_id": task_id, "goal": t["objective"],
            "project_summary": vision.get("pitch") or plan["intent"]["goal"],
            "relevant_design_pillars": [p["id"] for p in vision.get("pillars", [])],
            "artifact_refs": [a["artifact_id"] for b in t["bindings"] for a in project.get("artifacts", {}).get(b["from"], []) if a["artifact_type"] == b["artifact_type"]],
            "constraints": {"platforms": plan["intent"]["platforms"], "engine": plan["intent"]["engine"], **plan["intent"]["constraints"]},
            "required_capability": t["capability_id"], "acceptance_criteria": t["acceptance_criteria"]}
