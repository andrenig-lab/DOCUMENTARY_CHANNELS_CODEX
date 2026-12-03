"""Strict handoff gates between production phases.

The A->B gate follows the general DOCUMENTARY_CHANNELS contract v1.1.0.
The B->C gate validates the final visual delivery invariants. Exact legacy
field/file mapping is handled by phase-specific adapters.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .whisperx_gate import validate_whisperx_reference


_SHA256 = re.compile(r"^[a-fA-F0-9]{64}$")


@dataclass
class HandoffResult:
    accepted: bool
    handoff_id: str
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def validate_handoff(payload: dict[str, Any], *, episode_root: str | Path | None = None) -> HandoffResult:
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
        if payload.get("contract_version") != "1.2.0":
            errors.append("A->B requires contract_version 1.2.0 with the WhisperX release gate")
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
        if payload.get("audio_locked") is not True:
            errors.append("A->B cannot begin before approved chapter audio is received and locked")
        audio_hashes = payload.get("audio_hashes")
        if not isinstance(audio_hashes, dict) or not audio_hashes:
            errors.append("A->B requires a SHA-256 for every approved chapter audio in audio_hashes")
        elif any(not isinstance(k, str) or not k or not _SHA256.fullmatch(str(v)) for k, v in audio_hashes.items()):
            errors.append("A->B audio_hashes must map each chapter ID to a SHA-256")
        duration = payload.get("audio_duration_seconds")
        if not isinstance(duration, (int, float)) or isinstance(duration, bool) or duration <= 0:
            errors.append("A->B requires measured positive total audio duration")
        reference = payload.get("whisperx_alignment")
        if episode_root is None:
            errors.append("A->B WhisperX package must be validated against episode_root before release")
        else:
            gate = validate_whisperx_reference(reference, episode_root,
                episode_id=str(payload.get("episode_id", "")), expected_audio_hashes=audio_hashes if isinstance(audio_hashes, dict) else None)
            errors.extend(gate.errors)

    if route == ("B", "C"):
        if payload.get("contract_version") != "1.2.0":
            errors.append("B->C requires contract_version 1.2.0 with the WhisperX package reference")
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
        audio_hashes = payload.get("audio_hashes")
        if not isinstance(audio_hashes, dict) or not audio_hashes:
            errors.append("B->C requires chapter audio hashes from the released WhisperX package")
        reference = payload.get("whisperx_alignment")
        if episode_root is None:
            errors.append("B->C WhisperX package must be revalidated against the delivery root")
        else:
            gate = validate_whisperx_reference(reference, episode_root,
                episode_id=str(payload.get("episode_id", "")), expected_audio_hashes=audio_hashes if isinstance(audio_hashes, dict) else None)
            errors.extend(gate.errors)
        duration = payload.get("audio_duration_seconds")
        if not isinstance(duration, (int, float)) or duration <= 0:
            errors.append("B->C requires the measured locked-audio duration")
        for field_name in ("scene_plan_complete", "asset_approvals_complete",
                           "rights_review_complete"):
            if payload.get(field_name) is not True:
                errors.append(f"B->C requires {field_name}=true")

    return HandoffResult(not errors, handoff_id, errors, warnings)
