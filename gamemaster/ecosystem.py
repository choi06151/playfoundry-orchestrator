"""Discovery: what is really there, as Core reports it and as the folders show it."""
import shutil

from .config import path, read_json
from .core import Core


def discover(core: Core, health: bool = False) -> dict:
    studios = core.items("/studios")
    if health:
        for s in studios:
            if s["studio_id"] not in ("core", "agents"):
                core.post(f"/studios/{s['studio_id']}/health")
        studios = core.items("/studios")
    caps = core.items("/capabilities")
    rows = []
    for s in studios:
        mine = [c for c in caps if c["studio_id"] == s["studio_id"]]
        status = mine[0]["studio_status"] if mine else s.get("health_status", "Unknown")
        rows.append({
            "studio_id": s["studio_id"], "name": s["name"], "version": s["version"], "root_path": s.get("root_path"),
            "health_status": status, "adapter": s.get("adapter"), "supported_protocols": s.get("protocols") or [],
            "capabilities": sorted(c["capability_id"] for c in mine if c["implementation_status"] in ("implemented", "partial")),
            "pending": {c["capability_id"]: c.get("status_reason", "") for c in mine if c["implementation_status"] not in ("implemented", "partial")},
            "needs_approval": sorted(c["capability_id"] for c in mine if c["side_effects"] in ("external_or_destructive", "project_modification")),
            "output_artifacts": sorted({a for c in mine for a in c.get("produces", [])}),
            "integration_status": "Connected" if mine else "Registered without capabilities",
        })
    for name, root in core.cfg.get("expected_studios", {}).items():
        p = path(root)
        has = p.is_dir() and any(x.name != ".git" for x in p.iterdir())
        rows.append({"studio_id": f"{name}-studio", "name": f"{name} studio", "version": None, "root_path": str(p),
                     "health_status": "Development" if has else "Unconfigured", "capabilities": [],
                     "integration_status": "Files present, not registered" if has else "Folder is empty: not implemented"})
    return {"studios": rows, "capability_count": len(caps)}


def capabilities(core: Core) -> dict:
    """capability_id -> the offer Core would use (implemented and studio Available wins)."""
    best = {}
    for c in core.items("/capabilities"):
        rank = (c["implementation_status"] in ("implemented", "partial"), c["studio_status"] == "Available", c["implementation_status"] == "implemented")
        if c["capability_id"] not in best or rank > best[c["capability_id"]][0]:
            best[c["capability_id"]] = (rank, c)
    return {k: v[1] for k, v in best.items()}


def environment(core: Core) -> dict:
    disk = shutil.disk_usage(core.home.anchor)
    tools = {n: bool(shutil.which(n)) for n in ("git", "node", "uv", "claude", "codex", "ollama", "docker", "blender", "ffmpeg", "dotnet")}
    return {"disk_free_gb": round(disk.free / 1e9, 1), "tools_on_path": tools,
            "core_installed": core.exe().exists(), "core_running": core.alive()}


def manifest_of(root: str) -> dict | None:
    f = path(root) / "STUDIO_MANIFEST.json"
    return read_json(f) if f.exists() else None
