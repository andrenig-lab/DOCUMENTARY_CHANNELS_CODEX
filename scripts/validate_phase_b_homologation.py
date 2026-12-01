#!/usr/bin/env python3
"""Static Phase B homologation audit for repository documentation and templates.
Schema v1.0.1 requires explicit composition_type; this gate also checks the versioned template and documentation references.

This verifies documentary/contract consistency only. It does not test providers,
visual quality, local engines, media bytes, audio timing or production rendering.
"""
from __future__ import annotations
import argparse
import csv
import json
import sys
from pathlib import Path

MODELS = {
    "gd-archival-investigation": ("ARCHIVAL_INVESTIGATION", "01_ARCHIVAL_INVESTIGATION.md", "01_ARCHIVAL_INVESTIGATION_COMPOSITIONS.md"),
    "gd-cartographic-editorial": ("CARTOGRAPHIC_EDITORIAL", "02_CARTOGRAPHIC_EDITORIAL.md", "02_CARTOGRAPHIC_EDITORIAL_COMPOSITIONS.md"),
    "gd-paper-collage-documentary": ("PAPER_COLLAGE_DOCUMENTARY", "03_PAPER_COLLAGE_DOCUMENTARY.md", "03_PAPER_COLLAGE_COMPOSITIONS.md"),
    "gd-mixed-media-motion-graphics": ("MIXED_MEDIA_MOTION_GRAPHICS", "04_MIXED_MEDIA_MOTION_GRAPHICS.md", "04_MIXED_MEDIA_COMPOSITIONS.md"),
    "gd-cinematic-paper-diorama": ("CINEMATIC_PAPER_DIORAMA", "05_CINEMATIC_PAPER_DIORAMA.md", "05_CINEMATIC_PAPER_DIORAMA_COMPOSITIONS.md"),
}
BASE = Path("VISUAL_MODELS/GLOBAL_DOSSIERS")
def audit(root: Path) -> list[str]:
    errors: list[str] = []
    def require(path: str) -> str:
        p = root / path
        if not p.is_file():
            errors.append(f"MISSING: {path}")
            return ""
        return p.read_text(encoding="utf-8")
    require("AGENTS.md")
    require("PHASE_B/FASE_B_VISUAL_INTELLIGENCE_SPEC_v1.0.0.md")
    require("PHASE_B/CHANNEL_VISUAL_GOVERNANCE_v1.0.0.md")
    require("PHASE_B/SCENE_PLAN_DATA_DICTIONARY_v2.md")
    require("PHASE_B/VISUAL_PLANNING_V2/VISUAL_PLANNING_WORKFLOW.md")
    require("TOOL_CONTRACTS/SCENE_VISUAL_EXECUTION_SPEC_v1.0.1.md")
    require("TOOL_CONTRACTS/SCENE_COMPOSITION_SCHEMA_v1.2.1.md")
    require("CHANNELS/FERN/REFERENCE_PLAYBOOK/README.md")
    gov = require("VISUAL_MODELS/GLOBAL_DOSSIERS/GOVERNANCE_v1.1.0.md")
    if gov:
        for model in MODELS.values():
            if model[0] not in gov:
                errors.append(f"GOVERNANCE: missing canonical model {model[0]}")
        if "FLAT_VECTOR_2D" not in gov or "not" not in gov.lower():
            errors.append("GOVERNANCE: Flat Vector module boundary is not explicit")
    for skill, (model_id, manual, atlas) in MODELS.items():
        skill_text = require(f"AGENT_SKILLS/{skill}/SKILL.md")
        require(str(BASE / "MODELS" / manual))
        require(str(BASE / "COMPOSITION_ATLAS" / atlas))
        if skill_text:
            for token in (model_id, manual, atlas):
                if token not in skill_text:
                    errors.append(f"SKILL {skill}: missing exact reference {token}")
            if "FERN" in skill_text.upper():
                errors.append(f"SKILL {skill}: contains Fern cross-channel reference")
    flat = require(str(BASE / "MODELS/MODULE_FLAT_VECTOR_2D.md"))
    if flat and ("MIXED_MEDIA_MOTION_GRAPHICS" not in flat or "not" not in flat.lower()):
        errors.append("Flat Vector module must explicitly remain subordinate to Mixed Media")
    fern = require("AGENT_SKILLS/fern-visual-direction/SKILL.md")
    fern_ref = require("CHANNELS/FERN/REFERENCE_PLAYBOOK/README.md")
    if fern:
        if "Global Dossiers visual models" not in fern or "Do not force" not in fern:
            errors.append("Fern Skill must explicitly reject the Global Dossiers model catalog")
        if "ARCHIVAL_INVESTIGATION" in fern or "CARTOGRAPHIC_EDITORIAL" in fern:
            errors.append("Fern Skill must not encode Global Dossiers model IDs")
    if fern_ref and "four" not in fern_ref.lower():
        errors.append("Fern reference playbook must retain four functional families")
    try:
        with (root / "PHASE_B/VISUAL_PLANNING_V2/scene_plan_v2.csv").open(encoding="utf-8-sig", newline="") as f:
            scene_fields = next(csv.reader(f))
        required_scene = {"scene_id","chapter_id","sequence","timestamp_basis","start_time_local","end_time_local","narration_text_exact","model_id","image_approval_status","animation_prompt_status"}
        if not required_scene.issubset(scene_fields):
            errors.append(f"scene_plan_v2.csv missing fields: {sorted(required_scene-set(scene_fields))}")
    except (OSError, StopIteration, csv.Error) as exc:
        errors.append(f"scene_plan_v2.csv unreadable: {exc}")
    try:
        with (root / "PHASE_B/VISUAL_PLANNING_V2/asset_manifest_template.v1.0.2.csv").open(encoding="utf-8-sig", newline="") as f:
            asset_fields = next(csv.reader(f))
        required_asset = {"asset_id","scene_id","asset_type","relative_path","approval_status","sha256"}
        if not required_asset.issubset(asset_fields):
            errors.append(f"asset manifest template missing active B-C minimum fields: {sorted(required_asset-set(asset_fields))}")
    except (OSError, StopIteration, csv.Error) as exc:
        errors.append(f"asset manifest template unreadable: {exc}")
    try:
        with (root / "PHASE_B/VISUAL_PLANNING_V2/approval_log_template.v1.0.2.csv").open(encoding="utf-8-sig", newline="") as f:
            approval_fields = set(next(csv.reader(f)))
        required_approval = {"approval_id","episode_id","scene_id","asset_id","stage","version","status","reviewer","approved_at_utc"}
        if not required_approval.issubset(approval_fields):
            errors.append(f"approval log template missing active B-C fields: {sorted(required_approval-approval_fields)}")
    except (OSError, StopIteration, csv.Error) as exc:
        errors.append(f"approval log template unreadable: {exc}")
    try:
        with (root / "PHASE_B/VISUAL_PLANNING_V2/image_approvals.csv").open(encoding="utf-8-sig", newline="") as f:
            image_approval_fields = set(next(csv.reader(f)))
        required_image_approval = {"asset_id","generated_file","review_status","approved_by","approval_date","approved_sha256"}
        if not required_image_approval.issubset(image_approval_fields):
            errors.append(f"image approvals template missing content-bound approval fields: {sorted(required_image_approval-image_approval_fields)}")
    except (OSError, StopIteration, csv.Error) as exc:
        errors.append(f"image approvals template unreadable: {exc}")
    try:
        with (root / "PHASE_B/VISUAL_PLANNING_V2/source_register.csv").open(encoding="utf-8-sig", newline="") as f:
            source_fields = set(next(csv.reader(f)))
        required_source = {"source_id","source_type","source_reference","license_status","verification_status"}
        if not required_source.issubset(source_fields):
            errors.append(f"source register template missing active FASE C fields: {sorted(required_source-source_fields)}")
    except (OSError, StopIteration, csv.Error) as exc:
        errors.append(f"source register template unreadable: {exc}")
    try:
        with (root / "PHASE_B/VISUAL_PLANNING_V2/asset_scene_links_template.v1.1.0.csv").open(encoding="utf-8-sig", newline="") as f:
            link_fields = set(next(csv.reader(f)))
        required_link = {"asset_id","scene_id"}
        if not required_link.issubset(link_fields):
            errors.append(f"asset scene links template missing fields: {sorted(required_link-link_fields)}")
    except (OSError, StopIteration, csv.Error) as exc:
        errors.append(f"asset scene links template unreadable: {exc}")
    for schema in ("TOOL_CONTRACTS/schemas/scene-composition.schema.json", "TOOL_CONTRACTS/schemas/scene-composition.v1.2.1.schema.json", "TOOL_CONTRACTS/schemas/scene-visual-specs.v1.0.1.schema.json", "TOOL_CONTRACTS/schemas/skill-handoff.schema.json", "PHASE_B/asset_manifest_v1.0.0.schema.json"):
        try:
            json.loads((root/schema).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"SCHEMA {schema} invalid: {exc}")
    visual_template = "PHASE_B/VISUAL_PLANNING_V2/scene_visual_specs_template.v1.0.1.json"
    try:
        template_data = json.loads((root / visual_template).read_text(encoding="utf-8"))
        if template_data.get("schema_version") != "1.0.1" or not template_data.get("scenes"):
            errors.append(f"VISUAL SPEC TEMPLATE invalid: {visual_template}")
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"VISUAL SPEC TEMPLATE unreadable: {exc}")
    # Catch accidentally committed literal backslash-n sequences across Markdown.
    for markdown_path in root.rglob("*.md"):
        if any(part in {".git", ".agents", ".claude", "node_modules", "__pycache__"} for part in markdown_path.parts):
            continue
        try:
            content = markdown_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            errors.append(f"MARKDOWN unreadable {markdown_path.relative_to(root)}: {exc}")
            continue
        if "\\n" in content:
            errors.append(f"FORMATTING: literal \\n sequence remains in {markdown_path.relative_to(root)}")
    return errors

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args()
    errors = audit(args.root.resolve())
    if errors:
        print("\n".join(errors))
        print(f"PHASE_B_HOMOLOGATION_AUDIT=FAIL ({len(errors)} issue(s))")
        return 1
    print("PHASE_B_HOMOLOGATION_AUDIT=PASS")
    print("Scope: repository structure, model/skill references, channel separation, CSV minimum fields and JSON syntax.")
    print("Not covered: Codex runtime, provider access, asset/image quality, audio, rendering or production episode QC.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
