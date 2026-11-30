"""Small append-only JSONL event store with durable writes."""

from __future__ import annotations

import json
import os
import threading
from pathlib import Path
from typing import Any, Iterator

from .models import Event, make_id, utc_now


class EventStore:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()

    def append(
        self,
        aggregate_type: str,
        aggregate_id: str,
        event_type: str,
        payload: dict[str, Any],
        actor: str = "system",
    ) -> Event:
        event = Event(
            event_id=make_id("evt"),
            aggregate_type=aggregate_type,
            aggregate_id=aggregate_id,
            event_type=event_type,
            payload=payload,
            occurred_at=utc_now(),
            actor=actor,
        )
        line = json.dumps(event.__dict__, ensure_ascii=False, sort_keys=True)
        with self._lock:
            with self.path.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(line + "\n")
                stream.flush()
                os.fsync(stream.fileno())
        return event

    def read_all(self) -> Iterator[Event]:
        if not self.path.exists():
            return iter(())
        def records() -> Iterator[Event]:
            with self.path.open("r", encoding="utf-8") as stream:
                for number, line in enumerate(stream, start=1):
                    if not line.strip():
                        continue
                    try:
                        raw = json.loads(line)
                        yield Event(**raw)
                    except Exception as exc:
                        raise ValueError(
                            f"Corrupt event log at line {number}: {exc}"
                        ) from exc
        return records()

    def for_aggregate(self, aggregate_type: str, aggregate_id: str) -> list[Event]:
        return [
            event for event in self.read_all()
            if event.aggregate_type == aggregate_type
            and event.aggregate_id == aggregate_id
        ]