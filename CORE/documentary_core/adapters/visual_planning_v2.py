"""Field-preserving adapter from Visual Planning v2.0.0 to B->C v1.1.0."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable

VISUAL_MODELS = {
    "ARCHIVAL_INVESTIGATION",
    "CARTOGRAPHIC_EDITORIAL",
    "PAPER_COLLAGE_DOCUMENTARY",
    "MIXED_MEDIA_MOTION_GRAPHICS",
    "CINEMATIC_PAPER_DIORAMA",
}

SCENE_FIELD_MAP = {
    "start_time_local": "start_time",
    "end_time_local": "end_time",
    "model_id": "visual_model_id",
    "image_approval_status": "approval_status",
}

PRESERVED_UNINTERPRETED_FIELDS = {
    "timestamp_basis", "episode_offset_seconds", "start_time_global",
    "end_time_global", "narration_segment_ids", "visual_claim",
    "evidence_required", "visual_method", "asset_ids", "composition_id",
    "visual_description", "onscreen_text", "continuity_refs", "motion_type",
    "motion_rationale", "camera_plan", "transition",
    "animation_prompt_status", "research_status", "notes",
}


@dataclass
class VisualPlanningAdaptation:
    rows: list[dict[str, Any]]
    mapped_fields: dict[str, str] = field(default_factory=lambda: dict(SCENE_FIELD_MAP))
    preserved_uninterpreted_fields: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def _split_ids(value: Any) -> list[str]:
    if value is None or str(value).strip() == "":
        return []
    return [part.strip() for part in str(value).replace(";", ",").split(",") if part.strip()]


def adapt_scene_plan_v2_rows(
    source_rows: Iterable[dict[str, Any]],
    episode_visual_model_id: str,
    chapter_durations: dict[str, float] | None = None,
) -> VisualPlanningAdaptation:
    """Map only proven equivalents; preserve every source column unchanged."""
    rows: list[dict[str, Any]] = []
    errors: list[str] = []
    warnings: list[str] = []
    durations = chapter_durations or {}

    if episode_visual_model_id not in VISUAL_MODELS:
        return VisualPlanningAdaptation([], errors=["Episode visual_model_id is not canonical"])

    required = {
        "scene_id", "chapter_id", "sequence", "timestamp_basis",
        "start_time_local", "end_time_local", "narration_text_exact",
        "visual_function", "model_id", "image_approval_status",
    }
    for index, original in enumerate(source_rows, start=2):
        row = dict(original)
        missing = sorted(k for k in required if k not in row or row[k] in (None, ""))
        if missing:
            errors.append(f"row {index}: missing v2 fields: {', '.join(missing)}")
            continue
        if str(row["timestamp_basis"]).strip() != "CHAPTER_LOCAL_SECONDS":
            errors.append(f"row {index}: timestamp_basis must be CHAPTER_LOCAL_SECONDS")
            continue

        model_id = str(row["model_id"]).strip()
        if model_id not in VISUAL_MODELS or model_id != episode_visual_model_id:
            errors.append(f"row {index}: model_id differs from the locked episode model")
            continue
        try:
            start = float(row["start_time_local"])
            end = float(row["end_time_local"])
            sequence = int(row["sequence"])
        except (TypeError, ValueError):
            errors.append(f"row {index}: sequence and local times must be numeric")
            continue
        if sequence < 1 or start < 0 or end <= start:
            errors.append(f"row {index}: invalid sequence or local time range")
            continue
        chapter_id = str(row["chapter_id"]).strip()
        if chapter_id in durations and end > float(durations[chapter_id]) + 0.001:
            errors.append(f"row {index}: scene exceeds measured chapter duration")
            continue

        approval = str(row["image_approval_status"]).strip().upper()
        approval_map = {
            "APPROVED": "approved", "PENDING": "pending",
            "REJECTED": "rejected", "REVISION_REQUIRED": "revision_required",
        }
        if approval not in approval_map:
            errors.append(f"row {index}: unknown image_approval_status {approval}")
            continue

        # Source columns survive; normalized aliases are added for the B->C importer.
        row.update({
            "start_time": f"{start:.6f}",
            "end_time": f"{end:.6f}",
            "visual_model_id": model_id,
            "approval_status": approval_map[approval],
            "source_schema": "VISUAL_PLANNING_V2.0.0",
            "source_asset_ids": _split_ids(row.get("asset_ids")),
        })
        rows.append(row)

    preserved = sorted({k for row in rows for k in row if k in PRESERVED_UNINTERPRETED_FIELDS})
    if preserved:
        warnings.append(
            "Advanced Visual Planning fields are preserved but are not all executed by the current B->C runtime"
        )
    return VisualPlanningAdaptation(
        rows, preserved_uninterpreted_fields=preserved, errors=errors, warnings=warnings
    )


def validate_asset_references(
    scenes: Iterable[dict[str, Any]],
    assets: Iterable[dict[str, Any]],
) -> list[str]:
    """Do not flatten N:N links into the legacy asset_manifest scene_id field."""
    errors: list[str] = []
    asset_ids = {str(row.get("asset_id", "")).strip() for row in assets}
    asset_ids.discard("")
    asset_scene = {
        str(row.get("asset_id", "")).strip(): str(row.get("scene_id", "")).strip()
        for row in assets
    }
    references: dict[str, set[str]] = {}
    for scene in scenes:
        scene_id = str(scene.get("scene_id", "")).strip()
        for asset_id in scene.get("source_asset_ids", _split_ids(scene.get("asset_ids"))):
            if asset_id not in asset_ids:
                errors.append(f"Scene {scene_id} references unknown asset_id {asset_id}")
            elif asset_scene.get(asset_id) != scene_id:
                errors.append(
                    f"Asset {asset_id} scene link mismatch: scene plan says {scene_id}, asset manifest says {asset_scene.get(asset_id)}"
                )
            references.setdefault(asset_id, set()).add(scene_id)
    for asset_id, linked_scenes in references.items():
        if len(linked_scenes) > 1:
            errors.append(
                f"Asset {asset_id} links to multiple scenes; explicit asset_scene_links.csv is required"
            )
    return errors
