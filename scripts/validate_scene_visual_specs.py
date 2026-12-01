#!/usr/bin/env python3
"""Validate the engine-neutral Phase B scene visual specification sidecar."""
from __future__ import annotations
import argparse, csv, json, math, sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "TOOL_CONTRACTS" / "schemas"
sys.path.insert(0, str(ROOT))
from scripts.validate_scene_composition import _schema_errors

def load_schema(schema_version: str = "1.0.0") -> dict[str, Any]:
    schema_path = SCHEMA_DIR / f"scene-visual-specs.v{schema_version}.schema.json"
    data = json.loads(schema_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("schema root must be an object")
    return data

def validate_document(document: Any, schema: dict[str, Any] | None = None, source_scene_rows: list[dict[str, Any]] | None = None, asset_rows: list[dict[str, Any]] | None = None, handoff_envelope: dict[str, Any] | None = None) -> list[str]:
    schema = schema or load_schema(str(document.get("schema_version", "1.0.0")) if isinstance(document, dict) else "1.0.0")
    errors = _schema_errors(document, schema)
    if errors or not isinstance(document, dict):
        return errors
    envelope = {k: document.get(k) for k in ("episode_id", "channel_id", "source_handoff_id")}
    scenes = document.get("scenes", [])
    seen_scenes: set[str] = set()
    scene_index: dict[str, dict[str, Any]] = {}
    for scene in scenes:
        if not isinstance(scene, dict): continue
        sid = scene.get("scene_id", "<missing>")
        if sid in seen_scenes: errors.append(f"{sid}: duplicate scene_id")
        seen_scenes.add(sid); scene_index[sid] = scene
        duration = scene.get("end_time_local", 0) - scene.get("start_time_local", 0)
        if duration <= 0: errors.append(f"{sid}: scene interval must have positive duration")
        spatial_mode = scene.get("spatial_mode")
        coordinate_space = scene.get("coordinate_space")
        if spatial_mode == "2D" and coordinate_space == "WORLD_UNITS":
            errors.append(f"{sid}: 2D scenes cannot use WORLD_UNITS coordinates")
        if spatial_mode == "3D" and coordinate_space != "WORLD_UNITS":
            errors.append(f"{sid}: 3D scenes require WORLD_UNITS coordinates")
        if spatial_mode == "2.5D" and coordinate_space == "CANVAS_PIXELS":
            errors.append(f"{sid}: 2.5D scenes require NORMALIZED or WORLD_UNITS coordinates")
        if scene.get("spec_status") == "APPROVED_FOR_PHASE_C":
            if spatial_mode not in {"2D","2.5D","3D"}:
                errors.append(f"{sid}: approved spec requires explicit spatial_mode")
            if not scene.get("spec_approval_ref"):
                errors.append(f"{sid}: APPROVED_FOR_PHASE_C requires spec_approval_ref")
            composition_type = scene.get("composition_type")
            placeholders = {"", "REQUIRED_EXPLICIT_VALUE", "TBD", "TODO", "UNKNOWN", "UNSET", "NONE", "NULL"}
            if not isinstance(composition_type, str) or composition_type.strip().upper() in placeholders:
                errors.append(f"{sid}: APPROVED_FOR_PHASE_C requires an explicit non-placeholder composition_type; do not infer it from composition_id or prose")
        layers = scene.get("layers", [])
        layer_ids = {x.get("layer_id") for x in layers if isinstance(x, dict)}
        if len(layer_ids) != len(layers): errors.append(f"{sid}: duplicate or invalid layer_id")
        z_values = [x.get("z_index") for x in layers if isinstance(x, dict)]
        if len(z_values) != len(set(z_values)):
            errors.append(f"{sid}: layer z_index values must be unique for deterministic compositing")
        for layer in layers:
            if not isinstance(layer, dict): continue
            lid = layer.get("layer_id", "<missing>")
            bounds = layer.get("bounds")
            if isinstance(bounds, dict) and (bounds.get("x", 1) + bounds.get("width", 0) > 1.000001 or bounds.get("y", 1) + bounds.get("height", 0) > 1.000001):
                errors.append(f"{sid}/{lid}: layer bounds exceed normalized canvas")
            layer_frames = layer.get("keyframes", [])
            layer_times = [frame.get("time_seconds", -1) for frame in layer_frames]
            if layer_times and layer_times[0] != 0:
                errors.append(f"{sid}/{lid}: first layer keyframe must define the scene start at 0 seconds")
            if layer_times != sorted(layer_times) or len(layer_times) != len(set(layer_times)):
                errors.append(f"{sid}/{lid}: layer keyframes must have unique ascending times")
            for frame in layer_frames:
                if frame.get("time_seconds", -1) > duration:
                    errors.append(f"{sid}/{lid}: layer keyframe exceeds scene duration")
            if scene.get("spatial_mode") in {"2.5D","3D"}:
                if "depth" not in layer or "depth_unit" not in layer:
                    errors.append(f"{sid}/{lid}: {scene['spatial_mode']} layer requires explicit depth and depth_unit")
            if layer.get("alpha_mode") == "MASK_ASSET" and not layer.get("mask_asset_id"):
                errors.append(f"{sid}/{lid}: MASK_ASSET requires mask_asset_id")
        camera = scene.get("camera", {})
        target = camera.get("target_layer_id") if isinstance(camera, dict) else None
        if target and target not in layer_ids:
            errors.append(f"{sid}: camera target_layer_id references unknown layer {target}")
        if isinstance(camera, dict):
            if camera.get("coordinate_space") != coordinate_space:
                errors.append(f"{sid}: camera coordinate_space must match scene coordinate_space")
            if camera.get("projection") == "PERSPECTIVE" and not camera.get("focal_length_mm"):
                errors.append(f"{sid}: PERSPECTIVE camera requires focal_length_mm")
            frame_rect = camera.get("frame", {})
            if isinstance(frame_rect, dict) and (frame_rect.get("x", 1) + frame_rect.get("width", 0) > 1.000001 or frame_rect.get("y", 1) + frame_rect.get("height", 0) > 1.000001):
                errors.append(f"{sid}: camera frame exceeds normalized canvas")
            camera_frames = camera.get("keyframes", [])
            times = [frame.get("time_seconds", -1) for frame in camera_frames]
            if times and times[0] != 0:
                errors.append(f"{sid}: first camera keyframe must define the scene start at 0 seconds")
            if times != sorted(times) or len(times) != len(set(times)):
                errors.append(f"{sid}: camera keyframes must have unique ascending times")
            for frame in camera_frames:
                if frame.get("time_seconds", -1) > duration:
                    errors.append(f"{sid}: camera keyframe exceeds scene duration")
        transition = scene.get("transition", {})
        if transition.get("status") == "NOT_REQUIRED" and len(transition) != 1:
            errors.append(f"{sid}: NOT_REQUIRED transition must not contain execution parameters")
        if transition.get("status") == "BLOCKED" and scene.get("spec_status") == "APPROVED_FOR_PHASE_C":
            errors.append(f"{sid}: blocked transition prevents Phase C approval")
        if transition.get("status") == "SPECIFIED":
            if transition.get("type") not in {"CUT","MATCH_CUT","DISSOLVE","EDITORIAL_WIPE","CONTINUITY"}:
                errors.append(f"{sid}: SPECIFIED transition requires a supported type")
            if not isinstance(transition.get("duration_seconds"), (int,float)) or isinstance(transition.get("duration_seconds"), bool):
                errors.append(f"{sid}: SPECIFIED transition requires numeric duration_seconds")
            target_scene = transition.get("target_scene_id")
            if target_scene not in scene_index and target_scene not in {x.get("scene_id") for x in scenes if isinstance(x, dict)}:
                errors.append(f"{sid}: transition target_scene_id does not exist")
            kind, length = transition.get("type"), transition.get("duration_seconds")
            if kind in {"CUT","MATCH_CUT"} and length != 0:
                errors.append(f"{sid}: CUT/MATCH_CUT duration must be zero")
            if kind in {"DISSOLVE","EDITORIAL_WIPE","CONTINUITY"} and (not isinstance(length,(int,float)) or length <= 0):
                errors.append(f"{sid}: duration-based transition requires positive duration")
            if kind == "EDITORIAL_WIPE" and not transition.get("direction") and not transition.get("mask_asset_id"):
                errors.append(f"{sid}: EDITORIAL_WIPE requires direction or mask_asset_id")
        text_status = scene.get("text_overlays_status")
        overlays = scene.get("text_overlays", [])
        if text_status == "NOT_REQUIRED" and overlays:
            errors.append(f"{sid}: NOT_REQUIRED text status must have an empty text_overlays array")
        if text_status == "SPECIFIED" and not overlays:
            errors.append(f"{sid}: SPECIFIED text status requires at least one overlay")
        if text_status == "BLOCKED" and scene.get("spec_status") == "APPROVED_FOR_PHASE_C":
            errors.append(f"{sid}: blocked text overlays prevent Phase C approval")
        overlay_ids = [x.get("overlay_id") for x in overlays if isinstance(x, dict)]
        if len(overlay_ids) != len(set(overlay_ids)):
            errors.append(f"{sid}: duplicate overlay_id")
        composite_z = z_values + [x.get("z_index") for x in overlays if isinstance(x, dict)]
        if len(composite_z) != len(set(composite_z)):
            errors.append(f"{sid}: layer and text overlay z_index values must be globally unique")
        for overlay in overlays:
            placement = overlay.get("placement", {})
            if placement.get("x", 1) + placement.get("width", 0) > 1.000001 or placement.get("y", 1) + placement.get("height", 0) > 1.000001:
                errors.append(f"{sid}/{overlay.get('overlay_id','<missing>')}: text placement exceeds normalized canvas")
    if len({(document.get("episode_id"), document.get("channel_id"), document.get("source_handoff_id"))}) != 1:
        errors.append("document: inconsistent episode provenance")
    ordered_scenes = [x for x in scenes if isinstance(x, dict)]
    for index, scene in enumerate(ordered_scenes):
        sid = scene.get("scene_id", "<missing>")
        transition = scene.get("transition", {})
        if scene.get("spec_status") == "APPROVED_FOR_PHASE_C" and transition.get("status") == "BLOCKED":
            errors.append(f"{sid}: blocked transition prevents Phase C approval")
        if transition.get("status") == "SPECIFIED":
            expected_next = ordered_scenes[index + 1].get("scene_id") if index + 1 < len(ordered_scenes) else None
            if transition.get("target_scene_id") != expected_next:
                errors.append(f"{sid}: transition target must be the immediately following scene in episode order")
        if scene.get("episode_id") is not None:
            errors.append(f"{sid}: scene-level episode_id is not permitted; use envelope provenance")

    if handoff_envelope is not None:
        if not isinstance(handoff_envelope, dict):
            errors.append("handoff: expected a JSON object")
            handoff_envelope = {}
        expected = {
            "episode_id": handoff_envelope.get("episode_id"),
            "channel_id": handoff_envelope.get("channel_id"),
            "source_handoff_id": handoff_envelope.get("handoff_id"),
        }
        for key, value in expected.items():
            if not isinstance(value, str) or not value.strip() or document.get(key) != value:
                errors.append(f"document: {key} does not match the validated A-to-B handoff")
        if handoff_envelope.get("from_phase") != "A" or handoff_envelope.get("to_phase") != "B":
            errors.append("handoff: expected from_phase=A and to_phase=B")
        if handoff_envelope.get("editorial_package_status") != "APPROVED_FOR_PHASE_B":
            errors.append("handoff: editorial_package_status must be APPROVED_FOR_PHASE_B")

    if source_scene_rows is not None:
        source_by_id: dict[str, dict[str, Any]] = {}
        for row_number, row in enumerate(source_scene_rows, start=2):
            source_id = str(row.get("scene_id", "")).strip()
            if not source_id:
                errors.append(f"scene_plan row {row_number}: missing scene_id")
                continue
            if source_id in source_by_id:
                errors.append(f"scene_plan row {row_number}: duplicate scene_id {source_id}")
                continue
            source_by_id[source_id] = row
        spec_by_id = {str(x.get("scene_id", "")).strip(): x for x in ordered_scenes}
        for missing in sorted(set(source_by_id) - set(spec_by_id)):
            errors.append(f"scene_visual_specs: missing structured spec for source scene {missing}")
        for extra in sorted(set(spec_by_id) - set(source_by_id)):
            errors.append(f"scene_visual_specs: unknown scene_id not present in source scene_plan: {extra}")
        for scene_id in sorted(set(source_by_id) & set(spec_by_id)):
            source = source_by_id[scene_id]
            spec = spec_by_id[scene_id]
            if str(source.get("chapter_id", "")).strip() != spec.get("chapter_id"):
                errors.append(f"{scene_id}: chapter_id differs from source scene_plan")
            for field in ("start_time_local", "end_time_local"):
                try:
                    source_value = float(source[field])
                    spec_value = float(spec[field])
                except (KeyError, TypeError, ValueError):
                    errors.append(f"{scene_id}: source scene_plan has invalid {field}")
                    continue
                if not math.isclose(source_value, spec_value, rel_tol=0, abs_tol=0.000001):
                    errors.append(f"{scene_id}: {field} differs from source scene_plan")
            source_model = str(source.get("model_id", "")).strip()
            if document.get("visual_model_id") and source_model and source_model != document["visual_model_id"]:
                errors.append(f"{scene_id}: source model_id differs from episode-locked visual_model_id")
    if asset_rows is not None:
        asset_ids = {str(row.get("asset_id", "")).strip() for row in asset_rows if str(row.get("asset_id", "")).strip()}
        asset_scene_links: set[tuple[str, str]] = set()
        for row in asset_rows:
            aid = str(row.get("asset_id", "")).strip()
            for field_name in ("scene_id", "scene_ids"):
                raw = str(row.get(field_name, "") or "")
                for linked_scene in raw.replace("|", ";").replace(",", ";").split(";"):
                    linked_scene = linked_scene.strip()
                    if aid and linked_scene:
                        asset_scene_links.add((aid, linked_scene))
        if not asset_ids:
            errors.append("asset_manifest: no usable asset_id values")
        if not asset_scene_links:
            errors.append("asset_manifest: no usable asset_id-to-scene links")
        for scene in ordered_scenes:
            sid = scene.get("scene_id", "<missing>")
            referenced: list[tuple[str, str]] = []
            for layer in scene.get("layers", []):
                if not isinstance(layer, dict):
                    continue
                aid = layer.get("asset_id")
                if aid not in asset_ids:
                    errors.append(f"{sid}/{layer.get('layer_id','<missing>')}: unknown asset_id {aid!r} in asset manifest")
                elif (aid, sid) not in asset_scene_links:
                    errors.append(f"{sid}/{layer.get('layer_id','<missing>')}: asset_id {aid!r} is not linked to this scene")
                if aid:
                    referenced.append((aid, layer.get("layer_id", "<missing>")))
                mask_id = layer.get("mask_asset_id")
                if mask_id and mask_id not in asset_ids:
                    errors.append(f"{sid}/{layer.get('layer_id','<missing>')}: unknown mask_asset_id {mask_id!r} in asset manifest")
                elif mask_id and (mask_id, sid) not in asset_scene_links:
                    errors.append(f"{sid}/{layer.get('layer_id','<missing>')}: mask_asset_id {mask_id!r} is not linked to this scene")
            transition = scene.get("transition", {})
            mask_id = transition.get("mask_asset_id") if isinstance(transition, dict) else None
            if mask_id and mask_id not in asset_ids:
                errors.append(f"{sid}: unknown transition mask_asset_id {mask_id!r} in asset manifest")
            elif mask_id and (mask_id, sid) not in asset_scene_links:
                errors.append(f"{sid}: transition mask_asset_id {mask_id!r} is not linked to this scene")
    return errors

def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--scene-plan", type=Path, help="Optional source scene_plan_v2.csv for exact scene/chapter/time/model cross-checks")
    parser.add_argument("--asset-manifest", type=Path, help="Optional asset_manifest.csv for layer and mask asset-ID resolution")
    parser.add_argument("--asset-scene-links", type=Path, help="Optional asset_scene_links.csv for shared/multi-scene asset associations")
    parser.add_argument("--handoff", type=Path, help="Optional validated A-to-B handoff JSON for episode/channel provenance cross-checks")
    args=parser.parse_args()
    try:
        data=json.loads(args.input.read_text(encoding="utf-8"))
        source_rows = None
        if args.scene_plan:
            with args.scene_plan.open(encoding="utf-8-sig", newline="") as handle:
                source_rows = list(csv.DictReader(handle))
        asset_rows = None
        if args.asset_manifest:
            with args.asset_manifest.open(encoding="utf-8-sig", newline="") as handle:
                asset_rows = list(csv.DictReader(handle))
        asset_link_rows = []
        if args.asset_scene_links:
            with args.asset_scene_links.open(encoding="utf-8-sig", newline="") as handle:
                asset_link_rows = list(csv.DictReader(handle))
            links_by_asset = {}
            for link in asset_link_rows:
                aid = str(link.get("asset_id", "")).strip()
                sid = str(link.get("scene_id", "")).strip()
                if aid and sid:
                    links_by_asset.setdefault(aid, set()).add(sid)
            for asset in asset_rows or []:
                aid = str(asset.get("asset_id", "")).strip()
                existing = {x.strip() for x in str(asset.get("scene_ids", "") or "").replace("|", ";").replace(",", ";").split(";") if x.strip()}
                existing.update(links_by_asset.get(aid, set()))
                if existing:
                    asset["scene_ids"] = ";".join(sorted(existing))
        handoff = json.loads(args.handoff.read_text(encoding="utf-8")) if args.handoff else None
        errors=validate_document(data, source_scene_rows=source_rows, asset_rows=asset_rows, handoff_envelope=handoff)
    except (OSError,json.JSONDecodeError,ValueError) as exc:
        print(f"ERROR: {exc}"); return 2
    if errors:
        print(json.dumps({"status":"INVALID","errors":errors},indent=2)); return 1
    print(json.dumps({"status":"STRUCTURED_SPEC_VALIDATED_NOT_RENDERED","scene_count":len(data["scenes"])},indent=2))
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
