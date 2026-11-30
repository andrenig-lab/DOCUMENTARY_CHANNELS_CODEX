"""Lossless adapter for the DOCUMENTARY_CHANNELS A->B handoff v1.1.0."""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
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


def adapt_editorial_handoff_v1_1(payload: dict[str, Any]) -> EditorialHandoffResult:
    """Validate documented A->B fields and preserve the entire source payload.

    The general contract defines required editorial concepts but does not
    define a complete internal JSON schema. This adapter therefore does not
    infer dossier/source structures or rename undocumented fields.
    """
    if not isinstance(payload, dict):
        raise TypeError("A->B payload must be a JSON object")

    source = deepcopy(payload)
    gate = validate_handoff(source)
    envelope = {
        "adapter_id": "DOCUMENTARY_CHANNELS_A_B_V1_1",
        "contract_version": str(source.get("schema_version", "1.1.0")),
        "handoff_id": source.get("handoff_id"),
        "episode_id": source.get("episode_id"),
        "from_phase": source.get("from_phase"),
        "to_phase": source.get("to_phase"),
        "editorial_package_status": source.get("editorial_package_status"),
        "artifact_ids": deepcopy(source.get("artifact_ids", [])),
        "audio_locked": source.get("audio_locked") is True,
        "audio_sha256": source.get("audio_sha256"),
        "audio_duration_seconds": source.get("audio_duration_seconds"),
    }
    return EditorialHandoffResult(
        accepted=gate.accepted,
        handoff_id=gate.handoff_id,
        contract_version=envelope["contract_version"],
        envelope=envelope,
        source_payload=source,
        errors=list(gate.errors),
        warnings=list(gate.warnings),
    )
