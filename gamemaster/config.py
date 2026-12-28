"""Settings. Relative paths are relative to the orchestrator folder."""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class GameMasterError(Exception):
    def __init__(self, code: str, message: str, details=None):
        super().__init__(message)
        self.code, self.message, self.details = code, message, details

    def to_dict(self):
        return {"error": {"code": self.code, "message": self.message, "details": self.details}}


def path(value: str) -> Path:
    p = Path(value)
    return (p if p.is_absolute() else ROOT / p).resolve()


def load() -> dict:
    file = Path(os.environ.get("GAMEMASTER_CONFIG") or ROOT / "config" / "orchestrator.local.json")
    if not file.exists():
        file = ROOT / "config" / "orchestrator.json"
    return json.loads(file.read_text(encoding="utf-8"))


def read_json(p: Path):
    return json.loads(Path(p).read_text(encoding="utf-8-sig"))


def write_json(p: Path, data) -> None:
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, p)
