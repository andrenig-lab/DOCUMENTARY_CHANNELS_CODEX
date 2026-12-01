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

        (self.root / "CORE" / "composition_engine.py").write_text(
            """class CompositionError(Exception):
    pass

def build_composition(visual, scenes, output):
    composition_scenes = []
    for scene in scenes:
        scene_id = scene["scene_id"]
        motion = scene.get("motion", {})
        # Copy approved, interpreted decisions exactly; do not synthesize layout or motion.
        composition_scenes.append({
            "scene_id": scene_id,
            "visual_claim": scene.get("visual_claim", ""),
            "motion": motion,
        })
    output.mkdir(parents=True, exist_ok=True)
    blocking = []
    manifest = {
        "scenes": composition_scenes,
    }
    return manifest
""",
            encoding="utf-8",
        )
        (self.root / "TESTS" / "test_composition_engine.py").write_text(
            """class Tests:
    def test_missing_capability_blocks_scene(self):
        pass
""",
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
        self.assertIn('"motion_intent_type": motion_intent_type', runtime_text)
        self.assertEqual(runtime_text.count("plans.append({"), 1)
        self.assertIn("test_animation_plan_is_attached_to_scene_as_unexecuted_intent", test_text)
        self.assertIn("test_phase_b_motion_type_is_preserved_separately_from_custom_fallback", test_text)
        self.assertTrue(runtime.with_name(runtime.name + ".pre_visual_intent_bridge.bak").is_file())
        self.assertTrue(tests.with_name(tests.name + ".pre_visual_intent_bridge.bak").is_file())
        composition = self.root / "CORE" / "composition_engine.py"
        composition_text = composition.read_text(encoding="utf-8")
        self.assertIn('"visual_intent": visual_intent', composition_text)
        self.assertIn('"animation_intents": animation_intents', composition_text)
        self.assertIn('"animation_plan": animation_plan', composition_text)
        self.assertIn('"motion": motion_payload', composition_text)
        self.assertTrue(composition.with_name(composition.name + ".pre_visual_intent_bridge.bak").is_file())
        composition_tests = self.root / "TESTS" / "test_composition_engine.py"
        self.assertIn("test_manifest_preserves_visual_and_animation_intents", composition_tests.read_text(encoding="utf-8"))
        self.assertIn("test_manifest_preserves_phase_b_motion_intent", composition_tests.read_text(encoding="utf-8"))
        self.assertTrue(composition_tests.with_name(composition_tests.name + ".pre_visual_intent_bridge.bak").is_file())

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
