"""Patch a v1.3-patched FASE C v0.1.0 source to consume normalized visual_specs.

The existing Visual Interpreter already reads visual_specs_dir. This patch adds
sidecar extensions (text overlays, source provenance and explicit extra
capabilities), fixes composition_id/spec-file-ID conflation, and wires the
Execution Core to a prepared scene-to-runtime-spec mapping.
"""
from __future__ import annotations

import argparse
import os
import shutil
import tempfile
from pathlib import Path


V13_REQUIRED = {
    "visual_runtime": (
        "_structured_value(value: Any)",
        '"motion_intent_type": motion_intent_type',
        '"visual_intent": visual_intent',
        '"animation_intents": animations_by_scene.get(sid, [])',
        '"animation_plan": {',
    ),
    "visual_tests": (
        "test_visual_intent_preserves_phase_b_semantics_without_inventing_commands",
        "test_phase_b_motion_type_is_preserved_separately_from_custom_fallback",
    ),
    "composition_runtime": (
        "visual_intent = scene.get",
        '"animation_intents": animation_intents',
        '"motion": motion_payload',
        '"animation_plan": animation_plan',
    ),
    "composition_tests": (
        "test_manifest_preserves_visual_and_animation_intents",
        "test_manifest_preserves_phase_b_motion_intent",
    ),
}

VISUAL_COMPOSITION_LINE = '        composition = _s(spec.get("composition_type") or spec.get("composition") or merged.get("composition") or merged.get("composition_id"))\n'
VISUAL_COMPOSITION_FIXED = '        composition = _s(spec.get("composition_type") or spec.get("composition") or merged.get("composition"))\n'
VISUAL_SPEC_ANCHOR = '        transition_spec = spec.get("transition") if isinstance(spec.get("transition"), dict) else {}\n'
VISUAL_SPEC_INSERT = '''        text_overlays = spec.get("text_overlays", [])
        if not isinstance(text_overlays, list) or any(not isinstance(item, dict) for item in text_overlays):
            raise VisualInterpretError(f"Cena {sid}: text_overlays precisa ser uma lista de objetos.")
        text_overlays_status = spec.get("text_overlays_status", "NOT_REQUIRED")
        if text_overlays_status not in {"SPECIFIED", "NOT_REQUIRED"}:
            raise VisualInterpretError(f"Cena {sid}: text_overlays_status bloqueado ou inválido.")
        if text_overlays_status == "SPECIFIED" and not text_overlays:
            raise VisualInterpretError(f"Cena {sid}: text_overlays_status SPECIFIED exige overlays.")
        if text_overlays_status == "NOT_REQUIRED" and text_overlays:
            raise VisualInterpretError(f"Cena {sid}: overlays presentes com status NOT_REQUIRED.")
        structured_visual_spec = spec.get("structured_visual_spec")
        if structured_visual_spec is not None:
            if not isinstance(structured_visual_spec, dict):
                raise VisualInterpretError(f"Cena {sid}: structured_visual_spec precisa ser objeto.")
            if _s(structured_visual_spec.get("scene_id")) != sid:
                raise VisualInterpretError(f"Cena {sid}: structured_visual_spec.scene_id diverge.")
            if structured_visual_spec.get("spec_status") != "APPROVED_FOR_PHASE_C":
                raise VisualInterpretError(f"Cena {sid}: structured_visual_spec não aprovado.")
            if not _s(structured_visual_spec.get("spec_approval_ref")):
                raise VisualInterpretError(f"Cena {sid}: spec_approval_ref ausente.")
        extra_required = spec.get("required_engine_capabilities", [])
        if not isinstance(extra_required, list) or any(not isinstance(item, str) or not item.strip() for item in extra_required):
            raise VisualInterpretError(f"Cena {sid}: required_engine_capabilities inválido.")
        spatial_mode = spec.get("spatial_mode")
        coordinate_space = spec.get("coordinate_space")
'''
VISUAL_CAP_ANCHOR = '        approval = _s(merged.get("approval_status")).lower()'
VISUAL_CAP_INSERT = '''        requirements = sorted(set(requirements) | set(extra_required))
        if text_overlays:
            requirements = sorted(set(requirements) | {"FEATURE:TEXT_OVERLAYS"})
'''
VISUAL_PLAN_ANCHOR = '            "layers": layers,\n'
VISUAL_PLAN_INSERT = '''            "text_overlays": text_overlays,
            "text_overlays_status": text_overlays_status,
            "structured_visual_spec": structured_visual_spec,
            "structured_visual_spec_status": "PRESERVED_NOT_EXECUTED" if structured_visual_spec is not None else "NOT_PROVIDED",
            "spatial_mode": spatial_mode,
            "coordinate_space": coordinate_space,
'''

COMPOSITION_VALIDATE_ANCHOR = '        # Copy approved, interpreted decisions exactly; do not synthesize layout or motion.\n'
COMPOSITION_VALIDATE_INSERT = '''        text_overlays = scene.get("text_overlays", [])
        if not isinstance(text_overlays, list) or any(not isinstance(item, dict) for item in text_overlays):
            raise CompositionError(f"Cena {scene_id}: text_overlays precisa ser uma lista de objetos.")
        text_overlays_status = scene.get("text_overlays_status", "NOT_REQUIRED")
        if text_overlays_status not in {"SPECIFIED", "NOT_REQUIRED"}:
            raise CompositionError(f"Cena {scene_id}: text_overlays_status inválido.")
        if text_overlays_status == "SPECIFIED" and not text_overlays:
            raise CompositionError(f"Cena {scene_id}: SPECIFIED exige text_overlays.")
        if text_overlays_status == "NOT_REQUIRED" and text_overlays:
            raise CompositionError(f"Cena {scene_id}: overlays presentes com status NOT_REQUIRED.")
        structured_visual_spec = scene.get("structured_visual_spec")
        structured_visual_spec_status = scene.get("structured_visual_spec_status", "NOT_PROVIDED")
        if structured_visual_spec is not None:
            if not isinstance(structured_visual_spec, dict):
                raise CompositionError(f"Cena {scene_id}: structured_visual_spec precisa ser objeto.")
            if structured_visual_spec.get("scene_id") != scene_id:
                raise CompositionError(f"Cena {scene_id}: structured_visual_spec.scene_id diverge.")
            if structured_visual_spec.get("spec_status") != "APPROVED_FOR_PHASE_C":
                raise CompositionError(f"Cena {scene_id}: structured_visual_spec não aprovado.")
            if not isinstance(structured_visual_spec.get("spec_approval_ref"), str) or not structured_visual_spec["spec_approval_ref"].strip():
                raise CompositionError(f"Cena {scene_id}: spec_approval_ref ausente.")
            if structured_visual_spec_status != "PRESERVED_NOT_EXECUTED":
                raise CompositionError(f"Cena {scene_id}: structured_visual_spec_status inválido.")
        spatial_mode = scene.get("spatial_mode")
        coordinate_space = scene.get("coordinate_space")
'''
COMPOSITION_PLAN_ANCHOR = '            "layers": scene.get("layers", []),\n'
COMPOSITION_PLAN_INSERT = '''            "text_overlays": text_overlays,
            "text_overlays_status": text_overlays_status,
            "structured_visual_spec": structured_visual_spec,
            "structured_visual_spec_status": structured_visual_spec_status,
            "spatial_mode": spatial_mode,
            "coordinate_space": coordinate_space,
'''

EXEC_HELPER_ANCHOR = 'def run_execution_core(\n'
EXEC_HELPER_INSERT = '''def _apply_visual_spec_mapping(
    timeline_path: str | Path,
    mapping_path: str | Path,
    visual_specs_dir: str | Path,
) -> dict[str, Any]:
    """Attach validated runtime spec filenames/families to the derived timeline."""
    timeline_file = Path(timeline_path).expanduser().resolve()
    mapping_file = Path(mapping_path).expanduser().resolve()
    specs_root = Path(visual_specs_dir).expanduser().resolve()
    if not specs_root.is_dir():
        raise ExecutionCoreError(f"visual_specs_dir não encontrado: {specs_root}")
    timeline = _read_json(timeline_file, "timeline.json")
    mapping = _read_json(mapping_file, "runtime_visual_spec_mapping.json")
    if mapping.get("schema_version") != "1.0.0" or mapping.get("status") != "RUNTIME_VISUAL_SPECS_PREPARED_NOT_EXECUTED":
        raise ExecutionCoreError("Runtime visual-spec mapping ausente, inválido ou não preparado.")
    if mapping.get("episode_id") != timeline.get("episode_id"):
        raise ExecutionCoreError("Runtime visual-spec mapping pertence a outro episode_id.")
    for provenance_key in ("channel_id", "source_handoff_id", "visual_model_id"):
        if not isinstance(mapping.get(provenance_key), str) or not mapping[provenance_key].strip():
            raise ExecutionCoreError(f"Runtime visual-spec mapping sem {provenance_key} autoritativo.")
    records = mapping.get("scenes")
    if not isinstance(records, list) or not records:
        raise ExecutionCoreError("Runtime visual-spec mapping não contém scenes.")
    if mapping.get("scene_count") != len(records):
        raise ExecutionCoreError("Runtime visual-spec mapping scene_count diverge da lista scenes.")
    by_id: dict[str, dict[str, Any]] = {}
    for record in records:
        if not isinstance(record, dict):
            raise ExecutionCoreError("Runtime visual-spec mapping contém registro inválido.")
        sid = str(record.get("scene_id") or "").strip()
        if not sid or sid in by_id:
            raise ExecutionCoreError(f"scene_id vazio ou duplicado no runtime mapping: {sid!r}")
        by_id[sid] = record
    scenes = timeline.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise ExecutionCoreError("Timeline sem cenas para associar aos runtime specs.")
    timeline_ids = {str(scene.get("scene_id") or "").strip() for scene in scenes if isinstance(scene, dict)}
    if timeline_ids != set(by_id):
        missing = sorted(timeline_ids - set(by_id))
        extra = sorted(set(by_id) - timeline_ids)
        raise ExecutionCoreError(f"Runtime spec scene mapping diverge da timeline; missing={missing}, extra={extra}")
    camera_families = {"STATIC", "PAN", "TILT", "ZOOM", "DOLLY", "ORBIT", "TRACK", "PARALLAX", "HANDHELD", "CUSTOM", "HOLD"}
    transition_families = {"CUT", "FADE", "DISSOLVE", "WIPE", "MATCH_CUT", "MORPH", "NONE", "CUSTOM"}
    for scene in scenes:
        sid = str(scene.get("scene_id")).strip()
        record = by_id[sid]
        if record.get("chapter_id") != scene.get("chapter_id"):
            raise ExecutionCoreError(f"Cena {sid}: chapter_id diverge entre mapping e timeline.")
        try:
            start_matches = abs(float(record.get("start_time_local")) - float(scene.get("local_start_seconds"))) <= 0.000001
            end_matches = abs(float(record.get("end_time_local")) - float(scene.get("local_end_seconds"))) <= 0.000001
        except (TypeError, ValueError):
            start_matches = end_matches = False
        if not start_matches or not end_matches:
            raise ExecutionCoreError(f"Cena {sid}: intervalo local diverge entre mapping e timeline.")
        filename = str(record.get("runtime_spec_file") or "").replace(chr(92), "/")
        candidate = Path(filename)
        if not filename or candidate.is_absolute() or any(part in {"", ".", ".."} for part in candidate.parts):
            raise ExecutionCoreError(f"Cena {sid}: runtime_spec_file inseguro.")
        spec_path = (specs_root / candidate).resolve()
        try:
            spec_path.relative_to(specs_root)
        except ValueError as exc:
            raise ExecutionCoreError(f"Cena {sid}: runtime spec fora de visual_specs_dir.") from exc
        if not spec_path.is_file():
            raise ExecutionCoreError(f"Cena {sid}: runtime spec não encontrado: {spec_path}")
        runtime_spec = _read_json(spec_path, f"runtime visual spec {sid}")
        if runtime_spec.get("runtime_visual_spec_version") != "1.0.0":
            raise ExecutionCoreError(f"Cena {sid}: runtime_visual_spec_version inválida.")
        if runtime_spec.get("scene_id") != sid:
            raise ExecutionCoreError(f"Cena {sid}: runtime spec scene_id diverge.")
        source_spec = runtime_spec.get("structured_visual_spec")
        if not isinstance(source_spec, dict) or source_spec.get("scene_id") != sid:
            raise ExecutionCoreError(f"Cena {sid}: structured_visual_spec ausente ou divergente.")
        if source_spec.get("spec_status") != "APPROVED_FOR_PHASE_C" or not str(source_spec.get("spec_approval_ref") or "").strip():
            raise ExecutionCoreError(f"Cena {sid}: structured visual spec não aprovado ou sem referência.")
        provenance = runtime_spec.get("provenance")
        if not isinstance(provenance, dict):
            raise ExecutionCoreError(f"Cena {sid}: runtime spec sem proveniência.")
        for provenance_key in ("episode_id", "channel_id", "source_handoff_id", "visual_model_id"):
            if provenance.get(provenance_key) != mapping.get(provenance_key):
                raise ExecutionCoreError(f"Cena {sid}: runtime spec {provenance_key} diverge do mapping.")
        if provenance.get("spec_approval_ref") != source_spec.get("spec_approval_ref"):
            raise ExecutionCoreError(f"Cena {sid}: spec_approval_ref diverge da proveniência.");
        if scene.get("visual_model_id") != mapping.get("visual_model_id"):
            raise ExecutionCoreError(f"Cena {sid}: visual_model_id diverge do episódio bloqueado.")
        required = runtime_spec.get("required_engine_capabilities", [])
        if not isinstance(required, list) or any(not isinstance(item, str) or not item.strip() for item in required):
            raise ExecutionCoreError(f"Cena {sid}: required_engine_capabilities inválido.")
        camera_family = record.get("camera_family")
        transition_family = record.get("transition_family")
        if camera_family not in camera_families or transition_family not in transition_families:
            raise ExecutionCoreError(f"Cena {sid}: família de câmera/transição não suportada.")
        scene["composition_spec_path"] = filename
        scene["camera_spec"] = camera_family
        scene["transition"] = transition_family
    _write_json(timeline_file, timeline)
    return {
        "status": "RUNTIME_VISUAL_SPECS_ATTACHED_NOT_EXECUTED",
        "scene_count": len(scenes),
        "mapping_path": str(mapping_file),
        "visual_specs_dir": str(specs_root),
        "render_ready": False,
    }


'''
EXEC_SIGNATURE_ANCHOR = '''    preferred_adapter: str | None = None,
    require_content_bound_approval: bool = True,
'''
EXEC_SIGNATURE_INSERT = '''    preferred_adapter: str | None = None,
    visual_specs_dir: str | Path | None = None,
    visual_spec_mapping: str | Path | None = None,
    require_content_bound_approval: bool = True,
'''
EXEC_VALIDATION_ANCHOR = '''    package = Path(package_zip).expanduser().resolve()
    root = Path(workspace).expanduser().resolve()
'''
EXEC_VALIDATION_INSERT = '''    if bool(visual_specs_dir) != bool(visual_spec_mapping):
        raise ExecutionCoreError("visual_specs_dir e visual_spec_mapping devem ser informados juntos.")
'''
EXEC_TIMELINE_ANCHOR = '''        timeline_path = timeline_dir / "timeline.json"
        stages["timeline"] = timeline_summary
'''
EXEC_TIMELINE_INSERT = '''        if visual_specs_dir and visual_spec_mapping:
            stages["structured_visual_specs"] = _apply_visual_spec_mapping(
                timeline_path, visual_spec_mapping, visual_specs_dir
            )
'''
EXEC_INTERPRETER_OLD = '''        visual_summary = interpret_timeline(
            timeline_path, visual_dir, delivery_dir=delivery
        )
'''
EXEC_INTERPRETER_NEW = '''        visual_summary = interpret_timeline(
            timeline_path, visual_dir, delivery_dir=delivery,
            visual_specs_dir=visual_specs_dir,
        )
'''
EXEC_CLI_ANCHOR = '    parser.add_argument("--ffprobe", help="Caminho explícito para ffprobe.exe.")\n'
EXEC_CLI_INSERT = '''    parser.add_argument("--visual-specs-dir", help="Pasta com os JSONs normalizados de visual_specs por cena.")
    parser.add_argument("--visual-spec-mapping", help="JSON de associação scene_id → runtime visual spec.")
'''
EXEC_CALL_ANCHOR = '''            adapter_config=args.adapter_config, preferred_adapter=args.prefer_adapter,
            require_content_bound_approval=not args.allow_path_only_approval,
'''
EXEC_CALL_NEW = '''            adapter_config=args.adapter_config, preferred_adapter=args.prefer_adapter,
            visual_specs_dir=args.visual_specs_dir, visual_spec_mapping=args.visual_spec_mapping,
            require_content_bound_approval=not args.allow_path_only_approval,
'''

V14_MARKERS = {
    "visual_runtime": (
        "text_overlays = spec.get(\"text_overlays\", [])",
        "FEATURE:TEXT_OVERLAYS",
        '"structured_visual_spec": structured_visual_spec',
        'merged.get("composition"))',
    ),
    "visual_tests": (
        "test_structured_sidecar_runtime_spec_is_interpreted",
        "test_composition_id_is_not_a_composition_type",
    ),
    "composition_runtime": (
        'text_overlays = scene.get("text_overlays", [])',
        '"structured_visual_spec": structured_visual_spec',
    ),
    "composition_tests": (
        "test_manifest_preserves_text_overlays_and_structured_sidecar",
        "test_rejects_unapproved_structured_sidecar",
    ),
    "execution_runtime": (
        "def _apply_visual_spec_mapping(",
        "visual_specs_dir: str | Path | None = None",
        "visual_spec_mapping=args.visual_spec_mapping",
    ),
    "execution_tests": (
        "test_runtime_visual_spec_mapping_attaches_to_timeline",
        "test_runtime_visual_spec_mapping_rejects_scene_drift",
        "test_runtime_visual_spec_mapping_rejects_wrong_provenance",
        "test_runtime_visual_spec_mapping_rejects_timing_drift",
    ),
}


def _replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one anchor for {label}; found {count}.")
    return text.replace(old, new, 1)


def _insert_once(text: str, anchor: str, insertion: str, label: str) -> str:
    count = text.count(anchor)
    if count != 1:
        raise SystemExit(f"Expected exactly one insertion point for {label}; found {count}.")
    return text.replace(anchor, insertion + anchor, 1)


def _atomic_write(path: Path, content: str) -> None:
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="", dir=path.parent, delete=False) as stream:
        stream.write(content)
        temporary = Path(stream.name)
    os.replace(temporary, path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Patch FASE C v0.1.0 with the structured visual-spec runtime adapter.")
    parser.add_argument("--root", required=True, help="Production System root containing CORE/ and TESTS/")
    parser.add_argument("--apply", action="store_true", help="Write changes; default is read-only audit.")
    args = parser.parse_args()
    root = Path(args.root).expanduser().resolve()
    targets = {
        "visual_runtime": root / "CORE" / "visual_interpreter.py",
        "visual_tests": root / "TESTS" / "test_visual_interpreter.py",
        "composition_runtime": root / "CORE" / "composition_engine.py",
        "composition_tests": root / "TESTS" / "test_composition_engine.py",
        "execution_runtime": root / "CORE" / "execution_core.py",
        "execution_tests": root / "TESTS" / "test_execution_core.py",
    }
    missing = [str(path) for path in targets.values() if not path.is_file()]
    if missing:
        raise SystemExit("Required FASE C files not found:\n" + "\n".join(missing))
    original = {name: path.read_text(encoding="utf-8") for name, path in targets.items()}
    for name, markers in V13_REQUIRED.items():
        if not all(marker in original[name] for marker in markers):
            raise SystemExit(f"{name}: v1.3 Visual Intent Bridge markers missing; refusing incompatible source.")
    states = {name: [marker in original[name] for marker in markers] for name, markers in V14_MARKERS.items()}
    if all(all(flags) for flags in states.values()):
        print("Structured Visual Specs Runtime Bridge v1.4.0: already patched")
        return
    if any(any(flags) for flags in states.values()):
        raise SystemExit("Structured Visual Specs Runtime Bridge v1.4.0: partial patch detected; refusing to guess.")

    updated = dict(original)
    visual = _replace_once(original["visual_runtime"], VISUAL_COMPOSITION_LINE, VISUAL_COMPOSITION_FIXED, "composition_id semantic fix")
    visual = _insert_once(visual, VISUAL_SPEC_ANCHOR, VISUAL_SPEC_INSERT, "runtime sidecar/text spec extraction")
    visual = _insert_once(visual, VISUAL_CAP_ANCHOR, VISUAL_CAP_INSERT, "additional engine capabilities")
    visual = _insert_once(visual, VISUAL_PLAN_ANCHOR, VISUAL_PLAN_INSERT, "visual execution plan extensions")
    updated["visual_runtime"] = visual

    updated["visual_tests"] = _insert_once(
        original["visual_tests"],
        '    def test_legacy_flat_vector_alias_is_normalized(self):\n',
        '''    def test_structured_sidecar_runtime_spec_is_interpreted(self):
        spec_dir = self.root / "runtime_specs"
        spec_dir.mkdir()
        timeline = json.loads(self.timeline.read_text())
        timeline["scenes"][0]["composition_spec_path"] = "SC001.json"
        self.timeline.write_text(json.dumps(timeline), encoding="utf-8")
        sidecar_scene = {
            "scene_id": "SC001", "spec_status": "APPROVED_FOR_PHASE_C",
            "spec_approval_ref": "APR001", "spatial_mode": "2D",
        }
        runtime_spec = {
            "layers": [{"layer_id": "L1", "asset_id": "AST001", "z_index": 0}],
            "keyframes": [{"time_seconds": 0, "target_type": "CAMERA"}],
            "camera": {"projection": "2D_ORTHOGRAPHIC", "keyframes": []},
            "motion": {"intent_type": "HOLD"},
            "transition": {"status": "NOT_REQUIRED"},
            "text_overlays": [{"overlay_id": "TXT1", "text_exact": "ARCHIVE"}],
            "text_overlays_status": "SPECIFIED",
            "structured_visual_spec": sidecar_scene,
            "required_engine_capabilities": ["FEATURE:MASKS"],
            "spatial_mode": "2D", "coordinate_space": "NORMALIZED",
        }
        (spec_dir / "SC001.json").write_text(json.dumps(runtime_spec), encoding="utf-8")
        out = self.root / "out_structured"
        interpret_timeline(self.timeline, out, visual_specs_dir=spec_dir)
        data = json.loads((out / "visual_execution_plan.json").read_text())
        scene = data["scenes"][0]
        self.assertEqual(scene["text_overlays"], runtime_spec["text_overlays"])
        self.assertEqual(scene["structured_visual_spec"], sidecar_scene)
        self.assertEqual(scene["structured_visual_spec_status"], "PRESERVED_NOT_EXECUTED")
        self.assertIn("FEATURE:MASKS", scene["required_engine_capabilities"])
        self.assertIn("FEATURE:TEXT_OVERLAYS", scene["required_engine_capabilities"])
        self.assertFalse(data["render_ready"])

    def test_composition_id_is_not_a_composition_type(self):
        spec_dir = self.root / "runtime_specs"
        spec_dir.mkdir()
        timeline = json.loads(self.timeline.read_text())
        timeline["scenes"][0]["composition_spec_path"] = "SC001.json"
        self.timeline.write_text(json.dumps(timeline), encoding="utf-8")
        (spec_dir / "SC001.json").write_text(json.dumps({
            "layers": [], "keyframes": [], "camera": {}, "motion": {}, "transition": {},
        }), encoding="utf-8")
        out = self.root / "out_no_composition_type"
        interpret_timeline(self.timeline, out, visual_specs_dir=spec_dir)
        data = json.loads((out / "visual_execution_plan.json").read_text())
        self.assertIsNone(data["scenes"][0]["composition"])

''',
        "visual interpreter regression tests",
    )

    composition = _insert_once(original["composition_runtime"], COMPOSITION_VALIDATE_ANCHOR, COMPOSITION_VALIDATE_INSERT, "composition extension validation")
    composition = _insert_once(composition, COMPOSITION_PLAN_ANCHOR, COMPOSITION_PLAN_INSERT, "composition manifest extensions")
    updated["composition_runtime"] = composition
    updated["composition_tests"] = _insert_once(
        original["composition_tests"],
        '    def test_missing_capability_blocks_scene(self):\n',
        '''    def test_manifest_preserves_text_overlays_and_structured_sidecar(self):
        data = json.loads(self.visual.read_text())
        scene = data["scenes"][0]
        sidecar = {
            "scene_id": "SC001", "spec_status": "APPROVED_FOR_PHASE_C",
            "spec_approval_ref": "APR001",
        }
        scene["text_overlays"] = [{"overlay_id": "TXT1", "text_exact": "ARCHIVE"}]
        scene["text_overlays_status"] = "SPECIFIED"
        scene["structured_visual_spec"] = sidecar
        scene["structured_visual_spec_status"] = "PRESERVED_NOT_EXECUTED"
        self.visual.write_text(json.dumps(data), encoding="utf-8")
        report = build_composition(self.visual, self.adapter, self.out)
        manifest = json.loads((self.out / "composition_manifest.json").read_text())
        self.assertEqual(manifest["scenes"][0]["text_overlays"], scene["text_overlays"])
        self.assertEqual(manifest["scenes"][0]["structured_visual_spec"], sidecar)
        self.assertEqual(manifest["scenes"][0]["structured_visual_spec_status"], "PRESERVED_NOT_EXECUTED")
        self.assertFalse(manifest["render_ready"])

    def test_rejects_unapproved_structured_sidecar(self):
        data = json.loads(self.visual.read_text())
        data["scenes"][0]["structured_visual_spec"] = {
            "scene_id": "SC001", "spec_status": "DRAFT",
            "spec_approval_ref": "APR001",
        }
        data["scenes"][0]["structured_visual_spec_status"] = "PRESERVED_NOT_EXECUTED"
        self.visual.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaises(CompositionError):
            build_composition(self.visual, self.adapter, self.out)

''',
        "composition engine regression tests",
    )

    execution = _insert_once(original["execution_runtime"], EXEC_HELPER_ANCHOR, EXEC_HELPER_INSERT, "execution core mapping helper")
    execution = _replace_once(execution, EXEC_SIGNATURE_ANCHOR, EXEC_SIGNATURE_INSERT, "execution core function parameters")
    execution = _insert_once(execution, EXEC_VALIDATION_ANCHOR, EXEC_VALIDATION_INSERT, "paired CLI/API argument validation")
    execution = _insert_once(execution, EXEC_TIMELINE_ANCHOR, EXEC_TIMELINE_INSERT, "timeline mapping application")
    execution = _replace_once(execution, EXEC_INTERPRETER_OLD, EXEC_INTERPRETER_NEW, "visual_specs_dir interpreter argument")
    execution = _insert_once(execution, EXEC_CLI_ANCHOR, EXEC_CLI_INSERT, "execution core CLI arguments")
    execution = _replace_once(execution, EXEC_CALL_ANCHOR, EXEC_CALL_NEW, "execution core CLI forwarding")
    updated["execution_runtime"] = execution
    updated["execution_tests"] = _insert_once(
        original["execution_tests"],
        '    def test_runtime_visual_spec_mapping_rejects_wrong_provenance(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            timeline = root / "timeline.json"
            specs = root / "visual_specs"
            specs.mkdir()
            timeline.write_text(json.dumps({"episode_id": "EP001", "scenes": [{
                "scene_id": "SC001", "chapter_id": "CH01",
                "local_start_seconds": 0, "local_end_seconds": 4,
                "visual_model_id": "ARCHIVAL_INVESTIGATION",
            }]}))
            (specs / "SC001.json").write_text(json.dumps({
                "scene_id": "SC001", "runtime_visual_spec_version": "1.0.0",
                "structured_visual_spec": {"scene_id": "SC001", "spec_status": "APPROVED_FOR_PHASE_C", "spec_approval_ref": "APR001"},
                "provenance": {"episode_id": "EP001", "channel_id": "FERN",
                               "source_handoff_id": "HANDOFF001", "visual_model_id": "ARCHIVAL_INVESTIGATION",
                               "spec_approval_ref": "APR001"},
                "required_engine_capabilities": [],
            }))
            mapping = root / "mapping.json"
            mapping.write_text(json.dumps({
                "schema_version": "1.0.0", "status": "RUNTIME_VISUAL_SPECS_PREPARED_NOT_EXECUTED",
                "episode_id": "EP001", "channel_id": "GLOBAL_DOSSIERS",
                "source_handoff_id": "HANDOFF001", "visual_model_id": "ARCHIVAL_INVESTIGATION",
                "scene_count": 1,
                "scenes": [{"scene_id": "SC001", "chapter_id": "CH01",
                            "start_time_local": 0, "end_time_local": 4,
                            "runtime_spec_file": "SC001.json",
                            "camera_family": "STATIC", "transition_family": "CUT"}],
            }))
            with self.assertRaises(execution_core.ExecutionCoreError):
                execution_core._apply_visual_spec_mapping(timeline, mapping, specs)

    def test_runtime_visual_spec_mapping_rejects_timing_drift(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            timeline = root / "timeline.json"
            specs = root / "visual_specs"
            specs.mkdir()
            timeline.write_text(json.dumps({"episode_id": "EP001", "scenes": [{
                "scene_id": "SC001", "chapter_id": "CH01",
                "local_start_seconds": 0, "local_end_seconds": 4,
                "visual_model_id": "ARCHIVAL_INVESTIGATION",
            }]}))
            mapping = root / "mapping.json"
            mapping.write_text(json.dumps({
                "schema_version": "1.0.0", "status": "RUNTIME_VISUAL_SPECS_PREPARED_NOT_EXECUTED",
                "episode_id": "EP001", "channel_id": "GLOBAL_DOSSIERS",
                "source_handoff_id": "HANDOFF001", "visual_model_id": "ARCHIVAL_INVESTIGATION",
                "scene_count": 1,
                "scenes": [{"scene_id": "SC001", "chapter_id": "CH01",
                            "start_time_local": 1, "end_time_local": 4,
                            "runtime_spec_file": "SC001.json",
                            "camera_family": "STATIC", "transition_family": "CUT"}],
            }))
            with self.assertRaises(execution_core.ExecutionCoreError):
                execution_core._apply_visual_spec_mapping(timeline, mapping, specs)

    def test_empty_visual_plan_rejected(self):\n',
        '''    def test_runtime_visual_spec_mapping_attaches_to_timeline(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            timeline = root / "timeline.json"
            specs = root / "visual_specs"
            specs.mkdir()
            (specs / "SC001.json").write_text("{}")
            timeline.write_text(json.dumps({
                "episode_id": "EP001",
                "scenes": [{"scene_id": "SC001", "chapter_id": "CH01",
                            "local_start_seconds": 0, "local_end_seconds": 4,
                            "visual_model_id": "ARCHIVAL_INVESTIGATION",
                            "source_fields": {"composition_id": "OLD_ID"}}],
            }))
            (specs / "SC001.json").write_text(json.dumps({
                "scene_id": "SC001", "runtime_visual_spec_version": "1.0.0",
                "structured_visual_spec": {"scene_id": "SC001", "spec_status": "APPROVED_FOR_PHASE_C", "spec_approval_ref": "APR001"},
                "provenance": {"episode_id": "EP001", "channel_id": "GLOBAL_DOSSIERS",
                               "source_handoff_id": "HANDOFF001", "visual_model_id": "ARCHIVAL_INVESTIGATION",
                               "spec_approval_ref": "APR001"},
                "required_engine_capabilities": [],
            }))
            mapping = root / "mapping.json"
            mapping.write_text(json.dumps({
                "schema_version": "1.0.0",
                "status": "RUNTIME_VISUAL_SPECS_PREPARED_NOT_EXECUTED",
                "episode_id": "EP001", "channel_id": "GLOBAL_DOSSIERS",
                "source_handoff_id": "HANDOFF001", "visual_model_id": "ARCHIVAL_INVESTIGATION",
                "scene_count": 1,
                "scenes": [{
                    "scene_id": "SC001", "chapter_id": "CH01",
                    "start_time_local": 0, "end_time_local": 4,
                    "runtime_spec_file": "SC001.json",
                    "camera_family": "STATIC", "transition_family": "CUT",
                }],
            }))
            result = execution_core._apply_visual_spec_mapping(timeline, mapping, specs)
            updated = json.loads(timeline.read_text())
            self.assertEqual(result["status"], "RUNTIME_VISUAL_SPECS_ATTACHED_NOT_EXECUTED")
            self.assertEqual(updated["scenes"][0]["composition_spec_path"], "SC001.json")
            self.assertEqual(updated["scenes"][0]["camera_spec"], "STATIC")
            self.assertEqual(updated["scenes"][0]["transition"], "CUT")
            self.assertEqual(updated["scenes"][0]["source_fields"]["composition_id"], "OLD_ID")

    def test_runtime_visual_spec_mapping_rejects_scene_drift(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            timeline = root / "timeline.json"
            specs = root / "visual_specs"
            specs.mkdir()
            timeline.write_text(json.dumps({"episode_id": "EP001", "scenes": [{"scene_id": "SC001"}]}))
            mapping = root / "mapping.json"
            mapping.write_text(json.dumps({
                "schema_version": "1.0.0",
                "status": "RUNTIME_VISUAL_SPECS_PREPARED_NOT_EXECUTED",
                "episode_id": "EP001", "channel_id": "GLOBAL_DOSSIERS",
                "source_handoff_id": "HANDOFF001", "visual_model_id": "ARCHIVAL_INVESTIGATION",
                "scene_count": 1,
                "scenes": [{"scene_id": "SC999", "chapter_id": "CH01",
                            "start_time_local": 0, "end_time_local": 4,
                            "runtime_spec_file": "SC999.json",
                            "camera_family": "STATIC", "transition_family": "CUT"}],
            }))
            with self.assertRaises(execution_core.ExecutionCoreError):
                execution_core._apply_visual_spec_mapping(timeline, mapping, specs)

''',
        "execution core mapping tests",
    )

    if not args.apply:
        print("AUDIT_ONLY: Structured Visual Specs Runtime Bridge v1.4.0 is applicable. Re-run with --apply.")
        return
    for name, path in targets.items():
        backup = path.with_name(path.name + ".pre_structured_visual_specs_bridge.bak")
        if not backup.exists():
            shutil.copy2(path, backup)
    for name, path in targets.items():
        _atomic_write(path, updated[name])
        print(f"patched: {path}")
    print("Run: python -m unittest discover -s TESTS -v")


if __name__ == "__main__":
    main()
