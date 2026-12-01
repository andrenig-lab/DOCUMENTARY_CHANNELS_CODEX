#!/usr/bin/env python3
"""Run a synthetic Vox B-C ZIP through the exact supplied FASE C source packages.

This is a pre-render compatibility probe only. It refuses non-synthetic packages
and never invokes a renderer.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath
from typing import Any

EXPECTED_PREFLIGHT_SHA256 = "cffb07a1865165102ee01dd6c5e4339827d2af8dc17b8ea7ef014d548ff3ede2"
EXPECTED_EXECUTION_CORE_SHA256 = "febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3"
SYNTHETIC_CLASSIFICATION = "SYNTHETIC_TEST_ONLY_NOT_A_REAL_EPISODE"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_extract(archive_path: Path, destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=False)
    with zipfile.ZipFile(archive_path) as archive:
        for info in archive.infolist():
            name = info.filename.replace("\\", "/")
            relative = PurePosixPath(name)
            if relative.is_absolute() or any(part in {"", ".", ".."} for part in relative.parts):
                raise ValueError(f"Unsafe ZIP member: {info.filename}")
            mode = (info.external_attr >> 16) & 0xFFFF
            if (mode & 0o170000) == 0o120000:
                raise ValueError(f"Symlink is not allowed: {info.filename}")
            target = (destination / Path(*relative.parts)).resolve()
            if destination.resolve() not in target.parents and target != destination.resolve():
                raise ValueError(f"ZIP member escapes destination: {info.filename}")
        archive.extractall(destination)


def find_source_root(extracted: Path, relative: str) -> Path:
    matches = list(extracted.rglob(relative))
    if len(matches) != 1:
        raise FileNotFoundError(f"Expected one {relative} in {extracted}, found {len(matches)}")
    return matches[0].parent


def import_from_root(root: Path, module_name: str):
    for name in (
        "delivery_preflight", "visual_catalog", "delivery_importer",
        "asset_registry", "timeline_builder", "visual_interpreter",
        "engine_adapters", "composition_engine", "execution_core",
    ):
        sys.modules.pop(name, None)
    sys.path.insert(0, str(root))
    try:
        return importlib.import_module(module_name)
    except Exception:
        sys.path.pop(0)
        raise


def clear_import_root(root: Path) -> None:
    if sys.path and sys.path[0] == str(root):
        sys.path.pop(0)
    for name in (
        "delivery_preflight", "visual_catalog", "delivery_importer",
        "asset_registry", "timeline_builder", "visual_interpreter",
        "engine_adapters", "composition_engine", "execution_core",
    ):
        sys.modules.pop(name, None)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--delivery-zip", required=True, type=Path)
    parser.add_argument("--preflight-zip", required=True, type=Path)
    parser.add_argument("--execution-core-zip", required=True, type=Path)
    parser.add_argument("--workspace", type=Path, help="Optional persistent output folder")
    args = parser.parse_args()

    for label, path, expected in (
        ("Preflight", args.preflight_zip, EXPECTED_PREFLIGHT_SHA256),
        ("Execution Core", args.execution_core_zip, EXPECTED_EXECUTION_CORE_SHA256),
    ):
        actual = sha256_file(path)
        if actual.lower() != expected.lower():
            raise SystemExit(f"{label} source ZIP SHA-256 mismatch: {actual}")

    with tempfile.TemporaryDirectory(prefix="vox_fase_c_probe_") as temp:
        temp_root = Path(temp)
        preflight_extract = temp_root / "preflight"
        execution_extract = temp_root / "execution_core"
        delivery_extract = temp_root / "delivery"
        safe_extract(args.preflight_zip, preflight_extract)
        safe_extract(args.execution_core_zip, execution_extract)
        safe_extract(args.delivery_zip, delivery_extract)

        delivery_manifest = json.loads(
            (delivery_extract / "delivery_manifest.json").read_text(encoding="utf-8-sig")
        )
        audit_path = delivery_extract / "handoff_audit.json"
        if not audit_path.is_file():
            raise SystemExit("handoff_audit.json is required for synthetic probe classification")
        audit = json.loads(audit_path.read_text(encoding="utf-8-sig"))
        if audit.get("classification") != SYNTHETIC_CLASSIFICATION:
            raise SystemExit("Refusing non-synthetic package; this harness is test-only")
        if audit.get("exporter") != "VOX_BC_EXPORTER_v1.0.0":
            raise SystemExit("handoff_audit.json does not identify Vox B-C Exporter v1.0.0")
        if audit.get("delivery_manifest_sha256") != sha256_file(delivery_extract / "delivery_manifest.json"):
            raise SystemExit("delivery_manifest_sha256 in handoff audit does not match package manifest")
        declared_audio = {
            item["chapter_id"]: item.get("audio_sha256")
            for item in delivery_manifest.get("chapters", [])
        }
        if audit.get("audio_hashes") != declared_audio:
            raise SystemExit("audio_hashes in handoff audit do not match delivery manifest")

        preflight_root = find_source_root(preflight_extract, "delivery_preflight.py")
        preflight = import_from_root(preflight_root, "delivery_preflight")
        try:
            preflight_result = preflight.preflight_delivery(delivery_extract)
        finally:
            clear_import_root(preflight_root)

        execution_root = find_source_root(execution_extract, "execution_core.py")
        execution_core = import_from_root(execution_root, "execution_core")
        try:
            output_workspace = args.workspace.resolve() if args.workspace else temp_root / "runs"
            first = execution_core.run_execution_core(
                args.delivery_zip, output_workspace / "capability_discovery"
            )
            stages = first.get("stages", {})
            if first.get("status") in {"BLOCKED_ASSET_ELIGIBILITY", "EXECUTION_CORE_FAILED"}:
                raise SystemExit(
                    "Execution Core did not reach engine capability discovery: "
                    + json.dumps(first, ensure_ascii=False)
                )
            requirements = stages.get("engine_requirements", {}).get("required_engine_capabilities")
            if not isinstance(requirements, list) or not requirements:
                raise SystemExit("Execution Core did not expose required engine capabilities")

            adapter_id = "synthetic-fixture-capability-only"
            adapter_config = temp_root / "synthetic_adapter.json"
            adapter_config.write_text(json.dumps({
                "adapters": [{
                    "adapter_id": adapter_id,
                    "label": "Synthetic capability declaration only — not a renderer",
                    "commands": [],
                    "capabilities": requirements,
                    "limitations": [
                        "Synthetic test profile only",
                        "No rendering, animation, muxing or QC implementation",
                    ],
                }]
            }, indent=2), encoding="utf-8")

            second_workspace = output_workspace / "composition_validation"
            result = execution_core.run_execution_core(
                args.delivery_zip,
                second_workspace,
                adapter_config=adapter_config,
                preferred_adapter=adapter_id,
                require_content_bound_approval=True,
            )
        finally:
            clear_import_root(execution_root)

        stages = result.get("stages", {})
        expected = {
            "import": stages.get("import", {}).get("import_status") == "IMPORTED_LEGACY_PREFLIGHT_PASSED",
            "asset_registry": stages.get("asset_registry", {}).get("status") == "VALIDATED",
            "timeline": stages.get("timeline", {}).get("status") == "BUILT",
            "visual_interpreter": stages.get("visual_interpreter", {}).get("status") == "INTERPRETED",
            "asset_eligibility": stages.get("asset_eligibility_gate", {}).get("status") == "ASSETS_ELIGIBLE",
            "engine_adapter": stages.get("engine_adapter", {}).get("status") == "COMPATIBLE",
            "composition": stages.get("composition", {}).get("status") == "COMPOSITION_PLAN_VALIDATED",
            "not_rendered": result.get("status") == "COMPOSITION_PLAN_VALIDATED_NOT_RENDERED"
                and result.get("render_ready") is False,
        }
        failed = [name for name, passed in expected.items() if not passed]
        report = {
            "classification": SYNTHETIC_CLASSIFICATION,
            "preflight_source_sha256": EXPECTED_PREFLIGHT_SHA256,
            "execution_core_source_sha256": EXPECTED_EXECUTION_CORE_SHA256,
            "delivery_zip_sha256": sha256_file(args.delivery_zip),
            "preflight_status": preflight_result.get("status"),
            "execution_core_status": result.get("status"),
            "render_ready": result.get("render_ready"),
            "stage_checks": expected,
            "required_engine_capabilities": requirements,
            "limitations": [
                "The adapter profile is a test-only capability declaration, not a renderer.",
                "This probe stops at composition-plan validation.",
                "No real episode or production approval is tested.",
            ],
        }
        print(json.dumps(report, ensure_ascii=False, indent=2))
        if preflight_result.get("status") != "passed" or failed:
            raise SystemExit("FASE C synthetic runtime probe failed: " + ", ".join(failed))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
