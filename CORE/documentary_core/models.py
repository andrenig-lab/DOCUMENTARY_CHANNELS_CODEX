"""Canonical records. Records are intentionally independent of phase-specific payloads."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def make_id(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex}"


@dataclass
class Channel:
    channel_id: str
    name: str
    language: str
    visual_profile_id: str
    status: str = "ACTIVE"
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class Episode:
    episode_id: str
    channel_id: str
    title: str
    language: str
    status: str = "IDEA"
    current_phase: str = "A"
    version: int = 1
    audio_locked: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class ArtifactRef:
    artifact_id: str
    episode_id: str
    artifact_type: str
    relative_path: str
    sha256: str
    schema_version: str
    status: str = "DRAFT"
    source_url: str | None = None
    license_id: str | None = None
    approved_by: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class Approval:
    approval_id: str
    target_type: str
    target_id: str
    decision: str
    actor: str
    rationale: str
    created_at: str = field(default_factory=utc_now)


@dataclass
class EngineRequirement:
    required_capabilities: list[str]
    preferred_engine_ids: list[str] = field(default_factory=list)
    max_cost_tier: str | None = None
    constraints: dict[str, Any] = field(default_factory=dict)


@dataclass
class Execution:
    execution_id: str
    episode_id: str
    phase: str
    engine_id: str
    status: str = "PENDING"
    input_artifact_ids: list[str] = field(default_factory=list)
    output_artifact_ids: list[str] = field(default_factory=list)
    started_at: str | None = None
    finished_at: str | None = None
    error: str | None = None


@dataclass
class Render:
    render_id: str
    episode_id: str
    execution_id: str
    file_path: str
    sha256: str
    duration_seconds: float
    profile: dict[str, Any] = field(default_factory=dict)


@dataclass
class QCReport:
    report_id: str
    episode_id: str
    render_id: str
    technical_status: str
    human_review_status: str
    checks: list[dict[str, Any]] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


@dataclass
class Event:
    event_id: str
    aggregate_type: str
    aggregate_id: str
    event_type: str
    payload: dict[str, Any]
    occurred_at: str = field(default_factory=utc_now)
    actor: str = "system"
    schema_version: str = "1.0.0"


def to_dict(record: Any) -> dict[str, Any]:
    """Convert a dataclass record into a JSON-ready dictionary."""
    return asdict(record)