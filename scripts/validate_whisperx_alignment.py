#!/usr/bin/env python3
"""Validate a released WhisperX package and print its handoff reference."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "CORE"))

from documentary_core.whisperx_gate import make_whisperx_reference, validate_whisperx_package


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--episode-root", type=Path, required=True)
    parser.add_argument("--package", required=True, help="Package path relative to episode root")
    parser.add_argument("--episode-id")
    args = parser.parse_args()
    result = validate_whisperx_package(
        args.package, args.episode_root, expected_episode_id=args.episode_id
    )
    output = {"status": "READY_FOR_PHASE_B" if result.accepted else "BLOCKED",
              "package_sha256": result.package_sha256, "errors": result.errors}
    if result.accepted:
        output["handoff_reference"] = make_whisperx_reference(result, args.package)
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0 if result.accepted else 2


if __name__ == "__main__":
    raise SystemExit(main())
