"""Fail-closed Phase B Visual Planning v2 -> Vox B-C delivery exporter.

This module only packages explicitly approved source material. It does not create
editorial approvals, alter audio, invent timings, or render visual instructions.
The first implementation intentionally accepts WAV chapter audio only.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import tempfile
import wave
import zipfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any, Iterable

from ..handoff import validate_handoff
from .visual_planning_v2 import adapt_scene_plan_v2_rows
from .vox_bc_v1_1 import VISUAL_MODELS, _resolve_inside, sha256_file, validate_delivery
from .visual_handoff import VisualHandoffError, build_visual_handoff_index


_SHA256 = re.compile(r"^[a-fA-F0-9]{64}$")
_GATE_SPECS = {
    "editorial_gate": "APPROVED",
    "audio_gate": "LOCKED",
    "visual_plan_gate": "APPROVED",
    "handoff_gate": "APPROVED",
}
_SCENE_REQUIRED = {
    "scene_id", "chapter_id", "sequence", "timestamp_basis",
    "start_time_local", "end_time_local", "narration_text_exact",
    "narration_segment_ids", "visual_function", "visual_method", "model_id",
    "image_approval_status", "asset_ids",
}
_ASSET_REQUIRED = {
    "asset_id", "scene_id", "asset_type", "relative_path",
    "approval_status", "sha256", "license_status", "source_id", "provenance",
}
_IMAGE_APPROVAL_REQUIRED = {
    "asset_id", "generated_file", "review_status", "approved_by",
    "approval_date", "approved_sha256",
}
_APPROVAL_LOG_REQUIRED = {
    "approval_id", "episode_id", "scene_id", "asset_id", "stage",
    "version", "status", "reviewer", "approved_at_utc",
}
_TRANSCRIPT_REQUIRED = {"chapter_id", "segment_id", "start_time", "end_time", "text_exact"}
_SOURCE_REQUIRED = {
    "source_id", "source_type", "source_reference",
    "license_status", "verification_status",
}


class VoxExportError(ValueError):
    """Raised when the Phase B source cannot be safely exported."""

    def __init__(self, errors: list[str], warnings: list[str] | None = None):
        self.errors = errors
        self.warnings = warnings or []
        super().__init__("Phase B -> Vox B-C export blocked: " + "; ".join(errors))


@dataclass
class ExportContext:
    root: Path
    config: dict[str, Any]
    manifest: dict[str, Any]
    scenes: list[dict[str, Any]]
    assets: list[dict[str, str]]
    transcript: list[dict[str, str]]
    approval_log: list[dict[str, str]]
    image_approvals: list[dict[str, str]]
    source_register: list[dict[str, str]]
    chapters: list[dict[str, Any]]
    asset_links: list[dict[str, str]]
    channel_id: str
    source_handoff_id: str
    warnings: list[str] = field(default_factory=list)


def _read_csv(path: Path, required: set[str], label: str) -> list[dict[str, str]]:
    if not path.is_file():
        raise VoxExportError([f"Required source file is missing: {label}"])
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fields = set(reader.fieldnames or [])
        missing = sorted(required - fields)
        if missing:
            raise VoxExportError([f"{label} missing columns: {', '.join(missing)}"])
        return [dict(row) for row in reader]


def _write_json_deterministic(path: Path, value: dict[str, Any]) -> None:
    # Explicit LF line endings keep the ZIP byte-identical on Windows and POSIX.
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def _write_csv(path: Path, rows: list[dict[str, Any]], required: set[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    extras = sorted({key for row in rows for key in row if key not in required})
    fields = sorted(required) + extras
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({
                key: ";".join(value) if isinstance(value, list) else value
                for key, value in row.items()
            })


def _ids(value: Any) -> list[str]:
    if value is None:
        return []
    return [part.strip() for part in str(value).replace(";", ",").split(",") if part.strip()]


def _normalized_text(value: str) -> str:
    return " ".join(str(value).split())


def _utc_timestamp(value: str, label: str) -> None:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError) as exc:
        raise VoxExportError([f"{label} must be an ISO-8601 UTC timestamp"]) from exc
    if parsed.tzinfo is None or parsed.utcoffset() != timezone.utc.utcoffset(parsed):
        raise VoxExportError([f"{label} must include an explicit UTC timezone"])


def _approval_date(value: str, label: str) -> None:
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return
    except (TypeError, ValueError):
        pass
    try:
        from datetime import date
        date.fromisoformat(value)
    except (TypeError, ValueError) as exc:
        raise VoxExportError([f"{label} must be ISO-8601 date or datetime"]) from exc


def _measure_wav(path: Path) -> float:
    try:
        with wave.open(str(path), "rb") as wav:
            frames = wav.getnframes()
            rate = wav.getframerate()
            if frames <= 0 or rate <= 0:
                raise VoxExportError([f"WAV has no measurable duration: {path.name}"])
            return frames / float(rate)
    except (wave.Error, EOFError) as exc:
        raise VoxExportError([f"Chapter audio is not a readable PCM WAV: {path.name}: {exc}"]) from exc


def _safe_identifier(value: str, label: str) -> str:
    reserved = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}
    if (
        not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", value)
        or value in {".", ".."} or value.endswith(".")
        or value.upper() in reserved
    ):
        raise VoxExportError([f"{label} is not a safe portable identifier: {value}"])
    return value


def _status_is_unresolved(value: str) -> bool:
    return str(value).strip().upper() in {
        "", "UNKNOWN", "PENDING", "BLOCKED", "UNVERIFIED",
        "NOT_VERIFIED", "NOT_CLEARED", "TEST_ONLY",
    }


def _source_file(root: Path, relative: str, label: str) -> Path:
    try:
        raw = root
        for part in PurePosixPath(relative.replace("\\", "/")).parts:
            raw = raw / part
            if raw.is_symlink():
                raise VoxExportError([f"Symlink is not allowed for {label}: {relative}"])
        path = _resolve_inside(root, relative)
    except VoxExportError:
        raise
    except Exception as exc:
        raise VoxExportError([f"Unsafe {label} path: {exc}"]) from exc
    if not path.is_file():
        raise VoxExportError([f"{label} does not exist: {relative}"])
    return path


def _require_gate(config: dict[str, Any], key: str, expected: str) -> None:
    gate = config.get(key)
    if not isinstance(gate, dict):
        raise VoxExportError([f"{key} must be an explicit approval record"])
    if str(gate.get("status", "")).upper() != expected:
        raise VoxExportError([f"{key}.status must be {expected}"])
    if not str(gate.get("approved_by", "")).strip():
        raise VoxExportError([f"{key}.approved_by is required"])
    timestamp = str(gate.get("approved_at_utc", "")).strip()
    if not timestamp:
        raise VoxExportError([f"{key}.approved_at_utc is required"])
    _utc_timestamp(timestamp, f"{key}.approved_at_utc")


def _load_context(source_root: str | Path, config: dict[str, Any]) -> ExportContext:
    if not isinstance(config, dict):
        raise VoxExportError(["export config must be a JSON object"])
    root = Path(source_root).resolve()
    if not root.is_dir():
        raise VoxExportError([f"Source root does not exist: {root}"])

    for key, expected in _GATE_SPECS.items():
        _require_gate(config, key, expected)

    handoff_relative = "handoff/a_to_b_handoff.json"
    handoff_path = _source_file(root, handoff_relative, "A-to-B handoff envelope")
    try:
        a_to_b = json.loads(handoff_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise VoxExportError([f"A-to-B handoff envelope is not valid UTF-8 JSON: {exc}"]) from exc
    if not isinstance(a_to_b, dict):
        raise VoxExportError(["A-to-B handoff envelope root must be a JSON object"])
    handoff_result = validate_handoff(a_to_b, episode_root=root)
    if not handoff_result.accepted:
        raise VoxExportError([
            "A-to-B handoff envelope is invalid: " + "; ".join(handoff_result.errors)
        ])
    if a_to_b.get("from_phase") != "A" or a_to_b.get("to_phase") != "B":
        raise VoxExportError(["A-to-B handoff envelope must have from_phase=A and to_phase=B"])
    if a_to_b.get("editorial_package_status") != "APPROVED_FOR_PHASE_B":
        raise VoxExportError(["A-to-B handoff must be APPROVED_FOR_PHASE_B"])
    if str(a_to_b.get("episode_id", "")).strip() != str(config.get("episode_id", "")).strip():
        raise VoxExportError(["A-to-B handoff episode_id does not match export config episode_id"])
    channel_id = str(a_to_b.get("channel_id", "")).strip()
    source_handoff_id = str(a_to_b.get("handoff_id", "")).strip()
    if not channel_id:
        raise VoxExportError(["A-to-B handoff channel_id is required"])
    if not source_handoff_id:
        raise VoxExportError(["A-to-B handoff handoff_id is required"])

    for key in ("project_id", "episode_id", "visual_model_id"):
        if not str(config.get(key, "")).strip():
            raise VoxExportError([f"config.{key} is required"])
    model_id = str(config["visual_model_id"])
    if model_id not in VISUAL_MODELS:
        raise VoxExportError(["visual_model_id is not in the canonical five-model catalog"])
    modules = config.get("visual_module_ids", [])
    if not isinstance(modules, list):
        raise VoxExportError(["visual_module_ids must be a list"])
    if "FLAT_VECTOR_2D" in modules and model_id != "MIXED_MEDIA_MOTION_GRAPHICS":
        raise VoxExportError(["FLAT_VECTOR_2D is only valid inside MIXED_MEDIA_MOTION_GRAPHICS"])

    planning = root / "planning"
    required_source_files = (
        "planning/scene_plan_v2.csv",
        "planning/asset_manifest.csv",
        "planning/transcript_timestamps.csv",
        "planning/approval_log.csv",
        "planning/image_approvals.csv",
        "planning/source_register.csv",
    )
    for relative in required_source_files:
        _source_file(root, relative, relative)
    scene_rows = _read_csv(planning / "scene_plan_v2.csv", _SCENE_REQUIRED, "planning/scene_plan_v2.csv")
    asset_rows = _read_csv(planning / "asset_manifest.csv", _ASSET_REQUIRED, "planning/asset_manifest.csv")
    transcript = _read_csv(planning / "transcript_timestamps.csv", _TRANSCRIPT_REQUIRED, "planning/transcript_timestamps.csv")
    approval_log = _read_csv(planning / "approval_log.csv", _APPROVAL_LOG_REQUIRED, "planning/approval_log.csv")
    image_approvals = _read_csv(planning / "image_approvals.csv", _IMAGE_APPROVAL_REQUIRED, "planning/image_approvals.csv")
    source_register = _read_csv(planning / "source_register.csv", _SOURCE_REQUIRED, "planning/source_register.csv")
    if not asset_rows or not transcript or not approval_log or not image_approvals or not source_register:
        raise VoxExportError([
            "asset manifest, transcript, approval log, image approvals and source register must all contain records"
        ])

    chapters_config = config.get("chapters")
    if not isinstance(chapters_config, list) or not chapters_config:
        raise VoxExportError(["config.chapters must be a non-empty list"])
    chapters: list[dict[str, Any]] = []
    durations: dict[str, float] = {}
    running_offset = 0.0
    seen_chapters: set[str] = set()
    folded_chapters: set[str] = set()
    for item in chapters_config:
        if not isinstance(item, dict):
            raise VoxExportError(["each chapters entry must be an object"])
        chapter_id = str(item.get("chapter_id", "")).strip()
        audio_rel = str(item.get("audio_path", "")).strip()
        if not chapter_id or chapter_id in seen_chapters:
            raise VoxExportError([f"Missing or duplicate chapter_id: {chapter_id}"])
        _safe_identifier(chapter_id, "chapter_id")
        if chapter_id.casefold() in folded_chapters:
            raise VoxExportError([f"Chapter IDs collide on case-insensitive filesystems: {chapter_id}"])
        folded_chapters.add(chapter_id.casefold())
        seen_chapters.add(chapter_id)
        audio = _source_file(root, audio_rel, f"{chapter_id} audio")
        if audio.suffix.lower() != ".wav":
            raise VoxExportError([f"Only WAV chapter audio is supported in exporter v1.0.0: {audio_rel}"])
        duration = _measure_wav(audio)
        digest = sha256_file(audio)
        chapters.append({
            "chapter_id": chapter_id,
            "audio_path": f"narration/{chapter_id}.wav",
            "source_audio_path": audio_rel.replace("\\", "/"),
            "duration_seconds": round(duration, 6),
            "episode_offset_seconds": round(running_offset, 6),
            "audio_sha256": digest,
        })
        durations[chapter_id] = duration
        running_offset += duration

    configured_audio_hashes = {chapter["chapter_id"]: chapter["audio_sha256"] for chapter in chapters}
    if configured_audio_hashes != a_to_b.get("audio_hashes"):
        raise VoxExportError(["Configured chapter audio paths/hashes differ from the approved A-to-B WhisperX handoff"])

    adapted = adapt_scene_plan_v2_rows(scene_rows, model_id, durations)
    if adapted.errors:
        raise VoxExportError(adapted.errors, adapted.warnings)
    scenes = adapted.rows
    if not scenes:
        raise VoxExportError(["scene_plan_v2.csv contains no scenes"])
    scene_ids = [str(row["scene_id"]).strip() for row in scenes]
    if len(scene_ids) != len(set(scene_ids)):
        raise VoxExportError(["scene_id values must be unique"])
    sequences = [int(row["sequence"]) for row in scenes]
    if len(sequences) != len(set(sequences)):
        raise VoxExportError(["sequence values must be unique across the episode"])
    for row in scenes:
        if row["chapter_id"] not in durations:
            raise VoxExportError([f"Scene {row['scene_id']} references unknown chapter {row['chapter_id']}"])
        if str(row["image_approval_status"]).upper() != "APPROVED":
            raise VoxExportError([f"Scene {row['scene_id']} is not explicitly approved"])

    transcript_by_id: dict[tuple[str, str], dict[str, str]] = {}
    for row in transcript:
        chapter_id = row["chapter_id"].strip()
        segment_id = row["segment_id"].strip()
        if chapter_id not in durations or not segment_id:
            raise VoxExportError([f"Transcript segment has unknown chapter or empty ID: {segment_id}"])
        key = (chapter_id, segment_id)
        if key in transcript_by_id:
            raise VoxExportError([f"Duplicate transcript segment: {chapter_id}/{segment_id}"])
        start = float(row["start_time"])
        end = float(row["end_time"])
        if start < 0 or end <= start or end > durations[chapter_id] + 0.001:
            raise VoxExportError([f"Transcript segment outside measured chapter duration: {segment_id}"])
        if not row["text_exact"].strip():
            raise VoxExportError([f"Transcript segment has empty text_exact: {segment_id}"])
        transcript_by_id[key] = row

    referenced_transcript_ids: set[tuple[str, str]] = set()
    for scene in scenes:
        segment_ids = _ids(scene.get("narration_segment_ids"))
        if len(segment_ids) != len(set(segment_ids)):
            raise VoxExportError([f"Scene {scene['scene_id']} repeats a narration_segment_id"])
        if not segment_ids:
            raise VoxExportError([f"Scene {scene['scene_id']} lacks narration_segment_ids"])
        texts: list[str] = []
        for segment_id in segment_ids:
            segment = transcript_by_id.get((scene["chapter_id"], segment_id))
            if segment is None:
                raise VoxExportError([
                    f"Scene {scene['scene_id']} references missing transcript segment {segment_id}"
                ])
            segment_start = float(segment["start_time"])
            segment_end = float(segment["end_time"])
            scene_start = float(scene["start_time"])
            scene_end = float(scene["end_time"])
            if segment_start < scene_start - 0.001 or segment_end > scene_end + 0.001:
                raise VoxExportError([
                    f"Transcript segment {segment_id} falls outside scene {scene['scene_id']} timing"
                ])
            referenced_transcript_ids.add((scene["chapter_id"], segment_id))
            texts.append(segment["text_exact"])
        if _normalized_text(" ".join(texts)) != _normalized_text(scene["narration_text_exact"]):
            raise VoxExportError([
                f"Scene {scene['scene_id']} narration_text_exact does not match its referenced transcript segments"
            ])
    orphan_transcript = sorted(set(transcript_by_id) - referenced_transcript_ids)
    if orphan_transcript:
        raise VoxExportError([
            "Transcript segments are not assigned to any scene: "
            + ", ".join(f"{chapter}/{segment}" for chapter, segment in orphan_transcript[:20])
        ])

    assets_by_id: dict[str, dict[str, str]] = {}
    asset_links: set[tuple[str, str]] = set()
    scene_set = set(scene_ids)
    folded_asset_ids: set[str] = set()
    for row in asset_rows:
        asset_id = row["asset_id"].strip()
        if not asset_id or asset_id in assets_by_id:
            raise VoxExportError([f"Missing or duplicate asset_id: {asset_id}"])
        _safe_identifier(asset_id, "asset_id")
        if asset_id.casefold() in folded_asset_ids:
            raise VoxExportError([f"Asset IDs collide on case-insensitive filesystems: {asset_id}"])
        folded_asset_ids.add(asset_id.casefold())
        if row["approval_status"].strip().lower() != "approved":
            raise VoxExportError([f"Asset {asset_id} is not explicitly approved in the asset manifest"])
        if not _SHA256.fullmatch(row["sha256"].strip()):
            raise VoxExportError([f"Asset {asset_id} has invalid source SHA-256"])
        source_path = _source_file(root, row["relative_path"], f"Asset {asset_id}")
        actual_hash = sha256_file(source_path)
        if actual_hash.lower() != row["sha256"].strip().lower():
            raise VoxExportError([f"Asset {asset_id} source SHA-256 mismatch"])
        if _status_is_unresolved(row["license_status"]) and not (
            config.get("test_fixture") is True and row["license_status"].strip().upper() == "TEST_ONLY"
        ):
            raise VoxExportError([f"Asset {asset_id} has unresolved license_status: {row['license_status']}"])
        source_id = row["source_id"].strip()
        if not source_id or source_id not in {source["source_id"].strip() for source in source_register}:
            raise VoxExportError([f"Asset {asset_id} has no matching source_id in source_register.csv"])
        if not row["provenance"].strip():
            raise VoxExportError([f"Asset {asset_id} has no provenance classification"])
        if row["scene_id"].strip() not in scene_set:
            raise VoxExportError([f"Asset {asset_id} primary scene_id is unknown"])
        assets_by_id[asset_id] = row

    scene_assets: dict[str, set[str]] = {}
    for scene in scenes:
        scene_id = str(scene["scene_id"]).strip()
        for asset_id in _ids(scene.get("asset_ids")):
            if asset_id not in assets_by_id:
                raise VoxExportError([f"Scene {scene_id} references unknown asset_id {asset_id}"])
            scene_assets.setdefault(asset_id, set()).add(scene_id)
    for asset_id, row in assets_by_id.items():
        related = scene_assets.get(asset_id, set())
        if not related:
            raise VoxExportError([f"Asset {asset_id} is not referenced by any scene"])
        primary_scene = row["scene_id"].strip()
        if primary_scene not in related:
            raise VoxExportError([f"Asset {asset_id} primary scene_id is not present in scene_plan_v2.csv"])
        for scene_id in sorted(related - {primary_scene}):
            asset_links.add((asset_id, scene_id))

    approvals_by_asset: dict[str, dict[str, str]] = {}
    for row in image_approvals:
        asset_id = row["asset_id"].strip()
        if asset_id not in assets_by_id:
            raise VoxExportError([f"Image approval references unknown asset_id: {asset_id}"])
        if asset_id in approvals_by_asset:
            raise VoxExportError([f"Duplicate image approval record for asset {asset_id}"])
        approvals_by_asset[asset_id] = row
    for asset_id, asset in assets_by_id.items():
        approval = approvals_by_asset.get(asset_id)
        if approval is None:
            raise VoxExportError([f"Asset {asset_id} has no image_approvals.csv record"])
        if approval["review_status"].strip().upper() != "APPROVED":
            raise VoxExportError([f"Asset {asset_id} image review is not APPROVED"])
        if approval["approved_sha256"].strip().lower() != asset["sha256"].strip().lower():
            raise VoxExportError([f"Asset {asset_id} approved_sha256 does not match delivered source bytes"])
        if not approval["approved_by"].strip():
            raise VoxExportError([f"Asset {asset_id} approved_by is required"])
        _approval_date(approval["approval_date"], f"Asset {asset_id} approval_date")
        generated = PurePosixPath(approval["generated_file"].replace("\\", "/"))
        expected = PurePosixPath(asset["relative_path"].replace("\\", "/"))
        if generated != expected:
            raise VoxExportError([f"Asset {asset_id} generated_file does not match asset relative_path"])

    approval_records: dict[str, list[dict[str, str]]] = {}
    for row in approval_log:
        if row["asset_id"].strip() not in assets_by_id:
            raise VoxExportError([f"Approval {row['approval_id']} references unknown asset_id"])
        if row["scene_id"].strip() not in scene_set:
            raise VoxExportError([f"Approval {row['approval_id']} references unknown scene_id"])
        if row["episode_id"].strip() != str(config["episode_id"]).strip():
            raise VoxExportError([f"Approval {row['approval_id']} episode_id does not match export config"])
        if row["status"].strip().lower() == "approved":
            if not row["reviewer"].strip():
                raise VoxExportError([f"Approval {row['approval_id']} reviewer is required"])
            _utc_timestamp(row["approved_at_utc"], f"Approval {row['approval_id']} approved_at_utc")
            approval_records.setdefault(row["asset_id"].strip(), []).append(row)
    for asset_id in assets_by_id:
        if asset_id not in approval_records:
            raise VoxExportError([f"Asset {asset_id} lacks a matching approved approval_log.csv record"])

    source_ids: set[str] = set()
    if not source_register:
        raise VoxExportError(["source_register.csv contains no provenance records"])
    for row in source_register:
        source_id = row["source_id"].strip()
        if not source_id or source_id in source_ids:
            raise VoxExportError([f"Missing or duplicate source_id: {source_id}"])
        source_ids.add(source_id)
        if not row["source_reference"].strip():
            raise VoxExportError([f"Source {source_id} lacks source_reference"])
        if _status_is_unresolved(row["license_status"]) and not (
            config.get("test_fixture") is True and row["license_status"].strip().upper() == "TEST_ONLY"
        ):
            raise VoxExportError([f"Source {source_id} has unresolved license_status"])
        if _status_is_unresolved(row["verification_status"]) and not (
            config.get("test_fixture") is True and row["verification_status"].strip().upper() == "TEST_ONLY"
        ):
            raise VoxExportError([f"Source {source_id} has unresolved verification_status"])

    manifest_chapters = [
        {key: value for key, value in chapter.items() if key != "source_audio_path"}
        for chapter in chapters
    ]
    whisperx_reference = a_to_b.get("whisperx_alignment")
    if not isinstance(whisperx_reference, dict):
        raise VoxExportError(["A-to-B handoff must carry the approved WhisperX alignment reference"])
    manifest = {
        "schema_version": "1.2.0-candidate",
        "project_id": str(config["project_id"]),
        "episode_id": str(config["episode_id"]),
        "channel_id": channel_id,
        "source_handoff_id": source_handoff_id,
        "visual_model_id": model_id,
        "visual_module_ids": modules,
        "timestamp_basis": "CHAPTER_LOCAL_SECONDS",
        "chapters": manifest_chapters,
        "whisperx_alignment": whisperx_reference,
        "scene_plan_path": "planning/scene_plan.csv",
        "asset_manifest_path": "planning/asset_manifest.csv",
        "transcript_path": "planning/transcript_timestamps.csv",
        "visual_planning_source_path": "planning/scene_plan_v2.csv",
        "delivery_status": "approved",
    }
    links = [{"asset_id": aid, "scene_id": sid} for aid, sid in sorted(asset_links)]
    return ExportContext(
        root=root, config=config, manifest=manifest, scenes=scenes,
        assets=list(assets_by_id.values()), transcript=transcript,
        approval_log=approval_log, image_approvals=image_approvals,
        source_register=source_register, chapters=chapters,
        asset_links=links,
        channel_id=channel_id,
        source_handoff_id=source_handoff_id,
        warnings=[
            "Exporter v1.1.0 supports WAV chapter audio only.",
            "Narration text is checked against explicitly referenced transcript segments; source-audio correspondence remains a human/editorial gate.",
            "This export does not execute animation, rendering, muxing or final audiovisual QC.",
        ],
    )


def audit_phase_b_source(source_root: str | Path, config: dict[str, Any]) -> dict[str, Any]:
    """Read-only dry-run audit. It never creates or modifies files."""
    try:
        context = _load_context(source_root, config)
    except VoxExportError as exc:
        return {"status": "BLOCKED", "errors": exc.errors, "warnings": exc.warnings}
    except (OSError, ValueError, KeyError, TypeError, csv.Error) as exc:
        return {"status": "BLOCKED", "errors": [str(exc)], "warnings": []}
    return {
        "status": (
            "SYNTHETIC_TEST_READY"
            if config.get("test_fixture") is True else "READY_TO_PACKAGE"
        ),
        "errors": [],
        "warnings": context.warnings,
        "episode_id": context.manifest["episode_id"],
        "scene_count": len(context.scenes),
        "asset_count": len(context.assets),
        "chapter_count": len(context.chapters),
        "shared_asset_links": len(context.asset_links),
        "audio": [
            {
                "chapter_id": chapter["chapter_id"],
                "duration_seconds": chapter["duration_seconds"],
                "sha256": chapter["audio_sha256"],
            }
            for chapter in context.chapters
        ],
    }


def _copy_source_file(root: Path, target: Path, source_relative: str, target_relative: str) -> None:
    source = _source_file(root, source_relative, source_relative)
    target_path = target / Path(*PurePosixPath(target_relative.replace("\\", "/")).parts)
    target_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target_path)
    if sha256_file(source) != sha256_file(target_path):
        raise VoxExportError([f"Copy verification failed: {source_relative} -> {target_relative}"])


def _build_delivery(context: ExportContext, stage: Path) -> None:
    stage.mkdir(parents=True, exist_ok=False)
    planning = stage / "planning"
    planning.mkdir()

    _write_json_deterministic(stage / "delivery_manifest.json", context.manifest)

    normalized_scenes: list[dict[str, Any]] = []
    for row in context.scenes:
        item = dict(row)
        item.pop("source_asset_ids", None)
        normalized_scenes.append(item)
    scene_required = {
        "scene_id", "chapter_id", "sequence", "start_time", "end_time",
        "narration_text_exact", "visual_function", "visual_model_id",
        "asset_ids", "approval_status",
    }
    _write_csv(planning / "scene_plan.csv", normalized_scenes, scene_required)
    shutil.copyfile(context.root / "planning" / "scene_plan_v2.csv", planning / "scene_plan_v2.csv")

    normalized_assets: list[dict[str, Any]] = []
    for row in context.assets:
        item = dict(row)
        source_relative = str(item["relative_path"]).replace("\\", "/")
        suffix = Path(source_relative).suffix.lower()
        if suffix and not re.fullmatch(r"\.[a-z0-9]{1,10}", suffix):
            raise VoxExportError([f"Asset {item['asset_id']} has an unsafe file extension"])
        output_relative = f"assets/{item['asset_id']}{suffix}"
        item["source_relative_path"] = source_relative
        item["relative_path"] = output_relative
        normalized_assets.append(item)
        _copy_source_file(context.root, stage, source_relative, output_relative)
    asset_required = {
        "asset_id", "scene_id", "asset_type", "relative_path",
        "source_relative_path", "approval_status", "sha256",
    }
    _write_csv(planning / "asset_manifest.csv", normalized_assets, asset_required)

    _write_csv(
        planning / "asset_scene_links.csv",
        context.asset_links,
        {"asset_id", "scene_id"},
    )
    shutil.copyfile(
        context.root / "planning" / "transcript_timestamps.csv",
        planning / "transcript_timestamps.csv",
    )
    shutil.copyfile(
        context.root / "planning" / "approval_log.csv",
        planning / "approval_log.csv",
    )
    shutil.copyfile(
        context.root / "planning" / "source_register.csv",
        planning / "source_register.csv",
    )

    handoff_dir = stage / "handoff"
    handoff_dir.mkdir(parents=True, exist_ok=True)
    _copy_source_file(
        context.root, stage, "handoff/a_to_b_handoff.json",
        "handoff/a_to_b_handoff.json"
    )

    # FASE C receives the exact approved alignment package and every hash-bound
    # input artifact at its original relative path. The package is never rebuilt.
    wx = context.manifest["whisperx_alignment"]
    wx_package = json.loads((context.root / wx["path"]).read_text(encoding="utf-8"))
    wx_files = {wx["path"]}
    wx_files.add(wx_package["approved_script"]["path"])
    for audio_row in wx_package["audio_files"]:
        wx_files.add(audio_row["audio_path"])
        for field in ("approved_text", "transcript", "alignment", "comparison"):
            wx_files.add(audio_row[field]["path"])
    for relative in sorted(wx_files):
        _copy_source_file(context.root, stage, relative, relative)

    vox_source = stage / "vox_source"
    source_plans = vox_source / "plans"
    source_approvals = vox_source / "approvals"
    source_research = vox_source / "research"
    source_inputs = vox_source / "inputs"
    for directory in (source_plans, source_approvals, source_research, source_inputs):
        directory.mkdir(parents=True, exist_ok=True)

    # Preserve the original Phase B material at the paths consumed by FASE C.
    shutil.copyfile(
        context.root / "planning" / "scene_plan_v2.csv",
        source_plans / "scene_plan.csv",
    )
    shutil.copyfile(
        context.root / "planning" / "asset_manifest.csv",
        source_plans / "asset_manifest.csv",
    )
    shutil.copyfile(
        context.root / "planning" / "image_approvals.csv",
        source_approvals / "image_approvals.csv",
    )
    shutil.copyfile(
        context.root / "planning" / "source_register.csv",
        source_research / "source_register.csv",
    )
    shutil.copyfile(
        context.root / "planning" / "transcript_timestamps.csv",
        source_inputs / "transcript_timestamps.csv",
    )
    # Preserve every Phase B planning artifact, including continuity/QC notes and
    # unknown future columns/files, without copying the source media a second time.
    phase_b_archive = vox_source / "phase_b_planning"
    phase_b_archive.mkdir(parents=True, exist_ok=True)
    for item in sorted((context.root / "planning").rglob("*")):
        relative = item.relative_to(context.root).as_posix()
        if item.is_symlink():
            raise VoxExportError([f"Symlink is not allowed in Phase B planning source: {relative}"])
        if item.is_dir():
            (phase_b_archive / item.relative_to(context.root / "planning")).mkdir(
                parents=True, exist_ok=True
            )
        elif item.is_file():
            target_relative = (
                Path("vox_source") / "phase_b_planning" / item.relative_to(context.root / "planning")
            ).as_posix()
            _copy_source_file(context.root, stage, relative, target_relative)

    optional_animation_rel = "planning/animation_plan.csv"
    optional_animation = context.root / optional_animation_rel
    if optional_animation.is_file():
        _copy_source_file(
            context.root, stage, optional_animation_rel,
            "vox_source/plans/animation_plan.csv"
        )

    optional_visual_specs = context.root / "planning" / "visual_specs"
    if optional_visual_specs.is_symlink():
        raise VoxExportError(["Symlink is not allowed for planning/visual_specs"])
    has_visual_spec_files = False
    if optional_visual_specs.is_dir():
        for item in optional_visual_specs.rglob("*"):
            relative = item.relative_to(context.root).as_posix()
            if item.is_symlink():
                raise VoxExportError([f"Symlink is not allowed in visual_specs: {relative}"])
            if item.is_dir():
                (stage / "vox_source" / "plans" / "visual_specs" / item.relative_to(optional_visual_specs)).mkdir(
                    parents=True, exist_ok=True
                )
            elif item.is_file():
                has_visual_spec_files = True
                target_relative = (
                    Path("vox_source") / "plans" / "visual_specs" / item.relative_to(optional_visual_specs)
                ).as_posix()
                _copy_source_file(context.root, stage, relative, target_relative)

    # Structured visual execution is additive to legacy Vox B-C v1.1.0.
    # Opt in only when a Phase B sidecar or authored per-scene spec files exist.
    structured_visual_execution = (
        (context.root / "planning" / "scene_visual_specs.json").is_file()
        or has_visual_spec_files
    )
    visual_specs_dir = source_plans / "visual_specs"
    context.manifest["structured_visual_execution"] = structured_visual_execution
    if structured_visual_execution:
        visual_specs_dir.mkdir(parents=True, exist_ok=True)
        try:
            visual_handoff_index = build_visual_handoff_index(
                normalized_scenes,
                visual_specs_dir,
                episode_id=context.manifest["episode_id"],
                visual_model_id=context.manifest["visual_model_id"],
                visual_module_ids=context.manifest.get("visual_module_ids", []),
            )
        except VisualHandoffError as exc:
            raise VoxExportError([f"Visual handoff index is invalid: {exc}"]) from exc

        visual_records = {
            item["scene_id"]: item for item in visual_handoff_index["scenes"]
        }
        for scene in normalized_scenes:
            record = visual_records.get(scene["scene_id"], {})
            scene["visual_spec_path"] = record.get("visual_spec_path") or ""
        _write_json_deterministic(
            source_plans / "VISUAL_HANDOFF_INDEX.json",
            visual_handoff_index,
        )

        summary = visual_handoff_index["summary"]
        if summary["invalid_spec_count"]:
            raise VoxExportError([
                "Visual handoff contains invalid scene specifications; fix the Phase B spec files before export"
            ])
        if not summary["visual_handoff_ready"]:
            if context.config.get("test_fixture") is not True:
                raise VoxExportError([
                    "Structured visual execution requires a COMPLETE Visual Handoff Index; "
                    f"current status is {summary['status']}"
                ])
            context.warnings.append(
                "Synthetic test fixture has an incomplete Visual Handoff Index; it is not render-ready"
            )

        context.manifest["visual_handoff_index_path"] = "vox_source/plans/VISUAL_HANDOFF_INDEX.json"
        context.manifest["visual_specs_dir"] = "vox_source/plans/visual_specs"
        context.manifest["visual_handoff_status"] = summary["status"]
        context.manifest["visual_handoff_ready"] = summary["visual_handoff_ready"]
        mapping_file = visual_specs_dir / "visual_spec_mapping.json"
        if mapping_file.is_file():
            context.manifest["visual_spec_mapping_path"] = (
                "vox_source/plans/visual_specs/visual_spec_mapping.json"
            )
    else:
        for key in (
            "visual_handoff_index_path", "visual_specs_dir", "visual_handoff_status",
            "visual_handoff_ready", "visual_spec_mapping_path",
        ):
            context.manifest.pop(key, None)
        for scene in normalized_scenes:
            scene["visual_spec_path"] = ""

    _write_csv(
        planning / "scene_plan.csv",
        normalized_scenes,
        scene_required | {"visual_spec_path"},
    )
    _write_json_deterministic(stage / "delivery_manifest.json", context.manifest)

    for chapter in context.chapters:
        _copy_source_file(
            context.root, stage, chapter["source_audio_path"], chapter["audio_path"]
        )

    audit = {
        "exporter": "VOX_BC_EXPORTER_v1.2.0-candidate",
        "channel_id": context.channel_id,
        "source_handoff_id": context.source_handoff_id,
        "classification": (
            "SYNTHETIC_TEST_ONLY_NOT_A_REAL_EPISODE"
            if context.config.get("test_fixture") is True else "PRODUCTION_CANDIDATE"
        ),
        "source_files_sha256": {
            item.relative_to(context.root).as_posix(): sha256_file(item)
            for item in sorted((context.root / "planning").rglob("*"))
            if item.is_file()
        } | {
            "handoff/a_to_b_handoff.json": sha256_file(
                context.root / "handoff" / "a_to_b_handoff.json"
            )
        },
        "delivery_manifest_sha256": sha256_file(stage / "delivery_manifest.json"),
        "audio_hashes": {
            chapter["chapter_id"]: chapter["audio_sha256"]
            for chapter in context.chapters
        },
        "asset_hashes": {
            asset["asset_id"]: asset["sha256"]
            for asset in context.assets
        },
        "structured_visual_execution": structured_visual_execution,
        "shared_asset_links": context.asset_links,
        "limitations": context.warnings,
    }
    if structured_visual_execution:
        audit.update({
            "visual_handoff_index_sha256": sha256_file(
                source_plans / "VISUAL_HANDOFF_INDEX.json"
            ),
            "visual_spec_hashes": {
                item["scene_id"]: item["visual_spec_sha256"]
                for item in visual_handoff_index["scenes"]
                if item.get("visual_spec_sha256")
            },
            "visual_spec_mapping_sha256": (
                sha256_file(visual_specs_dir / "visual_spec_mapping.json")
                if (visual_specs_dir / "visual_spec_mapping.json").is_file() else None
            ),
        })
    _write_json_deterministic(stage / "handoff_audit.json", audit)

    # Validate the exact generated folder with the repository's B-C intake adapter.
    validate_delivery(
        stage,
        require_audio_hash=True,
        probe_audio=False,
        allow_synthetic_test_fixture=context.config.get("test_fixture") is True,
    )


def _zip_deterministic(source: Path, archive_path: Path) -> None:
    # Compress only known text formats. Media and unknown/binary files are stored
    # verbatim so highly compressible WAVs or binary assets cannot exceed the
    # FASE C Importer's ZIP-bomb compression-ratio gate.
    text_suffixes = {".csv", ".json", ".txt", ".md", ".yaml", ".yml", ".xml", ".html", ".css", ".toml", ".ini"}
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(item for item in source.rglob("*") if item.is_file()):
            relative = path.relative_to(source).as_posix()
            info = zipfile.ZipInfo(relative, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = (
                zipfile.ZIP_DEFLATED if path.suffix.lower() in text_suffixes else zipfile.ZIP_STORED
            )
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes())


def export_phase_b_to_vox_delivery(
    source_root: str | Path,
    config: dict[str, Any],
    output_zip: str | Path,
    *,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Create a B-C ZIP only when all explicit gates and source checks pass."""
    context = _load_context(source_root, config)
    if dry_run:
        return audit_phase_b_source(source_root, config)

    output = Path(output_zip).resolve()
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite existing delivery: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="vox_export_", dir=str(output.parent)) as temp:
        temp_root = Path(temp)
        stage = temp_root / "delivery"
        archive_temp = temp_root / "delivery.zip"
        _build_delivery(context, stage)
        _zip_deterministic(stage, archive_temp)
        archive_hash = sha256_file(archive_temp)
        final_temp = output.with_name(output.name + ".tmp")
        try:
            shutil.copyfile(archive_temp, final_temp)
            os.replace(final_temp, output)
        finally:
            if final_temp.exists():
                final_temp.unlink()
    return {
        "status": (
            "SYNTHETIC_TEST_PACKAGE_VALIDATED"
            if config.get("test_fixture") is True else "READY_FOR_BC_IMPORT"
        ),
        "output_zip": str(output),
        "archive_sha256": archive_hash,
        "scene_count": len(context.scenes),
        "asset_count": len(context.assets),
        "chapter_count": len(context.chapters),
        "shared_asset_links": len(context.asset_links),
        "warnings": context.warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Export approved Phase B Visual Planning v2 to Vox B-C ZIP")
    parser.add_argument("--source", required=True, help="Phase B source package directory")
    parser.add_argument("--config", required=True, help="JSON export-gates and chapter configuration")
    parser.add_argument("--output", help="Output delivery ZIP; required unless --dry-run")
    parser.add_argument("--dry-run", action="store_true", help="Audit only; do not create files")
    args = parser.parse_args()
    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    if not args.dry_run and not args.output:
        parser.error("--output is required unless --dry-run")
    try:
        result = export_phase_b_to_vox_delivery(
            args.source, config, args.output or "unused.zip", dry_run=args.dry_run
        )
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "BLOCKED", "error": str(exc)}, ensure_ascii=False, indent=2))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("status") in {"READY_TO_PACKAGE", "READY_FOR_BC_IMPORT"} else 2


if __name__ == "__main__":
    raise SystemExit(main())
