"""Against the installed Core and the real Design Studio, in a throwaway Core home. Set GAMEMASTER_REAL=1 to run.
No paid call is made and nothing is approved."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from gamemaster import api, config
from gamemaster.core import Core

PORT = 8712
REAL = os.environ.get("GAMEMASTER_REAL") == "1"


@unittest.skipUnless(REAL, "set GAMEMASTER_REAL=1 to run against the installed Core and studios")
class RealCore(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.home = Path(tempfile.mkdtemp(prefix="gm-core-"))
        cfg = config.load() | {"core_home": str(cls.home), "port": PORT}
        cfg["studios"] = [s for s in cfg["studios"] if s["id"] in ("design-studio", "ui-studio")]
        (cls.home / "gm.json").write_text(json.dumps(cfg), encoding="utf-8")
        os.environ["GAMEMASTER_CONFIG"] = str(cls.home / "gm.json")
        core = Core(cfg)
        core.configure()
        cls.server = subprocess.Popen([str(core.exe()), "server", "start"], env=core.env(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
        import time
        for _ in range(120):
            if core.alive() and core.token_file().exists():
                break
            time.sleep(0.5)
        api.discover(health=True)
        cls.spec = config.read_json(config.path("examples/laser_game_spec.json"))
        cls.records = []

    @classmethod
    def tearDownClass(cls):
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(cls.server.pid)], capture_output=True) if os.name == "nt" else cls.server.terminate()
        cls.server.wait(30)
        for r in cls.records:
            (config.ROOT / "Workspace" / "runs" / f"{r}.json").unlink(missing_ok=True)
        shutil.rmtree(cls.home, ignore_errors=True)
        os.environ.pop("GAMEMASTER_CONFIG", None)

    def run_plan(self, spec, text="게임 UI 화면 만들어줘"):
        plan = api.plan(text, spec=spec)
        record = api.execute(plan["plan_id"])
        self.records.append(record["run_id"])
        return plan, record

    def test_two_studios_hand_over_an_artifact_and_resume_does_not_repeat(self):
        plan, record = self.run_plan(self.spec)
        self.assertEqual(record["studios_used"], ["design-studio", "ui-studio"])
        self.assertFalse(record["contains_mock"])
        self.assertEqual(record["failures"], {})
        again = api.execute(plan["plan_id"])
        self.assertEqual((again["levels"], again["artifacts"]), (record["levels"], record["artifacts"]))
        impact = api.impact(record["run_id"], "ui_spec")
        self.assertIn("wireframe", impact["affected_tasks"])
        self.assertIn("spec", impact["unaffected_tasks"])

    def test_invalid_specification_fails_and_nothing_downstream_starts(self):
        _, record = self.run_plan({"title": "Broken"})
        self.assertEqual(record["quality"]["verdict"], "FAIL")
        self.assertEqual(record["tasks"].get("spec"), "Failed")
        self.assertEqual(set(record["skipped"]), {"scope", "ui_spec", "wireframe"})
        self.assertEqual(record["repair_rounds"], 0, "a validation error must not be retried")


if __name__ == "__main__":
    unittest.main()
