#!/usr/bin/env python3
"""Validate the engine-neutral Phase B scene visual specification sidecar."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "TOOL_CONTRACTS" / "schemas" / "scene-visual-specs.v1.0.0.schema.json"
sys.path.insert(0, str(ROOT))
from scripts.validate_scene_composition import _schema_errors

def load_schema() -> dict[str, Any]:
    data = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("schema root must be an object")
    return data

def validate_document(document: Any, schema: dict[str, Any] | None = None) -> list[str]:
    schema = schema or load_schema()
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
        if scene.get("spec_status") == "APPROVED_FOR_PHASE_C":
            if spatial_mode not in {"2D","2.5D","3D"}:
                errors.append(f"{sid}: approved spec requires explicit spatial_mode")
            if not scene.get("spec_approval_ref"):
                errors.append(f"{sid}: APPROVED_FOR_PHASE_C requires spec_approval_ref")
        layers = scene.get("layers", [])
        layer_ids = {x.get("layer_id") for x in layers if isinstance(x, dict)}
        if len(layer_ids) != len(layers): errors.append(f"{sid}: duplicate or invalid layer_id")
        for layer in layers:
            if not isinstance(layer, dict): continue
            lid = layer.get("layer_id", "<missing>")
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
    return errors

def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args=parser.parse_args()
    try:
        data=json.loads(args.input.read_text(encoding="utf-8"))
        errors=validate_document(data)
    except (OSError,json.JSONDecodeError,ValueError) as exc:
        print(f"ERROR: {exc}"); return 2
    if errors:
        print(json.dumps({"status":"INVALID","errors":errors},indent=2)); return 1
    print(json.dumps({"status":"STRUCTURED_SPEC_VALIDATED_NOT_RENDERED","scene_count":len(data["scenes"])},indent=2))
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
