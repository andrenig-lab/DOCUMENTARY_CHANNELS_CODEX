#!/usr/bin/env python3
"""Validate a Phase B sidecar and prepare native FASE C per-scene visual_specs."""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "CORE"))
sys.path.insert(0, str(ROOT / "scripts"))

from documentary_core.adapters.scene_visual_specs_v1_0 import prepare_runtime_visual_specs
from validate_scene_visual_specs import validate_document


def read_json(path: Path, label: str):
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"{label} inválido: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"{label} precisa ser objeto JSON.")
    return data


def read_csv(path: Path, label: str):
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows:
        raise ValueError(f"{label} está vazio.")
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sidecar", required=True, type=Path)
    parser.add_argument("--scene-plan", required=True, type=Path)
    parser.add_argument("--asset-manifest", required=True, type=Path)
    parser.add_argument("--asset-scene-links", type=Path, help="Optional asset_id-to-scene_id link CSV from the B→C delivery.")
    parser.add_argument("--handoff", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--mapping", type=Path)
    args = parser.parse_args(argv)

    try:
        sidecar = read_json(args.sidecar, "scene_visual_specs.json")
        handoff = read_json(args.handoff, "A-to-B handoff")
        source_rows = read_csv(args.scene_plan, "scene_plan_v2.csv")
        asset_rows = read_csv(args.asset_manifest, "asset_manifest.csv")
        asset_link_rows = read_csv(args.asset_scene_links, "asset_scene_links.csv") if args.asset_scene_links else []
        links_by_asset = {}
        for link in asset_link_rows:
            aid = str(link.get("asset_id", "")).strip()
            sid = str(link.get("scene_id", "")).strip()
            if aid and sid:
                links_by_asset.setdefault(aid, set()).add(sid)
        for asset in asset_rows:
            aid = str(asset.get("asset_id", "")).strip()
            existing = {x.strip() for x in str(asset.get("scene_ids", "") or "").replace("|", ";").replace(",", ";").split(";") if x.strip()}
            existing.update(links_by_asset.get(aid, set()))
            if existing:
                asset["scene_ids"] = ";".join(sorted(existing))
        schema_version = str(sidecar.get("schema_version", ""))
        schema = read_json(
            ROOT / "TOOL_CONTRACTS" / "schemas" / f"scene-visual-specs.v{schema_version}.schema.json",
            "scene visual specs schema",
        )
        validation_errors = validate_document(
            sidecar,
            schema=schema,
            source_scene_rows=source_rows,
            asset_rows=asset_rows,
            handoff_envelope=handoff,
        )
        if validation_errors:
            print(json.dumps({
                "status": "BLOCKED_VALIDATION",
                "errors": validation_errors,
                "render_ready": False,
            }, ensure_ascii=False, indent=2))
            return 2

        model_id = sidecar.get("visual_model_id")
        if not isinstance(model_id, str) or not model_id.strip():
            raise ValueError("scene_visual_specs.visual_model_id precisa ser o modelo bloqueado do episódio.")
        result = prepare_runtime_visual_specs(
            sidecar,
            source_rows,
            asset_rows,
            handoff,
            args.output_dir,
            expected_visual_model_id=model_id,
            asset_scene_links=asset_link_rows,
            mapping_path=args.mapping,
        )
        print(json.dumps({
            "accepted": result.accepted,
            "status": result.status,
            "visual_specs_dir": result.visual_specs_dir,
            "mapping_path": result.mapping_path,
            "scene_count": result.scene_count,
            "mapping_report": result.mapping_report,
            "errors": result.errors,
            "render_ready": False,
        }, ensure_ascii=False, indent=2))
        return 0 if result.accepted else 3
    except (OSError, ValueError, TypeError) as exc:
        print(json.dumps({
            "status": "BLOCKED",
            "error": str(exc),
            "render_ready": False,
        }, ensure_ascii=False, indent=2), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
