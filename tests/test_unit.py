"""Logic only. Capabilities here are made-up fixtures: these tests say nothing about real studios."""
import json
import tempfile
import unittest
import wave
from pathlib import Path

from gamemaster import intent, planner, quality, repair, runner
from gamemaster.config import GameMasterError


def cap(cid, produces=(), roles=None, status="Available", effects="workspace_write", approval="never", required=()):
    return {"capability_id": cid, "studio_id": cid.split(".")[0] + "-studio", "studio_status": status, "implementation_status": "implemented",
            "side_effects": effects, "approval_policy": approval, "produces": list(produces), "estimated_cost": None,
            "input_schema": {"required": list(required)},
            "input_artifacts": [{"role": r, "artifact_types": t, "required": False} for r, t in (roles or {}).items()]}


CAPS = {c["capability_id"]: c for c in [
    cap("design.create_game_spec", ["game_specification", "data"], required=["spec"]),
    cap("design.estimate_development_scope", effects="read_only"),
    cap("ui.create_ui_specification", ["ui-studio.ui_spec"], {"game_spec": ["game_specification"]}),
    cap("ui.generate_wireframe", ["ui-studio.wireframes"], {"ui_spec": ["ui-studio.ui_spec"]}),
]}


class Intent(unittest.TestCase):
    def test_korean_particles_and_assumptions(self):
        i = intent.analyze("레이저 키우기 게임 프로토타입을 만들어줘. UI와 사운드도.")
        self.assertLessEqual({"ui", "audio", "playable_prototype", "game_spec"}, set(i["expected_deliverables"]))
        self.assertTrue(any("engine" in a["assumption"] for a in i["assumptions"]))

    def test_stated_values_are_not_assumptions(self):
        i = intent.analyze("혼자 한 달 안에 만들 Unity 모바일 게임, 미국과 중국")
        self.assertEqual((i["platforms"], i["target_markets"], i["development_duration_days"]), (["android", "ios"], ["US", "CN"], 30))
        self.assertFalse(any("engine" in a["assumption"] or "team" in a["assumption"] for a in i["assumptions"]))

    def test_us_is_not_the_word_us(self):
        self.assertEqual(intent.analyze("make us a puzzle game")["target_markets"], [])

    def test_empty(self):
        with self.assertRaises(GameMasterError):
            intent.analyze("  ")


class Planning(unittest.TestCase):
    def plan(self, spec={"title": "T"}, caps=CAPS, text="게임 UI 만들어줘", autonomy=2):
        return planner.build_plan(intent.analyze(text, autonomy), caps, spec)

    def states(self, plan):
        return {t["task_id"]: t["state"] for t in plan["tasks"]}

    def test_order_follows_dependencies(self):
        p = self.plan()
        self.assertEqual(p["order"][0], ["spec"])
        self.assertEqual(self.states(p)["wireframe"], "ready")

    def test_missing_spec_blocks_dependents(self):
        s = self.states(self.plan(spec=None, text="게임 UI 화면"))
        self.assertEqual((s["spec"], s["ui_spec"], s["wireframe"]), ("needs_input", "waiting", "waiting"))

    def test_unregistered_capability_is_blocked_not_assumed(self):
        p = self.plan(text="게임 UI 화면과 QA 테스트, 마케팅 트레일러")
        self.assertEqual(self.states(p)["qa"], "blocked")
        self.assertIsNone(next(t for t in p["tasks"] if t["task_id"] == "marketing")["capability_id"])

    def test_offline_studio_blocks(self):
        caps = CAPS | {"ui.create_ui_specification": CAPS["ui.create_ui_specification"] | {"studio_status": "Offline"}}
        s = self.states(self.plan(caps=caps))
        self.assertEqual((s["ui_spec"], s["wireframe"]), ("blocked", "waiting"))

    def test_type_mismatch_is_found_before_execution(self):
        caps = CAPS | {"ui.create_ui_specification": cap("ui.create_ui_specification", ["ui-studio.ui_spec"], {"game_spec": ["other_type", "data"]})}
        p = self.plan(caps=caps)
        self.assertEqual(self.states(p)["ui_spec"], "blocked", "'data' must not match an arbitrary JSON file")

    def test_external_effects_need_approval(self):
        caps = CAPS | {"ui.create_ui_specification": CAPS["ui.create_ui_specification"] | {"side_effects": "external_or_destructive"}}
        self.assertEqual(self.states(self.plan(caps=caps))["ui_spec"], "needs_approval")

    def test_cycle(self):
        with self.assertRaises(ValueError):
            planner.order([{"task_id": "a", "dependencies": ["b"]}, {"task_id": "b", "dependencies": ["a"]}])

    def test_context_has_no_chat_history(self):
        p = self.plan(spec={"title": "T", "vision": {"pitch": "p", "pillars": [{"id": "x"}]}})
        c = planner.context_package(p, "ui_spec", {"artifacts": {"spec": [{"artifact_id": "art_1", "artifact_type": "game_specification"}, {"artifact_id": "art_2", "artifact_type": "data"}]}})
        self.assertEqual((c["artifact_refs"], c["relevant_design_pillars"]), (["art_1"], ["x"]))

    def test_autonomy_1_does_not_execute(self):
        with self.assertRaises(GameMasterError):
            runner.execute(None, self.plan(autonomy=1))


class Quality(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())

    def art(self, name, data, **more):
        f = self.dir / name
        f.write_bytes(data)
        return {"file_path": str(f), "artifact_type": "data"} | more

    def test_bad_files_fail(self):
        for name, data in (("e.json", b""), ("x.json", b"{"), ("n.json", b"{}"), ("x.svg", b"<svg"), ("x.wav", b"RIFF")):
            self.assertEqual(quality.evaluate_artifact(self.art(name, data))["status"], "failed", name)

    def test_silence_fails_and_sound_waits_for_a_person(self):
        for name, sample, expected in (("s.wav", b"\0\0", "failed"), ("a.wav", b"\x10\x10", "needs_human_review")):
            with wave.open(str(self.dir / name), "wb") as w:
                w.setnchannels(1), w.setsampwidth(2), w.setframerate(8000), w.writeframes(sample * 100)
            self.assertEqual(quality.evaluate_artifact({"file_path": str(self.dir / name), "artifact_type": "audio"})["status"], expected)

    def test_mock_stale_modified_and_qa_fail(self):
        base = self.art("a.json", b'{"a":1}')
        for extra, status in (({"is_mock": True}, None), ({"stale": True}, None), ({}, "modified")):
            self.assertEqual(quality.evaluate_artifact(base | extra, status)["status"], "failed")
        report = self.art("qa.json", json.dumps({"verdict": "FAIL"}).encode(), artifact_type="qa_report")
        self.assertEqual(quality.evaluate_artifact(report)["status"], "failed")

    def test_gate_never_passes_unfinished_work(self):
        plan = {"tasks": [{"task_id": "a", "state": "ready", "acceptance_criteria": []}, {"task_id": "b", "state": "blocked", "acceptance_criteria": []}]}
        self.assertEqual(quality.gate(plan, {"a": {"status": "Completed"}}, [])["verdict"], "INCOMPLETE")
        self.assertEqual(quality.gate(plan, {"a": {"status": "Failed"}}, [])["verdict"], "FAIL")
        self.assertEqual(quality.evaluate_output("a", {})["status"], "failed")


class Repair(unittest.TestCase):
    def test_only_passing_failures_are_repeated_and_bounded(self):
        d = {"a": repair.diagnose({"status": "Failed", "error": {"category": "validation", "code": "X"}}),
             "b": repair.diagnose({"status": "TimedOut"}),
             "c": repair.diagnose({"status": "Failed", "error": {"category": "budget"}}),
             "d": repair.diagnose({"status": "WaitingForApproval"})}
        self.assertEqual(repair.rerunnable(d, 0, 1), ["b"])
        self.assertEqual(repair.rerunnable(d, 1, 1), [])

    def test_ids_cannot_leave_the_folder(self):
        for bad in ("../x", "a/b", "a\\b", ""):
            with self.assertRaises(GameMasterError):
                runner.store(bad)


if __name__ == "__main__":
    unittest.main()
