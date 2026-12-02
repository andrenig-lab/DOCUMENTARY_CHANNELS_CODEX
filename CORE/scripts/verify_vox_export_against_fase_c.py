#!/usr/bin/env python3
"""Run a synthetic Vox B-C ZIP through the exact supplied FASE C source packages.

This is a pre-render compatibility probe only. It refuses non-synthetic packages
and never invokes a renderer. A persistent --workspace retains extracted source
packages, preflight/import reports and execution outputs for audit.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib
import json
import subprocess
import sys
import tempfile
import zipfile
from contextlib import nullcontext
from pathlib import Path, PurePosixPath
from typing import Any

PROJECT_CORE_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_CORE_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_CORE_ROOT))
from documentary_core.adapters.vox_bc_v1_1 import validate_delivery as validate_project_delivery

EXPECTED_PREFLIGHT_SHA256 = "cffb07a1865165102ee01dd6c5e4339827d2af8dc17b8ea7ef014d548ff3ede2"
EXPECTED_EXECUTION_CORE_SHA256 = "febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3"
SYNTHETIC_CLASSIFICATION = "SYNTHETIC_TEST_ONLY_NOT_A_REAL_EPISODE"
SUPPORTED_EXPORTERS = {"VOX_BC_EXPORTER_v1.0.0", "VOX_BC_EXPORTER_v1.1.0"}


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


def validate_delivery_package(delivery_extract: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    """Validate the synthetic exporter audit against the extracted delivery contents."""
    manifest_path = delivery_extract / "delivery_manifest.json"
    audit_path = delivery_extract / "handoff_audit.json"
    if not manifest_path.is_file():
        raise ValueError("delivery_manifest.json is required")
    if not audit_path.is_file():
        raise ValueError("handoff_audit.json is required for synthetic probe classification")

    delivery_manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    audit = json.loads(audit_path.read_text(encoding="utf-8-sig"))

    if audit.get("classification") != SYNTHETIC_CLASSIFICATION:
        raise ValueError("Refusing non-synthetic package; this harness is test-only")
    exporter = audit.get("exporter")
    if exporter not in SUPPORTED_EXPORTERS:
        raise ValueError(
            "Unsupported Vox exporter in handoff audit: "
            f"{exporter!r}; expected one of {sorted(SUPPORTED_EXPORTERS)}"
        )
    if audit.get("delivery_manifest_sha256") != sha256_file(manifest_path):
        raise ValueError("delivery_manifest_sha256 in handoff audit does not match package manifest")

    for key in ("channel_id", "source_handoff_id"):
        audit_value = audit.get(key)
        manifest_value = delivery_manifest.get(key)
        if audit_value and manifest_value and audit_value != manifest_value:
            raise ValueError(f"{key} in handoff audit does not match delivery manifest")

    declared_audio = {
        item["chapter_id"]: item.get("audio_sha256")
        for item in delivery_manifest.get("chapters", [])
    }
    if audit.get("audio_hashes") != declared_audio:
        raise ValueError("audio_hashes in handoff audit do not match delivery manifest")

    # v1.1.0 emits per-asset hashes. Verify them against the normalized asset manifest.
    if audit.get("asset_hashes") is not None:
        relative_manifest = delivery_manifest.get("asset_manifest_path") or "planning/asset_manifest.csv"
        relative = PurePosixPath(str(relative_manifest).replace("\\", "/"))
        if relative.is_absolute() or any(part in {"", ".", ".."} for part in relative.parts):
            raise ValueError(f"Unsafe asset_manifest_path in delivery manifest: {relative_manifest}")
        asset_manifest_path = delivery_extract.joinpath(*relative.parts).resolve()
        if delivery_extract.resolve() not in asset_manifest_path.parents:
            raise ValueError("asset_manifest_path escapes delivery directory")
        if not asset_manifest_path.is_file():
            raise ValueError("Asset hash audit exists but asset manifest is missing")
        with asset_manifest_path.open("r", encoding="utf-8-sig", newline="") as stream:
            rows = csv.DictReader(stream)
            declared_assets = {
                row.get("asset_id", ""): (row.get("sha256") or row.get("file_sha256") or "")
                for row in rows
                if row.get("asset_id")
            }
        if audit.get("asset_hashes") != declared_assets:
            raise ValueError("asset_hashes in handoff audit do not match asset manifest")

    if audit.get("visual_handoff_index_sha256") is not None:
        index_relative = delivery_manifest.get("visual_handoff_index_path")
        if not index_relative:
            raise ValueError("visual_handoff_index_sha256 exists but manifest has no index path")
        index_rel = PurePosixPath(str(index_relative).replace("\\", "/"))
        if index_rel.is_absolute() or any(part in {"", ".", ".."} for part in index_rel.parts):
            raise ValueError(f"Unsafe visual_handoff_index_path: {index_relative}")
        index_path = delivery_extract.joinpath(*index_rel.parts).resolve()
        if delivery_extract.resolve() not in index_path.parents or not index_path.is_file():
            raise ValueError("Visual Handoff Index is missing or escapes delivery directory")
        if sha256_file(index_path) != audit.get("visual_handoff_index_sha256"):
            raise ValueError("visual_handoff_index_sha256 does not match Visual Handoff Index")
        index_data = json.loads(index_path.read_text(encoding="utf-8-sig"))
        declared_spec_hashes = {
            item.get("scene_id"): item.get("visual_spec_sha256")
            for item in index_data.get("scenes", [])
            if isinstance(item, dict) and item.get("visual_spec_sha256")
        }
        if audit.get("visual_spec_hashes", {}) != declared_spec_hashes:
            raise ValueError("visual_spec_hashes in handoff audit do not match Visual Handoff Index")

    return delivery_manifest, audit


def _safe_delivery_path(root: Path, raw_value: str, label: str, *, directory: bool = False) -> Path:
    relative = PurePosixPath(str(raw_value).replace(chr(92), "/"))
    if relative.is_absolute() or any(part in {"", ".", ".."} for part in relative.parts):
        raise ValueError(f"Unsafe {label}: {raw_value}")
    resolved = root.joinpath(*relative.parts).resolve()
    try:
        resolved.relative_to(root.resolve())
    except ValueError as exc:
        raise ValueError(f"{label} escapes delivery directory: {raw_value}") from exc
    if resolved.is_symlink():
        raise ValueError(f"Symlink is not allowed for {label}: {raw_value}")
    if directory and not resolved.is_dir():
        raise ValueError(f"{label} directory is missing: {raw_value}")
    if not directory and not resolved.is_file():
        raise ValueError(f"{label} file is missing: {raw_value}")
    return resolved


def validate_structured_visual_package(
    delivery_extract: Path, manifest: dict[str, Any], audit: dict[str, Any]
) -> dict[str, Any]:
    if manifest.get("structured_visual_execution") is not True:
        raise ValueError("Structured visual execution package required; legacy package supplied")
    if manifest.get("visual_handoff_status") != "COMPLETE" or manifest.get("visual_handoff_ready") is not True:
        raise ValueError("Structured visual package is not marked COMPLETE/ready")
    index_path = _safe_delivery_path(delivery_extract, manifest.get("visual_handoff_index_path", ""), "visual_handoff_index_path")
    specs_dir = _safe_delivery_path(delivery_extract, manifest.get("visual_specs_dir", ""), "visual_specs_dir", directory=True)
    mapping_path = _safe_delivery_path(delivery_extract, manifest.get("visual_spec_mapping_path", ""), "visual_spec_mapping_path")
    if not audit.get("visual_handoff_index_sha256") or sha256_file(index_path) != audit["visual_handoff_index_sha256"]:
        raise ValueError("Visual Handoff Index hash is missing or mismatched")
    if not audit.get("visual_spec_mapping_sha256") or sha256_file(mapping_path) != audit["visual_spec_mapping_sha256"]:
        raise ValueError("Runtime visual-spec mapping hash is missing or mismatched")
    index = json.loads(index_path.read_text(encoding="utf-8-sig"))
    mapping = json.loads(mapping_path.read_text(encoding="utf-8-sig"))
    if index.get("summary", {}).get("status") != "COMPLETE" or index.get("summary", {}).get("visual_handoff_ready") is not True:
        raise ValueError("Visual Handoff Index is not COMPLETE/ready")
    if mapping.get("schema_version") != "1.0.0" or mapping.get("status") != "RUNTIME_VISUAL_SPECS_PREPARED_NOT_EXECUTED":
        raise ValueError("Runtime visual-spec mapping schema/status is invalid")
    for key in ("episode_id", "channel_id", "source_handoff_id", "visual_model_id"):
        if mapping.get(key) != manifest.get(key):
            raise ValueError(f"Runtime mapping {key} does not match delivery manifest")
    if index.get("episode_id") != manifest.get("episode_id") or index.get("visual_model_id") != manifest.get("visual_model_id"):
        raise ValueError("Visual Handoff Index episode/model does not match delivery manifest")
    mapping_scenes = mapping.get("scenes")
    index_scenes = index.get("scenes")
    if not isinstance(mapping_scenes, list) or not isinstance(index_scenes, list):
        raise ValueError("Runtime mapping or Visual Handoff Index scenes is invalid")
    if mapping.get("scene_count") != len(mapping_scenes) or len(mapping_scenes) != len(index_scenes):
        raise ValueError("Runtime mapping, index and declared scene counts do not agree")
    mapping_by_id = {item.get("scene_id"): item for item in mapping_scenes if isinstance(item, dict)}
    index_by_id = {item.get("scene_id"): item for item in index_scenes if isinstance(item, dict)}
    if len(mapping_by_id) != len(mapping_scenes) or set(mapping_by_id) != set(index_by_id):
        raise ValueError("Runtime mapping scene IDs do not match Visual Handoff Index")
    for scene_id, record in mapping_by_id.items():
        index_record = index_by_id[scene_id]
        filename = str(record.get("runtime_spec_file") or "")
        spec_path = _safe_delivery_path(specs_dir, filename, f"runtime spec for {scene_id}")
        if index_record.get("visual_spec_path") != filename:
            raise ValueError(f"Scene {scene_id}: runtime mapping path diverges from index")
        raw_spec = spec_path.read_bytes()
        if hashlib.sha256(raw_spec).hexdigest() != index_record.get("visual_spec_sha256"):
            raise ValueError(f"Scene {scene_id}: runtime spec hash diverges from index")
        spec = json.loads(raw_spec.decode("utf-8-sig"))
        source_spec = spec.get("structured_visual_spec")
        provenance = spec.get("provenance")
        if spec.get("scene_id") != scene_id or not isinstance(source_spec, dict) or source_spec.get("scene_id") != scene_id:
            raise ValueError(f"Scene {scene_id}: runtime spec identity is invalid")
        if source_spec.get("spec_status") != "APPROVED_FOR_PHASE_C":
            raise ValueError(f"Scene {scene_id}: structured visual spec is not approved")
        composition_type = str(spec.get("composition_type") or "").strip().upper()
        if composition_type in {"", "REQUIRED_EXPLICIT_VALUE", "TBD", "TODO", "UNKNOWN", "UNSET", "NONE", "NULL"}:
            raise ValueError(f"Scene {scene_id}: runtime composition_type is missing or a placeholder")
        if not isinstance(provenance, dict):
            raise ValueError(f"Scene {scene_id}: runtime spec provenance is missing")
        for key in ("episode_id", "channel_id", "source_handoff_id", "visual_model_id"):
            if provenance.get(key) != mapping.get(key):
                raise ValueError(f"Scene {scene_id}: runtime spec provenance {key} diverges from mapping")
        if record.get("chapter_id") != source_spec.get("chapter_id"):
            raise ValueError(f"Scene {scene_id}: chapter_id diverges between mapping and spec")
        try:
            starts_match = abs(float(record.get("start_time_local")) - float(source_spec.get("start_time_local"))) <= 0.000001
            ends_match = abs(float(record.get("end_time_local")) - float(source_spec.get("end_time_local"))) <= 0.000001
        except (TypeError, ValueError):
            starts_match = ends_match = False
        if not starts_match or not ends_match:
            raise ValueError(f"Scene {scene_id}: timing diverges between mapping and spec")
    return {"visual_specs_dir": specs_dir, "mapping_path": mapping_path, "mapping": mapping, "index": index, "scene_count": len(mapping_scenes)}


def apply_execution_core_bridges(system_root: Path) -> dict[str, Any]:
    """Patch only the extracted, hash-verified source copy and run its tests."""
    patch_dir = PROJECT_CORE_ROOT.parent / "PHASE_C_EXECUTION" / "PATCHES"
    patchers = (
        ("visual_intent_bridge", patch_dir / "apply_visual_intent_bridge.py"),
        ("structured_visual_specs_bridge", patch_dir / "apply_structured_visual_specs_bridge.py"),
    )
    results = []
    for label, patcher in patchers:
        if not patcher.is_file():
            raise FileNotFoundError(f"Required Execution Core patcher is missing: {patcher}")
        completed = subprocess.run(
            [sys.executable, str(patcher), "--root", str(system_root), "--apply"],
            cwd=PROJECT_CORE_ROOT.parent, capture_output=True, text=True, check=False,
        )
        results.append({"patcher": label, "returncode": completed.returncode, "stdout_tail": completed.stdout[-4000:], "stderr_tail": completed.stderr[-4000:]})
        if completed.returncode != 0:
            raise RuntimeError(f"Execution Core patcher {label} failed: {completed.stdout[-3000:]} {completed.stderr[-3000:]}")
    tests_dir = system_root / "TESTS"
    if not tests_dir.is_dir():
        raise FileNotFoundError(f"Execution Core TESTS directory not found: {tests_dir}")
    test_run = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "TESTS", "-v"],
        cwd=system_root, capture_output=True, text=True, check=False,
    )
    test_suite = {"returncode": test_run.returncode, "stdout_tail": test_run.stdout[-8000:], "stderr_tail": test_run.stderr[-8000:]}
    if test_run.returncode != 0:
        raise RuntimeError("Patched exact Execution Core test suite failed: " + test_run.stdout[-4000:] + test_run.stderr[-4000:])
    return {"patchers": results, "test_suite": test_suite, "status": "PATCHED_AND_TESTED"}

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
    parser.add_argument("--workspace", type=Path, help="Optional empty persistent output folder")
    args = parser.parse_args()

    for label, path, expected in (
        ("Delivery", args.delivery_zip, None),
        ("Preflight", args.preflight_zip, EXPECTED_PREFLIGHT_SHA256),
        ("Execution Core", args.execution_core_zip, EXPECTED_EXECUTION_CORE_SHA256),
    ):
        if not path.is_file():
            raise SystemExit(f"{label} ZIP not found: {path}")
        actual = sha256_file(path)
        if expected and actual.lower() != expected.lower():
            raise SystemExit(f"{label} source ZIP SHA-256 mismatch: {actual}")

    if args.workspace:
        workspace_root = args.workspace.resolve()
        workspace_root.mkdir(parents=True, exist_ok=True)
        if any(workspace_root.iterdir()):
            raise SystemExit(f"Persistent workspace must be empty: {workspace_root}")
        context = nullcontext(str(workspace_root))
    else:
        context = tempfile.TemporaryDirectory(prefix="vox_fase_c_probe_")

    with context as temp:
        temp_root = Path(temp)
        preflight_extract = temp_root / "preflight"
        execution_extract = temp_root / "execution_core"
        delivery_extract = temp_root / "delivery"
        output_workspace = temp_root / "runs"
        safe_extract(args.preflight_zip, preflight_extract)
        safe_extract(args.execution_core_zip, execution_extract)
        safe_extract(args.delivery_zip, delivery_extract)

        try:
            delivery_manifest, audit = validate_delivery_package(delivery_extract)
            structured_visual = validate_structured_visual_package(delivery_extract, delivery_manifest, audit)
        except (ValueError, KeyError, OSError, json.JSONDecodeError) as exc:
            raise SystemExit(str(exc)) from exc

        try:
            project_core_delivery = validate_project_delivery(
                delivery_extract,
                require_audio_hash=True,
                probe_audio=True,
                allow_synthetic_test_fixture=True,
            )
        except Exception as exc:
            raise SystemExit("DOCUMENTARY_CHANNELS Core B-C validation failed: " + str(exc)) from exc
        if not project_core_delivery.report.synthetic_test_fixture or project_core_delivery.report.rights_clearance_gate_passed:
            raise SystemExit("Project Core did not preserve the synthetic/test-only rights boundary")

        preflight_root = find_source_root(preflight_extract, "delivery_preflight.py")
        preflight = import_from_root(preflight_root, "delivery_preflight")
        try:
            preflight_result = preflight.preflight_delivery(delivery_extract)
        finally:
            clear_import_root(preflight_root)

        if preflight_result.get("status") != "passed":
            failure_report = {
                "classification": SYNTHETIC_CLASSIFICATION,
                "exporter": audit.get("exporter"),
                "preflight_source_sha256": sha256_file(args.preflight_zip),
                "execution_core_source_sha256": sha256_file(args.execution_core_zip),
                "delivery_zip_sha256": sha256_file(args.delivery_zip),
                "preflight_status": preflight_result.get("status"),
                "preflight_result": preflight_result,
                "execution_core_status": "NOT_RUN_PRELIGHT_FAILED",
                "render_ready": False,
            }
            (temp_root / "probe_report.json").write_text(
                json.dumps(failure_report, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            print(json.dumps(failure_report, ensure_ascii=False, indent=2))
            raise SystemExit("Standalone FASE C Delivery Preflight failed")

        execution_root = find_source_root(execution_extract, "execution_core.py")
        execution_system_root = execution_root.parent
        bridge_validation = apply_execution_core_bridges(execution_system_root)
        execution_core = import_from_root(execution_root, "execution_core")
        try:
            first = execution_core.run_execution_core(
                args.delivery_zip,
                output_workspace / "capability_discovery",
                visual_specs_dir=structured_visual["visual_specs_dir"],
                visual_spec_mapping=structured_visual["mapping_path"],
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
                visual_specs_dir=structured_visual["visual_specs_dir"],
                visual_spec_mapping=structured_visual["mapping_path"],
                require_content_bound_approval=True,
            )
        finally:
            clear_import_root(execution_root)

        stages = result.get("stages", {})
        expected = {
            "project_core_rights_gate": project_core_delivery.report.synthetic_test_fixture is True
                and project_core_delivery.report.rights_clearance_gate_passed is False,
            "preflight": preflight_result.get("status") == "passed",
            "import": stages.get("import", {}).get("import_status") == "IMPORTED_LEGACY_PREFLIGHT_PASSED",
            "asset_registry": stages.get("asset_registry", {}).get("status") == "VALIDATED",
            "timeline": stages.get("timeline", {}).get("status") == "BUILT",
            "structured_visual_specs": stages.get("structured_visual_specs", {}).get("status") == "RUNTIME_VISUAL_SPECS_ATTACHED_NOT_EXECUTED"
                and stages.get("structured_visual_specs", {}).get("scene_count") == structured_visual["scene_count"],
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
            "exporter": audit.get("exporter"),
            "channel_id": delivery_manifest.get("channel_id"),
            "source_handoff_id": delivery_manifest.get("source_handoff_id"),
            "preflight_source_sha256": sha256_file(args.preflight_zip),
            "execution_core_source_sha256": sha256_file(args.execution_core_zip),
            "delivery_zip_sha256": sha256_file(args.delivery_zip),
            "project_core_validation": {
                "episode_id": project_core_delivery.report.episode_id,
                "synthetic_test_fixture": project_core_delivery.report.synthetic_test_fixture,
                "rights_clearance_gate_passed": project_core_delivery.report.rights_clearance_gate_passed,
                "chapter_count": project_core_delivery.report.chapter_count,
                "scene_count": project_core_delivery.report.scene_count,
                "asset_count": project_core_delivery.report.asset_count,
                "declared_audio_duration_seconds": project_core_delivery.manifest["chapters"][0].get("duration_seconds"),
                "audio_duration_probe_passed": not any("Audio duration not independently measured" in warning for warning in project_core_delivery.report.warnings),
                "warnings": project_core_delivery.report.warnings,
            },
            "preflight_status": preflight_result.get("status"),
            "preflight_warnings": preflight_result.get("warnings", []),
            "preflight_result": preflight_result,
            "capability_discovery_status": first.get("status"),
            "execution_core_status": result.get("status"),
            "render_ready": result.get("render_ready"),
            "execution_core_bridge_validation": bridge_validation,
            "structured_visual_mapping": {
                "scene_count": structured_visual["scene_count"],
                "mapping_sha256": sha256_file(structured_visual["mapping_path"]),
                "visual_specs_dir": str(structured_visual["visual_specs_dir"]),
            },
            "stage_checks": expected,
            "required_engine_capabilities": requirements,
            "asset_registry_summary": {
                "status": stages.get("asset_registry", {}).get("status"),
                "render_eligible_asset_count": stages.get("asset_registry", {}).get("render_eligible_asset_count"),
                "warning_count": stages.get("asset_registry", {}).get("warning_count"),
            },
            "timeline_summary": stages.get("timeline", {}),
            "visual_interpreter_summary": {
                "status": stages.get("visual_interpreter", {}).get("status"),
                "warning_count": stages.get("visual_interpreter", {}).get("warning_count"),
                "scene_count": stages.get("visual_interpreter", {}).get("scene_count"),
                "warnings": stages.get("visual_interpreter", {}).get("warnings", []),
            },
            "structured_visual_specs_summary": stages.get("structured_visual_specs", {}),
            "composition_summary": stages.get("composition", {}),
            "workspace_path": str(temp_root) if args.workspace else None,
            "preflight_report_path": str(delivery_extract / "preflight_report.json"),
            "execution_output_workspace": str(output_workspace),
            "rights_clearance_note": (
                "External Execution Core v0.1.0 checks that license_status is present but does not "
                "interpret TEST_ONLY as legal clearance. Asset Registry render_eligible is not a "
                "rights-clearance decision. This harness uses a no-command synthetic adapter and "
                "never invokes a renderer."
            ),
            "limitations": [
                "The adapter profile is a test-only capability declaration, not a renderer.",
                "This probe stops at composition-plan validation.",
                "No real episode, rights clearance or production approval is tested.",
                "A passing Asset Registry status does not establish legal rights clearance.",
            ],
        }
        report_path = temp_root / "probe_report.json"
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        if failed:
            raise SystemExit("FASE C synthetic runtime probe failed: " + ", ".join(failed))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
