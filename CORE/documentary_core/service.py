"""Application service joining core persistence, validation and event history."""

from __future__ import annotations

import json
import os
import tempfile
from dataclasses import asdict
from pathlib import Path
from typing import Any

from .event_store import EventStore
from .models import Approval, ArtifactRef, Channel, Episode, make_id
from .states import transition
from .validation import validate_artifact, validate_episode


class CoreService:
    def __init__(self, root: str | Path):
        self.root = Path(root).resolve()
        self.records = self.root / "records"
        self.records.mkdir(parents=True, exist_ok=True)
        self.events = EventStore(self.root / "events" / "event_log.jsonl")

    def _record_path(self, kind: str, record_id: str) -> Path:
        return self.records / kind / f"{record_id}.json"

    def _write_record(self, kind: str, record_id: str, value: dict[str, Any]) -> None:
        target = self._record_path(kind, record_id)
        target.parent.mkdir(parents=True, exist_ok=True)
        fd, temporary = tempfile.mkstemp(
            prefix=target.name + ".", suffix=".tmp", dir=str(target.parent)
        )
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
                json.dump(value, stream, ensure_ascii=False, indent=2, sort_keys=True)
                stream.write("\n")
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, target)
        except Exception:
            try:
                os.unlink(temporary)
            except FileNotFoundError:
                pass
            raise

    def _read_record(self, kind: str, record_id: str) -> dict[str, Any]:
        path = self._record_path(kind, record_id)
        with path.open("r", encoding="utf-8") as stream:
            return json.load(stream)

    def create_channel(self, channel: Channel) -> Channel:
        if not channel.channel_id or not channel.name or not channel.language:
            raise ValueError("channel_id, name and language are required")
        target = self._record_path("channels", channel.channel_id)
        if target.exists():
            raise FileExistsError(channel.channel_id)
        self._write_record("channels", channel.channel_id, asdict(channel))
        self.events.append("channel", channel.channel_id, "CHANNEL_CREATED", asdict(channel))
        return channel

    def create_episode(self, episode: Episode) -> Episode:
        validate_episode(episode)
        self._read_record("channels", episode.channel_id)
        target = self._record_path("episodes", episode.episode_id)
        if target.exists():
            raise FileExistsError(episode.episode_id)
        self._write_record("episodes", episode.episode_id, asdict(episode))
        self.events.append("episode", episode.episode_id, "EPISODE_CREATED", asdict(episode))
        return episode

    def get_episode(self, episode_id: str) -> Episode:
        return Episode(**self._read_record("episodes", episode_id))

    def transition_episode(
        self, episode_id: str, target_status: str, actor: str = "system"
    ) -> Episode:
        current = self.get_episode(episode_id)
        next_status = transition("episode", current.status, target_status)
        current.status = next_status
        current.version += 1
        self._write_record("episodes", episode_id, asdict(current))
        self.events.append(
            "episode", episode_id, "EPISODE_STATE_CHANGED",
            {"from": self.get_episode_status_from_event(episode_id), "to": next_status,
             "version": current.version},
            actor=actor,
        )
        return current

    def get_episode_status_from_event(self, episode_id: str) -> str:
        events = self.events.for_aggregate("episode", episode_id)
        for event in reversed(events):
            if event.event_type == "EPISODE_STATE_CHANGED":
                return str(event.payload["to"])
        for event in events:
            if event.event_type == "EPISODE_CREATED":
                return str(event.payload["status"])
        return "UNKNOWN"

    def add_artifact(self, artifact: ArtifactRef, actor: str = "system") -> ArtifactRef:
        validate_artifact(artifact)
        self._read_record("episodes", artifact.episode_id)
        target = self._record_path("artifacts", artifact.artifact_id)
        if target.exists():
            raise FileExistsError(artifact.artifact_id)
        self._write_record("artifacts", artifact.artifact_id, asdict(artifact))
        self.events.append(
            "artifact", artifact.artifact_id, "ARTIFACT_REGISTERED",
            asdict(artifact), actor=actor,
        )
        return artifact

    def record_approval(self, approval: Approval) -> Approval:
        if approval.decision not in {"APPROVED", "REJECTED", "CHANGES_REQUESTED"}:
            raise ValueError("Unsupported approval decision")
        if not approval.target_id or not approval.actor:
            raise ValueError("Approval target and actor are required")
        self._write_record("approvals", approval.approval_id, asdict(approval))
        self.events.append(
            approval.target_type, approval.target_id, "APPROVAL_RECORDED",
            asdict(approval), actor=approval.actor,
        )
        return approval