"""Application service joining core persistence, validation and event history."""

from __future__ import annotations

import json
import os
import re
import tempfile
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Any

from .event_store import EventStore
from .handoff import validate_handoff
from .adapters.editorial_a_b_v1_2 import adapt_editorial_handoff_v1_2
from .models import Approval, ArtifactRef, Channel, EditorialQuery, Episode, utc_now
from .states import transition
from .validation import validate_artifact, validate_episode


_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{2,127}$")
_ENTITY_KINDS = {
    "editorial_packages", "visual_plans", "beats", "scenes", "sources",
    "assets", "executions", "renders", "qc_reports", "handoffs", "editorial_queries",
}


class HandoffRejected(ValueError):
    def __init__(self, errors: list[str]):
        self.errors = errors
        super().__init__("Handoff rejected: " + "; ".join(errors))


class CoreService:
    def __init__(self, root: str | Path):
        self.root = Path(root).resolve()
        self.records = self.root / "records"
        self.records.mkdir(parents=True, exist_ok=True)
        self.events = EventStore(self.root / "events" / "event_log.jsonl")

    def _record_path(self, kind: str, record_id: str) -> Path:
        if not _ID.fullmatch(record_id):
            raise ValueError("Invalid record identifier")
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
        with self._record_path(kind, record_id).open("r", encoding="utf-8") as stream:
            return json.load(stream)

    def create_channel(self, channel: Channel) -> Channel:
        if not channel.channel_id or not channel.name or not channel.language:
            raise ValueError("channel_id, name and language are required")
        if self._record_path("channels", channel.channel_id).exists():
            raise FileExistsError(channel.channel_id)
        self.events.append("channel", channel.channel_id, "CHANNEL_CREATED", asdict(channel))
        self._write_record("channels", channel.channel_id, asdict(channel))
        return channel

    def create_episode(self, episode: Episode) -> Episode:
        validate_episode(episode)
        self._read_record("channels", episode.channel_id)
        if self._record_path("episodes", episode.episode_id).exists():
            raise FileExistsError(episode.episode_id)
        self.events.append("episode", episode.episode_id, "EPISODE_CREATED", asdict(episode))
        self._write_record("episodes", episode.episode_id, asdict(episode))
        return episode

    def get_episode(self, episode_id: str) -> Episode:
        return Episode(**self._read_record("episodes", episode_id))

    def transition_episode(
        self, episode_id: str, target_status: str, actor: str = "system"
    ) -> Episode:
        current = self.get_episode(episode_id)
        previous_status = current.status
        current.status = transition("episode", previous_status, target_status)
        current.version += 1
        self.events.append(
            "episode", episode_id, "EPISODE_STATE_CHANGED",
            {"from": previous_status, "to": current.status, "version": current.version},
            actor=actor,
        )
        self._write_record("episodes", episode_id, asdict(current))
        return current

    def recover_episode(self, episode_id: str) -> Episode:
        """Rebuild the episode snapshot from its immutable event history."""
        events = self.events.for_aggregate("episode", episode_id)
        created = next(
            (event for event in events if event.event_type == "EPISODE_CREATED"),
            None,
        )
        if created is None:
            raise LookupError(f"No creation event found for episode {episode_id}")
        episode = Episode(**created.payload)
        for event in events:
            if event.event_type != "EPISODE_STATE_CHANGED":
                continue
            if event.payload.get("from") != episode.status:
                raise ValueError(f"Event history is inconsistent for episode {episode_id}")
            episode.status = transition("episode", episode.status, event.payload["to"])
            episode.version = int(event.payload["version"])
        validate_episode(episode)
        self._write_record("episodes", episode_id, asdict(episode))
        return episode

    def add_artifact(self, artifact: ArtifactRef, actor: str = "system") -> ArtifactRef:
        validate_artifact(artifact)
        self._read_record("episodes", artifact.episode_id)
        if self._record_path("artifacts", artifact.artifact_id).exists():
            raise FileExistsError(artifact.artifact_id)
        self.events.append(
            "artifact", artifact.artifact_id, "ARTIFACT_REGISTERED",
            asdict(artifact), actor=actor,
        )
        self._write_record("artifacts", artifact.artifact_id, asdict(artifact))
        return artifact

    def record_approval(self, approval: Approval) -> Approval:
        if approval.decision not in {"APPROVED", "REJECTED", "CHANGES_REQUESTED"}:
            raise ValueError("Unsupported approval decision")
        if not approval.target_id or not approval.actor or not approval.target_type:
            raise ValueError("Approval target, type and actor are required")
        if self._record_path("approvals", approval.approval_id).exists():
            raise FileExistsError(approval.approval_id)
        self.events.append(
            approval.target_type, approval.target_id, "APPROVAL_RECORDED",
            asdict(approval), actor=approval.actor,
        )
        self._write_record("approvals", approval.approval_id, asdict(approval))
        return approval

    def register_entity(
        self, kind: str, record_id: str, record: Any, actor: str = "system"
    ) -> dict[str, Any]:
        """Persist a versioned domain entity without overwriting prior identities."""
        if kind not in _ENTITY_KINDS:
            raise ValueError(f"Unsupported entity kind: {kind}")
        payload = asdict(record) if is_dataclass(record) else record
        if not isinstance(payload, dict):
            raise TypeError("record must be a dataclass or dictionary")
        if self._record_path(kind, record_id).exists():
            raise FileExistsError(record_id)
        aggregate_type = {
            "editorial_queries": "editorial_query",
            "editorial_packages": "editorial_package",
            "visual_plans": "visual_plan",
            "qc_reports": "qc_report",
        }.get(kind, kind[:-1] if kind.endswith("s") else kind)
        self.events.append(
            aggregate_type, record_id, "ENTITY_REGISTERED", payload, actor=actor
        )
        self._write_record(kind, record_id, payload)
        return payload

    def record_handoff(self, payload: dict[str, Any], actor: str = "system",
                       episode_root: str | Path | None = None) -> dict[str, Any]:
        if (payload.get("from_phase"), payload.get("to_phase")) == ("A", "B"):
            if episode_root is None:
                raise HandoffRejected(["A->B recording requires episode_root to verify WhisperX and audio hashes"])
            adapted = adapt_editorial_handoff_v1_2(payload, episode_root=episode_root)
            if not adapted.accepted:
                raise HandoffRejected(adapted.errors)
            handoff_id = adapted.handoff_id
        else:
            if (payload.get("from_phase"), payload.get("to_phase")) == ("B", "C") and episode_root is None:
                raise HandoffRejected(["B->C recording requires episode_root to revalidate the WhisperX package"])
            result = validate_handoff(payload, episode_root=episode_root)
            if not result.accepted:
                raise HandoffRejected(result.errors)
            handoff_id = result.handoff_id
        # Persist the original source payload, not a lossy normalized projection.
        return self.register_entity("handoffs", handoff_id, payload, actor=actor)

    def open_editorial_query(self, query: EditorialQuery, actor: str) -> EditorialQuery:
        self._read_record("episodes", query.episode_id)
        if query.from_phase not in {"A", "B", "C"} or query.to_phase not in {"A", "B", "C"}:
            raise ValueError("Editorial query phases must be A, B or C")
        if query.from_phase == query.to_phase:
            raise ValueError("Editorial query must cross phase boundaries")
        if not query.affected_ids or not query.query_text.strip():
            raise ValueError("Editorial query requires affected IDs and a question")
        self.register_entity("editorial_queries", query.query_id, query, actor=actor)
        self.events.append(
            "editorial_query", query.query_id, "EDITORIAL_QUERY_OPENED",
            asdict(query), actor=actor,
        )
        return query

    def answer_editorial_query(
        self, query_id: str, response: str, actor: str
    ) -> dict[str, Any]:
        if not response.strip():
            raise ValueError("Editorial query response cannot be empty")
        query = self._read_record("editorial_queries", query_id)
        query["status"] = transition("editorial_query", query["status"], "ANSWERED")
        query["response"] = response
        query["answered_at"] = utc_now()
        query["version"] = int(query.get("version", 1)) + 1
        self.events.append(
            "editorial_query", query_id, "EDITORIAL_QUERY_ANSWERED",
            {"response": response, "version": query["version"]}, actor=actor,
        )
        self._write_record("editorial_queries", query_id, query)
        return query

    def close_editorial_query(self, query_id: str, actor: str) -> dict[str, Any]:
        query = self._read_record("editorial_queries", query_id)
        query["status"] = transition("editorial_query", query["status"], "CLOSED")
        query["version"] = int(query.get("version", 1)) + 1
        self.events.append(
            "editorial_query", query_id, "EDITORIAL_QUERY_CLOSED",
            {"version": query["version"]}, actor=actor,
        )
        self._write_record("editorial_queries", query_id, query)
        return query

    def get_entity(self, kind: str, record_id: str) -> dict[str, Any]:
        if kind not in _ENTITY_KINDS:
            raise ValueError(f"Unsupported entity kind: {kind}")
        return self._read_record(kind, record_id)
