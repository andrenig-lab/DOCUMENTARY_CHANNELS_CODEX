"""Strict handoff gates between production phases.

The A->B gate follows the general DOCUMENTARY_CHANNELS contract v1.1.0.
The B->C gate validates the final visual delivery invariants. Exact legacy
field/file mapping is handled by phase-specific adapters.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


_SHA256 = re.compile(r"^[a-fA-F0-9]{64}$")


@dataclass
class HandoffResult:
    accepted: bool
    handoff_id: str
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def validate_handoff(payload: dict[str, Any]) -> HandoffResult:
    handoff_id = str(payload.get("handoff_id", "unknown"))
    errors: list[str] = []
    warnings: list[str] = []

    required = ("handoff_id", "episode_id", "from_phase", "to_phase",
                "schema_version", "artifact_ids")
    for field_name in required:
        if field_name not in payload or payload[field_name] is None:
            errors.append(f"Missing required field: {field_name}")

    route = (payload.get("from_phase"), payload.get("to_phase"))
    if route not in {("A", "B"), ("B", "C")}:
        errors.append("Unsupported handoff route; only A->B and B->C are defined")

    artifact_ids = payload.get("artifact_ids")
    if not isinstance(artifact_ids, list) or not artifact_ids:
        errors.append("artifact_ids must be a non-empty list")
    elif not all(isinstance(item, str) and item.strip() for item in artifact_ids):
        errors.append("artifact_ids must contain non-empty strings")

    if not payload.get("episode_id"):
        return HandoffResult(False, handoff_id, errors, warnings)

    if route == ("A", "B"):
        if payload.get("editorial_package_status") != "APPROVED_FOR_PHASE_B":
            errors.append("A->B requires status APPROVED_FOR_PHASE_B")
        editorial_fields = (
            "channel_id", "language", "thesis", "dossier", "sources",
            "claim_ledger", "chronology", "chapters", "approved_script",
            "visual_brief",
        )
        for field_name in editorial_fields:
            value = payload.get(field_name)
            if value is None or value == "" or value == [] or value == {}:
                errors.append(f"A->B editorial package missing: {field_name}")
        if payload.get("audio_locked") is True:
            if not _SHA256.fullmatch(str(payload.get("audio_sha256", ""))):
                errors.append("Locked A->B audio requires SHA-256")
            duration = payload.get("audio_duration_seconds")
            if not isinstance(duration, (int, float)) or duration <= 0:
                errors.append("Locked A->B audio requires measured positive duration")
        else:
            warnings.append(
                "Audio is not locked: B may begin semantic planning, but final timing and B->C handoff remain blocked"
            )

    if route == ("B", "C"):
        if payload.get("visual_plan_status") != "APPROVED":
            errors.append("B->C requires an approved visual plan")
        if payload.get("visual_model_locked") is not True:
            errors.append("B->C requires one locked visual model for the episode")
        if not payload.get("visual_model_id"):
            errors.append("B->C requires visual_model_id")
        if payload.get("audio_locked") is not True:
            errors.append("B->C must preserve the locked approved audio")
        if not _SHA256.fullmatch(str(payload.get("audio_sha256", ""))):
            errors.append("B->C requires the unchanged audio SHA-256")
        duration = payload.get("audio_duration_seconds")
        if not isinstance(duration, (int, float)) or duration <= 0:
            errors.append("B->C requires the measured locked-audio duration")
        for field_name in ("scene_plan_complete", "asset_approvals_complete",
                           "rights_review_complete"):
            if payload.get(field_name) is not True:
                errors.append(f"B->C requires {field_name}=true")

    return HandoffResult(not errors, handoff_id, errors, warnings)
