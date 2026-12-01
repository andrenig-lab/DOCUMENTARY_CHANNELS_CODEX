#!/usr/bin/env python3
"""Validate proposed engine-neutral scene-composition records and cross-scene invariants.

This validator is an optional design-time gate. It does not replace the active
B-to-C v1.1.0 importer/preflight and does not execute media or measure audio.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

GLOBAL_DOSSIERS_MODELS = {
    "ARCHIVAL_INVESTIGATION",
    "CARTOGRAPHIC_EDITORIAL",
    "PAPER_COLLAGE_DOCUMENTARY",
    "MIXED_MEDIA_MOTION_GRAPHICS",
    "CINEMATIC_PAPER_DIORAMA",
}
GLOBAL_DOSSIERS_CHANNELS = {"GLOBAL_DOSSIERS", "global_dossiers"}
ALPHA_STATES = {"VERIFIED_ALPHA", "MASK_REQUIRED", "OPAQUE", "UNKNOWN"}
TIMESTAMP_BASIS = "CHAPTER_LOCAL_SECONDS"
SHA256 = re.compile(r"^[a-fA-F0-9]{64}$")


def _error(errors: list[str], scene_id: str, message: str) -> None:
    errors.append(f"{scene_id}: {message}")


def validate_scene(scene: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    scene_id = str(scene.get("scene_id", "<missing-scene-id>"))

    required = (
        "schema_version", "episode_id", "scene_id", "channel_id", "chapter_id",
        "sequence", "timestamp_basis", "start_time_local", "end_time_local",
        "narration_text_exact", "visual_intent", "composition", "motion",
        "acceptance_criteria",
    )
    for key in required:
        if key not in scene:
            _error(errors, scene_id, f"missing required field '{key}'")

    if errors:
        return errors

    if scene["schema_version"] != "1.0.0":
        _error(errors, scene_id, "unsupported schema_version; expected 1.0.0")
    if scene["timestamp_basis"] != TIMESTAMP_BASIS:
        _error(errors, scene_id, f"timestamp_basis must be {TIMESTAMP_BASIS}")

    start = scene["start_time_local"]
    end = scene["end_time_local"]
    if not isinstance(start, (int, float)) or isinstance(start, bool):
        _error(errors, scene_id, "start_time_local must be numeric")
    if not isinstance(end, (int, float)) or isinstance(end, bool):
        _error(errors, scene_id, "end_time_local must be numeric")
    if (isinstance(start, (int, float)) and not isinstance(start, bool)
            and isinstance(end, (int, float)) and not isinstance(end, bool)):
        if start < 0 or end <= start:
            _error(errors, scene_id, "scene interval must satisfy 0 <= start_time_local < end_time_local")
    if not isinstance(scene["narration_text_exact"], str) or not scene["narration_text_exact"].strip():
        _error(errors, scene_id, "narration_text_exact must be a non-empty exact excerpt")

    channel = scene["channel_id"]
    model = scene.get("visual_model_id")
    modules = scene.get("visual_module_ids", [])
    if not isinstance(modules, list):
        _error(errors, scene_id, "visual_module_ids must be an array")
        modules = []
    if channel in GLOBAL_DOSSIERS_CHANNELS:
        if model not in GLOBAL_DOSSIERS_MODELS:
            _error(errors, scene_id, "Global Dossiers requires one of the five canonical visual_model_id values")
        if "FLAT_VECTOR_2D" in modules and model != "MIXED_MEDIA_MOTION_GRAPHICS":
            _error(errors, scene_id, "FLAT_VECTOR_2D is allowed only inside MIXED_MEDIA_MOTION_GRAPHICS")

    composition = scene["composition"]
    if not isinstance(composition, dict):
        _error(errors, scene_id, "composition must be an object")
        composition = {}
    layers = composition.get("layers", [])
    if not isinstance(layers, list):
        _error(errors, scene_id, "composition.layers must be an array")
        layers = []
    seen_layers: set[str] = set()
    for layer in layers:
        if not isinstance(layer, dict):
            _error(errors, scene_id, "each composition layer must be an object")
            continue
        layer_id = layer.get("layer_id")
        if not isinstance(layer_id, str) or not layer_id:
            _error(errors, scene_id, "each layer requires a non-empty layer_id")
        elif layer_id in seen_layers:
            _error(errors, scene_id, f"duplicate layer_id '{layer_id}'")
        else:
            seen_layers.add(layer_id)
        alpha = layer.get("alpha_status")
        if alpha is not None and (not isinstance(alpha, str) or alpha not in ALPHA_STATES):
            _error(errors, scene_id, f"layer '{layer_id}' has invalid alpha_status")
        relative_path = layer.get("relative_path")
        if relative_path is not None:
            if not isinstance(relative_path, str):
                _error(errors, scene_id, f"layer '{layer_id}' relative_path must be a string or null")
            else:
                candidate = Path(relative_path)
                if candidate.is_absolute() or ".." in candidate.parts:
                    _error(errors, scene_id, f"layer '{layer_id}' has unsafe relative_path")

    approval = scene.get("approval", {})
    if not isinstance(approval, dict):
        if approval is not None:
            _error(errors, scene_id, "approval must be an object")
        approval = {}
    image_status = approval.get("image_status")
    approved_asset = approval.get("approved_image_asset_id")
    approved_hash = approval.get("approved_image_sha256")
    if image_status == "APPROVED":
        if not approved_asset:
            _error(errors, scene_id, "APPROVED image requires approved_image_asset_id")
        if not isinstance(approved_hash, str) or not SHA256.fullmatch(approved_hash):
            _error(errors, scene_id, "APPROVED image requires a valid approved_image_sha256")

    motion = scene["motion"]
    if not isinstance(motion, dict):
        _error(errors, scene_id, "motion must be an object")
        motion = {}
    if motion.get("mode") == "GENERATIVE_VIDEO":
        if image_status != "APPROVED":
            _error(errors, scene_id, "GENERATIVE_VIDEO requires an explicitly APPROVED base image")
        if not approved_asset or motion.get("base_image_asset_id") != approved_asset:
            _error(errors, scene_id, "GENERATIVE_VIDEO base_image_asset_id must match the approved image")
        if not approved_hash or motion.get("base_image_sha256") != approved_hash:
            _error(errors, scene_id, "GENERATIVE_VIDEO base_image_sha256 must match the approved image hash")
        if channel in GLOBAL_DOSSIERS_CHANNELS:
            duration = motion.get("duration_seconds")
            if (not isinstance(duration, (int, float)) or isinstance(duration, bool)
                    or duration <= 0 or duration > 5):
                _error(errors, scene_id, "Global Dossiers generated clip duration must be > 0 and <= 5 seconds")

    criteria = scene["acceptance_criteria"]
    if not isinstance(criteria, list) or not criteria or not all(isinstance(x, str) and x.strip() for x in criteria):
        _error(errors, scene_id, "acceptance_criteria must be a non-empty array of non-empty strings")

    return errors


def validate_document(document: Any) -> list[str]:
    if isinstance(document, list):
        scenes = document
    elif isinstance(document, dict) and isinstance(document.get("scenes"), list):
        scenes = document["scenes"]
    else:
        scenes = [document]

    errors: list[str] = []
    episode_models: dict[str, set[str]] = {}
    seen_scene_ids: set[tuple[str, str]] = set()

    for scene in scenes:
        if not isinstance(scene, dict):
            errors.append("document: each scene must be an object")
            continue
        errors.extend(validate_scene(scene))
        episode_id = str(scene.get("episode_id", ""))
        scene_id = str(scene.get("scene_id", ""))
        key = (episode_id, scene_id)
        if scene_id and key in seen_scene_ids:
            errors.append(f"{scene_id}: duplicate scene_id within episode {episode_id}")
        seen_scene_ids.add(key)
        if scene.get("channel_id") in GLOBAL_DOSSIERS_CHANNELS and scene.get("visual_model_id"):
            episode_models.setdefault(episode_id, set()).add(scene["visual_model_id"])

    for episode_id, models in episode_models.items():
        if len(models) > 1:
            errors.append(f"episode {episode_id}: Global Dossiers model lock violated: {sorted(models)}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON file containing one scene, a scene array or {scenes: [...]}")
    args = parser.parse_args()
    try:
        document = json.loads(args.input.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read JSON input: {exc}")
        return 2
    errors = validate_document(document)
    if errors:
        print(json.dumps({"status": "INVALID", "errors": errors}, indent=2))
        return 1
    print(json.dumps({"status": "VALID", "scene_count": len(document) if isinstance(document, list) else 1}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
