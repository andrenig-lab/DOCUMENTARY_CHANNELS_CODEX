"""Core primitives for DOCUMENTARY_CHANNELS."""

from .models import (
    Approval, ArtifactRef, Channel, EngineRequirement, Episode, Event,
    Execution, QCReport, Render,
)
from .event_store import EventStore
from .workspace import EpisodeWorkspace
from .capabilities import CapabilityRegistry, EngineCapability, EngineSelectionError
from .states import InvalidTransition, transition
from .validation import ValidationError, validate_episode, validate_artifact
from .service import CoreService

__all__ = [
    "Approval", "ArtifactRef", "Channel", "EngineRequirement", "Episode",
    "Event", "Execution", "QCReport", "Render", "EventStore",
    "EpisodeWorkspace", "CapabilityRegistry", "EngineCapability",
    "EngineSelectionError", "InvalidTransition", "transition",
    "ValidationError", "validate_episode", "validate_artifact", "CoreService",
]