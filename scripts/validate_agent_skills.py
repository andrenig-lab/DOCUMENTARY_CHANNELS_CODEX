#!/usr/bin/env python3
"""Validate canonical Agent Skill package names and required frontmatter."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

FRONTMATTER = re.compile(r"\A---\s*\n(?P<meta>.*?)\n---\s*(?:\n|\Z)", re.DOTALL)
NAME = re.compile(r"^name:\s*([a-z0-9][a-z0-9-]*)\s*$", re.MULTILINE)
DESCRIPTION = re.compile(r"^description:\s*(.*?)\s*$", re.MULTILINE)


def validate_skill(skill_dir: Path) -> list[str]:
    errors: list[str] = []
    skill_file = skill_dir / "SKILL.md"
    if not skill_file.is_file():
        return [f"{skill_dir}: missing SKILL.md"]

    text = skill_file.read_text(encoding="utf-8")
    match = FRONTMATTER.match(text)
    if not match:
        return [f"{skill_file}: missing valid YAML frontmatter block"]

    metadata = match.group("meta")
    name_match = NAME.search(metadata)
    description_match = DESCRIPTION.search(metadata)

    if not name_match:
        errors.append(f"{skill_file}: missing or invalid 'name' field")
    elif name_match.group(1) != skill_dir.name:
        errors.append(
            f"{skill_file}: name '{name_match.group(1)}' does not match directory '{skill_dir.name}'"
        )

    if not description_match or len(description_match.group(1).strip()) < 20:
        errors.append(f"{skill_file}: description must contain at least 20 characters")

    return errors


def validate_root(root: Path) -> tuple[list[str], int]:
    skills_root = root / "AGENT_SKILLS"
    if not skills_root.is_dir():
        return [f"{skills_root}: directory not found"], 0

    skill_dirs = sorted(
        p for p in skills_root.iterdir()
        if p.is_dir() and not p.name.startswith(".")
    )
    errors: list[str] = []
    names: dict[str, Path] = {}
    checked = 0

    for skill_dir in skill_dirs:
        if not (skill_dir / "SKILL.md").exists():
            continue
        checked += 1
        errors.extend(validate_skill(skill_dir))
        try:
            raw = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
            match = FRONTMATTER.match(raw)
            name_match = NAME.search(match.group("meta")) if match else None
            if name_match:
                name = name_match.group(1)
                if name in names:
                    errors.append(
                        f"{skill_dir}: duplicate skill name '{name}' also used by {names[name]}"
                    )
                else:
                    names[name] = skill_dir
        except OSError as exc:
            errors.append(f"{skill_dir}: unable to read SKILL.md: {exc}")

    if checked == 0:
        errors.append(f"{skills_root}: no skill packages found")
    return errors, checked


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()

    errors, checked = validate_root(args.root.resolve())
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        print(f"FAILED: {checked} skill package(s) checked; {len(errors)} error(s)")
        return 1

    print(f"OK: {checked} skill package(s) passed metadata validation")
    return 0


if __name__ == "__main__":
    sys.exit(main())
