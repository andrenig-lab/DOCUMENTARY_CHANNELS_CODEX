from __future__ import annotations

import argparse
import os
import shutil
import tempfile
from pathlib import Path

HELPER_ANCHOR = "def _normal_model(raw: str, modules: list[str]) -> tuple[str, list[str], list[str]]:\n"
HELPER_INSERT = '''def _structured_value(value: Any) -> Any:
    """Parse JSON-encoded objects/lists without converting descriptive prose into commands."""
    if not isinstance(value, str):
        return value
    raw = value.strip()
    if not raw:
        return value
    if raw.startswith(("{", "[")):
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            return value
        if isinstance(parsed, (dict, list)):
            return parsed
    return value


'''

ANIMATION_ANCHOR = '    seen_ids: set[str] = set()\n'
ANIMATION_INSERT = '''    # Timeline Builder preserves animation_plan rows, but v0.1.0 does not
    # connect them to scenes. Keep the full source record and create a
    # scene-indexed semantic view. This is NOT an executable animation plan.
    animation_rows = timeline.get("animation_plan", [])
    if not isinstance(animation_rows, list):
        raise VisualInterpretError("animation_plan precisa ser uma lista.")
    scene_ids_in_timeline = {
        _s(item.get("scene_id")) for item in scenes if isinstance(item, dict)
    }
    animation_entries: list[dict[str, Any]] = []
    animations_by_scene: dict[str, list[dict[str, Any]]] = {}
    unassigned_animation_entries: list[dict[str, Any]] = []
    for index, row in enumerate(animation_rows, start=1):
        if not isinstance(row, dict):
            raise VisualInterpretError(f"animation_plan[{index}] precisa ser objeto.")
        scene_id = _s(row.get("scene_id"))
        if scene_id and scene_id not in scene_ids_in_timeline:
            raise VisualInterpretError(
                f"animation_plan[{index}] referencia cena desconhecida: {scene_id}."
            )
        source_fields = row.get("source_fields") if isinstance(row.get("source_fields"), dict) else {}
        animation_intent = {}
        for key in (
            "action", "static_elements", "camera", "parallax",
            "continuity_constraints", "prompt", "notes",
        ):
            value = _structured_value(source_fields.get(key))
            if value is not None and value != "":
                animation_intent[key] = value
        entry = {
            "scene_id": scene_id or None,
            "asset_id": _s(row.get("asset_id")) or None,
            "clip_duration_seconds": row.get("clip_duration_seconds"),
            "approval_status": _s(row.get("approval_status")) or None,
            "animation_status": _s(row.get("animation_status")) or None,
            "animation_intent": animation_intent,
            "source_fields": source_fields,
            "interpretation_status": "PRESERVED_NOT_EXECUTED",
        }
        animation_entries.append(entry)
        if scene_id:
            animations_by_scene.setdefault(scene_id, []).append(entry)
        else:
            unassigned_animation_entries.append(entry)

    if unassigned_animation_entries:
        warnings.append({
            "code": "ANIMATION_PLAN_ENTRY_WITHOUT_SCENE",
            "message": "Entradas de animation_plan sem scene_id foram preservadas, mas não associadas a uma cena.",
            "count": len(unassigned_animation_entries),
        })

'''
RUNTIME_ANCHOR = '        plans.append({\n            "scene_id": sid,\n'
RUNTIME_INSERT = '''        # Editorial/visual intent is retained as semantic data. JSON arrays
        # and objects are parsed, while prose remains prose. None of these
        # fields becomes an executable camera, layer or animation command.
        visual_intent = {}
        for key in (
            "narrative_function", "visual_function", "visual_claim",
            "evidence_required", "visual_method", "visual_hierarchy", "camera_plan",
            "hero_elements", "supporting_elements", "background_surface",
            "layer_plan", "motion_rationale",
        ):
            value = _structured_value(merged.get(key))
            if value is not None and value != "":
                visual_intent[key] = value

        plans.append({
            "scene_id": sid,
            "visual_intent": visual_intent,
            "animation_intents": animations_by_scene.get(sid, []),
'''
REPORT_ANCHOR = '        "scenes": plans,\n'
REPORT_INSERT = '''        "scenes": plans,
        "animation_plan": {
            "entry_count": len(animation_entries),
            "entries": animation_entries,
            "unassigned_entries": unassigned_animation_entries,
            "interpretation_status": "PRESERVED_NOT_EXECUTED",
        },
'''
TEST_ANCHOR = '    def test_legacy_flat_vector_alias_is_normalized(self):\n'
TEST_INSERT = '''    def test_visual_intent_preserves_phase_b_semantics_without_inventing_commands(self):
        timeline = json.loads(self.timeline.read_text())
        source = timeline["scenes"][0]["source_fields"]
        source.update({
            "narrative_function": "EXPLAIN",
            "visual_function": "EXPLAIN_CAUSAL_RELATIONSHIP",
            "visual_claim": "The network depends on regional infrastructure",
            "evidence_required": '["SOURCE_01", "MAP_02"]',
            "visual_method": "CARTOGRAPHIC_OVERLAY",
            "visual_hierarchy": '{"primary":"network","secondary":"power_grid"}',
            "hero_elements": '["data_center"]',
            "supporting_elements": '["power_substation"]',
            "background_surface": "ARCHIVAL_MAP",
            "layer_plan": '[{"id":"map","z":0},{"id":"network","z":1}]',
            "motion_rationale": "Reveal the dependency progressively",
        })
        self.timeline.write_text(json.dumps(timeline), encoding="utf-8")
        out = self.root / "out_visual_intent"
        interpret_timeline(self.timeline, out)
        data = json.loads((out / "visual_execution_plan.json").read_text())
        scene = data["scenes"][0]
        intent = scene["visual_intent"]
        self.assertEqual(intent["narrative_function"], "EXPLAIN")
        self.assertEqual(intent["evidence_required"], ["SOURCE_01", "MAP_02"])
        self.assertEqual(intent["visual_hierarchy"]["primary"], "network")
        self.assertEqual(intent["layer_plan"][1]["id"], "network")
        self.assertEqual(intent["motion_rationale"], "Reveal the dependency progressively")
        self.assertEqual(scene["motion"]["family"], "HOLD")
        self.assertEqual(scene["camera"]["family"], "STATIC")
        self.assertFalse(data["render_ready"])

    def test_animation_plan_is_attached_to_scene_as_unexecuted_intent(self):
        timeline = json.loads(self.timeline.read_text())
        timeline["animation_plan"] = [{
            "scene_id": "SC001",
            "asset_id": "AST001",
            "clip_duration_seconds": 4.0,
            "approval_status": "approved",
            "animation_status": "PENDING_REVIEW",
            "source_fields": {
                "action": "Reveal the network lines progressively",
                "static_elements": '["title","document_frame"]',
                "camera": "STATIC",
                "parallax": "LOW",
                "continuity_constraints": '["Do not move labels","Keep borders fixed"]',
                "prompt": "Animate only the network lines",
                "provider_specific_extension": "preserve this too",
            },
        }]
        self.timeline.write_text(json.dumps(timeline), encoding="utf-8")
        out = self.root / "out_animation_intent"
        interpret_timeline(self.timeline, out)
        data = json.loads((out / "visual_execution_plan.json").read_text())
        scene = data["scenes"][0]
        self.assertEqual(len(scene["animation_intents"]), 1)
        intent = scene["animation_intents"][0]
        self.assertEqual(intent["animation_intent"]["static_elements"], ["title", "document_frame"])
        self.assertEqual(intent["animation_intent"]["continuity_constraints"][0], "Do not move labels")
        self.assertEqual(intent["source_fields"]["provider_specific_extension"], "preserve this too")
        self.assertEqual(intent["interpretation_status"], "PRESERVED_NOT_EXECUTED")
        self.assertEqual(data["animation_plan"]["entry_count"], 1)
        self.assertEqual(data["animation_plan"]["interpretation_status"], "PRESERVED_NOT_EXECUTED")
        self.assertFalse(data["render_ready"])

    def test_animation_plan_without_scene_is_preserved_and_warned(self):
        timeline = json.loads(self.timeline.read_text())
        timeline["animation_plan"] = [{
            "scene_id": None, "asset_id": "AST001",
            "clip_duration_seconds": None, "approval_status": None,
            "animation_status": None, "source_fields": {"action": "Keep as unassigned"},
        }]
        self.timeline.write_text(json.dumps(timeline), encoding="utf-8")
        out = self.root / "out_unassigned_animation"
        interpret_timeline(self.timeline, out)
        data = json.loads((out / "visual_execution_plan.json").read_text())
        self.assertEqual(len(data["animation_plan"]["unassigned_entries"]), 1)
        self.assertIn(
            "ANIMATION_PLAN_ENTRY_WITHOUT_SCENE",
            [item["code"] for item in data["warnings"]],
        )

'''
PATCH_MARKERS = (
    "_structured_value(value: Any)",
    "ANIMATION_PLAN_ENTRY_WITHOUT_SCENE",
    '"visual_intent": visual_intent',
    '"animation_intents": animations_by_scene.get(sid, [])',
    '"animation_plan": {',
)
TEST_MARKERS = (
    "test_visual_intent_preserves_phase_b_semantics_without_inventing_commands",
    "test_animation_plan_is_attached_to_scene_as_unexecuted_intent",
    "test_animation_plan_without_scene_is_preserved_and_warned",
)


def atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", newline="", dir=path.parent, delete=False
    ) as stream:
        stream.write(content)
        temporary = Path(stream.name)
    os.replace(temporary, path)


def patch_text(text: str, anchors: list[tuple[str, str, str, bool]], markers: tuple[str, ...], label: str) -> str:
    present = [marker in text for marker in markers]
    if all(present):
        print(f"{label}: already patched")
        return text
    if any(present):
        raise SystemExit(f"{label}: partial patch detected; refusing to guess or overwrite.")
    updated = text
    for anchor, insertion, description, replace_anchor in anchors:
        if anchor not in updated:
            raise SystemExit(f"{label}: expected insertion point missing ({description}); file unchanged.")
        replacement = insertion if replace_anchor else insertion + anchor
        updated = updated.replace(anchor, replacement, 1)
    return updated


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Safely add semantic visual and unexecuted animation intent to FASE C Visual Interpreter."
    )
    parser.add_argument("--root", required=True, help="Production System root containing CORE/ and TESTS/")
    parser.add_argument("--apply", action="store_true", help="Apply changes; without this flag the patcher only audits.")
    parser.add_argument("--no-backup", action="store_true", help="Do not create .pre_visual_intent_bridge.bak copies.")
    args = parser.parse_args()

    root = Path(args.root).expanduser().resolve()
    runtime = root / "CORE" / "visual_interpreter.py"
    tests = root / "TESTS" / "test_visual_interpreter.py"
    if not runtime.is_file() or not tests.is_file():
        raise SystemExit("Expected CORE/visual_interpreter.py and TESTS/test_visual_interpreter.py under --root")

    runtime_text = runtime.read_text(encoding="utf-8")
    test_text = tests.read_text(encoding="utf-8")

    runtime_updated = patch_text(
        runtime_text,
        [
            (HELPER_ANCHOR, HELPER_INSERT, "structured-value helper", False),
            (ANIMATION_ANCHOR, ANIMATION_INSERT, "animation-plan scene index", False),
            (RUNTIME_ANCHOR, RUNTIME_INSERT, "scene semantic-intent output", True),
            (REPORT_ANCHOR, REPORT_INSERT, "report-level animation-plan preservation", True),
        ],
        PATCH_MARKERS,
        "runtime",
    )
    test_updated = patch_text(
        test_text,
        [(TEST_ANCHOR, TEST_INSERT, "visual intent regression tests", False)],
        TEST_MARKERS,
        "tests",
    )

    if runtime_updated == runtime_text and test_updated == test_text:
        print("No changes required.")
        return
    if not args.apply:
        print("AUDIT_ONLY: patch is applicable. Re-run with --apply to write files.")
        return

    for target, updated in ((runtime, runtime_updated), (tests, test_updated)):
        backup = target.with_name(target.name + ".pre_visual_intent_bridge.bak")
        if not args.no_backup and not backup.exists():
            shutil.copy2(target, backup)
        atomic_write(target, updated)
        print(f"patched: {target}")
    print("Run: python -m unittest discover -s TESTS -v")


if __name__ == "__main__":
    main()
