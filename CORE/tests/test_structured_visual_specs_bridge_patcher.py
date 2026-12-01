from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PATCHER = ROOT / "PHASE_C_EXECUTION" / "PATCHES" / "apply_structured_visual_specs_bridge.py"


class StructuredVisualSpecsBridgePatcherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "PRODUCTION_SYSTEM"
        (self.root / "CORE").mkdir(parents=True)
        (self.root / "TESTS").mkdir()

        (self.root / "CORE" / "visual_interpreter.py").write_text(
            '''from typing import Any
def _structured_value(value: Any): return value
def interpret_timeline():
    plans = []
    for scene in []:
        motion_intent_type = None
        visual_intent = {}
        animations_by_scene = {}
        sid = "SC001"
        source = {}
        merged = {}
        spec = {}
        layers = []
        keyframes = []
        camera_spec = {}
        motion_spec = {}
        transition_spec = spec.get("transition") if isinstance(spec.get("transition"), dict) else {}
        composition = _s(spec.get("composition_type") or spec.get("composition") or merged.get("composition") or merged.get("composition_id"))
        requirements = _capabilities(
            model, modules, composition, camera, motion, transition,
            bool(layers), bool(keyframes)
        )
        approval = _s(merged.get("approval_status")).lower()
        plans.append({
            "scene_id": sid,
            "visual_intent": visual_intent,
            "motion_intent_type": motion_intent_type,
            "animation_intents": animations_by_scene.get(sid, []),
            "animation_plan": {
                "scenes": [],
            },
            "layers": layers,
        })
''',
            encoding="utf-8",
        )
        (self.root / "TESTS" / "test_visual_interpreter.py").write_text(
            '''class Tests:
    def test_visual_intent_preserves_phase_b_semantics_without_inventing_commands(self):
        pass
    def test_phase_b_motion_type_is_preserved_separately_from_custom_fallback(self):
        pass
    def test_legacy_flat_vector_alias_is_normalized(self):
        pass
''',
            encoding="utf-8",
        )
        (self.root / "CORE" / "composition_engine.py").write_text(
            '''def build_composition():
    composition_scenes = []
    for scene in []:
        scene_id = "SC001"
        visual_intent = scene.get("visual_intent")
        animation_intents = []
        motion_payload = {}
        animation_plan = {}
        # Copy approved, interpreted decisions exactly; do not synthesize layout or motion.
        composition_scenes.append({
            "motion": motion_payload,
            "animation_intents": animation_intents,
            "animation_plan": animation_plan,
            "layers": scene.get("layers", []),
        })
''',
            encoding="utf-8",
        )
        (self.root / "TESTS" / "test_composition_engine.py").write_text(
            '''class Tests:
    def test_manifest_preserves_visual_and_animation_intents(self):
        pass
    def test_manifest_preserves_phase_b_motion_intent(self):
        pass
    def test_missing_capability_blocks_scene(self):
        pass
''',
            encoding="utf-8",
        )
        (self.root / "CORE" / "execution_core.py").write_text(
            '''from pathlib import Path
def run_execution_core(
    package_zip,
    workspace,
    *,
    ffprobe=None,
    adapter_config=None,
    preferred_adapter: str | None = None,
    require_content_bound_approval: bool = True,
):
    package = Path(package_zip).expanduser().resolve()
    root = Path(workspace).expanduser().resolve()
    try:
        timeline_path = timeline_dir / "timeline.json"
        stages["timeline"] = timeline_summary
        visual_summary = interpret_timeline(
            timeline_path, visual_dir, delivery_dir=delivery
        )
def main():
    parser.add_argument("--ffprobe", help="Caminho explícito para ffprobe.exe.")
    try:
        report = run_execution_core(
            args.package, args.workspace, ffprobe=args.ffprobe,
            adapter_config=args.adapter_config, preferred_adapter=args.prefer_adapter,
            require_content_bound_approval=not args.allow_path_only_approval,
        )
''',
            encoding="utf-8",
        )
        (self.root / "TESTS" / "test_execution_core.py").write_text(
            '''class Tests:
    def test_empty_visual_plan_rejected(self):
        pass
''',
            encoding="utf-8",
        )

    def tearDown(self):
        self.tmp.cleanup()

    def run_patcher(self, *args):
        return subprocess.run(
            [sys.executable, str(PATCHER), "--root", str(self.root), *args],
            capture_output=True, text=True,
        )

    def test_audit_is_read_only(self):
        compiled = subprocess.run(
            [sys.executable, "-m", "py_compile", str(PATCHER)],
            capture_output=True, text=True,
        )
        self.assertEqual(compiled.returncode, 0, compiled.stderr)
        path = self.root / "CORE" / "visual_interpreter.py"
        before = path.read_bytes()
        result = self.run_patcher()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("AUDIT_ONLY", result.stdout)
        self.assertEqual(path.read_bytes(), before)

    def test_apply_patches_all_six_files_and_is_idempotent(self):
        result = self.run_patcher("--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        visual = (self.root / "CORE" / "visual_interpreter.py").read_text(encoding="utf-8")
        composition = (self.root / "CORE" / "composition_engine.py").read_text(encoding="utf-8")
        execution = (self.root / "CORE" / "execution_core.py").read_text(encoding="utf-8")
        self.assertIn('text_overlays = spec.get("text_overlays", [])', visual)
        self.assertIn('"structured_visual_spec": structured_visual_spec', visual)
        self.assertNotIn('merged.get("composition_id"))', visual)
        self.assertIn('text_overlays = scene.get("text_overlays", [])', composition)
        self.assertIn('"text_overlays": text_overlays', composition)
        self.assertIn("def _apply_visual_spec_mapping(", execution)
        self.assertIn("visual_specs_dir=visual_specs_dir", execution)
        for relative in (
            "CORE/visual_interpreter.py.pre_structured_visual_specs_bridge.bak",
            "TESTS/test_visual_interpreter.py.pre_structured_visual_specs_bridge.bak",
            "CORE/composition_engine.py.pre_structured_visual_specs_bridge.bak",
            "TESTS/test_composition_engine.py.pre_structured_visual_specs_bridge.bak",
            "CORE/execution_core.py.pre_structured_visual_specs_bridge.bak",
            "TESTS/test_execution_core.py.pre_structured_visual_specs_bridge.bak",
        ):
            self.assertTrue((self.root / relative).is_file())
        second = self.run_patcher("--apply")
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn("already patched", second.stdout)

    def test_rejects_unknown_source_without_v13_bridge(self):
        (self.root / "CORE" / "visual_interpreter.py").write_text("def interpret_timeline(): pass\n", encoding="utf-8")
        result = self.run_patcher("--apply")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("v1.3 Visual Intent Bridge markers missing", result.stderr)

    def test_rejects_partial_v14_state(self):
        path = self.root / "CORE" / "visual_interpreter.py"
        path.write_text(path.read_text(encoding="utf-8") + '\n# text_overlays = spec.get("text_overlays", [])\n', encoding="utf-8")
        result = self.run_patcher("--apply")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("partial patch detected", result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
