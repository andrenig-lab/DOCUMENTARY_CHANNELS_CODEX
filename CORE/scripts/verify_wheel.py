"""Verify that the built Core wheel contains the adapter package."""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

wheel_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("dist")
wheels = sorted(wheel_dir.glob("*.whl"))
if len(wheels) != 1:
    raise SystemExit(f"Expected exactly one wheel in {wheel_dir}, found {len(wheels)}")

required = {
    "documentary_core/adapters/__init__.py",
    "documentary_core/adapters/visual_planning_v2.py",
    "documentary_core/adapters/vox_bc_v1_1.py",
    "documentary_core/adapters/vox_bc_export.py",
}
with zipfile.ZipFile(wheels[0]) as archive:
    names = set(archive.namelist())
missing = sorted(required - names)
if missing:
    raise SystemExit("Wheel is missing adapter modules: " + ", ".join(missing))
print(f"CORE_WHEEL_PACKAGE_AUDIT=PASS; wheel={wheels[0].name}; adapters={len(required)}")
