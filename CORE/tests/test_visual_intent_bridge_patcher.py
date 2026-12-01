from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PATCHER = (
    Path(__file__).resolve().parents[2]
    / "PHASE_C_EXECUTION"
    / "PATCHES"
    / "apply_visual_intent_bridge.py"
)


class VisualIntentBridgePatcherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "PRODUCTION_SYSTEM"
        (self.root / "CORE").mkdir(parents=True)
        (self.root / "TESTS").mkdir()
        (self.root / "CORE" / "visual_interpreter.py").write_text(
            """from typing import Any
import json

def _normal_model(raw: str, modules: list[str]) -> tuple[str, list[str], list[str]]:
    return raw, modules, []

def interpret_timeline(timeline):
    warnings = []
    scenes = timeline.get("scenes", [])
    plans = []
    seen_ids: set[str] = set()
    for scene in scenes:
        sid = scene["scene_id"]
        plans.append({
            "scene_id": sid,
            "chapter_id": scene.get("chapter_id"),
        })
    report = {
        "scenes": plans,
    }
    return report
""",
            encoding="utf-8",
        )
        (self.root / "TESTS" / "test_visual_interpreter.py").write_text(
            "class Tests:\n"
            "    def test_legacy_flat_vector_alias_is_normalized(self):\n"
            "        pass\n",
            encoding="utf-8",
        )

    def tearDown(self):
        self.tmp.cleanup()

    def run_patcher(self, *args):
        return subprocess.run(
            [sys.executable, str(PATCHER), "--root", str(self.root), *args],
            capture_output=True,
            text=True,
        )

    def test_default_mode_is_read_only_audit(self):
        runtime = self.root / "CORE" / "visual_interpreter.py"
        before = runtime.read_bytes()
        result = self.run_patcher()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("AUDIT_ONLY", result.stdout)
        self.assertEqual(runtime.read_bytes(), before)
        self.assertFalse(runtime.with_name(runtime.name + ".pre_visual_intent_bridge.bak").exists())

    def test_apply_creates_backup_and_is_idempotent(self):
        result = self.run_patcher("--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        runtime = self.root / "CORE" / "visual_interpreter.py"
        tests = self.root / "TESTS" / "test_visual_interpreter.py"
        runtime_text = runtime.read_text(encoding="utf-8")
        test_text = tests.read_text(encoding="utf-8")
        self.assertIn('"visual_intent": visual_intent', runtime_text)
        self.assertIn('"animation_intents": animations_by_scene.get(sid, [])', runtime_text)
        self.assertIn('"animation_plan": {', runtime_text)
        self.assertEqual(runtime_text.count("plans.append({"), 1)
        self.assertIn("test_animation_plan_is_attached_to_scene_as_unexecuted_intent", test_text)
        self.assertTrue(runtime.with_name(runtime.name + ".pre_visual_intent_bridge.bak").is_file())
        self.assertTrue(tests.with_name(tests.name + ".pre_visual_intent_bridge.bak").is_file())

        second = self.run_patcher("--apply")
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn("already patched", second.stdout)
        self.assertEqual(runtime_text, runtime.read_text(encoding="utf-8"))

    def test_partial_patch_is_refused(self):
        runtime = self.root / "CORE" / "visual_interpreter.py"
        runtime.write_text(
            runtime.read_text(encoding="utf-8") + '\n# "visual_intent": visual_intent\n',
            encoding="utf-8",
        )
        result = self.run_patcher("--apply")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("partial patch detected", result.stderr)
        self.assertFalse(runtime.with_name(runtime.name + ".pre_visual_intent_bridge.bak").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
