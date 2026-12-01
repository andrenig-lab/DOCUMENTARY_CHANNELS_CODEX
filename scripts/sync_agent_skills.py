#!/usr/bin/env python3
"""Sync canonical AGENT_SKILLS into an agent's native discovery directory."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path
from typing import Any

TARGETS = {
    "codex": Path(".agents/skills"),
    "antigravity": Path(".agents/skills"),
    "claude-code": Path(".claude/skills"),
}
MANIFEST_NAME = ".documentary_channels_sync_manifest.json"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def collect_skill_files(source_root: Path) -> dict[str, Path]:
    result: dict[str, Path] = {}
    if not source_root.is_dir():
        raise FileNotFoundError(f"Skill source directory not found: {source_root}")
    for skill_dir in sorted(p for p in source_root.iterdir() if p.is_dir() and not p.is_symlink() and not p.name.startswith(".")):
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.is_file():
            continue
        for path in sorted(skill_dir.rglob("*")):
            if path.is_file() and not path.is_symlink() and "__pycache__" not in path.parts and path.name != ".DS_Store":
                result[path.relative_to(source_root).as_posix()] = path
    if not result:
        raise ValueError(f"No Skill packages found under {source_root}")
    return result


def load_manifest(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"schema_version": "1.0.0", "files": {}}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Invalid sync manifest {path}: {exc}") from exc
    if not isinstance(data, dict) or not isinstance(data.get("files"), dict):
        raise ValueError(f"Invalid sync manifest structure: {path}")
    return data


def sync_skills(
    source_root: Path,
    target_root: Path,
    *,
    force: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    source_files = collect_skill_files(source_root)
    manifest_path = target_root / MANIFEST_NAME
    previous = load_manifest(manifest_path)
    previous_files = previous.get("files", {})

    plan: list[tuple[str, Path, Path, str]] = []
    conflicts: list[str] = []
    unchanged = 0

    for relative, source in source_files.items():
        destination = target_root / relative
        source_hash = sha256_file(source)
        if not destination.exists():
            plan.append((relative, source, destination, source_hash))
            continue

        destination_hash = sha256_file(destination)
        if destination_hash == source_hash:
            unchanged += 1
            continue

        prior_record = previous_files.get(relative, {})
        prior_hash = prior_record.get("sha256") if isinstance(prior_record, dict) else None
        if force or (prior_hash and destination_hash == prior_hash):
            plan.append((relative, source, destination, source_hash))
        else:
            conflicts.append(relative)

    if conflicts:
        return {
            "status": "CONFLICT",
            "copied": 0,
            "updated": 0,
            "unchanged": unchanged,
            "conflicts": conflicts,
            "dry_run": dry_run,
        }

    copied = 0
    updated = 0
    next_manifest = dict(previous)
    next_manifest["schema_version"] = "1.0.0"
    next_files = dict(previous_files)

    for relative, source, destination, source_hash in plan:
        existed = destination.exists()
        if not dry_run:
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
            next_files[relative] = {"sha256": source_hash}
        if existed:
            updated += 1
        else:
            copied += 1

    if not dry_run:
        next_manifest["files"] = next_files
        target_root.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(
            json.dumps(next_manifest, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )

    return {
        "status": "DRY_RUN" if dry_run else "SUCCESS",
        "copied": copied,
        "updated": updated,
        "unchanged": unchanged,
        "conflicts": [],
        "dry_run": dry_run,
        "target": str(target_root),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Repository root")
    parser.add_argument("--target", choices=sorted(TARGETS), required=True)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--force", action="store_true", help="Overwrite destination conflicts")
    args = parser.parse_args()

    root = args.root.resolve()
    source = root / "AGENT_SKILLS"
    target = root / TARGETS[args.target]

    try:
        result = sync_skills(source, target, force=args.force, dry_run=args.dry_run)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}")
        return 2

    print(json.dumps(result, indent=2))
    return 1 if result["status"] == "CONFLICT" else 0


if __name__ == "__main__":
    sys.exit(main())
