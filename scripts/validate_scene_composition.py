#!/usr/bin/env python3
"""Validate the proposed engine-neutral scene-composition schema and cross-scene invariants.

This is an optional design-time gate. It does not replace the active B-to-C
v1.1.0 importer/preflight, measure audio, approve assets, or execute media.
The validator implements the JSON Schema keywords used by the checked-in
scene-composition schema using only the Python standard library.
"""

from __future__ import annotations

import argparse
from datetime import datetime
import json
import re
import sys
from pathlib import Path
from typing import Any

SCHEMA_PATH = (
    Path(__file__).resolve().parents[1]
    / "TOOL_CONTRACTS"
    / "schemas"
    / "scene-composition.v1.2.1.schema.json"
)
GLOBAL_DOSSIERS_MODELS = {
    "ARCHIVAL_INVESTIGATION",
    "CARTOGRAPHIC_EDITORIAL",
    "PAPER_COLLAGE_DOCUMENTARY",
    "MIXED_MEDIA_MOTION_GRAPHICS",
    "CINEMATIC_PAPER_DIORAMA",
}
TIMESTAMP_BASIS = "CHAPTER_LOCAL_SECONDS"
SHA256 = re.compile(r"^[a-fA-F0-9]{64}$")


def _error(errors: list[str], scene_id: str, message: str) -> None:
    errors.append(f"{scene_id}: {message}")


def _matches_type(value: Any, expected: str) -> bool:
    if expected == "object":
        return isinstance(value, dict)
    if expected == "array":
        return isinstance(value, list)
    if expected == "string":
        return isinstance(value, str)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "null":
        return value is None
    return True


def _schema_errors(
    value: Any,
    schema: dict[str, Any],
    path: str = "$",
    root_schema: dict[str, Any] | None = None,
) -> list[str]:
    """Validate the repository's JSON Schema subset, including local JSON pointers."""
    if root_schema is None:
        root_schema = schema
    if "$ref" in schema:
        pointer = schema["$ref"]
        if not isinstance(pointer, str) or not pointer.startswith("#/"):
            return [f"{path}: unsupported schema reference {pointer!r}"]
        target: Any = root_schema
        try:
            for part in pointer[2:].split("/"):
                target = target[part.replace("~1", "/").replace("~0", "~")]
        except (KeyError, TypeError):
            return [f"{path}: unresolved schema reference {pointer!r}"]
        return _schema_errors(value, target, path, root_schema)
    errors: list[str] = []
    expected = schema.get("type")
    if expected is not None:
        accepted = expected if isinstance(expected, list) else [expected]
        if not any(_matches_type(value, item) for item in accepted):
            return [f"{path}: expected type {' or '.join(accepted)}"]

    if "const" in schema and value != schema["const"]:
        errors.append(f"{path}: must equal {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: value {value!r} is not in the allowed enum")
    if isinstance(value, str):
        if "minLength" in schema and len(value) < schema["minLength"]:
            errors.append(f"{path}: length must be >= {schema['minLength']}")
        if "pattern" in schema and re.search(schema["pattern"], value) is None:
            errors.append(f"{path}: value does not match required pattern")
        if schema.get("format") == "date-time":
            try:
                datetime.fromisoformat(value.replace("Z", "+00:00"))
            except ValueError:
                errors.append(f"{path}: expected ISO 8601 date-time")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{path}: must be >= {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(f"{path}: must be <= {schema['maximum']}")
        if "exclusiveMinimum" in schema and value <= schema["exclusiveMinimum"]:
            errors.append(f"{path}: must be > {schema['exclusiveMinimum']}")
        if "exclusiveMaximum" in schema and value >= schema["exclusiveMaximum"]:
            errors.append(f"{path}: must be < {schema['exclusiveMaximum']}")
    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            errors.append(f"{path}: requires at least {schema['minItems']} items")
        if schema.get("uniqueItems"):
            serialized = [json.dumps(item, sort_keys=True, ensure_ascii=False) for item in value]
            if len(serialized) != len(set(serialized)):
                errors.append(f"{path}: items must be unique")
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for index, item in enumerate(value):
                errors.extend(_schema_errors(item, item_schema, f"{path}[{index}]", root_schema))
    if isinstance(value, dict):
        for required in schema.get("required", []):
            if required not in value:
                errors.append(f"{path}: missing required field '{required}'")
        properties = schema.get("properties", {})
        for key, item in value.items():
            if key in properties:
                errors.extend(_schema_errors(item, properties[key], f"{path}.{key}", root_schema))
            elif schema.get("additionalProperties") is False:
                errors.append(f"{path}: unknown field '{key}'")
            elif isinstance(schema.get("additionalProperties"), dict):
                errors.extend(_schema_errors(item, schema["additionalProperties"], f"{path}.{key}", root_schema))
    return errors


def validate_scene(scene: dict[str, Any], schema: dict[str, Any] | None = None) -> list[str]:
    errors: list[str] = []
    scene_id = str(scene.get("scene_id", "<missing-scene-id>"))
    if schema is None:
        schema = load_schema()
    errors.extend(_schema_errors(scene, schema))
    start, end = scene.get("start_time_local"), scene.get("end_time_local")
    if (isinstance(start, (int, float)) and not isinstance(start, bool)
            and isinstance(end, (int, float)) and not isinstance(end, bool)
            and (start < 0 or end <= start)):
        _error(errors, scene_id, "scene interval must satisfy 0 <= start_time_local < end_time_local")

    channel = scene.get("channel_id")
    model = scene.get("visual_model_id")
    modules = scene.get("visual_module_ids", [])
    if not isinstance(modules, list):
        _error(errors, scene_id, "visual_module_ids must be an array")
        modules = []
    # The canonical five-model IDs are the Global Dossiers model catalog.
    # Channel identity itself is never guessed from a model name.
    is_global_dossiers_model = model in GLOBAL_DOSSIERS_MODELS
    if is_global_dossiers_model and "FLAT_VECTOR_2D" in modules and model != "MIXED_MEDIA_MOTION_GRAPHICS":
        _error(errors, scene_id, "FLAT_VECTOR_2D is allowed only inside MIXED_MEDIA_MOTION_GRAPHICS")

    composition = scene.get("composition", {})
    if isinstance(composition, dict):
        layers = composition.get("layers", [])
        if isinstance(layers, list):
            seen_layers: set[str] = set()
            for layer in layers:
                if not isinstance(layer, dict):
                    continue
                layer_id = layer.get("layer_id")
                if isinstance(layer_id, str) and layer_id:
                    if layer_id in seen_layers:
                        _error(errors, scene_id, f"duplicate layer_id '{layer_id}'")
                    seen_layers.add(layer_id)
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
        approval = {}
    image_status = approval.get("image_status")
    approved_asset = approval.get("approved_image_asset_id")
    approved_hash = approval.get("approved_image_sha256")

    motion = scene.get("motion", {})
    if not isinstance(motion, dict):
        motion = {}
    if motion.get("mode") == "GENERATIVE_VIDEO":
        if image_status != "APPROVED":
            _error(errors, scene_id, "GENERATIVE_VIDEO requires an explicitly APPROVED base image")
        if not approved_asset or motion.get("base_image_asset_id") != approved_asset:
            _error(errors, scene_id, "GENERATIVE_VIDEO base_image_asset_id must match the approved image")
        if not approved_hash or motion.get("base_image_sha256") != approved_hash:
            _error(errors, scene_id, "GENERATIVE_VIDEO base_image_sha256 must match the approved image hash")
        if is_global_dossiers_model:
            duration = motion.get("duration_seconds")
            if (not isinstance(duration, (int, float)) or isinstance(duration, bool)
                    or duration <= 0 or duration > 5):
                _error(errors, scene_id, "Global Dossiers generated clip duration must be > 0 and <= 5 seconds")

    # Keep the schema errors in the final result and avoid treating missing
    # containers as executable values.
    return errors


def load_schema() -> dict[str, Any]:
    try:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"cannot load scene-composition schema at {SCHEMA_PATH}: {exc}") from exc
    if not isinstance(schema, dict):
        raise RuntimeError("scene-composition schema root must be a JSON object")
    return schema


def validate_document(document: Any, schema: dict[str, Any] | None = None) -> list[str]:
    schema = schema or load_schema()
    envelope: dict[str, Any] = {}
    if isinstance(document, list):
        scenes = document
    elif isinstance(document, dict) and isinstance(document.get("scenes"), list):
        scenes = document["scenes"]
        envelope = document
    else:
        scenes = [document]

    errors: list[str] = []
    if envelope:
        for key in ("episode_id", "channel_id", "source_handoff_id"):
            if not isinstance(envelope.get(key), str) or not envelope[key].strip():
                errors.append(f"document: episode envelope requires non-empty {key}")
    episode_models: dict[str, set[str]] = {}
    episode_channels: dict[str, set[str]] = {}
    seen_scene_ids: set[tuple[str, str]] = set()
    seen_sequences: set[tuple[str, str, int]] = set()
    intervals: dict[tuple[str, str], list[tuple[float, float, str]]] = {}

    for scene in scenes:
        if not isinstance(scene, dict):
            errors.append("document: each scene must be an object")
            continue
        errors.extend(validate_scene(scene, schema))
        episode_id = str(scene.get("episode_id", ""))
        chapter_id = str(scene.get("chapter_id", ""))
        scene_id = str(scene.get("scene_id", ""))
        channel_id = str(scene.get("channel_id", ""))
        if episode_id:
            episode_channels.setdefault(episode_id, set()).add(channel_id)
        if envelope:
            for key in ("episode_id", "channel_id", "source_handoff_id"):
                if scene.get(key) != envelope.get(key):
                    errors.append(
                        f"{scene_id}: {key} does not match the episode handoff envelope"
                    )
        key = (episode_id, scene_id)
        if scene_id and key in seen_scene_ids:
            errors.append(f"{scene_id}: duplicate scene_id within episode {episode_id}")
        seen_scene_ids.add(key)

        sequence = scene.get("sequence")
        if isinstance(sequence, int) and not isinstance(sequence, bool):
            seq_key = (episode_id, chapter_id, sequence)
            if seq_key in seen_sequences:
                errors.append(f"{scene_id}: duplicate sequence {sequence} within chapter {chapter_id}")
            seen_sequences.add(seq_key)

        start, end = scene.get("start_time_local"), scene.get("end_time_local")
        if (isinstance(start, (int, float)) and not isinstance(start, bool)
                and isinstance(end, (int, float)) and not isinstance(end, bool)
                and end > start):
            intervals.setdefault((episode_id, chapter_id), []).append((float(start), float(end), scene_id))

        model = scene.get("visual_model_id")
        if model in GLOBAL_DOSSIERS_MODELS:
            episode_models.setdefault(episode_id, set()).add(model)

    for episode_id, channels in episode_channels.items():
        if len(channels) > 1:
            errors.append(f"episode {episode_id}: channel_id drift detected: {sorted(channels)}")

    for (episode_id, chapter_id), chapter_intervals in intervals.items():
        ordered = sorted(chapter_intervals)
        for previous, current in zip(ordered, ordered[1:]):
            if current[0] < previous[1]:
                errors.append(
                    f"{current[2]}: overlaps {previous[2]} in chapter {chapter_id} "
                    f"({episode_id})"
                )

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
        schema = load_schema()
    except (OSError, json.JSONDecodeError, RuntimeError) as exc:
        print(f"ERROR: cannot read validator input/schema: {exc}")
        return 2
    errors = validate_document(document, schema)
    scene_count = (
        len(document) if isinstance(document, list)
        else len(document["scenes"]) if isinstance(document, dict) and isinstance(document.get("scenes"), list)
        else 1
    )
    if errors:
        print(json.dumps({"status": "INVALID", "scene_count": scene_count, "errors": errors}, indent=2))
        return 1
    print(json.dumps({"status": "VALID", "scene_count": scene_count}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
