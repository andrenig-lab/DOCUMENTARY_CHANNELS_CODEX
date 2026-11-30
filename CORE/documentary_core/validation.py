"""Structural validation for core records."""

from __future__ import annotations

import re

from .models import ArtifactRef, Episode


class ValidationError(ValueError):
    pass


_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{2,127}$")


def _required(value: str, field: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{field} is required")


def _id(value: str, field: str) -> None:
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise ValidationError(f"{field} has invalid identifier format")


def validate_episode(episode: Episode) -> None:
    _id(episode.episode_id, "episode_id")
    _id(episode.channel_id, "channel_id")
    _required(episode.title, "title")
    _required(episode.language, "language")
    if episode.version < 1:
        raise ValidationError("version must be >= 1")
    if episode.audio_locked and episode.status in {"IDEA", "PITCH_APPROVED"}:
        raise ValidationError("audio cannot be locked before editorial production")


def validate_artifact(artifact: ArtifactRef) -> None:
    _id(artifact.artifact_id, "artifact_id")
    _id(artifact.episode_id, "episode_id")
    _required(artifact.artifact_type, "artifact_type")
    _required(artifact.relative_path, "relative_path")
    if artifact.relative_path.startswith(("/", "\\")) or ".." in artifact.relative_path.split("/"):
        raise ValidationError("relative_path must remain inside the episode workspace")
    if not re.fullmatch(r"[a-fA-F0-9]{64}", artifact.sha256):
        raise ValidationError("sha256 must contain exactly 64 hexadecimal characters")
    _required(artifact.schema_version, "schema_version")