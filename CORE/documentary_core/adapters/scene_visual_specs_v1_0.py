"""Fail-closed attachment of approved Phase B structured scene specs to the v0.1.0 timeline input.

This adapter only transports the authored sidecar as an opaque, scene-scoped
record. It does not translate transforms/keyframes into renderer commands.
The full JSON Schema/asset/handoff validator must run before this adapter.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict, dataclass, field
import math
from typing import Any, Iterable


@dataclass
class StructuredVisualSpecAdaptation:
    accepted: bool
    timeline: dict[str, Any]
    mapped_scene_ids: list[str] = field(default_factory=list)
    mapping_report: list[dict[str, str]] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    status: str = "BLOCKED"


def _index_rows(rows: Iterable[dict[str, Any]], label: str) -> tuple[dict[str, dict[str, Any]], list[str]]:
    indexed: dict[str, dict[str, Any]] = {}
    errors: list[str] = []
    for index, row in enumerate(rows, start=2):
        if not isinstance(row, dict):
            errors.append(f"{label} row {index}: expected object")
            continue
        scene_id = str(row.get("scene_id", "")).strip()
        if not scene_id:
            errors.append(f"{label} row {index}: scene_id is required")
            continue
        if scene_id in indexed:
            errors.append(f"{label} row {index}: duplicate scene_id {scene_id}")
            continue
        indexed[scene_id] = row
    return indexed, errors


def _same_time(left: Any, right: Any) -> bool:
    try:
        return math.isclose(float(left), float(right), rel_tol=0, abs_tol=1e-6)
    except (TypeError, ValueError):
        return False


def attach_structured_visual_specs(
    timeline: dict[str, Any],
    sidecar: dict[str, Any],
    source_scene_rows: Iterable[dict[str, Any]],
    *,
    expected_episode_id: str,
    expected_channel_id: str,
    expected_handoff_id: str,
    expected_visual_model_id: str,
) -> StructuredVisualSpecAdaptation:
    """Attach one approved sidecar scene to each existing runtime timeline scene.

    source_scene_rows must be the canonical Phase B scene_plan_v2.csv rows.
    sidecar must already have passed validate_scene_visual_specs.py with the
    approved A-to-B handoff and asset manifest. This function repeats identity,
    episode-model and exact scene/chapter/time matching at the adapter boundary.
    """
    untouched = deepcopy(timeline) if isinstance(timeline, dict) else {}
    errors: list[str] = []

    if not isinstance(timeline, dict):
        errors.append("timeline: expected object")
    if not isinstance(sidecar, dict):
        errors.append("sidecar: expected object")
    if errors:
        return StructuredVisualSpecAdaptation(False, untouched, errors=errors)

    expected_envelope = {
        "episode_id": expected_episode_id,
        "channel_id": expected_channel_id,
        "source_handoff_id": expected_handoff_id,
        "visual_model_id": expected_visual_model_id,
    }
    for key, expected in expected_envelope.items():
        if not isinstance(expected, str) or not expected.strip():
            errors.append(f"adapter configuration: {key} must be non-empty")
        elif sidecar.get(key) != expected:
            errors.append(f"sidecar: {key} does not match authoritative episode/handoff configuration")
    if sidecar.get("schema_version") != "1.0.0":
        errors.append("sidecar: schema_version must be 1.0.0")

    sidecar_scenes = sidecar.get("scenes")
    timeline_scenes = timeline.get("scenes")
    if not isinstance(sidecar_scenes, list) or not sidecar_scenes:
        errors.append("sidecar: scenes must be a non-empty list")
        sidecar_scenes = []
    if not isinstance(timeline_scenes, list) or not timeline_scenes:
        errors.append("timeline: scenes must be a non-empty list")
        timeline_scenes = []

    source_by_id, source_errors = _index_rows(source_scene_rows, "scene_plan_v2.csv")
    spec_by_id, spec_errors = _index_rows(sidecar_scenes, "scene_visual_specs")
    timeline_by_id, timeline_errors = _index_rows(timeline_scenes, "runtime timeline")
    errors.extend(source_errors + spec_errors + timeline_errors)

    source_ids, spec_ids, timeline_ids = set(source_by_id), set(spec_by_id), set(timeline_by_id)
    for scene_id in sorted(source_ids - spec_ids):
        errors.append(f"sidecar: missing structured spec for source scene {scene_id}")
    for scene_id in sorted(spec_ids - source_ids):
        errors.append(f"sidecar: unknown scene_id {scene_id} absent from canonical scene plan")
    for scene_id in sorted(source_ids - timeline_ids):
        errors.append(f"timeline: missing runtime scene {scene_id}")
    for scene_id in sorted(timeline_ids - source_ids):
        errors.append(f"timeline: unknown scene_id {scene_id} absent from canonical scene plan")

    for scene_id in sorted(source_ids & spec_ids):
        source = source_by_id[scene_id]
        spec = spec_by_id[scene_id]
        if str(source.get("chapter_id", "")).strip() != spec.get("chapter_id"):
            errors.append(f"{scene_id}: chapter_id differs from canonical scene plan")
        for field_name in ("start_time_local", "end_time_local"):
            if not _same_time(source.get(field_name), spec.get(field_name)):
                errors.append(f"{scene_id}: {field_name} differs from canonical scene plan")
        if str(source.get("model_id", "")).strip() != expected_visual_model_id:
            errors.append(f"{scene_id}: source model_id differs from locked episode model")
        if spec.get("spec_status") != "APPROVED_FOR_PHASE_C":
            errors.append(f"{scene_id}: structured spec is not APPROVED_FOR_PHASE_C")
        if not isinstance(spec.get("spec_approval_ref"), str) or not spec["spec_approval_ref"].strip():
            errors.append(f"{scene_id}: approved structured spec requires spec_approval_ref")

    for scene_id in sorted(source_ids & timeline_ids):
        target = timeline_by_id[scene_id]
        if target.get("structured_visual_spec") is not None:
            errors.append(f"{scene_id}: refusing to overwrite existing structured_visual_spec")
        source_fields = target.get("source_fields", {})
        if source_fields is not None and not isinstance(source_fields, dict):
            errors.append(f"{scene_id}: runtime source_fields must be an object")
        elif isinstance(source_fields, dict) and source_fields.get("structured_visual_spec") is not None:
            errors.append(f"{scene_id}: refusing to overwrite existing structured_visual_spec in source_fields")

    if errors:
        return StructuredVisualSpecAdaptation(False, untouched, errors=errors)

    adapted = deepcopy(timeline)
    adapted_by_id = {scene["scene_id"]: scene for scene in adapted["scenes"]}
    report: list[dict[str, str]] = []
    mapped: list[str] = []
    for scene_id in sorted(source_ids):
        runtime_scene = adapted_by_id[scene_id]
        source_fields = deepcopy(runtime_scene.get("source_fields") or {})
        source_fields["structured_visual_spec"] = deepcopy(spec_by_id[scene_id])
        runtime_scene["source_fields"] = source_fields
        mapped.append(scene_id)
        report.append({
            "scene_id": scene_id,
            "source": "planning/scene_visual_specs.json#scenes[scene_id]",
            "target": "timeline.scenes[scene_id].source_fields.structured_visual_spec",
            "operation": "OPAQUE_COPY_NO_TRANSFORMATION",
            "execution_status": "PRESERVED_NOT_EXECUTED",
        })

    return StructuredVisualSpecAdaptation(
        accepted=True,
        timeline=adapted,
        mapped_scene_ids=mapped,
        mapping_report=report,
        status="STRUCTURED_SPEC_ATTACHED_NOT_EXECUTED",
    )


def adaptation_to_dict(result: StructuredVisualSpecAdaptation) -> dict[str, Any]:
    """Return a JSON-ready adapter report."""
    return asdict(result)
