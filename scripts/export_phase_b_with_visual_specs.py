#!/usr/bin/env python3
"""Prepare structured Phase B visual specs and export one coherent Vox B-C ZIP."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "CORE"))
sys.path.insert(0, str(ROOT / "scripts"))

from documentary_core.adapters.scene_visual_specs_v1_0 import prepare_runtime_visual_specs
from documentary_core.adapters.vox_bc_export import VoxExportError, export_phase_b_to_vox_delivery
from validate_scene_visual_specs import validate_document


class StructuredVisualExportError(ValueError):
    """Raised when the structured visual sidecar cannot be safely exported."""


def _read_json(path: Path, label: str) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise StructuredVisualExportError(f"{label} is not valid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise StructuredVisualExportError(f"{label} must be a JSON object")
    return value


def _read_csv(path: Path, label: str) -> tuple[list[str], list[dict[str, str]]]:
    if not path.is_file():
        raise StructuredVisualExportError(f"Required file is missing: {label}")
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fields = list(reader.fieldnames or [])
        rows = [dict(row) for row in reader]
    if not fields or not rows:
        raise StructuredVisualExportError(f"{label} must contain a header and at least one row")
    return fields, rows


def _split_ids(value: Any) -> list[str]:
    if value is None:
        return []
    return [part.strip() for part in str(value).replace("|", ";").replace(",", ";").split(";") if part.strip()]


def _reject_symlinks(root: Path) -> None:
    for current, directories, files in os.walk(root, followlinks=False):
        base = Path(current)
        for name in directories + files:
            candidate = base / name
            if candidate.is_symlink():
                raise StructuredVisualExportError(f"Symlinks are not allowed in the source package: {candidate}")


def _write_scene_plan_with_spec_paths(
    path: Path,
    fields: list[str],
    rows: list[dict[str, str]],
) -> None:
    if "visual_spec_path" in fields:
        raise StructuredVisualExportError(
            "Source scene_plan_v2.csv already contains visual_spec_path; refusing to overwrite an existing mapping"
        )
    original = path.with_name("scene_plan_v2.source.csv")
    if original.exists():
        raise StructuredVisualExportError("scene_plan_v2.source.csv already exists in the source package")
    shutil.copyfile(path, original)
    output_fields = fields + ["visual_spec_path"]
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=output_fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            item = dict(row)
            scene_id = str(item.get("scene_id", "")).strip()
            if not scene_id:
                raise StructuredVisualExportError("scene plan contains a blank scene_id")
            item["visual_spec_path"] = f"{scene_id}.json"
            writer.writerow(item)


def _verify_exported_zip(path: Path) -> dict[str, Any]:
    try:
        with zipfile.ZipFile(path, "r") as archive:
            names = set(archive.namelist())
            manifest = json.loads(archive.read("delivery_manifest.json").decode("utf-8"))
            index_path = str(manifest.get("visual_handoff_index_path", ""))
            mapping_path = str(manifest.get("visual_spec_mapping_path", ""))
            if not index_path or index_path not in names:
                raise StructuredVisualExportError("delivery ZIP is missing its Visual Handoff Index")
            if not mapping_path or mapping_path not in names:
                raise StructuredVisualExportError("delivery ZIP is missing its runtime visual-spec mapping")
            index = json.loads(archive.read(index_path).decode("utf-8"))
            mapping = json.loads(archive.read(mapping_path).decode("utf-8"))
            summary = index.get("summary", {})
            if summary.get("status") != "COMPLETE" or summary.get("visual_handoff_ready") is not True:
                raise StructuredVisualExportError(
                    f"Visual Handoff Index is not COMPLETE: {summary.get('status')}"
                )
            indexed = {row.get("scene_id"): row for row in index.get("scenes", [])}
            mapped = mapping.get("scenes", [])
            if len(mapped) != summary.get("scene_count"):
                raise StructuredVisualExportError("runtime mapping scene_count differs from the Visual Handoff Index")
            specs_root = str(manifest.get("visual_specs_dir", "")).rstrip("/")
            for row in mapped:
                scene_id = row.get("scene_id")
                filename = row.get("runtime_spec_file")
                spec_path = f"{specs_root}/{filename}"
                if not scene_id or not filename or spec_path not in names:
                    raise StructuredVisualExportError(f"runtime spec is missing from ZIP for scene {scene_id!r}")
                record = indexed.get(scene_id)
                if not record or record.get("spec_status") != "COMPLETE":
                    raise StructuredVisualExportError(f"Visual Handoff Index is incomplete for scene {scene_id!r}")
                spec_bytes = archive.read(spec_path)
                if hashlib.sha256(spec_bytes).hexdigest() != record.get("visual_spec_sha256"):
                    raise StructuredVisualExportError(f"runtime spec hash differs from index for scene {scene_id!r}")
            return {
                "visual_handoff_status": summary.get("status"),
                "visual_handoff_ready": summary.get("visual_handoff_ready"),
                "scene_count": summary.get("scene_count"),
                "visual_handoff_index_path": index_path,
                "visual_spec_mapping_path": mapping_path,
                "visual_spec_mapping_sha256": hashlib.sha256(archive.read(mapping_path)).hexdigest(),
                "render_ready": False,
            }
    except (OSError, KeyError, zipfile.BadZipFile, json.JSONDecodeError) as exc:
        raise StructuredVisualExportError(f"cannot verify exported delivery ZIP: {exc}") from exc


def export_phase_b_with_structured_visual_specs(
    source_root: str | Path,
    config: dict[str, Any],
    output_zip: str | Path,
    *,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Prepare specs in an isolated copy, then run the existing Vox exporter.

    The user's Phase B source directory is never modified. Production export
    succeeds only when every scene receives a validated, indexed runtime spec.
    """
    source = Path(source_root).expanduser().resolve()
    output = Path(output_zip).expanduser().resolve()
    if not source.is_dir():
        raise StructuredVisualExportError(f"Phase B source directory does not exist: {source}")
    if not dry_run and output.exists():
        raise FileExistsError(f"Refusing to overwrite existing delivery: {output}")
    if not dry_run and source in output.parents:
        raise StructuredVisualExportError("output ZIP must be outside the Phase B source directory")
    _reject_symlinks(source)

    sidecar_source = source / "planning" / "scene_visual_specs.json"
    if not sidecar_source.is_file():
        raise StructuredVisualExportError(
            "planning/scene_visual_specs.json is required by this structured-sidecar export path"
        )

    created_output = False
    try:
        with tempfile.TemporaryDirectory(prefix="vox_structured_visual_") as temporary:
            staged = Path(temporary) / "phase_b_source"
            shutil.copytree(source, staged)

            planning = staged / "planning"
            sidecar = _read_json(planning / "scene_visual_specs.json", "scene_visual_specs.json")
            handoff = _read_json(staged / "handoff" / "a_to_b_handoff.json", "A-to-B handoff")
            scene_plan_path = planning / "scene_plan_v2.csv"
            scene_fields, scene_rows = _read_csv(scene_plan_path, "planning/scene_plan_v2.csv")
            _, asset_rows = _read_csv(planning / "asset_manifest.csv", "planning/asset_manifest.csv")

            asset_links: list[dict[str, str]] = []
            links_by_asset: dict[str, set[str]] = {}
            for scene in scene_rows:
                scene_id = str(scene.get("scene_id", "")).strip()
                for asset_id in _split_ids(scene.get("asset_ids")):
                    asset_links.append({"asset_id": asset_id, "scene_id": scene_id})
                    links_by_asset.setdefault(asset_id, set()).add(scene_id)
            for asset in asset_rows:
                asset_id = str(asset.get("asset_id", "")).strip()
                existing = set(_split_ids(asset.get("scene_id"))) | set(_split_ids(asset.get("scene_ids")))
                existing.update(links_by_asset.get(asset_id, set()))
                if existing:
                    asset["scene_ids"] = ";".join(sorted(existing))

            schema_version = str(sidecar.get("schema_version", ""))
            schema_path = ROOT / "TOOL_CONTRACTS" / "schemas" / f"scene-visual-specs.v{schema_version}.schema.json"
            schema = _read_json(schema_path, "scene visual specs schema")
            validation_errors = validate_document(
                sidecar,
                schema=schema,
                source_scene_rows=scene_rows,
                asset_rows=asset_rows,
                handoff_envelope=handoff,
            )
            if validation_errors:
                raise StructuredVisualExportError(
                    "structured scene visual specs failed validation: " + "; ".join(validation_errors)
                )

            model_id = str(config.get("visual_model_id", "")).strip()
            if not model_id:
                raise StructuredVisualExportError("config.visual_model_id is required")
            if sidecar.get("visual_model_id") != model_id:
                raise StructuredVisualExportError("sidecar visual_model_id differs from export config")

            visual_specs_dir = planning / "visual_specs"
            if visual_specs_dir.exists() and any(visual_specs_dir.iterdir()):
                raise StructuredVisualExportError(
                    "planning/visual_specs already contains files; refusing to mix pre-existing specs with generated specs"
                )
            mapping_path = visual_specs_dir / "visual_spec_mapping.json"
            prepared = prepare_runtime_visual_specs(
                sidecar,
                scene_rows,
                asset_rows,
                handoff,
                visual_specs_dir,
                expected_visual_model_id=model_id,
                asset_scene_links=asset_links,
                mapping_path=mapping_path,
            )
            if not prepared.accepted:
                raise StructuredVisualExportError(
                    "runtime visual-spec preparation was blocked: " + "; ".join(prepared.errors)
                )
            if prepared.scene_count != len(scene_rows):
                raise StructuredVisualExportError(
                    "runtime visual-spec count does not match the canonical scene plan"
                )

            _write_scene_plan_with_spec_paths(scene_plan_path, scene_fields, scene_rows)
            result = export_phase_b_to_vox_delivery(
                staged,
                config,
                output,
                dry_run=dry_run,
            )
            result["structured_visual_specs"] = {
                "status": prepared.status,
                "scene_count": prepared.scene_count,
                "mapping_path": "planning/visual_specs/visual_spec_mapping.json",
                "render_ready": False,
            }
            if dry_run:
                result["visual_handoff_expected_status"] = "COMPLETE"
                result["render_ready"] = False
                return result

            created_output = True
            result.update(_verify_exported_zip(output))
            if result.get("visual_handoff_status") != "COMPLETE":
                raise StructuredVisualExportError("exported Visual Handoff Index is not COMPLETE")
            return result
    except Exception:
        if created_output and output.exists():
            output.unlink()
        raise


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path, help="Phase B source package directory")
    parser.add_argument("--config", required=True, type=Path, help="JSON exporter gates and chapter configuration")
    parser.add_argument("--output", type=Path, help="Output ZIP; required unless --dry-run")
    parser.add_argument("--dry-run", action="store_true", help="Validate and prepare in a temporary copy only")
    args = parser.parse_args(argv)
    if not args.dry_run and args.output is None:
        parser.error("--output is required unless --dry-run")
    try:
        config = _read_json(args.config, "export config")
        result = export_phase_b_with_structured_visual_specs(
            args.source,
            config,
            args.output or Path("unused.zip"),
            dry_run=args.dry_run,
        )
    except (OSError, ValueError, TypeError) as exc:
        print(json.dumps({"status": "BLOCKED", "error": str(exc), "render_ready": False}, ensure_ascii=False, indent=2))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if args.dry_run or result.get("visual_handoff_status") == "COMPLETE" else 3


if __name__ == "__main__":
    raise SystemExit(main())
