#!/usr/bin/env python3
"""Validate portable Skill handoff envelopes and phase/channel invariants.

Contract-level validator only: it does not invoke agents, providers, media tools,
or the active A-to-B / B-to-C package importers.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
if str(REPOSITORY_ROOT / "CORE") not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT / "CORE"))
from documentary_core.whisperx_gate import validate_whisperx_reference

SHA256 = re.compile(r"^[a-fA-F0-9]{64}$")
PHASES = {"FASE_A", "FASE_B", "FASE_C", "CORE"}
APPROVALS = {"APPROVED", "APPROVED_FOR_PHASE_B", "APPROVED_FOR_PHASE_C", "PENDING", "REJECTED", "NOT_REQUIRED"}
GD_MODELS = {
    "ARCHIVAL_INVESTIGATION", "CARTOGRAPHIC_EDITORIAL",
    "PAPER_COLLAGE_DOCUMENTARY", "MIXED_MEDIA_MOTION_GRAPHICS",
    "CINEMATIC_PAPER_DIORAMA",
}


def validate_handoff(data: Any, *, episode_root: str | Path | None = None) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["handoff must be a JSON object"]

    required = (
        "schema_version", "handoff_id", "episode_id", "channel_id",
        "from_skill", "to_skill", "owning_phase", "requested_outcome",
        "source_artifacts", "contract_refs", "approval", "unresolved_questions",
        "risks", "constraints", "requested_output", "acceptance_criteria",
    )
    for key in required:
        if key not in data:
            errors.append(f"missing required field '{key}'")
    if errors:
        return errors

    for key in ("handoff_id", "episode_id", "channel_id", "from_skill", "to_skill", "requested_outcome"):
        if not isinstance(data[key], str) or not data[key].strip():
            errors.append(f"{key} must be a non-empty string")
    if data["schema_version"] != "1.0.0":
        errors.append("schema_version must be 1.0.0")
    if data["owning_phase"] not in PHASES:
        errors.append(f"owning_phase must be one of {sorted(PHASES)}")

    for field in ("source_artifacts", "contract_refs", "unresolved_questions", "risks", "constraints", "acceptance_criteria"):
        if not isinstance(data[field], list):
            errors.append(f"{field} must be an array")
    if isinstance(data["source_artifacts"], list):
        for index, artifact in enumerate(data["source_artifacts"]):
            if not isinstance(artifact, dict):
                errors.append(f"source_artifacts[{index}] must be an object")
                continue
            for key in ("artifact_id", "path", "version"):
                if not isinstance(artifact.get(key), str) or not artifact[key].strip():
                    errors.append(f"source_artifacts[{index}].{key} is required")
            digest = artifact.get("sha256")
            if digest is not None and (not isinstance(digest, str) or not SHA256.fullmatch(digest)):
                errors.append(f"source_artifacts[{index}].sha256 must be 64 hexadecimal characters")

    approval = data["approval"]
    if not isinstance(approval, dict):
        errors.append("approval must be an object")
        approval = {}
    if approval.get("status") not in APPROVALS:
        errors.append(f"approval.status must be one of {sorted(APPROVALS)}")
    if approval.get("status") in {"APPROVED", "APPROVED_FOR_PHASE_B", "APPROVED_FOR_PHASE_C"}:
        if not approval.get("approver_ref"):
            errors.append("approved handoff requires approval.approver_ref")

    output = data["requested_output"]
    if not isinstance(output, dict) or not output.get("artifact_type") or not output.get("destination"):
        errors.append("requested_output requires artifact_type and destination")
    criteria = data["acceptance_criteria"]
    if not isinstance(criteria, list) or not criteria or not all(isinstance(x, str) and x.strip() for x in criteria):
        errors.append("acceptance_criteria must contain at least one non-empty criterion")

    # Channel-specific visual governance.
    channel = str(data["channel_id"]).upper()
    metadata = data.get("metadata", {})
    if not isinstance(metadata, dict):
        errors.append("metadata must be an object")
        metadata = {}
    if channel in {"GLOBAL_DOSSIERS", "GLOBAL-DOSSIERS"}:
        model = metadata.get("visual_model_id")
        if model is not None and model not in GD_MODELS:
            errors.append("Global Dossiers visual_model_id must be one of the five canonical models")
        if metadata.get("visual_module_id") == "FLAT_VECTOR_2D" and model != "MIXED_MEDIA_MOTION_GRAPHICS":
            errors.append("FLAT_VECTOR_2D is a module only within MIXED_MEDIA_MOTION_GRAPHICS")
    if channel in {"FERN", "FERN_CHANNEL"} and metadata.get("visual_model_id") in GD_MODELS:
        errors.append("Fern handoff must not inherit the Global Dossiers visual model lock")

    # Phase gates: a blocked or unapproved upstream handoff cannot advance.
    phase = data["owning_phase"]
    approval_status = approval.get("status")
    unresolved = data["unresolved_questions"] if isinstance(data["unresolved_questions"], list) else []
    status = data.get("handoff_status", "READY")
    if status not in {"READY", "BLOCKED", "QUERY_REQUIRED"}:
        errors.append("handoff_status must be READY, BLOCKED or QUERY_REQUIRED")
    block_reasons = data.get("block_reasons", [])
    if not isinstance(block_reasons, list):
        errors.append("block_reasons must be an array")
        block_reasons = []
    if status == "READY" and (approval_status in {"PENDING", "REJECTED"} or unresolved):
        errors.append("READY handoff cannot have pending/rejected approval or unresolved questions")
    if status in {"BLOCKED", "QUERY_REQUIRED"} and not block_reasons and not unresolved:
        errors.append("BLOCKED/QUERY_REQUIRED handoff must explain the blocker or unresolved question")
    if phase == "FASE_A" and data["to_skill"] == "phase-b-visual-intelligence":
        if approval_status != "APPROVED_FOR_PHASE_B":
            errors.append("A-to-B handoff requires APPROVED_FOR_PHASE_B")
        if metadata.get("audio_locked") is not True:
            errors.append("A-to-B visual planning cannot start before approved audio is received and locked")
        ref = metadata.get("whisperx_alignment")
        if episode_root is None:
            errors.append("A-to-B requires episode_root to validate the released WhisperX package and audio hashes")
        else:
            gate = validate_whisperx_reference(ref, episode_root, episode_id=data["episode_id"],
                expected_audio_hashes=metadata.get("audio_hashes") if isinstance(metadata.get("audio_hashes"), dict) else None)
            errors.extend(gate.errors)
    if phase == "FASE_B" and data["to_skill"] == "phase-c-execution":
        if approval_status != "APPROVED_FOR_PHASE_C":
            errors.append("B-to-C handoff requires APPROVED_FOR_PHASE_C")
        ref = metadata.get("whisperx_alignment")
        if episode_root is None:
            errors.append("B-to-C requires episode_root to revalidate the same WhisperX package")
        else:
            gate = validate_whisperx_reference(ref, episode_root, episode_id=data["episode_id"],
                expected_audio_hashes=metadata.get("audio_hashes") if isinstance(metadata.get("audio_hashes"), dict) else None)
            errors.extend(gate.errors)
    if phase == "FASE_C" and metadata.get("attempts_to_modify_approved_narration") is True:
        errors.append("FASE_C cannot modify approved narration/audio")
    if status != "READY" and data.get("advance_state") is True:
        errors.append("blocked/query-required handoff cannot advance downstream state")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--episode-root", type=Path, help="Required for A->B/B->C to verify WhisperX files and audio hashes")
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read JSON input: {exc}")
        return 2
    errors = validate_handoff(payload, episode_root=args.episode_root)
    print(json.dumps({"status": "INVALID" if errors else "VALID", "errors": errors}, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
