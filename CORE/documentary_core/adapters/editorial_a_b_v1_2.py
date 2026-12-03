"""Lossless A->B v1.2 adapter gated by a hash-validated WhisperX package."""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..handoff import validate_handoff


@dataclass
class EditorialHandoffResult:
    accepted: bool
    handoff_id: str
    contract_version: str
    envelope: dict[str, Any]
    source_payload: dict[str, Any]
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def adapt_editorial_handoff_v1_2(payload: dict[str, Any], *, episode_root: str | Path) -> EditorialHandoffResult:
    if not isinstance(payload, dict):
        raise TypeError("A->B payload must be a JSON object")
    source = deepcopy(payload)
    gate = validate_handoff(source, episode_root=episode_root)
    reference = deepcopy(source.get("whisperx_alignment"))
    envelope = {
        "adapter_id": "DOCUMENTARY_CHANNELS_A_B_V1_2",
        "contract_version": "1.2.0",
        "handoff_id": source.get("handoff_id"),
        "episode_id": source.get("episode_id"),
        "from_phase": source.get("from_phase"),
        "to_phase": source.get("to_phase"),
        "editorial_package_status": source.get("editorial_package_status"),
        "artifact_ids": deepcopy(source.get("artifact_ids", [])),
        "audio_locked": source.get("audio_locked") is True,
        "audio_hashes": deepcopy(source.get("audio_hashes", {})),
        "whisperx_alignment": reference,
    }
    return EditorialHandoffResult(
        accepted=gate.accepted,
        handoff_id=gate.handoff_id,
        contract_version="1.2.0",
        envelope=envelope,
        source_payload=source,
        errors=list(gate.errors),
        warnings=list(gate.warnings),
    )
