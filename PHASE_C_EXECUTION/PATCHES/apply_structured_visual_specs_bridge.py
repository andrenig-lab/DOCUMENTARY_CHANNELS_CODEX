"""Apply the v1.4 structured visual-spec pass-through to a v1.3-patched FASE C source.

The patch transports the approved engine-neutral scene record through the
Visual Interpreter and Composition Engine. It deliberately does not convert
the record into executable renderer commands.
"""
from __future__ import annotations

import argparse
import os
import shutil
import tempfile
from pathlib import Path


V13_VISUAL_REQUIRED = (
    "_structured_value(value: Any)",
    '"motion_intent_type": motion_intent_type',
    '"visual_intent": visual_intent',
    '"animation_intents": animations_by_scene.get(sid, [])',
    '"animation_plan": {',
)
V13_VISUAL_TEST_REQUIRED = (
    "test_visual_intent_preserves_phase_b_semantics_without_inventing_commands",
    "test_phase_b_motion_type_is_preserved_separately_from_custom_fallback",
)
V13_COMPOSITION_REQUIRED = (
    "visual_intent = scene.get",
    '"animation_intents": animation_intents',
    '"motion": motion_payload',
    '"animation_plan": animation_plan',
)
V13_COMPOSITION_TEST_REQUIRED = (
    "test_manifest_preserves_visual_and_animation_intents",
    "test_manifest_preserves_phase_b_motion_intent",
)

VISUAL_ANCHOR = '        plans.append({\n            "scene_id": sid,\n'
VISUAL_INSERT = '''        # The sidecar is an approved, engine-neutral record. Preserve it
        # exactly; this bridge does not execute layers, transforms or keyframes.
        structured_visual_spec = _structured_value(merged.get("structured_visual_spec"))
        if structured_visual_spec is not None:
            if not isinstance(structured_visual_spec, dict):
                raise VisualInterpretError("structured_visual_spec precisa ser objeto.")
            if _s(structured_visual_spec.get("scene_id")) != sid:
                raise VisualInterpretError("structured_visual_spec.scene_id diverge da cena.")
            if structured_visual_spec.get("spec_status") != "APPROVED_FOR_PHASE_C":
                raise VisualInterpretError("structured_visual_spec não está aprovado para FASE C.")
            approval_ref = structured_visual_spec.get("spec_approval_ref")
            if not isinstance(approval_ref, str) or not approval_ref.strip():
                raise VisualInterpretError("structured_visual_spec exige spec_approval_ref.")
        structured_visual_spec_status = (
            "PRESERVED_NOT_EXECUTED" if structured_visual_spec is not None else "NOT_PROVIDED"
        )

'''
VISUAL_SCENE_ANCHOR = '            "animation_intents": animations_by_scene.get(sid, []),\n'
VISUAL_SCENE_INSERT = '''            "structured_visual_spec": structured_visual_spec,
            "structured_visual_spec_status": structured_visual_spec_status,
'''

COMPOSITION_ANCHOR = '        # Copy approved, interpreted decisions exactly; do not synthesize layout or motion.\n'
COMPOSITION_INSERT = '''        structured_visual_spec = scene.get("structured_visual_spec")
        structured_visual_spec_status = scene.get("structured_visual_spec_status", "NOT_PROVIDED")
        if structured_visual_spec is not None:
            if not isinstance(structured_visual_spec, dict):
                raise CompositionError(f"Cena {scene_id}: structured_visual_spec precisa ser objeto.")
            if structured_visual_spec.get("scene_id") != scene_id:
                raise CompositionError(f"Cena {scene_id}: structured_visual_spec.scene_id diverge da cena.")
            if structured_visual_spec.get("spec_status") != "APPROVED_FOR_PHASE_C":
                raise CompositionError(f"Cena {scene_id}: structured_visual_spec não está aprovado.")
            approval_ref = structured_visual_spec.get("spec_approval_ref")
            if not isinstance(approval_ref, str) or not approval_ref.strip():
                raise CompositionError(f"Cena {scene_id}: structured_visual_spec exige spec_approval_ref.")
            if structured_visual_spec_status != "PRESERVED_NOT_EXECUTED":
                raise CompositionError(f"Cena {scene_id}: status de structured_visual_spec inválido.")

'''
COMPOSITION_SCENE_ANCHOR = '            "animation_intents": animation_intents,\n'
COMPOSITION_SCENE_INSERT = '''            "structured_visual_spec": structured_visual_spec,
            "structured_visual_spec_status": structured_visual_spec_status,
'''

VISUAL_TEST_ANCHOR = '    def test_phase_b_motion_type_is_preserved_separately_from_custom_fallback(self):\n'
VISUAL_TEST_INSERT = '''    def test_structured_visual_spec_is_preserved_as_unexecuted_source(self):
        timeline = json.loads(self.timeline.read_text())
        spec = {
            "scene_id": "SC001",
            "spec_status": "APPROVED_FOR_PHASE_C",
            "spec_approval_ref": "APR001",
            "layers": [{"layer_id": "L1", "asset_id": "AS1", "z_index": 0}],
            "camera": {"projection": "2D_ORTHOGRAPHIC", "keyframes": [{"time_seconds": 0}]},
        }
        timeline["scenes"][0]["source_fields"]["structured_visual_spec"] = spec
        self.timeline.write_text(json.dumps(timeline), encoding="utf-8")
        out = self.root / "out_structured_visual_spec"
        interpret_timeline(self.timeline, out)
        data = json.loads((out / "visual_execution_plan.json").read_text())
        scene = data["scenes"][0]
        self.assertEqual(scene["structured_visual_spec"], spec)
        self.assertEqual(scene["structured_visual_spec_status"], "PRESERVED_NOT_EXECUTED")
        self.assertFalse(data["render_ready"])

    def test_rejects_unapproved_or_malformed_structured_visual_spec(self):
        timeline = json.loads(self.timeline.read_text())
        timeline["scenes"][0]["source_fields"]["structured_visual_spec"] = "not-an-object"
        self.timeline.write_text(json.dumps(timeline), encoding="utf-8")
        with self.assertRaises(VisualInterpretError):
            interpret_timeline(self.timeline, self.root / "out_invalid_structured_visual_spec")

'''
COMPOSITION_TEST_ANCHOR = '    def test_manifest_preserves_phase_b_motion_intent(self):\n'
COMPOSITION_TEST_INSERT = '''    def test_manifest_preserves_structured_visual_spec_without_executing_it(self):
        visual = json.loads(self.visual.read_text())
        spec = {
            "scene_id": "SC001",
            "spec_status": "APPROVED_FOR_PHASE_C",
            "spec_approval_ref": "APR001",
            "layers": [{"layer_id": "L1", "asset_id": "AS1", "z_index": 0}],
            "camera": {"projection": "2D_ORTHOGRAPHIC", "keyframes": [{"time_seconds": 0}]},
        }
        visual["scenes"][0]["structured_visual_spec"] = spec
        visual["scenes"][0]["structured_visual_spec_status"] = "PRESERVED_NOT_EXECUTED"
        self.visual.write_text(json.dumps(visual), encoding="utf-8")
        build_composition(self.visual, self.adapter, self.out)
        data = json.loads((self.out / "composition_manifest.json").read_text())
        self.assertEqual(data["scenes"][0]["structured_visual_spec"], spec)
        self.assertEqual(data["scenes"][0]["structured_visual_spec_status"], "PRESERVED_NOT_EXECUTED")

    def test_composition_rejects_invalid_structured_visual_spec(self):
        visual = json.loads(self.visual.read_text())
        visual["scenes"][0]["structured_visual_spec"] = "not-an-object"
        self.visual.write_text(json.dumps(visual), encoding="utf-8")
        with self.assertRaises(CompositionError):
            build_composition(self.visual, self.adapter, self.out)

'''

V14_MARKERS = {
    "visual_runtime": (
        "structured_visual_spec = _structured_value(merged.get",
        '"structured_visual_spec": structured_visual_spec',
        '"structured_visual_spec_status": structured_visual_spec_status',
    ),
    "visual_tests": (
        "test_structured_visual_spec_is_preserved_as_unexecuted_source",
        "test_rejects_unapproved_or_malformed_structured_visual_spec",
    ),
    "composition_runtime": (
        'structured_visual_spec = scene.get("structured_visual_spec")',
        '"structured_visual_spec": structured_visual_spec',
        '"structured_visual_spec_status": structured_visual_spec_status',
    ),
    "composition_tests": (
        "test_manifest_preserves_structured_visual_spec_without_executing_it",
        "test_composition_rejects_invalid_structured_visual_spec",
    ),
}


def atomic_write(path: Path, content: str) -> None:
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", newline="", dir=path.parent, delete=False
    ) as stream:
        stream.write(content)
        temporary = Path(stream.name)
    os.replace(temporary, path)


def apply_anchors(text: str, anchors: list[tuple[str, str, str]]) -> str:
    updated = text
    for anchor, insertion, label in anchors:
        if anchor not in updated:
            raise SystemExit(f"Expected v1.3 insertion point missing ({label}); refusing to guess.")
        updated = updated.replace(anchor, insertion + anchor, 1)
    return updated


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Preserve approved Phase B structured visual specs through the v1.3 FASE C bridge."
    )
    parser.add_argument("--root", required=True, help="Production System root containing CORE/ and TESTS/")
    parser.add_argument("--apply", action="store_true", help="Write changes; default is read-only audit.")
    args = parser.parse_args()

    root = Path(args.root).expanduser().resolve()
    targets = {
        "visual_runtime": root / "CORE" / "visual_interpreter.py",
        "visual_tests": root / "TESTS" / "test_visual_interpreter.py",
        "composition_runtime": root / "CORE" / "composition_engine.py",
        "composition_tests": root / "TESTS" / "test_composition_engine.py",
    }
    missing = [str(path) for path in targets.values() if not path.is_file()]
    if missing:
        raise SystemExit("Required FASE C files not found:\n" + "\n".join(missing))

    original = {name: path.read_text(encoding="utf-8") for name, path in targets.items()}
    required_v13 = {
        "visual_runtime": V13_VISUAL_REQUIRED,
        "visual_tests": V13_VISUAL_TEST_REQUIRED,
        "composition_runtime": V13_COMPOSITION_REQUIRED,
        "composition_tests": V13_COMPOSITION_TEST_REQUIRED,
    }
    for name, markers in required_v13.items():
        if not all(marker in original[name] for marker in markers):
            raise SystemExit(f"{name}: v1.3 Visual Intent Bridge markers missing; refusing incompatible source.")

    states = {
        name: [marker in original[name] for marker in markers]
        for name, markers in V14_MARKERS.items()
    }
    if all(all(flags) for flags in states.values()):
        print("Structured Visual Specs Bridge v1.4.0: already patched")
        return
    if any(any(flags) for flags in states.values()):
        raise SystemExit("Structured Visual Specs Bridge v1.4.0: partial patch detected; refusing to guess.")

    updated = dict(original)
    updated["visual_runtime"] = apply_anchors(original["visual_runtime"], [
        (VISUAL_ANCHOR, VISUAL_INSERT, "visual interpreter scene payload"),
        (VISUAL_SCENE_ANCHOR, VISUAL_SCENE_INSERT, "visual execution plan passthrough"),
    ])
    updated["visual_tests"] = apply_anchors(original["visual_tests"], [
        (VISUAL_TEST_ANCHOR, VISUAL_TEST_INSERT, "visual interpreter regression tests"),
    ])
    updated["composition_runtime"] = apply_anchors(original["composition_runtime"], [
        (COMPOSITION_ANCHOR, COMPOSITION_INSERT, "composition scene validation"),
        (COMPOSITION_SCENE_ANCHOR, COMPOSITION_SCENE_INSERT, "composition manifest passthrough"),
    ])
    updated["composition_tests"] = apply_anchors(original["composition_tests"], [
        (COMPOSITION_TEST_ANCHOR, COMPOSITION_TEST_INSERT, "composition engine regression tests"),
    ])

    if not args.apply:
        print("AUDIT_ONLY: Structured Visual Specs Bridge v1.4.0 is applicable. Re-run with --apply.")
        return

    for name, path in targets.items():
        backup = path.with_name(path.name + ".pre_structured_visual_specs_bridge.bak")
        if not backup.exists():
            shutil.copy2(path, backup)
    for name, path in targets.items():
        atomic_write(path, updated[name])
        print(f"patched: {path}")
    print("Run: python -m unittest discover -s TESTS -v")


if __name__ == "__main__":
    main()
