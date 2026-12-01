from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
V13_PATCHER = ROOT / "PHASE_C_EXECUTION" / "PATCHES" / "apply_visual_intent_bridge.py"
V14_PATCHER = ROOT / "PHASE_C_EXECUTION" / "PATCHES" / "apply_structured_visual_specs_bridge.py"


class StructuredVisualSpecsBridgePatcherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "PRODUCTION_SYSTEM"
        (self.root / "CORE").mkdir(parents=True)
        (self.root / "TESTS").mkdir()
        (self.root / "CORE" / "visual_interpreter.py").write_text(
            """from typing import Any
import json
from pathlib import Path

class VisualInterpretError(Exception):
    pass

def _s(value):
    return "" if value is None else str(value).strip()

def _normal_model(raw: str, modules: list[str]) -> tuple[str, list[str], list[str]]:
    return raw, modules, []

def interpret_timeline(timeline, output):
    warnings = []
    scenes = timeline.get("scenes", [])
    plans = []
    seen_ids: set[str] = set()
    for scene in scenes:
        sid = scene["scene_id"]
        merged = scene.get("source_fields", {})
        plans.append({
            "scene_id": sid,
            "chapter_id": scene.get("chapter_id"),
        })
    report = {
        "scenes": plans,
        "warnings": warnings,
        "render_ready": False,
    }
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    (output / "visual_execution_plan.json").write_text(json.dumps(report), encoding="utf-8")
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
            """import json
from pathlib import Path

class CompositionError(Exception):
    pass

def build_composition(visual, scenes, output):
    if isinstance(visual, (str, Path)):
        visual = json.loads(Path(visual).read_text(encoding="utf-8"))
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
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    blocking = []
    manifest = {
        "scenes": composition_scenes,
    }
    (output / "composition_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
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
        first = subprocess.run(
            [sys.executable, str(V13_PATCHER), "--root", str(self.root), "--apply"],
            capture_output=True, text=True,
        )
        self.assertEqual(first.returncode, 0, first.stderr)

    def tearDown(self):
        self.tmp.cleanup()

    def run_patcher(self, *args):
        return subprocess.run(
            [sys.executable, str(V14_PATCHER), "--root", str(self.root), *args],
            capture_output=True, text=True,
        )

    def test_audit_is_read_only(self):
        path = self.root / "CORE" / "visual_interpreter.py"
        before = path.read_bytes()
        result = self.run_patcher()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("AUDIT_ONLY", result.stdout)
        self.assertEqual(path.read_bytes(), before)

    def test_apply_passes_structured_spec_through_both_engines(self):
        result = self.run_patcher("--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        visual = (self.root / "CORE" / "visual_interpreter.py").read_text(encoding="utf-8")
        visual_tests = (self.root / "TESTS" / "test_visual_interpreter.py").read_text(encoding="utf-8")
        composition = (self.root / "CORE" / "composition_engine.py").read_text(encoding="utf-8")
        composition_tests = (self.root / "TESTS" / "test_composition_engine.py").read_text(encoding="utf-8")
        self.assertIn('structured_visual_spec = _structured_value(merged.get("structured_visual_spec"))', visual)
        self.assertIn('"structured_visual_spec": structured_visual_spec', visual)
        self.assertIn("test_structured_visual_spec_is_preserved_as_unexecuted_source", visual_tests)
        self.assertIn('structured_visual_spec = scene.get("structured_visual_spec")', composition)
        self.assertIn('"structured_visual_spec": structured_visual_spec', composition)
        self.assertIn("test_manifest_preserves_structured_visual_spec_without_executing_it", composition_tests)
        for relative in (
            "CORE/visual_interpreter.py.pre_structured_visual_specs_bridge.bak",
            "CORE/composition_engine.py.pre_structured_visual_specs_bridge.bak",
            "TESTS/test_visual_interpreter.py.pre_structured_visual_specs_bridge.bak",
            "TESTS/test_composition_engine.py.pre_structured_visual_specs_bridge.bak",
        ):
            self.assertTrue((self.root / relative).is_file())

        second = self.run_patcher("--apply")
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn("already patched", second.stdout)

    def _load_module(self, name, path):
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_structured_spec_survives_interpreter_and_composition_fixture(self):
        applied = self.run_patcher("--apply")
        self.assertEqual(applied.returncode, 0, applied.stderr)
        visual_module = self._load_module("visual_interpreter_fixture", self.root / "CORE" / "visual_interpreter.py")
        composition_module = self._load_module("composition_engine_fixture", self.root / "CORE" / "composition_engine.py")
        spec = {
            "scene_id": "SC001",
            "spec_status": "APPROVED_FOR_PHASE_C",
            "spec_approval_ref": "APR001",
            "layers": [{"layer_id": "L1", "asset_id": "AS1", "z_index": 0}],
            "camera": {"projection": "2D_ORTHOGRAPHIC", "keyframes": [{"time_seconds": 0}]},
        }
        timeline = {"scenes": [{
            "scene_id": "SC001", "chapter_id": "CH01",
            "source_fields": {"structured_visual_spec": spec},
        }]}
        visual_dir = self.root / "visual-output"
        visual_module.interpret_timeline(timeline, visual_dir)
        visual_plan = json.loads((visual_dir / "visual_execution_plan.json").read_text(encoding="utf-8"))
        self.assertEqual(visual_plan["scenes"][0]["structured_visual_spec"], spec)
        self.assertEqual(visual_plan["scenes"][0]["structured_visual_spec_status"], "PRESERVED_NOT_EXECUTED")
        composition_dir = self.root / "composition-output"
        composition_module.build_composition(visual_plan, visual_plan["scenes"], composition_dir)
        manifest = json.loads((composition_dir / "composition_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["scenes"][0]["structured_visual_spec"], spec)
        self.assertEqual(manifest["scenes"][0]["structured_visual_spec_status"], "PRESERVED_NOT_EXECUTED")

        invalid_timeline = {"scenes": [{
            "scene_id": "SC001", "chapter_id": "CH01",
            "source_fields": {"structured_visual_spec": {**spec, "spec_status": "DRAFT"}},
        }]}
        with self.assertRaises(visual_module.VisualInterpretError):
            visual_module.interpret_timeline(invalid_timeline, self.root / "invalid-visual-output")

        invalid_plan = json.loads(json.dumps(visual_plan))
        invalid_plan["scenes"][0]["structured_visual_spec"] = "not-an-object"
        with self.assertRaises(composition_module.CompositionError):
            composition_module.build_composition(invalid_plan, invalid_plan["scenes"], self.root / "invalid-composition-output")

    def test_rejects_source_without_v13_bridge(self):
        (self.root / "CORE" / "visual_interpreter.py").write_text("def interpret_timeline(x): pass\n", encoding="utf-8")
        result = self.run_patcher("--apply")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("v1.3 Visual Intent Bridge markers missing", result.stderr)

    def test_rejects_partial_v14_state(self):
        visual = self.root / "CORE" / "visual_interpreter.py"
        visual.write_text(visual.read_text(encoding="utf-8") + '\n# structured_visual_spec = _structured_value(merged.get\n', encoding="utf-8")
        result = self.run_patcher("--apply")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("partial patch detected", result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
