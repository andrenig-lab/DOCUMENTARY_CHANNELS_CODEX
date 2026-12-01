"""Translate approved Phase B scene specs into the existing FASE C visual_specs format.

This adapter writes one engine-neutral runtime spec JSON per scene plus a
scene-to-file mapping consumed by the patched Execution Core. It preserves the
complete Phase B scene object and never derives creative decisions from prose.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict, dataclass, field
import json
import math
import os
from pathlib import Path
import re
import tempfile
from typing import Any, Iterable


VERSION = "1.0.0"
CAMERA_FAMILIES = {
    "STATIC", "PAN", "TILT", "ZOOM", "DOLLY", "ORBIT", "TRACK",
    "PARALLAX", "HANDHELD", "CUSTOM", "HOLD",
}
TRANSITION_FAMILIES = {
    "CUT": "CUT",
    "MATCH_CUT": "MATCH_CUT",
    "DISSOLVE": "DISSOLVE",
    "EDITORIAL_WIPE": "WIPE",
    "CONTINUITY": "CUSTOM",
}


@dataclass
class RuntimeVisualSpecPreparation:
    accepted: bool
    status: str
    visual_specs_dir: str
    mapping_path: str
    scene_count: int = 0
    mapping_report: list[dict[str, Any]] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


def _text(value: Any) -> str:
    return "" if value is None else str(value).strip()


def _number_equal(left: Any, right: Any) -> bool:
    try:
        return math.isclose(float(left), float(right), rel_tol=0, abs_tol=1e-6)
    except (TypeError, ValueError):
        return False


def _split_ids(value: Any) -> list[str]:
    if isinstance(value, list):
        return [_text(item) for item in value if _text(item)]
    raw = _text(value)
    if not raw:
        return []
    if raw.startswith("["):
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, list):
                return [_text(item) for item in parsed if _text(item)]
        except json.JSONDecodeError:
            pass
    return [part.strip() for part in raw.replace("|", ";").replace(",", ";").split(";") if part.strip()]


def _index(rows: Iterable[dict[str, Any]], label: str, key_field: str = "scene_id") -> tuple[dict[str, dict[str, Any]], list[str]]:
    result: dict[str, dict[str, Any]] = {}
    errors: list[str] = []
    for row_number, row in enumerate(rows, start=2):
        if not isinstance(row, dict):
            errors.append(f"{label} row {row_number}: expected object")
            continue
        key = _text(row.get(key_field))
        if not key:
            errors.append(f"{label} row {row_number}: missing identifier")
            continue
        if key in result:
            errors.append(f"{label} row {row_number}: duplicate identifier {key}")
            continue
        result[key] = row
    return result, errors


def _camera_moves(camera: dict[str, Any]) -> bool:
    frames = camera.get("keyframes", [])
    if len(frames) < 2:
        return False
    first = frames[0]
    return any(
        frame.get("position") != first.get("position")
        or frame.get("rotation_degrees") != first.get("rotation_degrees")
        or frame.get("zoom") != first.get("zoom")
        for frame in frames[1:]
    )


def _camera_family(source_row: dict[str, Any], camera: dict[str, Any]) -> tuple[str, list[str]]:
    explicit = _text(source_row.get("camera_plan")).upper()
    moving = _camera_moves(camera)
    if explicit in CAMERA_FAMILIES:
        if explicit in {"STATIC", "HOLD"} and moving:
            return "", ["camera_plan declares STATIC/HOLD but structured camera keyframes move"]
        return explicit, []
    if explicit:
        return "CUSTOM", []
    return ("CUSTOM" if moving else "STATIC"), []


def _transition_family(transition: dict[str, Any]) -> tuple[str, list[str]]:
    status = transition.get("status")
    if status == "NOT_REQUIRED":
        return "CUT", []
    if status == "BLOCKED":
        return "", ["transition is BLOCKED"]
    raw_type = transition.get("type")
    family = TRANSITION_FAMILIES.get(raw_type)
    if not family:
        return "", [f"unsupported structured transition type: {raw_type!r}"]
    return family, []


def _keyframes(scene: dict[str, Any]) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    camera = scene["camera"]
    for index, frame in enumerate(camera.get("keyframes", [])):
        result.append({
            "time_seconds": frame["time_seconds"],
            "target_type": "CAMERA",
            "target_id": "CAMERA_MAIN",
            "transform": {
                "position": deepcopy(frame["position"]),
                "rotation_degrees": deepcopy(frame["rotation_degrees"]),
                "zoom": frame["zoom"],
            },
            "interpolation": frame["interpolation"],
            "easing": frame.get("easing"),
            "source_path": f"camera.keyframes[{index}]",
            "source_keyframe": deepcopy(frame),
        })
    for layer in scene["layers"]:
        for index, frame in enumerate(layer.get("keyframes", [])):
            result.append({
                "time_seconds": frame["time_seconds"],
                "target_type": "LAYER",
                "target_id": layer["layer_id"],
                "transform": deepcopy(frame["transform"]),
                "interpolation": frame["interpolation"],
                "easing": frame.get("easing"),
                "source_path": f"layers[{layer['layer_id']}].keyframes[{index}]",
                "source_keyframe": deepcopy(frame),
            })
    return result


def _required_capabilities(scene: dict[str, Any]) -> list[str]:
    required: set[str] = set()
    spatial = scene["spatial_mode"]
    camera = scene["camera"]
    if spatial == "2.5D":
        required.update({"FEATURE:DEPTH_LAYERS", "FEATURE:PARALLAX", "FEATURE:OCCLUSION"})
    elif spatial == "3D":
        required.update({"FEATURE:DEPTH_LAYERS", "FEATURE:3D_GEOMETRY", "FEATURE:3D_CAMERA", "FEATURE:OCCLUSION"})
    if camera.get("projection") == "PERSPECTIVE":
        required.add("FEATURE:PERSPECTIVE_CAMERA")
    if scene.get("text_overlays_status") == "SPECIFIED":
        required.add("FEATURE:TEXT_OVERLAYS")
    if scene.get("transition", {}).get("type") == "EDITORIAL_WIPE":
        required.add("FEATURE:EDITORIAL_WIPE")
    if scene.get("transition", {}).get("mask_asset_id"):
        required.add("FEATURE:MASKS")
    for layer in scene["layers"]:
        if layer.get("alpha_mode") == "MASK_ASSET" or layer.get("mask_asset_id"):
            required.add("FEATURE:MASKS")
        if layer.get("alpha_mode") == "SOURCE_ALPHA":
            required.add("FEATURE:ALPHA_COMPOSITING")
        if layer.get("depth") is not None:
            required.add("FEATURE:DEPTH_LAYERS")
        if layer.get("keyframes"):
            required.add("FEATURE:LAYER_KEYFRAMES")
    if len(camera.get("keyframes", [])) > 1 and _camera_moves(camera):
        required.add("FEATURE:CAMERA_KEYFRAMES")
    return sorted(required)


def _atomic_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", newline="", dir=path.parent, delete=False
    ) as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
        temporary = Path(stream.name)
    os.replace(temporary, path)


def prepare_runtime_visual_specs(
    sidecar: dict[str, Any],
    source_scene_rows: Iterable[dict[str, Any]],
    asset_rows: Iterable[dict[str, Any]],
    handoff_envelope: dict[str, Any],
    output_dir: str | Path,
    *,
    expected_visual_model_id: str,
    asset_scene_links: Iterable[dict[str, Any]] = (),
    mapping_path: str | Path | None = None,
) -> RuntimeVisualSpecPreparation:
    """Create per-scene visual_specs JSON and an Execution Core scene mapping.

    The full JSON Schema validator must be run first with the same handoff,
    scene plan and asset manifest. This function repeats provenance, scene,
    timing, approval and asset-to-scene checks at the runtime adapter boundary.
    """
    output = Path(output_dir).expanduser().resolve()
    errors: list[str] = []
    if not isinstance(sidecar, dict) or not isinstance(handoff_envelope, dict):
        return RuntimeVisualSpecPreparation(False, "BLOCKED", str(output), "", errors=["sidecar and handoff must be JSON objects"])

    expected = {
        "episode_id": _text(handoff_envelope.get("episode_id")),
        "channel_id": _text(handoff_envelope.get("channel_id")),
        "source_handoff_id": _text(handoff_envelope.get("handoff_id")),
        "visual_model_id": expected_visual_model_id,
    }
    for key, value in expected.items():
        if not value or sidecar.get(key) != value:
            errors.append(f"sidecar {key} does not match authoritative handoff/model")
    if sidecar.get("schema_version") != "1.0.1":
        errors.append("sidecar schema_version must be 1.0.1; explicit composition_type is required for runtime preparation")
    if handoff_envelope.get("from_phase") != "A" or handoff_envelope.get("to_phase") != "B":
        errors.append("handoff must declare from_phase=A and to_phase=B")
    if handoff_envelope.get("editorial_package_status") != "APPROVED_FOR_PHASE_B":
        errors.append("handoff must be APPROVED_FOR_PHASE_B")

    source_by_id, source_errors = _index(source_scene_rows, "scene_plan_v2")
    asset_by_id, asset_errors = _index(asset_rows, "asset_manifest", "asset_id")
    errors.extend(source_errors + asset_errors)
    spec_rows = sidecar.get("scenes")
    if not isinstance(spec_rows, list) or not spec_rows:
        errors.append("sidecar scenes must be a non-empty list")
        spec_rows = []
    spec_by_id, spec_errors = _index(spec_rows, "scene_visual_specs")
    errors.extend(spec_errors)

    links: set[tuple[str, str]] = set()
    for aid, row in asset_by_id.items():
        for sid in _split_ids(row.get("scene_id")) + _split_ids(row.get("scene_ids")):
            links.add((aid, sid))
    for link in asset_scene_links:
        if isinstance(link, dict):
            aid, sid = _text(link.get("asset_id")), _text(link.get("scene_id"))
            if aid and sid:
                links.add((aid, sid))

    source_ids, spec_ids = set(source_by_id), set(spec_by_id)
    for missing in sorted(source_ids - spec_ids):
        errors.append(f"missing structured visual spec for source scene {missing}")
    for extra in sorted(spec_ids - source_ids):
        errors.append(f"unknown sidecar scene_id {extra}")

    scene_mappings: list[dict[str, Any]] = []
    runtime_specs: dict[str, dict[str, Any]] = {}
    for scene_id in sorted(source_ids & spec_ids):
        source, scene = source_by_id[scene_id], spec_by_id[scene_id]
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", scene_id) or ".." in scene_id:
            errors.append(f"{scene_id}: unsafe scene_id for runtime spec filename")
            continue
        if _text(source.get("chapter_id")) != _text(scene.get("chapter_id")):
            errors.append(f"{scene_id}: chapter_id differs from canonical scene plan")
        for field_name in ("start_time_local", "end_time_local"):
            if not _number_equal(source.get(field_name), scene.get(field_name)):
                errors.append(f"{scene_id}: {field_name} differs from canonical scene plan")
        if _text(source.get("model_id")) != expected_visual_model_id:
            errors.append(f"{scene_id}: source model_id differs from locked episode model")
        if scene.get("spec_status") != "APPROVED_FOR_PHASE_C":
            errors.append(f"{scene_id}: spec is not APPROVED_FOR_PHASE_C")
        if not _text(scene.get("spec_approval_ref")):
            errors.append(f"{scene_id}: spec_approval_ref is required")
        composition_type = _text(scene.get("composition_type")).upper()
        if composition_type in {"", "REQUIRED_EXPLICIT_VALUE", "TBD", "TODO", "UNKNOWN", "UNSET", "NONE", "NULL"}:
            errors.append(f"{scene_id}: explicit composition_type is required and must not be a placeholder; it cannot be inferred from composition_id or prose")
        if scene.get("text_overlays_status") == "BLOCKED":
            errors.append(f"{scene_id}: text overlays are BLOCKED")
        if scene.get("text_overlays_status") == "SPECIFIED" and not scene.get("text_overlays"):
            errors.append(f"{scene_id}: SPECIFIED text status requires overlays")
        if scene.get("text_overlays_status") == "NOT_REQUIRED" and scene.get("text_overlays"):
            errors.append(f"{scene_id}: NOT_REQUIRED text status cannot contain overlays")

        referenced_assets: set[str] = set()
        for layer in scene.get("layers", []):
            aid = _text(layer.get("asset_id"))
            if aid:
                referenced_assets.add(aid)
            mask = _text(layer.get("mask_asset_id"))
            if mask:
                referenced_assets.add(mask)
        transition_mask = _text(scene.get("transition", {}).get("mask_asset_id"))
        if transition_mask:
            referenced_assets.add(transition_mask)
        for aid in sorted(referenced_assets):
            if aid not in asset_by_id:
                errors.append(f"{scene_id}: asset {aid} is absent from asset manifest")
            if (aid, scene_id) not in links:
                errors.append(f"{scene_id}: asset {aid} is not linked to this scene in asset manifest")

        camera_family, camera_errors = _camera_family(source, scene["camera"])
        transition_family, transition_errors = _transition_family(scene["transition"])
        errors.extend(f"{scene_id}: {message}" for message in camera_errors + transition_errors)
        if camera_errors or transition_errors:
            continue

        runtime_spec = {
            "scene_id": scene_id,
            "runtime_visual_spec_version": VERSION,
            "composition_type": scene.get("composition_type"),
            "layers": deepcopy(scene["layers"]),
            "camera": deepcopy(scene["camera"]),
            "motion": {
                "intent_type": _text(source.get("motion_type")) or "HOLD",
                "rationale": _text(source.get("motion_rationale")),
                "animation_plan_refs": deepcopy(scene.get("source_intent", {}).get("animation_plan_refs", [])),
            },
            "transition": deepcopy(scene["transition"]),
            "keyframes": _keyframes(scene),
            "text_overlays": deepcopy(scene.get("text_overlays", [])),
            "text_overlays_status": scene.get("text_overlays_status"),
            "spatial_mode": scene["spatial_mode"],
            "coordinate_space": scene["coordinate_space"],
            "required_engine_capabilities": _required_capabilities(scene),
            "structured_visual_spec": deepcopy(scene),
            "source_intent": deepcopy(scene.get("source_intent", {})),
            "provenance": {
                "episode_id": expected["episode_id"],
                "channel_id": expected["channel_id"],
                "source_handoff_id": expected["source_handoff_id"],
                "visual_model_id": expected["visual_model_id"],
                "spec_approval_ref": scene["spec_approval_ref"],
            },
        }
        filename = f"{scene_id}.json"
        runtime_specs[filename] = runtime_spec
        scene_mappings.append({
            "scene_id": scene_id,
            "chapter_id": _text(scene.get("chapter_id")),
            "start_time_local": scene.get("start_time_local"),
            "end_time_local": scene.get("end_time_local"),
            "runtime_spec_file": filename,
            "camera_family": camera_family,
            "transition_family": transition_family,
        })

    if errors:
        return RuntimeVisualSpecPreparation(False, "BLOCKED", str(output), "", errors=errors)
    if output.exists() and any(output.iterdir()):
        return RuntimeVisualSpecPreparation(
            False, "BLOCKED", str(output), "",
            errors=["visual_specs output directory must be empty to prevent stale runtime specs"],
        )
    output.mkdir(parents=True, exist_ok=True)
    for filename, data in runtime_specs.items():
        _atomic_json(output / filename, data)

    mapping_file = Path(mapping_path).expanduser().resolve() if mapping_path else output.parent / "runtime_visual_spec_mapping.json"
    mapping = {
        "schema_version": "1.0.0",
        "adapter_version": VERSION,
        "status": "RUNTIME_VISUAL_SPECS_PREPARED_NOT_EXECUTED",
        "episode_id": expected["episode_id"],
        "channel_id": expected["channel_id"],
        "source_handoff_id": expected["source_handoff_id"],
        "visual_model_id": expected["visual_model_id"],
        "scene_count": len(scene_mappings),
        "scenes": scene_mappings,
    }
    _atomic_json(mapping_file, mapping)
    return RuntimeVisualSpecPreparation(
        True,
        "RUNTIME_VISUAL_SPECS_PREPARED_NOT_EXECUTED",
        str(output),
        str(mapping_file),
        scene_count=len(scene_mappings),
        mapping_report=scene_mappings,
    )


def preparation_to_dict(result: RuntimeVisualSpecPreparation) -> dict[str, Any]:
    return asdict(result)
