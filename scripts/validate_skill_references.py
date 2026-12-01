#!/usr/bin/env python3
"""Validate repository-root file references explicitly cited by canonical Skills."""
from __future__ import annotations
import argparse
import re
import sys
from pathlib import Path

PATH_TOKEN = re.compile(chr(96) + r"([A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)+\.(?:md|csv|json|py|yml|yaml|zip))" + chr(96))

def audit(root: Path) -> tuple[list[str], int, int]:
    errors: list[str] = []
    skills = sorted((root / "AGENT_SKILLS").glob("*/SKILL.md"))
    checked_refs = 0
    for skill in skills:
        content = skill.read_text(encoding="utf-8")
        for token in sorted(set(PATH_TOKEN.findall(content))):
            checked_refs += 1
            if not (root / token).is_file():
                errors.append(f"{skill.relative_to(root)}: referenced repository file does not exist: {token}")
    return errors, len(skills), checked_refs

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    errors, skills, refs = audit(args.root.resolve())
    for error in errors:
        print(f"ERROR: {error}")
    print(f"SKILL_REFERENCE_AUDIT={'FAIL' if errors else 'PASS'}; skills={skills}; references={refs}; missing={len(errors)}")
    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main())
