"""MCP server (stdio). Thin: every tool calls gamemaster.api. Needs the 'mcp' package, which Core's environment has.

No tool approves anything, accepts a review or changes a budget. Core's own tools are not repeated here.
"""
try:                                                    # mcp 2.x renamed FastMCP
    from mcp.server.mcpserver import MCPServer
except ImportError:
    from mcp.server.fastmcp import FastMCP as MCPServer

from . import api
from .config import GameMasterError

server = MCPServer("game-master", instructions="Plans game production across studios and runs approved plans through AI Game Studio Core. "
                 "Call analyze_user_intent, create_project_plan, review_project_plan, then execute_approved_plan only after the user agrees.")


def _safe(fn, *args):
    try:
        return fn(*args)
    except GameMasterError as e:
        return e.to_dict()


@server.tool()
def analyze_user_intent(request: str, autonomy_level: int = 2) -> dict:
    """Structure a request and list every assumption made. Changes nothing."""
    return _safe(api.analyze, request, autonomy_level)


@server.tool()
def create_project_plan(request: str, game_spec: dict | None = None, autonomy_level: int = 2) -> dict:
    """Tasks, dependencies, studio routing and what is blocked. Executes nothing."""
    return _safe(api.plan, request, None, game_spec, autonomy_level)


@server.tool()
def review_project_plan(plan_id: str) -> dict:
    """Mechanical critique of a stored plan."""
    return _safe(api.review, plan_id)


@server.tool()
def execute_approved_plan(plan_id: str) -> dict:
    """Run the ready tasks of a plan the user agreed to. Work that needs approval in Core is not started."""
    return _safe(api.execute, plan_id)


@server.tool()
def get_project_progress(run_id: str) -> dict:
    """Task states and quality verdict of a run."""
    return _safe(api.status, run_id)


@server.tool()
def cancel_workflow(run_id: str) -> dict:
    """Stop the running parts of a run."""
    return _safe(api.cancel, run_id)


@server.tool()
def diagnose_failed_task(run_id: str) -> dict:
    """Classify failures; repeat only those that can succeed on a second try, within the limit."""
    return _safe(api.replan, run_id)


@server.tool()
def analyze_change_impact(run_id: str, task_id: str) -> dict:
    """What a change of one task's result would affect. Changes nothing."""
    return _safe(api.impact, run_id, task_id)


@server.tool()
def get_project_context(plan_id: str, task_id: str) -> dict:
    """The small context package for one task."""
    return _safe(api.context, plan_id, task_id)


@server.tool()
def get_ecosystem_health(run_checks: bool = False) -> dict:
    """Studios, their state and capabilities."""
    return _safe(api.discover, run_checks)


@server.tool()
def list_managed_projects() -> dict:
    """Projects in Core with their runs and pending approvals."""
    return _safe(api.portfolio)


if __name__ == "__main__":
    server.run()
