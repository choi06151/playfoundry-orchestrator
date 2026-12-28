"""Studio Core through its REST API with the *agent* token only.

Core answers 403 to an agent that tries to approve, accept a review, change budgets or register studios. The orchestrator
never reads operator.token, so that boundary is enforced by Core and not only by our own good behaviour.
"""
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from .config import GameMasterError, path, write_json


class Core:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.root = path(cfg["core_root"])
        self.home = path(cfg["core_home"])
        self.base = f"http://127.0.0.1:{cfg['port']}/api/v1"

    # --- setup -------------------------------------------------------------------------------------------------
    def exe(self) -> Path:
        win = self.root / ".venv" / "Scripts" / "gamestudio.exe"
        return win if sys.platform == "win32" else self.root / ".venv" / "bin" / "gamestudio"

    def env(self) -> dict:
        return {**os.environ, "GAMESTUDIO_HOME": str(self.home), "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"}

    def configure(self) -> None:
        """Our own Core home, so that the Core repository and its workspace stay untouched."""
        studios = [s | {"root_path": path(s["root_path"]).as_posix()} for s in self.cfg["studios"] if path(s["root_path"]).is_dir()]
        write_json(self.home / "config" / "studios.yaml", {"studios": studios})          # JSON is valid YAML
        core_yaml = self.home / "config" / "core.yaml"
        if not core_yaml.exists():
            core_yaml.write_text(f"port: {self.cfg['port']}\nworker_capacity: 2\n", encoding="utf-8")

    def cli(self, *args: str, timeout: float = 600) -> str:
        if not self.exe().exists():
            raise GameMasterError("CORE_NOT_INSTALLED", f"Studio Core is not installed: {self.exe()} is missing (run 'uv sync' there)")
        p = subprocess.run([str(self.exe()), *args], env=self.env(), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        if p.returncode:
            raise GameMasterError("CORE_CLI_FAILED", (p.stderr or p.stdout).strip()[-800:])
        return p.stdout

    def alive(self) -> bool:
        try:
            with urllib.request.urlopen(f"{self.base}/health", timeout=2) as r:
                return json.load(r).get("status") == "ok"
        except (OSError, ValueError):
            return False

    def start_server(self, wait: float = 60) -> str:
        if self.alive():
            return "already running"
        self.configure()
        flags = 0x00000008 | 0x00000200 if sys.platform == "win32" else 0                # detached, own process group
        # stdout is discarded: Core prints the operator token there.
        subprocess.Popen([str(self.exe()), "server", "start"], env=self.env(), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, creationflags=flags, start_new_session=sys.platform != "win32")
        deadline = time.monotonic() + wait
        while time.monotonic() < deadline:
            if self.alive() and self.token_file().exists():
                return "started"
            time.sleep(0.5)
        raise GameMasterError("CORE_UNAVAILABLE", f"the Core server did not answer on {self.base} within {wait:.0f} s; see {self.home / 'logs'}")

    def token_file(self) -> Path:
        return self.home / "workspace" / "auth" / "agent.token"

    # --- REST --------------------------------------------------------------------------------------------------
    def request(self, method: str, route: str, body=None, query=None, headers=None):
        token = os.environ.get("GAMESTUDIO_AGENT_TOKEN") or (self.token_file().read_text().strip() if self.token_file().exists() else "")
        url = self.base + route + ("?" + urllib.parse.urlencode({k: v for k, v in query.items() if v is not None}) if query else "")
        req = urllib.request.Request(url, method=method, data=None if body is None else json.dumps(body).encode(),
                                     headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json", **(headers or {})})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                raw = r.read()
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            try:
                err = json.load(e)["error"]
            except (ValueError, KeyError):
                err = {"code": f"HTTP_{e.code}", "message": e.reason}
            raise GameMasterError(err["code"], err.get("message", ""), err.get("details")) from None
        except OSError as e:
            raise GameMasterError("CORE_UNAVAILABLE", f"Studio Core does not answer ({e}). Run: game-master server start") from None

    def get(self, route, **query):
        return self.request("GET", route, query=query or None)

    def post(self, route, body=None, **headers):
        return self.request("POST", route, body or {}, headers=headers or None)

    def items(self, route, **query) -> list:
        out, offset = [], 0
        while True:
            page = self.get(route, limit=200, offset=offset, **query)
            out += page["items"]
            if not page.get("has_more"):
                return out
            offset += 200


def which(name: str) -> str | None:
    return shutil.which(name)
