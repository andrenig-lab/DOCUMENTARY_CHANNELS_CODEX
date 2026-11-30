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
    audio_artifact_id: str | None = None
    audio_sha256: str | None = None
    audio_duration_seconds: float | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class EditorialPackage:
    package_id: str
    episode_id: str
    version: int
    status: str
    schema_version: str
    artifact_ids: list[str] = field(default_factory=list)
    approved_at: str | None = None


@dataclass
class VisualPlan:
    visual_plan_id: str
    episode_id: str
    version: int
    visual_model_id: str
    status: str
    schema_version: str
    scene_ids: list[str] = field(default_factory=list)
    artifact_ids: list[str] = field(default_factory=list)


@dataclass
class Beat:
    beat_id: str
    episode_id: str
    chapter_id: str
    order_index: int
    narration_start_seconds: float
    narration_end_seconds: float
    function: str
    description: str
    claim_ids: list[str] = field(default_factory=list)
    timebase: str = "AUDIO_SECONDS"


@dataclass
class Scene:
    scene_id: str
    episode_id: str
    sequence_index: int
    start_seconds: float
    end_seconds: float
    visual_function: str
    beat_ids: list[str] = field(default_factory=list)
    asset_ids: list[str] = field(default_factory=list)
    status: str = "DRAFT"
    requirements: dict[str, Any] = field(default_factory=dict)
    timebase: str = "AUDIO_SECONDS"


@dataclass
class Source:
    source_id: str
    source_kind: str
    title: str
    url: str
    creator: str | None = None
    license_id: str | None = None
    commercial_use: bool | None = None
    attribution_required: bool | None = None
    accessed_at: str | None = None
    notes: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class Asset:
    asset_id: str
    episode_id: str
    asset_type: str
    relative_path: str | None
    sha256: str | None
    source_ids: list[str] = field(default_factory=list)
    rights_status: str = "UNKNOWN"
    approval_status: str = "NOT_STARTED"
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
class EditorialQuery:
    query_id: str
    episode_id: str
    from_phase: str
    to_phase: str
    affected_ids: list[str]
    query_text: str
    status: str = "OPEN"
    response: str | None = None
    created_at: str = field(default_factory=utc_now)
    answered_at: str | None = None
    version: int = 1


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