#!/usr/bin/env python3
"""Static quality gate for canonical Agent Skills; not a runtime invocation test."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

FRONTMATTER = re.compile(r"\A---\s*\n(?P<meta>.*?)\n---\s*(?:\n|\Z)", re.DOTALL)
NAME = re.compile(r"^name:\s*([a-z0-9][a-z0-9-]*)\s*$", re.MULTILINE)
DESCRIPTION = re.compile(r"^description:\s*(.*?)\s*$", re.MULTILINE)
VALIDATION_HEADING = re.compile(r"^##\s+.*(?:acceptance|validation|quality|qc|gate|test).*", re.I | re.M)

def audit(root: Path) -> tuple[list[str], list[str], int]:
    errors: list[str] = []
    gaps: list[str] = []
    skill_root = root / "AGENT_SKILLS"
    if not skill_root.is_dir():
        return [f"Missing {skill_root}"], [], 0
    packages = sorted(p for p in skill_root.iterdir() if p.is_dir() and not p.name.startswith("."))
    checked = 0
    for package in packages:
        path = package / "SKILL.md"
        if not path.is_file():
            errors.append(f"{package.name}: missing SKILL.md")
            continue
        checked += 1
        content = path.read_text(encoding="utf-8")
        match = FRONTMATTER.match(content)
        if not match:
            errors.append(f"{path}: invalid/missing YAML frontmatter")
            continue
        meta = match.group("meta")
        name = NAME.search(meta)
        desc = DESCRIPTION.search(meta)
        if not name or name.group(1) != package.name:
            errors.append(f"{path}: frontmatter name must match package directory")
        if not desc or len(desc.group(1).strip()) < 20:
            errors.append(f"{path}: actionable description of at least 20 chars required")
        if "\\n" in content:
            errors.append(f"{path}: literal backslash-n sequence found; use actual newlines")
        headings = [line[3:].strip().lower() for line in content.splitlines() if line.startswith("## ")]
        if not any(h in ("purpose", "purpose and authority", "scope", "direction") for h in headings):
            gaps.append(f"{package.name}: purpose/scope heading should be explicit")
        if not any(h in ("output", "outputs", "required report") for h in headings):
            gaps.append(f"{package.name}: output contract heading should be explicit")
        if not VALIDATION_HEADING.search(content):
            gaps.append(f"{package.name}: add measurable validation/acceptance criteria")
        if not re.search(r"^##\s+.*(failure|recovery|prohibited|constraints|rules).*", content, re.I | re.M):
            gaps.append(f"{package.name}: add failure, recovery or explicit stop/prohibition rules")
        if not re.search(r"^##\s+.*(example|acceptance|test).*", content, re.I | re.M):
            gaps.append(f"{package.name}: add a concrete example or test procedure")
    if checked == 0:
        errors.append("No canonical Skill packages found")
    return errors, gaps, checked

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    errors, gaps, checked = audit(args.root.resolve())
    for item in errors:
        print(f"ERROR: {item}")
    for item in gaps:
        print(f"GAP: {item}")
    print(f"SKILL_PACKAGE_AUDIT={'FAIL' if errors else 'PASS'}; packages={checked}; authoring_gaps={len(gaps)}")
    print("This checks static package hygiene only; it does not invoke Skills in Codex or another agent.")
    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main())
