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
            "layer_plan", "motion_rationale", "visual_description", "notes",
        ):
            value = _structured_value(merged.get(key))
            if value is not None and value != "":
                visual_intent[key] = value
        for target_key, source_key in (
            ("transition_intent", "transition"),
            ("onscreen_text", "onscreen_text"),
            ("continuity_refs", "continuity_refs"),
            ("research_status", "research_status"),
        ):
            value = _structured_value(merged.get(source_key))
            if value is not None and value != "":
                visual_intent[target_key] = value

        # Preserve the Phase B requested-motion vocabulary exactly. The
        # interpreter's legacy family normalization may report CUSTOM for
        # values it does not execute; this field prevents loss of intent.
        motion_intent_type = _s(merged.get("motion_type")) or None

        plans.append({
            "scene_id": sid,
            "motion_intent_type": motion_intent_type,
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

COMPOSITION_VALIDATION_ANCHOR = '        # Copy approved, interpreted decisions exactly; do not synthesize layout or motion.\n'
COMPOSITION_VALIDATION_INSERT = '''        visual_intent = scene.get("visual_intent", {})
        if not isinstance(visual_intent, dict):
            raise CompositionError(f"Cena {scene_id}: visual_intent precisa ser objeto.")
        animation_intents = scene.get("animation_intents", [])
        if not isinstance(animation_intents, list) or any(not isinstance(x, dict) for x in animation_intents):
            raise CompositionError(f"Cena {scene_id}: animation_intents precisa ser lista de objetos.")
        motion = scene.get("motion", {})
        if not isinstance(motion, dict):
            raise CompositionError(f"Cena {scene_id}: motion precisa ser objeto.")
        motion_payload = dict(motion)
        motion_intent_type = scene.get("motion_intent_type")
        if motion_intent_type is not None:
            if not isinstance(motion_intent_type, str) or not motion_intent_type.strip():
                raise CompositionError(f"Cena {scene_id}: motion_intent_type precisa ser texto não vazio.")
            motion_payload["intent_type"] = motion_intent_type

'''
COMPOSITION_SCENE_ANCHOR = '            "visual_claim": scene.get("visual_claim", ""),\n'
COMPOSITION_MOTION_ANCHOR = '            "motion": motion,\n'
COMPOSITION_MOTION_INSERT = '            "motion": motion_payload,\n'
COMPOSITION_SCENE_INSERT = '''            "visual_claim": scene.get("visual_claim", ""),
            "visual_intent": visual_intent,
            "animation_intents": animation_intents,
'''
COMPOSITION_PLAN_VALIDATION_ANCHOR = '    manifest = {\n'
COMPOSITION_PLAN_VALIDATION_INSERT = '''    animation_plan = visual.get("animation_plan", {
        "entry_count": 0,
        "entries": [],
        "unassigned_entries": [],
        "interpretation_status": "NOT_PROVIDED",
    })
    if not isinstance(animation_plan, dict):
        raise CompositionError("animation_plan precisa ser objeto.")
    animation_entries = animation_plan.get("entries", [])
    if not isinstance(animation_entries, list) or any(not isinstance(x, dict) for x in animation_entries):
        raise CompositionError("animation_plan.entries precisa ser lista de objetos.")
    if "unassigned_entries" in animation_plan and (
        not isinstance(animation_plan["unassigned_entries"], list)
        or any(not isinstance(x, dict) for x in animation_plan["unassigned_entries"])
    ):
        raise CompositionError("animation_plan.unassigned_entries precisa ser lista de objetos.")

'''
COMPOSITION_MANIFEST_ANCHOR = '        "scenes": composition_scenes,\n'
COMPOSITION_MANIFEST_INSERT = '''        "scenes": composition_scenes,
        "animation_plan": animation_plan,
'''

VISUAL_TEST_ANCHOR = '    def test_legacy_flat_vector_alias_is_normalized(self):\n'
VISUAL_TEST_INSERT = '''    def test_visual_intent_preserves_phase_b_semantics_without_inventing_commands(self):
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
            "transition": "MATCH_CUT",
            "onscreen_text": "Regional network",
            "continuity_refs": '["SC000"]',
            "research_status": "VERIFIED",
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
        self.assertEqual(intent["transition_intent"], "MATCH_CUT")
        self.assertEqual(intent["onscreen_text"], "Regional network")
        self.assertEqual(intent["continuity_refs"], ["SC000"])
        self.assertEqual(intent["research_status"], "VERIFIED")
        self.assertEqual(scene["motion"]["family"], "HOLD")
        self.assertEqual(scene["camera"]["family"], "STATIC")
        self.assertFalse(data["render_ready"])

    def test_phase_b_motion_type_is_preserved_separately_from_custom_fallback(self):
        timeline = json.loads(self.timeline.read_text())
        timeline["scenes"][0]["source_fields"].pop("motion_family", None)
        timeline["scenes"][0]["source_fields"]["motion_type"] = "DOCUMENT_REVEAL"
        self.timeline.write_text(json.dumps(timeline), encoding="utf-8")
        out = self.root / "out_requested_motion"
        interpret_timeline(self.timeline, out)
        data = json.loads((out / "visual_execution_plan.json").read_text())
        scene = data["scenes"][0]
        self.assertEqual(scene["motion"]["family"], "CUSTOM")
        self.assertEqual(scene["motion_intent_type"], "DOCUMENT_REVEAL")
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
        self.assertEqual(scene["camera"]["family"], "STATIC")
        self.assertEqual(scene["motion"]["family"], "HOLD")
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
COMPOSITION_TEST_ANCHOR = '    def test_missing_capability_blocks_scene(self):\n'
COMPOSITION_TEST_INSERT = '''    def test_manifest_preserves_visual_and_animation_intents(self):
        visual = json.loads(self.visual.read_text())
        visual["animation_plan"] = {
            "entry_count": 1,
            "entries": [{"scene_id": "SC001", "interpretation_status": "PRESERVED_NOT_EXECUTED"}],
            "unassigned_entries": [],
            "interpretation_status": "PRESERVED_NOT_EXECUTED",
        }
        visual["scenes"][0]["visual_intent"] = {
            "visual_function": "EXPLAIN_CAUSAL_RELATIONSHIP",
            "evidence_required": ["SRC001"],
        }
        visual["scenes"][0]["animation_intents"] = [{
            "scene_id": "SC001",
            "animation_intent": {"action": "Reveal network lines"},
            "interpretation_status": "PRESERVED_NOT_EXECUTED",
        }]
        self.visual.write_text(json.dumps(visual), encoding="utf-8")
        build_composition(self.visual, self.adapter, self.out)
        data = json.loads((self.out / "composition_manifest.json").read_text())
        scene = data["scenes"][0]
        self.assertEqual(scene["visual_intent"]["visual_function"], "EXPLAIN_CAUSAL_RELATIONSHIP")
        self.assertEqual(scene["animation_intents"][0]["animation_intent"]["action"], "Reveal network lines")
        self.assertEqual(data["animation_plan"]["entry_count"], 1)
        self.assertEqual(data["animation_plan"]["interpretation_status"], "PRESERVED_NOT_EXECUTED")

    def test_manifest_preserves_phase_b_motion_intent(self):
        visual = json.loads(self.visual.read_text())
        visual["scenes"][0]["motion_intent_type"] = "DOCUMENT_REVEAL"
        self.visual.write_text(json.dumps(visual), encoding="utf-8")
        build_composition(self.visual, self.adapter, self.out)
        data = json.loads((self.out / "composition_manifest.json").read_text())
        self.assertEqual(data["scenes"][0]["motion"]["intent_type"], "DOCUMENT_REVEAL")

    def test_invalid_animation_intents_block_composition(self):
        visual = json.loads(self.visual.read_text())
        visual["scenes"][0]["animation_intents"] = "not-a-list"
        self.visual.write_text(json.dumps(visual), encoding="utf-8")
        with self.assertRaises(CompositionError):
            build_composition(self.visual, self.adapter, self.out)

'''
PATCH_MARKERS = (
    "_structured_value(value: Any)",
    "ANIMATION_PLAN_ENTRY_WITHOUT_SCENE",
    '"motion_intent_type": motion_intent_type',
    '"visual_intent": visual_intent',
    '"animation_intents": animations_by_scene.get(sid, [])',
    '"animation_plan": {',
)
VISUAL_TEST_MARKERS = (
    "test_visual_intent_preserves_phase_b_semantics_without_inventing_commands",
    "test_phase_b_motion_type_is_preserved_separately_from_custom_fallback",
    "test_animation_plan_is_attached_to_scene_as_unexecuted_intent",
    "test_animation_plan_without_scene_is_preserved_and_warned",
)
COMPOSITION_MARKERS = (
    "visual_intent = scene.get",
    '"animation_intents": animation_intents',
    "motion_payload = dict(motion)",
    '"motion": motion_payload',
    "animation_plan = visual.get",
    '"animation_plan": animation_plan',
)
COMPOSITION_TEST_MARKERS = (
    "test_manifest_preserves_visual_and_animation_intents",
    "test_manifest_preserves_phase_b_motion_intent",
    "test_invalid_animation_intents_block_composition",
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
        description="Safely preserve Phase B semantic visual/animation intent through FASE C composition."
    )
    parser.add_argument("--root", required=True, help="Production System root containing CORE/ and TESTS/")
    parser.add_argument("--apply", action="store_true", help="Apply changes; without this flag the patcher only audits.")
    parser.add_argument("--no-backup", action="store_true", help="Do not create .pre_visual_intent_bridge.bak copies.")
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
    updated = dict(original)
    updated["visual_runtime"] = patch_text(
        original["visual_runtime"],
        [
            (HELPER_ANCHOR, HELPER_INSERT, "structured-value helper", False),
            (ANIMATION_ANCHOR, ANIMATION_INSERT, "animation-plan scene index", False),
            (RUNTIME_ANCHOR, RUNTIME_INSERT, "scene semantic-intent output", True),
            (REPORT_ANCHOR, REPORT_INSERT, "report-level animation-plan preservation", True),
        ],
        PATCH_MARKERS,
        "visual runtime",
    )
    updated["visual_tests"] = patch_text(
        original["visual_tests"],
        [(VISUAL_TEST_ANCHOR, VISUAL_TEST_INSERT, "visual intent regression tests", False)],
        VISUAL_TEST_MARKERS,
        "visual tests",
    )
    updated["composition_runtime"] = patch_text(
        original["composition_runtime"],
        [
            (COMPOSITION_VALIDATION_ANCHOR, COMPOSITION_VALIDATION_INSERT, "scene intent validation", False),
            (COMPOSITION_SCENE_ANCHOR, COMPOSITION_SCENE_INSERT, "scene intent passthrough", True),
            (COMPOSITION_MOTION_ANCHOR, COMPOSITION_MOTION_INSERT, "requested motion intent passthrough", True),
            (COMPOSITION_PLAN_VALIDATION_ANCHOR, COMPOSITION_PLAN_VALIDATION_INSERT, "report animation plan validation", False),
            (COMPOSITION_MANIFEST_ANCHOR, COMPOSITION_MANIFEST_INSERT, "manifest animation plan passthrough", True),
        ],
        COMPOSITION_MARKERS,
        "composition runtime",
    )
    updated["composition_tests"] = patch_text(
        original["composition_tests"],
        [(COMPOSITION_TEST_ANCHOR, COMPOSITION_TEST_INSERT, "composition passthrough regression tests", False)],
        COMPOSITION_TEST_MARKERS,
        "composition tests",
    )

    changed = [name for name in targets if updated[name] != original[name]]
    if not changed:
        print("No changes required.")
        return
    if not args.apply:
        print("AUDIT_ONLY: patch is applicable. Re-run with --apply to write files.")
        return

    for name in changed:
        target = targets[name]
        backup = target.with_name(target.name + ".pre_visual_intent_bridge.bak")
        if not args.no_backup and not backup.exists():
            shutil.copy2(target, backup)
    for name in changed:
        atomic_write(targets[name], updated[name])
        print(f"patched: {targets[name]}")
    print("Run: python -m unittest discover -s TESTS -v")


if __name__ == "__main__":
    main()
