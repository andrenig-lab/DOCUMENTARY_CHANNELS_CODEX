"""Structural validation for core records."""

from __future__ import annotations

import re

from .models import ArtifactRef, Episode


class ValidationError(ValueError):
    pass


_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{2,127}$")
_SHA256 = re.compile(r"^[a-fA-F0-9]{64}$")
_WINDOWS_DRIVE = re.compile(r"^[A-Za-z]:")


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
    if episode.audio_locked:
        if episode.status in {
            "IDEA", "PITCH_APPROVED", "RESEARCH_IN_PROGRESS", "RESEARCH_LOCKED",
            "OUTLINE_APPROVED", "SCRIPT_DRAFT", "SCRIPT_APPROVED", "NARRATION_READY",
        }:
            raise ValidationError("audio cannot be locked before the AUDIO_LOCKED gate")
        if not episode.audio_artifact_id or not _ID.fullmatch(episode.audio_artifact_id):
            raise ValidationError("locked audio requires a valid audio_artifact_id")
        if not episode.audio_sha256 or not _SHA256.fullmatch(episode.audio_sha256):
            raise ValidationError("locked audio requires a SHA-256 fingerprint")
        if episode.audio_duration_seconds is None or episode.audio_duration_seconds <= 0:
            raise ValidationError("locked audio requires a positive measured duration")


def validate_artifact(artifact: ArtifactRef) -> None:
    _id(artifact.artifact_id, "artifact_id")
    _id(artifact.episode_id, "episode_id")
    _required(artifact.artifact_type, "artifact_type")
    _required(artifact.relative_path, "relative_path")
    normalized = artifact.relative_path.replace("\\", "/")
    if (
        normalized.startswith("/")
        or _WINDOWS_DRIVE.match(normalized)
        or ".." in normalized.split("/")
    ):
        raise ValidationError("relative_path must remain inside the episode workspace")
    if not _SHA256.fullmatch(artifact.sha256):
        raise ValidationError("sha256 must contain exactly 64 hexadecimal characters")
    _required(artifact.schema_version, "schema_version")