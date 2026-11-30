"""Persistent capability registry and deterministic engine selection."""

from __future__ import annotations

import json
import os
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Iterable


class EngineSelectionError(RuntimeError):
    pass


@dataclass(frozen=True)
class EngineCapability:
    engine_id: str
    capabilities: frozenset[str]
    status: str = "VERIFIED"
    cost_tier: str = "FREE"
    version: str = "unknown"
    constraints: dict[str, str] = field(default_factory=dict)


class CapabilityRegistry:
    def __init__(self, engines: Iterable[EngineCapability] = ()):
        self._engines = {engine.engine_id: engine for engine in engines}

    def register(self, engine: EngineCapability) -> None:
        if not engine.engine_id:
            raise ValueError("engine_id is required")
        self._engines[engine.engine_id] = engine

    def list_engines(self) -> list[EngineCapability]:
        return sorted(self._engines.values(), key=lambda item: item.engine_id)

    def select(
        self,
        required: Iterable[str],
        preferred: Iterable[str] = (),
        allowed_statuses: tuple[str, ...] = ("VERIFIED",),
    ) -> EngineCapability:
        required_set = frozenset(required)
        eligible = [
            engine for engine in self._engines.values()
            if engine.status in allowed_statuses
            and required_set.issubset(engine.capabilities)
        ]
        if not eligible:
            missing = ", ".join(sorted(required_set)) or "(none)"
            raise EngineSelectionError(
                f"No verified engine satisfies required capabilities: {missing}"
            )
        by_id = {engine.engine_id: engine for engine in eligible}
        for engine_id in preferred:
            if engine_id in by_id:
                return by_id[engine_id]
        return sorted(eligible, key=lambda item: item.engine_id)[0]

    def get(self, engine_id: str) -> EngineCapability:
        try:
            return self._engines[engine_id]
        except KeyError as exc:
            raise EngineSelectionError(f"Unknown engine: {engine_id}") from exc

    def save(self, path: str | Path) -> Path:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "schema_version": "1.0.0",
            "engines": [
                {
                    **asdict(engine),
                    "capabilities": sorted(engine.capabilities),
                }
                for engine in self.list_engines()
            ],
        }
        fd, temporary = tempfile.mkstemp(
            prefix=target.name + ".", suffix=".tmp", dir=str(target.parent)
        )
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
                json.dump(payload, stream, ensure_ascii=False, indent=2, sort_keys=True)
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
        return target

    @classmethod
    def load(cls, path: str | Path) -> "CapabilityRegistry":
        with Path(path).open("r", encoding="utf-8") as stream:
            payload = json.load(stream)
        if payload.get("schema_version") != "1.0.0":
            raise ValueError("Unsupported capability registry schema version")
        engines = [
            EngineCapability(
                engine_id=item["engine_id"],
                capabilities=frozenset(item["capabilities"]),
                status=item.get("status", "UNVERIFIED"),
                cost_tier=item.get("cost_tier", "UNKNOWN"),
                version=item.get("version", "unknown"),
                constraints=item.get("constraints", {}),
            )
            for item in payload.get("engines", [])
        ]
        return cls(engines)
