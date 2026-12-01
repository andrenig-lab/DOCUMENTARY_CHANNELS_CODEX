"""Fail-closed bridge from Execution Core composition manifests to the Pillow/FFmpeg renderer.

This module prepares a renderer-facing visual plan only. It never renders,
approves assets, clears rights, or silently approximates unsupported features.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict, dataclass, field
import hashlib
import json
import math
from pathlib import Path
from typing import Any

from .vox_bc_v1_1 import VoxDelivery, VoxDeliveryError, validate_delivery

VERSION = "0.1.0"
SYNTHETIC = "SYNTHETIC_TEST_ONLY_NOT_A_REAL_EPISODE"
MODELS = {
    "ARCHIVAL_INVESTIGATION", "CARTOGRAPHIC_EDITORIAL",
    "PAPER_COLLAGE_DOCUMENTARY", "MIXED_MEDIA_MOTION_GRAPHICS",
    "CINEMATIC_PAPER_DIORAMA",
}
CAMERAS = {"STATIC", "HOLD", "NONE", "NONE_GENERATIVE", "FIXED"}
MOTIONS = {"HOLD", "STATIC", "NONE", "NONE_GENERATIVE"}


@dataclass
class BridgeResult:
    status: str
    render_ready: bool
    renderer_visual_plan: dict[str, Any] | None = None
    blocking_issues: list[dict[str, Any]] = field(default_factory=list)
    warnings: list[dict[str, Any]] = field(default_factory=list)
    source_hashes: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class RendererBridgeError(ValueError):
    pass


def _issue(code: str, message: str, scene_id: str | None = None, **extra: Any) -> dict[str, Any]:
    result = {"code": code, "message": message}
    if scene_id is not None:
        result["scene_id"] = scene_id
    result.update(extra)
    return result


def _finite(value: Any) -> bool:
    try:
        return math.isfinite(float(value))
    except (TypeError, ValueError):
        return False


def _hash_json(value: dict[str, Any]) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _assets(registry: dict[str, Any]) -> dict[str, dict[str, Any]]:
    rows = registry.get("assets")
    if not isinstance(rows, list):
        raise RendererBridgeError("asset_registry.assets must be a list")
    result = {}
    for row in rows:
        if not isinstance(row, dict):
            raise RendererBridgeError("asset registry contains a non-object asset")
        aid = str(row.get("asset_id") or "").strip()
        if not aid or aid in result:
            raise RendererBridgeError(f"missing or duplicate asset_id: {aid!r}")
        result[aid] = row
    return result


def _asset_issues(aid: str, asset: dict[str, Any]) -> list[dict[str, Any]]:
    issues = []
    if asset.get("render_eligible") is not True:
        issues.append(_issue("ASSET_NOT_RENDER_ELIGIBLE", f"Asset {aid} is not render eligible"))
    if asset.get("hash_verified") is not True:
        issues.append(_issue("ASSET_HASH_NOT_VERIFIED", f"Asset {aid} hash is not verified"))
    if asset.get("approval_integrity") != "CONTENT_HASH_VERIFIED":
        issues.append(_issue("ASSET_APPROVAL_NOT_CONTENT_BOUND", f"Asset {aid} approval is not content-bound"))
    if str(asset.get("license_status") or "").upper() in {
        "", "TEST_ONLY", "UNKNOWN", "PENDING", "BLOCKED", "UNVERIFIED", "NOT_CLEARED"
    }:
        issues.append(_issue("ASSET_RIGHTS_UNRESOLVED", f"Asset {aid} rights status is unresolved"))
    digest = str(asset.get("sha256") or "")
    if len(digest) != 64 or any(c not in "0123456789abcdefABCDEF" for c in digest):
        issues.append(_issue("ASSET_HASH_INVALID", f"Asset {aid} has an invalid SHA-256"))
    return issues


def _map_layer(layer: dict[str, Any], sid: str) -> tuple[dict[str, Any] | None, list[dict[str, Any]]]:
    issues = []
    lid = str(layer.get("layer_id") or "")
    if not lid:
        issues.append(_issue("LAYER_ID_MISSING", "Layer has no layer_id", sid))
    alpha_mode = layer.get("alpha_mode")
    if alpha_mode not in {None, "OPAQUE"}:
        issues.append(_issue("LAYER_ALPHA_MODE_UNSUPPORTED", f"Alpha mode {alpha_mode} requires byte-level alpha or mask execution not proven by this renderer", sid, layer_id=lid))
    if layer.get("mask_asset_id") or layer.get("role") == "MASK":
        issues.append(_issue("LAYER_MASK_UNSUPPORTED", "Mask assets and mask roles are not executed by this renderer", sid, layer_id=lid))
    if layer.get("depth") is not None or layer.get("depth_unit") is not None or layer.get("role") == "DEPTH_MAP":
        issues.append(_issue("LAYER_DEPTH_UNSUPPORTED", "Depth/depth-map semantics are not executed by this 2D renderer", sid, layer_id=lid))
    if layer.get("source_type") == "VIDEO":
        issues.append(_issue("VIDEO_LAYER_UNSUPPORTED", "Video layers are not equivalent to the renderer's separate scene-animation asset path", sid, layer_id=lid))
    if layer.get("constraints"):
        issues.append(_issue("LAYER_CONSTRAINTS_UNSUPPORTED", "Layer constraints have no renderer implementation", sid, layer_id=lid))
    if layer.get("asset_id") and not layer.get("fit"):
        issues.append(_issue("LAYER_FIT_POLICY_UNSPECIFIED", "Phase B v1.0.1 has no fit field; renderer defaults cannot be silently selected", sid, layer_id=lid))
    if isinstance(layer.get("transform"), dict):
        issues.append(_issue(
            "LAYER_TRANSFORM_UNSUPPORTED",
            "Nested transform/anchor cannot be mapped losslessly by the current Pillow renderer",
            sid, layer_id=lid,
        ))
    frames = layer.get("keyframes") or []
    if frames:
        static_pose = (
            isinstance(frames, list) and len(frames) == 1
            and isinstance(frames[0], dict) and _finite(frames[0].get("time_seconds"))
            and abs(float(frames[0]["time_seconds"])) <= 1e-9
            and isinstance(layer.get("transform"), dict)
            and frames[0].get("transform") == layer.get("transform")
        )
        if not static_pose:
            issues.append(_issue(
                "LAYER_KEYFRAMES_UNSUPPORTED",
                "Time-varying or ambiguous layer keyframes are not executed by the current renderer",
                sid, layer_id=lid,
            ))
    if not all(_finite(layer.get(k)) for k in ("x", "y", "width", "height")):
        issues.append(_issue(
            "LAYER_GEOMETRY_AMBIGUOUS",
            "Renderer requires explicit x/y/width/height; dimensions and anchor will not be inferred",
            sid, layer_id=lid,
        ))
    if issues:
        return None, issues
    kind = str(layer.get("type") or layer.get("shape") or ("image" if layer.get("asset_id") else "")).lower()
    if not kind:
        return None, [_issue("LAYER_TYPE_MISSING", "Layer type cannot be determined", sid, layer_id=lid)]
    allowed = {
        "layer_id", "asset_id", "type", "shape", "x", "y", "width", "height",
        "z_index", "fit", "opacity", "rotation", "scale", "fill", "stroke",
        "outline", "stroke_width", "text", "font_size", "points", "geometry",
    }
    mapped = {k: deepcopy(v) for k, v in layer.items() if k in allowed}
    mapped["z_index"] = layer.get("z_index", 0)
    return mapped, []


def _validate_timeline(composition: dict[str, Any], timeline: dict[str, Any]) -> list[dict[str, Any]]:
    issues = []
    if timeline.get("status") not in {"BUILT", "VALIDATED"}:
        issues.append(_issue("TIMELINE_NOT_BUILT", "Timeline status must be BUILT or VALIDATED"))
    if timeline.get("timestamp_basis") != "CHAPTER_LOCAL_SECONDS":
        issues.append(_issue("TIMELINE_BASIS_UNSUPPORTED", "Timeline must use CHAPTER_LOCAL_SECONDS"))
    comp_scenes, timeline_scenes = composition.get("scenes"), timeline.get("scenes")
    if not isinstance(comp_scenes, list) or not isinstance(timeline_scenes, list):
        return issues + [_issue("SCENE_LIST_INVALID", "Both manifests must contain scene lists")]
    by_id = {str(s.get("scene_id")): s for s in timeline_scenes if isinstance(s, dict)}
    comp_ids = {str(s.get("scene_id")) for s in comp_scenes if isinstance(s, dict)}
    if len(by_id) != len(timeline_scenes) or set(by_id) != comp_ids:
        issues.append(_issue("SCENE_COVERAGE_MISMATCH", "Composition and timeline scene IDs differ"))
        return issues
    chapters = timeline.get("chapters")
    if not isinstance(chapters, list) or not chapters:
        issues.append(_issue("MEASURED_CHAPTERS_MISSING", "Timeline must contain measured chapter records"))
        chapters = []
    durations = {}
    for chapter in chapters:
        if not isinstance(chapter, dict):
            issues.append(_issue("CHAPTER_RECORD_INVALID", "Timeline chapter must be an object"))
            continue
        cid, duration = str(chapter.get("chapter_id") or ""), chapter.get("measured_duration_seconds")
        if not cid or cid in durations or not _finite(duration) or float(duration) <= 0:
            issues.append(_issue("MEASURED_CHAPTER_DURATION_INVALID", f"Invalid measured duration for {cid!r}"))
        else:
            durations[cid] = float(duration)
    intervals = {cid: [] for cid in durations}
    for scene in comp_scenes:
        if not isinstance(scene, dict):
            continue
        sid = str(scene.get("scene_id"))
        source = by_id[sid]
        timing = scene.get("timing") if isinstance(scene.get("timing"), dict) else {}
        for key in ("local_start_seconds", "local_end_seconds", "duration_seconds"):
            a, b = timing.get(key), source.get(key)
            if not _finite(a) or not _finite(b) or abs(float(a) - float(b)) > 0.001:
                issues.append(_issue("SCENE_TIMING_MISMATCH", f"Composition/timeline {key} differs", sid))
        if scene.get("chapter_id") != source.get("chapter_id"):
            issues.append(_issue("SCENE_CHAPTER_MISMATCH", "Composition/timeline chapter differs", sid))
        if scene.get("visual_model_id") != source.get("visual_model_id"):
            issues.append(_issue("SCENE_MODEL_MISMATCH", "Composition/timeline model differs", sid))
        if source.get("approval_status") not in {"approved", "accepted"}:
            issues.append(_issue("SCENE_NOT_APPROVED", "Timeline scene is not approved", sid))
        cid = str(scene.get("chapter_id"))
        if cid not in durations:
            issues.append(_issue("SCENE_CHAPTER_UNKNOWN", "Scene has no measured chapter audio", sid))
        elif _finite(timing.get("local_start_seconds")) and _finite(timing.get("local_end_seconds")):
            intervals[cid].append((float(timing["local_start_seconds"]), float(timing["local_end_seconds"]), sid))
    for cid, duration in durations.items():
        rows = sorted(intervals[cid])
        if not rows:
            issues.append(_issue("CHAPTER_HAS_NO_SCENES", f"Chapter {cid} has no scenes"))
            continue
        cursor = 0.0
        for start, end, sid in rows:
            if start > cursor + 0.04:
                issues.append(_issue("SCENE_COVERAGE_GAP", f"Visual gap in {cid}: {cursor:.3f}s–{start:.3f}s", sid))
            if start < cursor - 0.04:
                issues.append(_issue("SCENE_COVERAGE_OVERLAP", f"Visual overlap in {cid}", sid))
            cursor = max(cursor, end)
        if abs(cursor - duration) > 0.05:
            issues.append(_issue("SCENE_AUDIO_DURATION_MISMATCH", f"Visual end {cursor:.3f}s differs from measured audio {duration:.3f}s in {cid}"))
    return issues


def _build_renderer_visual_plan_from_validated(
    composition_manifest: dict[str, Any],
    timeline: dict[str, Any],
    asset_registry: dict[str, Any],
    delivery_validation: VoxDelivery,
) -> BridgeResult:
    """Validate gates and create renderer input; this function never renders.

    delivery_validation must be the object returned by the project-owned
    validate_delivery importer, not a caller-authored rights boolean.
    """
    if not all(isinstance(x, dict) for x in (composition_manifest, timeline, asset_registry)):
        return BridgeResult("BLOCKED", False, blocking_issues=[
            _issue("INPUT_OBJECT_INVALID", "Composition, timeline and Asset Registry inputs must be JSON objects")
        ])
    if not isinstance(delivery_validation, VoxDelivery):
        return BridgeResult("BLOCKED", False, blocking_issues=[
            _issue("DELIVERY_VALIDATION_REQUIRED", "Pass the VoxDelivery object returned by project-owned validate_delivery")
        ])
    blocking, warnings = [], []
    if composition_manifest.get("status") != "COMPOSITION_PLAN_VALIDATED":
        blocking.append(_issue("COMPOSITION_NOT_VALIDATED", "Composition manifest is not validated"))
    if composition_manifest.get("render_ready") is not False:
        blocking.append(_issue("COMPOSITION_RENDER_FLAG_INVALID", "Composition manifest must retain render_ready=false"))
    report = delivery_validation.report
    validated_manifest = delivery_validation.manifest
    if report.synthetic_test_fixture or validated_manifest.get("test_fixture") is True:
        blocking.append(_issue("SYNTHETIC_FIXTURE_BLOCKED", "Synthetic test fixtures cannot enter production rendering"))
    if report.rights_clearance_gate_passed is not True:
        blocking.append(_issue("RIGHTS_GATE_FAILED", "Project-owned Vox delivery validator did not pass rights clearance"))
    if str(report.episode_id) != str(composition_manifest.get("episode_id")):
        blocking.append(_issue("DELIVERY_EPISODE_MISMATCH", "Validated delivery episode_id differs from composition manifest"))
    if str(validated_manifest.get("delivery_status", "")).lower() != "approved":
        blocking.append(_issue("DELIVERY_NOT_APPROVED", "Validated Vox delivery is not approved"))
    if str(report.project_id) != str(composition_manifest.get("project_id")):
        blocking.append(_issue("DELIVERY_PROJECT_MISMATCH", "Validated delivery project_id differs from composition manifest"))
    if str(validated_manifest.get("project_id")) != str(composition_manifest.get("project_id")):
        blocking.append(_issue("DELIVERY_MANIFEST_PROJECT_MISMATCH", "Validated delivery manifest project_id differs from composition manifest"))
    if str(validated_manifest.get("episode_id")) != str(composition_manifest.get("episode_id")):
        blocking.append(_issue("DELIVERY_MANIFEST_EPISODE_MISMATCH", "Validated delivery manifest episode_id differs from composition manifest"))
    for label, source in (("timeline", timeline), ("Asset Registry", asset_registry)):
        if str(source.get("project_id")) != str(report.project_id):
            blocking.append(_issue("SOURCE_PROJECT_MISMATCH", f"{label} project_id differs from validated delivery"))
        if str(source.get("episode_id")) != str(report.episode_id):
            blocking.append(_issue("SOURCE_EPISODE_MISMATCH", f"{label} episode_id differs from validated delivery"))
    scenes = composition_manifest.get("scenes")
    model_values = {str(s.get("visual_model_id") or "") for s in scenes if isinstance(s, dict)} if isinstance(scenes, list) else set()
    model = next(iter(model_values)) if len(model_values) == 1 else ""
    if len(model_values) != 1:
        blocking.append(_issue("EPISODE_MODEL_NOT_LOCKED", "All scenes must use exactly one visual model"))
    declared_model = str(composition_manifest.get("visual_model_id") or "")
    if declared_model and declared_model != model:
        blocking.append(_issue("EPISODE_MODEL_MISMATCH", "Top-level and per-scene visual model declarations differ"))
    if model not in MODELS:
        blocking.append(_issue("VISUAL_MODEL_UNSUPPORTED", f"Unsupported locked model: {model}"))
    if str(report.visual_model_id) != model or str(validated_manifest.get("visual_model_id")) != model:
        blocking.append(_issue("DELIVERY_MODEL_MISMATCH", "Validated delivery visual model differs from composition scenes"))
    if str(validated_manifest.get("episode_id")) != str(composition_manifest.get("episode_id")):
        blocking.append(_issue("DELIVERY_EPISODE_MISMATCH", "Validated delivery manifest episode_id differs from composition manifest"))
    blocking.extend(_validate_timeline(composition_manifest, timeline))
    try:
        assets = _assets(asset_registry)
    except RendererBridgeError as exc:
        assets = {}
        blocking.append(_issue("ASSET_REGISTRY_INVALID", str(exc)))
    if asset_registry.get("status") != "VALIDATED":
        blocking.append(_issue("ASSET_REGISTRY_NOT_VALIDATED", "Asset Registry status must be VALIDATED"))
    validated_assets = {}
    for row in delivery_validation.assets:
        if isinstance(row, dict):
            aid = str(row.get("asset_id") or "").strip()
            if aid:
                validated_assets[aid] = row
    if set(validated_assets) != set(assets):
        blocking.append(_issue("ASSET_SOURCE_COVERAGE_MISMATCH", "Asset Registry asset IDs differ from the validated B→C delivery"))
    for aid, asset in assets.items():
        source_asset = validated_assets.get(aid)
        if source_asset is None:
            continue
        if str(source_asset.get("sha256") or "").lower() != str(asset.get("sha256") or "").lower():
            blocking.append(_issue("ASSET_SOURCE_HASH_MISMATCH", f"Asset Registry SHA-256 differs from validated delivery for {aid}", asset_id=aid))
    raw_links = asset_registry.get("asset_scene_links", [])
    links = {(str(x.get("scene_id")), str(x.get("asset_id"))) for x in raw_links if isinstance(x, dict)} if isinstance(raw_links, list) else set()
    if not isinstance(scenes, list) or not scenes:
        blocking.append(_issue("COMPOSITION_SCENES_MISSING", "Composition manifest has no scenes"))
        scenes = []
    mapped_scenes = []
    for scene in scenes:
        if not isinstance(scene, dict):
            blocking.append(_issue("SCENE_RECORD_INVALID", "Composition scene must be an object"))
            continue
        sid = str(scene.get("scene_id") or "")
        local = []
        if scene.get("spatial_mode") != "2D":
            local.append(_issue("SPATIAL_MODE_UNSUPPORTED", "Renderer bridge v0.1.0 supports 2D only", sid))
        if scene.get("coordinate_space") != "NORMALIZED":
            local.append(_issue("COORDINATE_SPACE_UNSUPPORTED", "Renderer bridge v0.1.0 supports NORMALIZED coordinates only", sid))
        if scene.get("composition_status") == "BLOCKED":
            local.append(_issue("COMPOSITION_SCENE_BLOCKED", "Composition scene is marked BLOCKED", sid))
        if scene.get("asset_approval_status") not in {"approved", "accepted"}:
            local.append(_issue("SCENE_ASSET_APPROVAL_MISSING", "Scene asset approval is not confirmed", sid))
        aids = scene.get("asset_ids")
        if not isinstance(aids, list) or not aids:
            local.append(_issue("SCENE_ASSET_IDS_MISSING", "Scene has no asset_ids", sid))
            aids = []
        for aid in aids:
            aid = str(aid)
            if aid not in assets:
                local.append(_issue("ASSET_UNKNOWN", f"Asset {aid} is absent from Asset Registry", sid, asset_id=aid))
                continue
            local.extend(_asset_issues(aid, assets[aid]))
            linked = (sid, aid) in links or sid in [str(x) for x in assets[aid].get("scene_ids", [])]
            if not linked:
                local.append(_issue("ASSET_SCENE_LINK_MISSING", f"Asset {aid} is not linked to {sid}", sid, asset_id=aid))
        layers = scene.get("layers", [])
        if not isinstance(layers, list):
            local.append(_issue("LAYERS_INVALID", "layers must be a list", sid))
            layers = []
        mapped_layers = []
        for layer in layers:
            if not isinstance(layer, dict):
                local.append(_issue("LAYER_RECORD_INVALID", "Layer must be an object", sid))
                continue
            mapped, layer_issues = _map_layer(layer, sid)
            local.extend(layer_issues)
            if mapped is not None:
                mapped_layers.append(mapped)
        overlays = scene.get("text_overlays", [])
        overlay_status = str(scene.get("text_overlays_status") or "NOT_SPECIFIED")
        if overlay_status == "SPECIFIED" or (isinstance(overlays, list) and overlays):
            local.append(_issue("TEXT_OVERLAYS_UNSUPPORTED", "Positioned text_overlays[] are not implemented by the current renderer", sid))
        elif overlay_status not in {"NOT_SPECIFIED", "NOT_REQUIRED", "NONE"}:
            local.append(_issue("TEXT_OVERLAY_STATUS_UNKNOWN", f"Unknown overlay status {overlay_status}", sid))
        camera = scene.get("camera", {})
        camera_family = str(camera.get("family") or "STATIC").upper() if isinstance(camera, dict) else str(camera).upper()
        camera_spec = camera.get("specification", {}) if isinstance(camera, dict) else {}
        camera_frames = camera_spec.get("keyframes", []) if isinstance(camera_spec, dict) else []
        if camera_family not in CAMERAS:
            local.append(_issue("CAMERA_FAMILY_UNSUPPORTED", f"Camera {camera_family} is not implemented", sid))
        if camera_spec.get("projection") != "2D_ORTHOGRAPHIC":
            local.append(_issue("CAMERA_PROJECTION_UNSUPPORTED", "Only 2D_ORTHOGRAPHIC camera projection is supported", sid))
        if camera_spec.get("coordinate_space") != "NORMALIZED" or scene.get("coordinate_space") != "NORMALIZED":
            local.append(_issue("CAMERA_COORDINATE_SPACE_UNSUPPORTED", "Camera and scene must both use NORMALIZED coordinates", sid))
        frame = camera_spec.get("frame", {})
        if frame != {"x": 0, "y": 0, "width": 1, "height": 1}:
            local.append(_issue("CAMERA_FRAME_UNSUPPORTED", "Only the full normalized canvas camera frame is supported", sid))
        if len(camera_frames) != 1:
            local.append(_issue("CAMERA_KEYFRAMES_UNSUPPORTED", "Only one explicit static camera pose is supported", sid))
        elif (
            not _finite(camera_frames[0].get("time_seconds"))
            or abs(float(camera_frames[0]["time_seconds"])) > 1e-9
            or camera_frames[0].get("position") != {"x": 0, "y": 0, "z": 0}
            or camera_frames[0].get("rotation_degrees") != {"x": 0, "y": 0, "z": 0}
            or camera_frames[0].get("zoom") != 1
        ):
            local.append(_issue("CAMERA_STATIC_POSE_UNSUPPORTED", "Static camera pose must be identity at scene time zero", sid))
        motion = scene.get("motion", {})
        motion_family = str(motion.get("family") or "HOLD").upper() if isinstance(motion, dict) else str(motion).upper()
        if motion_family not in MOTIONS:
            local.append(_issue("MOTION_REQUIRES_APPROVED_VIDEO", "Non-static motion requires a separate approved, hash-verified video asset", sid))
        transition = scene.get("transition", {})
        transition_family = str(transition.get("family") or "CUT").upper() if isinstance(transition, dict) else str(transition).upper()
        if transition_family not in {"CUT", "NONE"}:
            local.append(_issue("TRANSITION_UNSUPPORTED", f"Transition {transition_family} is not mapped by bridge v0.1.0", sid))
        frames = scene.get("keyframes", [])
        if frames:
            per_target = {}
            for frame in frames:
                if not isinstance(frame, dict):
                    local.append(_issue("SCENE_KEYFRAME_INVALID", "Scene keyframe must be an object", sid))
                    continue
                target = (str(frame.get("target_type") or "UNKNOWN"), str(frame.get("target_id") or "UNKNOWN"))
                per_target[target] = per_target.get(target, 0) + 1
            if any(count > 1 for count in per_target.values()):
                local.append(_issue("SCENE_KEYFRAMES_UNSUPPORTED", "Multiple time-separated keyframes for one target are not executed", sid))
        if local:
            blocking.extend(local)
            continue
        timing = scene.get("timing", {})
        mapped_scenes.append({
            "scene_id": sid, "chapter_id": scene.get("chapter_id"), "sequence": scene.get("sequence"),
            "visual_model_id": model, "visual_module_ids": deepcopy(scene.get("visual_module_ids", [])),
            "layers": mapped_layers, "camera": {"family": camera_family, "specification": {}},
            "motion": {"family": motion_family, "specification": {}},
            "transition": {"family": transition_family, "specification": {}},
            "onscreen_text": str(scene.get("onscreen_text") or ""),
            "source_composition_type": scene.get("composition"), "source_timing": deepcopy(timing),
            "source_asset_ids": deepcopy(aids), "source_scene_sha256": _hash_json(scene),
            "mapping_status": "MAPPED_WITHOUT_LOSS",
        })
    hashes = {
        "composition_manifest_sha256": _hash_json(composition_manifest),
        "timeline_sha256": _hash_json(timeline),
        "asset_registry_sha256": _hash_json(asset_registry),
    }
    if blocking:
        return BridgeResult("BLOCKED", False, None, blocking, warnings, hashes)
    plan = {
        "schema_version": "renderer-visual-plan/0.1.0", "status": "INTERPRETED",
        "render_ready": False, "project_id": composition_manifest.get("project_id"),
        "episode_id": composition_manifest.get("episode_id"), "visual_model_id": model,
        "scenes": mapped_scenes, "source_hashes": hashes, "bridge_version": VERSION,
        "execution_status": "RENDERER_INPUTS_PREPARED_NOT_RENDERED",
        "invariants": [
            "Narration and source audio are immutable.",
            "Unsupported visual features are not silently dropped or approximated.",
            "This plan is not render approval; render_ready remains false.",
        ],
    }
    return BridgeResult("RENDERER_INPUTS_PREPARED_NOT_RENDERED", False, plan, [], warnings, hashes)


def build_renderer_visual_plan(
    composition_manifest: dict[str, Any],
    timeline: dict[str, Any],
    asset_registry: dict[str, Any],
    delivery_root: str | Path,
    *,
    archive_sha256: str | None = None,
    ffprobe: str | None = None,
) -> BridgeResult:
    """Run the project-owned B→C validator, then prepare renderer inputs.

    Synthetic fixtures are not accepted by this production-facing entry point.
    The lower-level mapper is private and receives only the validator result.
    """
    try:
        delivery = validate_delivery(
            delivery_root,
            archive_sha256=archive_sha256,
            ffprobe=ffprobe,
            probe_audio=True,
            allow_synthetic_test_fixture=False,
        )
    except VoxDeliveryError as exc:
        return BridgeResult(
            "BLOCKED", False,
            blocking_issues=[_issue(
                "VOX_DELIVERY_INVALID",
                "The project-owned Vox B→C validator rejected the delivery",
                errors=exc.errors,
                warnings=exc.warnings,
            )],
        )
    return _build_renderer_visual_plan_from_validated(
        composition_manifest, timeline, asset_registry, delivery
    )


def write_renderer_visual_plan(result: BridgeResult, output_path: str | Path) -> Path:
    if result.status != "RENDERER_INPUTS_PREPARED_NOT_RENDERED" or not result.renderer_visual_plan:
        raise RendererBridgeError("Cannot write renderer plan: bridge result is blocked")
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result.renderer_visual_plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return target
