"""Capability registry and deterministic engine selection."""

from __future__ import annotations

from dataclasses import dataclass, field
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
        preferred_order = list(preferred)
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
        for engine_id in preferred_order:
            if engine_id in by_id:
                return by_id[engine_id]
        return sorted(eligible, key=lambda item: item.engine_id)[0]

    def get(self, engine_id: str) -> EngineCapability:
        try:
            return self._engines[engine_id]
        except KeyError as exc:
            raise EngineSelectionError(f"Unknown engine: {engine_id}") from exc