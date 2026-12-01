"""Deterministic Visual Handoff Index builder for B→C delivery packages.

The bridge indexes existing per-scene visual specs. It does not invent layers,
keyframes, camera moves or visual decisions when the Phase B source is incomplete.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path, PurePosixPath
from typing import Any, Iterable


SCHEMA_VERSION = "1.0.0"
STATIC_MOTIONS = {"", "HOLD", "STATIC", "NONE", "CUT"}
STATIC_CAMERAS = {"", "STATIC", "HOLD", "NONE"}
SPEC_ROOT_PREFIXES = (
    "vox_source/plans/visual_specs/",
    "planning/visual_specs/",
    "visual_specs/",
)


class VisualHandoffError(ValueError):
    pass


def _text(value: Any) -> str:
    return "" if value is None else str(value).strip()


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _stable_json_sha256(value: Any) -> str:
    data = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return _sha256_bytes(data)


def _safe_relative(value: str) -> PurePosixPath:
    raw = _text(value).replace("\\", "/")
    if not raw or raw.startswith("/") or (len(raw) > 1 and raw[1] == ":"):
        raise VisualHandoffError(f"Visual spec path is empty or absolute: {value!r}")
    path = PurePosixPath(raw)
    if any(part in {"", ".", ".."} for part in path.parts):
        raise VisualHandoffError(f"Unsafe visual spec path: {value!r}")
    return path


def _normalize_spec_path(value: str) -> PurePosixPath:
    raw = _text(value).replace("\\", "/")
    for prefix in SPEC_ROOT_PREFIXES:
        if raw.startswith(prefix):
            raw = raw[len(prefix):]
            break
    return _safe_relative(raw)


def _scene_duration(row: dict[str, Any]) -> float:
    try:
        start = float(row.get("start_time_local", row.get("start_time", 0)))
        end = float(row.get("end_time_local", row.get("end_time", 0)))
    except (TypeError, ValueError) as exc:
        raise VisualHandoffError(f"Scene {_text(row.get('scene_id'))} has non-numeric time bounds") from exc
    if start < 0 or end <= start:
        raise VisualHandoffError(f"Scene {_text(row.get('scene_id'))} has invalid time bounds")
    return end - start


def _validate_spec(
    spec: dict[str, Any],
    row: dict[str, Any],
    relative_path: str,
) -> tuple[str, list[str], list[str], int, int]:
    errors: list[str] = []
    missing: list[str] = []
    scene_id = _text(row.get("scene_id"))
    composition_id = _text(row.get("composition_id"))
    visual_model_id = _text(row.get("visual_model_id") or row.get("model_id"))

    if spec.get("scene_id") and _text(spec.get("scene_id")) != scene_id:
        errors.append("scene_id does not match scene plan")
    if spec.get("composition_id") and composition_id and _text(spec.get("composition_id")) != composition_id:
        errors.append("composition_id does not match scene plan")
    if spec.get("visual_model_id") and visual_model_id and _text(spec.get("visual_model_id")) != visual_model_id:
        errors.append("visual_model_id does not match scene plan")

    scene_asset_ids = {
        item.strip()
        for item in _text(row.get("asset_ids")).replace("|", ";").replace(",", ";").split(";")
        if item.strip()
    }
    layers = spec.get("layers")
    if not isinstance(layers, list) or not layers:
        missing.append("layers")
        layers = []
    else:
        layer_ids: set[str] = set()
        for index, layer in enumerate(layers, start=1):
            if not isinstance(layer, dict):
                errors.append(f"layer {index} must be an object")
                continue
            layer_id = _text(layer.get("id") or layer.get("layer_id"))
            if not layer_id:
                errors.append(f"layer {index} has no id")
            elif layer_id in layer_ids:
                errors.append(f"duplicate layer id: {layer_id}")
            else:
                layer_ids.add(layer_id)
            if "z_index" in layer:
                try:
                    float(layer["z_index"])
                except (TypeError, ValueError):
                    errors.append(f"layer {layer_id or index} has non-numeric z_index")
            layer_asset_id = _text(layer.get("asset_id"))
            if layer_asset_id and layer_asset_id not in scene_asset_ids:
                errors.append(f"layer {layer_id or index} references asset {layer_asset_id} not assigned to scene")

    keyframes = spec.get("keyframes")
    if not isinstance(keyframes, list):
        missing.append("keyframes")
        keyframes = []
    motion = _text(row.get("motion_type") or row.get("motion_family")).upper()
    camera = _text(row.get("camera_plan") or row.get("camera_spec") or row.get("camera")).upper()
    requires_keyframes = not (motion in STATIC_MOTIONS and camera in STATIC_CAMERAS)
    if requires_keyframes and not keyframes:
        missing.append("keyframes")

    try:
        duration = _scene_duration(row)
    except VisualHandoffError as exc:
        errors.append(str(exc))
        duration = 0.0
    for index, keyframe in enumerate(keyframes, start=1):
        if not isinstance(keyframe, dict):
            errors.append(f"keyframe {index} must be an object")
            continue
        raw_time = keyframe.get("time_seconds", keyframe.get("time"))
        if raw_time is None:
            errors.append(f"keyframe {index} has no time_seconds/time")
            continue
        try:
            value = float(raw_time)
        except (TypeError, ValueError):
            errors.append(f"keyframe {index} has non-numeric time")
            continue
        if value < 0 or value > duration + 0.001:
            errors.append(f"keyframe {index} is outside scene duration")

    for field in ("camera", "motion", "transition"):
        if not isinstance(spec.get(field), dict):
            missing.append(field)
    if not _text(spec.get("composition_type") or spec.get("composition")):
        missing.append("composition_type")

    if errors:
        status = "INVALID"
    elif missing:
        status = "PARTIAL"
    else:
        status = "COMPLETE"
    return status, sorted(set(missing)), errors, len(layers), len(keyframes)


def build_visual_handoff_index(
    scene_rows: Iterable[dict[str, Any]],
    visual_specs_dir: str | Path,
    *,
    episode_id: str,
    visual_model_id: str,
    visual_module_ids: list[str] | None = None,
) -> dict[str, Any]:
    """Index existing scene specs and report missing/incomplete visual handoffs.

    The directory is expected to contain the per-scene JSON files already
    supplied by Phase B. This function never generates or edits those files.
    """
    root = Path(visual_specs_dir).resolve()
    root.mkdir(parents=True, exist_ok=True)
    ordered = sorted(
        [dict(row) for row in scene_rows],
        key=lambda row: (int(row.get("sequence") or 0), _text(row.get("scene_id"))),
    )
    records: list[dict[str, Any]] = []
    seen: set[str] = set()

    for row in ordered:
        scene_id = _text(row.get("scene_id"))
        if not scene_id or scene_id in seen:
            raise VisualHandoffError(f"scene_id is empty or duplicated: {scene_id!r}")
        seen.add(scene_id)
        composition_id = _text(row.get("composition_id"))
        original_path = _text(row.get("visual_spec_path") or row.get("composition_spec_path"))
        candidate_path: Path | None = None
        relative_path: str | None = None
        errors: list[str] = []
        missing: list[str] = []
        spec_hash: str | None = None
        layer_count = 0
        keyframe_count = 0
        spec: dict[str, Any] = {}

        try:
            if original_path:
                relative = _normalize_spec_path(original_path)
            elif composition_id:
                relative = _safe_relative(composition_id + ".json")
            else:
                relative = None
                missing.append("composition_id_or_visual_spec_path")
            if relative is not None:
                candidate_path = (root / Path(*relative.parts)).resolve()
                if root not in candidate_path.parents:
                    raise VisualHandoffError(f"Visual spec path escapes visual_specs_dir: {relative}")
                relative_path = relative.as_posix()
        except VisualHandoffError as exc:
            errors.append(str(exc))

        if candidate_path is None or not candidate_path.is_file():
            if not errors:
                missing.append("visual_spec_file")
            status = "INVALID" if errors else "MISSING"
        else:
            try:
                raw = candidate_path.read_bytes()
                spec = json.loads(raw.decode("utf-8-sig"))
                if not isinstance(spec, dict):
                    raise VisualHandoffError("visual spec JSON must be an object")
                spec_hash = _sha256_bytes(raw)
                status, spec_missing, spec_errors, layer_count, keyframe_count = _validate_spec(
                    spec, row, relative_path or candidate_path.name
                )
                missing.extend(spec_missing)
                errors.extend(spec_errors)
            except (OSError, UnicodeDecodeError, json.JSONDecodeError, VisualHandoffError) as exc:
                status = "INVALID"
                errors.append(str(exc))

        records.append({
            "scene_id": scene_id,
            "chapter_id": _text(row.get("chapter_id")),
            "sequence": row.get("sequence"),
            "composition_id": composition_id or None,
            "visual_spec_path": relative_path if status in {"COMPLETE", "PARTIAL"} else None,
            "visual_spec_sha256": spec_hash,
            "source_scene_fields_sha256": _stable_json_sha256(row),
            "spec_status": status,
            "layer_count": layer_count,
            "keyframe_count": keyframe_count,
            "missing_fields": sorted(set(missing)),
            "errors": errors,
            "asset_ids": [
                item.strip() for item in _text(row.get("asset_ids")).replace("|", ";").replace(",", ";").split(";")
                if item.strip()
            ],
            "visual_function": _text(row.get("visual_function")),
            "visual_claim": _text(row.get("visual_claim")),
            "visual_description": _text(row.get("visual_description")),
            "motion_type": _text(row.get("motion_type")),
            "camera_plan": _text(row.get("camera_plan")),
            "transition": _text(row.get("transition")),
        })

    counts = {
        "complete_spec_count": sum(item["spec_status"] == "COMPLETE" for item in records),
        "partial_spec_count": sum(item["spec_status"] == "PARTIAL" for item in records),
        "missing_spec_count": sum(item["spec_status"] == "MISSING" for item in records),
        "invalid_spec_count": sum(item["spec_status"] == "INVALID" for item in records),
    }
    if counts["invalid_spec_count"]:
        overall = "INVALID"
    elif counts["missing_spec_count"]:
        overall = "MISSING"
    elif counts["partial_spec_count"]:
        overall = "PARTIAL"
    else:
        overall = "COMPLETE"

    return {
        "schema_version": SCHEMA_VERSION,
        "episode_id": episode_id,
        "visual_model_id": visual_model_id,
        "visual_module_ids": sorted(set(visual_module_ids or [])),
        "timestamp_basis": "CHAPTER_LOCAL_SECONDS",
        "scenes": records,
        "summary": {
            "status": overall,
            "scene_count": len(records),
            **counts,
            "visual_handoff_ready": overall == "COMPLETE",
        },
    }
