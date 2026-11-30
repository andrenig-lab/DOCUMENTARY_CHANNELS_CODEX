"""Episode workspace, atomic JSON writes and artifact hashing."""

from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any


_SAFE = re.compile(r"[^A-Za-z0-9._-]+")


def safe_segment(value: str) -> str:
    cleaned = _SAFE.sub("-", value.strip()).strip(".-")
    if not cleaned or cleaned in {".", ".."}:
        raise ValueError("Invalid path segment")
    return cleaned


class EpisodeWorkspace:
    def __init__(self, root: str | Path, channel_id: str, episode_id: str):
        self.root = Path(root).resolve()
        self.channel_id = safe_segment(channel_id)
        self.episode_id = safe_segment(episode_id)
        self.path = self.root / "channels" / self.channel_id / "episodes" / self.episode_id

    def initialize(self) -> Path:
        folders = [
            "editorial", "visual", "assets", "handoff", "executions",
            "renders", "qc", "logs",
        ]
        self.path.mkdir(parents=True, exist_ok=True)
        for folder in folders:
            (self.path / folder).mkdir(exist_ok=True)
        return self.path

    def write_json(self, relative_path: str, data: dict[str, Any]) -> Path:
        base = self.path.resolve()
        target = (base / relative_path).resolve()
        if base not in target.parents:
            raise ValueError("Workspace path traversal rejected")
        target.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True)
        fd, temporary = tempfile.mkstemp(
            prefix=target.name + ".", suffix=".tmp", dir=str(target.parent)
        )
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
                stream.write(payload + "\n")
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

    def read_json(self, relative_path: str) -> dict[str, Any]:
        base = self.path.resolve()
        target = (base / relative_path).resolve()
        if base not in target.parents:
            raise ValueError("Workspace path traversal rejected")
        with target.open("r", encoding="utf-8") as stream:
            value = json.load(stream)
        if not isinstance(value, dict):
            raise ValueError("Expected a JSON object")
        return value

    @staticmethod
    def sha256(path: str | Path) -> str:
        digest = hashlib.sha256()
        with Path(path).open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()