from __future__ import annotations

import argparse
from pathlib import Path

RUNTIME_ANCHOR = '        plans.append({\n            "scene_id": sid,\n'
RUNTIME_INSERT = '''        # Preserve editorial intent as first-class data. It is not an
        # executable camera/animation instruction unless an explicit visual
        # specification provides those commands.
        visual_intent = {
            "visual_function": _json_value(merged.get("visual_function")),
            "visual_claim": _json_value(merged.get("visual_claim")),
            "evidence_required": _json_value(merged.get("evidence_required")),
            "visual_method": _json_value(merged.get("visual_method")),
            "visual_hierarchy": _json_value(merged.get("visual_hierarchy")),
            "hero_elements": _json_value(merged.get("hero_elements")),
            "supporting_elements": _json_value(merged.get("supporting_elements")),
            "background_surface": _json_value(merged.get("background_surface")),
            "layer_plan": _json_value(merged.get("layer_plan")),
            "motion_rationale": _json_value(merged.get("motion_rationale")),
        }
        visual_intent = {
            key: value for key, value in visual_intent.items()
            if value not in (None, "")
        }

        plans.append({
            "scene_id": sid,
            "visual_intent": visual_intent,
'''

TEST_ANCHOR = '    def test_legacy_flat_vector_alias_is_normalized(self):\n'
TEST_INSERT = '''    def test_visual_planning_semantic_fields_are_first_class_and_not_guessed_as_commands(self):
        timeline = json.loads(self.timeline.read_text())
        source = timeline["scenes"][0]["source_fields"]
        source.update({
            "visual_function": "EXPLAIN_CAUSAL_RELATIONSHIP",
            "visual_claim": "The network depends on regional infrastructure",
            "evidence_required": ["SOURCE_01", "MAP_02"],
            "visual_method": "CARTOGRAPHIC_OVERLAY",
            "visual_hierarchy": {"primary": "network", "secondary": "power_grid"},
            "hero_elements": ["data_center"],
            "supporting_elements": ["power_substation"],
            "background_surface": "ARCHIVAL_MAP",
            "layer_plan": [{"id": "map", "z": 0}, {"id": "network", "z": 1}],
            "motion_rationale": "Reveal the dependency progressively",
        })
        self.timeline.write_text(json.dumps(timeline), encoding="utf-8")
        out = self.root / "out_semantic"
        interpret_timeline(self.timeline, out)
        data = json.loads((out / "visual_execution_plan.json").read_text())
        scene = data["scenes"][0]
        self.assertEqual(scene["visual_intent"]["visual_function"], "EXPLAIN_CAUSAL_RELATIONSHIP")
        self.assertEqual(scene["visual_intent"]["evidence_required"], ["SOURCE_01", "MAP_02"])
        self.assertEqual(scene["visual_intent"]["visual_hierarchy"]["primary"], "network")
        self.assertEqual(scene["visual_intent"]["motion_rationale"], "Reveal the dependency progressively")
        self.assertEqual(scene["motion"]["family"], "HOLD")
        self.assertEqual(scene["camera"]["family"], "STATIC")

'''

def apply(path: Path, anchor: str, insertion: str, label: str) -> None:
    text = path.read_text(encoding="utf-8")
    if '"visual_intent": visual_intent' in text or "test_visual_planning_semantic_fields_are_first_class" in text:
        if label == "runtime" and '"visual_intent": visual_intent' in text:
            print("runtime: already patched")
            return
        if label == "test" and "test_visual_planning_semantic_fields_are_first_class" in text:
            print("test: already patched")
            return
    if anchor not in text:
        raise SystemExit(f"{label}: expected insertion point not found; file left unchanged")
    path.write_text(text.replace(anchor, insertion + anchor, 1), encoding="utf-8")
    print(f"{label}: patched")

def main() -> None:
    parser = argparse.ArgumentParser(description="Apply the Visual Planning v2 semantic-intent bridge to FASE C.")
    parser.add_argument("--root", required=True, help="PRODUCTION_SYSTEM root containing CORE/ and TESTS/")
    args = parser.parse_args()
    root = Path(args.root).expanduser().resolve()
    runtime = root / "CORE" / "visual_interpreter.py"
    tests = root / "TESTS" / "test_visual_interpreter.py"
    if not runtime.is_file() or not tests.is_file():
        raise SystemExit("Expected CORE/visual_interpreter.py and TESTS/test_visual_interpreter.py under --root")
    apply(runtime, RUNTIME_ANCHOR, RUNTIME_INSERT, "runtime")
    apply(tests, TEST_ANCHOR, TEST_INSERT, "test")
    print("Run: python -m unittest discover -s TESTS -v")

if __name__ == "__main__":
    main()
