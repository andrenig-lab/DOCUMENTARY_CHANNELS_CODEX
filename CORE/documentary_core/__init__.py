"""Core primitives for DOCUMENTARY_CHANNELS."""

from .models import (
    Approval, Asset, ArtifactRef, Beat, Channel, EditorialPackage,
    EditorialQuery, EngineRequirement, Episode, Event, Execution, QCReport,
    Render, Scene, Source, VisualPlan,
)
from .event_store import EventStore
from .workspace import EpisodeWorkspace
from .capabilities import CapabilityRegistry, EngineCapability, EngineSelectionError
from .states import InvalidTransition, transition
from .validation import ValidationError, validate_episode, validate_artifact
from .service import CoreService, HandoffRejected
from .handoff import HandoffResult, validate_handoff

__all__ = [
    "Approval", "Asset", "ArtifactRef", "Beat", "Channel",
    "EditorialPackage", "EditorialQuery", "EngineRequirement", "Episode",
    "Event", "Execution", "QCReport", "Render", "Scene", "Source",
    "VisualPlan", "EventStore", "EpisodeWorkspace", "CapabilityRegistry",
    "EngineCapability", "EngineSelectionError", "InvalidTransition",
    "transition", "ValidationError", "validate_episode",
    "validate_artifact", "CoreService", "HandoffRejected",
    "HandoffResult", "validate_handoff",
]