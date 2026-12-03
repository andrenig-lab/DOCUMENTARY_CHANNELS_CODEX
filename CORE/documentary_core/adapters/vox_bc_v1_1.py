"""Importer and validator for the Vox B->C delivery contract v1.1.0 candidate.

Preserves source files and unknown CSV columns. This adapter is intentionally
separate from the canonical core and does not render or mutate approved media.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import zipfile
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any

from ..whisperx_gate import validate_whisperx_reference
from .visual_planning_v2 import adapt_scene_plan_v2_rows, validate_asset_references


VISUAL_MODELS = {
    "ARCHIVAL_INVESTIGATION",
    "CARTOGRAPHIC_EDITORIAL",
    "PAPER_COLLAGE_DOCUMENTARY",
    "MIXED_MEDIA_MOTION_GRAPHICS",
    "CINEMATIC_PAPER_DIORAMA",
}
_SHA256 = re.compile(r"^[a-fA-F0-9]{64}$")
_REQUIRED_MANIFEST = {
    "schema_version", "project_id", "episode_id", "visual_model_id",
    "chapters", "scene_plan_path", "asset_manifest_path", "transcript_path",
    "delivery_status",
}
_SCENE_COLUMNS = {
    "scene_id", "chapter_id", "sequence", "start_time", "end_time",
    "narration_text_exact", "visual_function", "visual_model_id", "approval_status",
}
_ASSET_COLUMNS = {
    "asset_id", "scene_id", "asset_type", "relative_path", "approval_status", "sha256",
}
_TRANSCRIPT_COLUMNS = {
    "chapter_id", "segment_id", "start_time", "end_time", "text_exact",
}
_UNRESOLVED_POLICY_STATUSES = {
    "", "UNKNOWN", "PENDING", "BLOCKED", "UNVERIFIED",
    "NOT_VERIFIED", "NOT_CLEARED", "TEST_ONLY",
}
_SYNTHETIC_TEST_CLASSIFICATION = "SYNTHETIC_TEST_ONLY_NOT_A_REAL_EPISODE"


def _is_unresolved_policy_status(value: str | None) -> bool:
    return str(value or "").strip().upper() in _UNRESOLVED_POLICY_STATUSES


class VoxDeliveryError(ValueError):
    def __init__(self, errors: list[str], warnings: list[str] | None = None):
        self.errors = errors
        self.warnings = warnings or []
        super().__init__("Vox delivery invalid: " + "; ".join(errors))


@dataclass
class VoxImportReport:
    episode_id: str
    project_id: str
    visual_model_id: str
    chapter_count: int
    scene_count: int
    asset_count: int
    transcript_segment_count: int
    archive_sha256: str | None = None
    warnings: list[str] = field(default_factory=list)
    preserved_files: list[str] = field(default_factory=list)
    synthetic_test_fixture: bool = False
    rights_clearance_gate_passed: bool = True
    visual_handoff_status: str = "MISSING"
    visual_handoff_ready: bool = False


@dataclass
class VoxDelivery:
    root: Path
    manifest: dict[str, Any]
    scenes: list[dict[str, str]]
    assets: list[dict[str, str]]
    transcript_segments: list[dict[str, str]]
    approval_log: list[dict[str, str]]
    source_register: list[dict[str, str]]
    report: VoxImportReport


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _safe_relative(value: str) -> PurePosixPath:
    normalized = str(value).replace("\\", "/")
    path = PurePosixPath(normalized)
    if (
        not normalized
        or path.is_absolute()
        or re.match(r"^[A-Za-z]:", normalized)
        or any(part in {"", ".", ".."} for part in path.parts)
    ):
        raise ValueError(f"Unsafe relative path: {value}")
    return path


def _resolve_inside(root: Path, value: str) -> Path:
    relative = _safe_relative(value)
    resolved_root = root.resolve()
    resolved = (resolved_root / Path(*relative.parts)).resolve()
    if resolved_root not in resolved.parents:
        raise ValueError(f"Path escapes delivery root: {value}")
    return resolved


def extract_delivery_zip(
    archive_path: str | Path,
    destination: str | Path,
    max_uncompressed_bytes: int = 20 * 1024 * 1024 * 1024,
    max_entries: int = 100000,
) -> tuple[Path, str]:
    """Safely extract a delivery ZIP without overwriting an existing destination."""
    archive = Path(archive_path)
    target = Path(destination).resolve()
    if target.exists():
        raise FileExistsError(target)
    archive_hash = sha256_file(archive)
    target.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(archive, "r") as zipped:
        infos = zipped.infolist()
        if len(infos) > max_entries:
            raise VoxDeliveryError(["ZIP contains too many entries"])
        total = sum(info.file_size for info in infos)
        if total > max_uncompressed_bytes:
            raise VoxDeliveryError(["ZIP exceeds the configured uncompressed size limit"])

        for info in infos:
            relative = _safe_relative(info.filename.rstrip("/"))
            mode = (info.external_attr >> 16) & 0xFFFF
            if (mode & 0o170000) == 0o120000:
                raise VoxDeliveryError([f"Symbolic link is not allowed: {info.filename}"])
            resolved = (target / Path(*relative.parts)).resolve()
            if target not in resolved.parents and resolved != target:
                raise VoxDeliveryError([f"ZIP path escapes destination: {info.filename}"])

        with tempfile.TemporaryDirectory(prefix="vox_delivery_", dir=str(target.parent)) as temp:
            staging = Path(temp) / "payload"
            staging.mkdir()
            for info in infos:
                relative = _safe_relative(info.filename.rstrip("/"))
                out = (staging / Path(*relative.parts)).resolve()
                if staging.resolve() not in out.parents and out != staging.resolve():
                    raise VoxDeliveryError([f"ZIP path escapes staging: {info.filename}"])
                if info.is_dir():
                    out.mkdir(parents=True, exist_ok=True)
                else:
                    out.parent.mkdir(parents=True, exist_ok=True)
                    with zipped.open(info, "r") as src, out.open("wb") as dst:
                        shutil.copyfileobj(src, dst)
            shutil.move(str(staging), str(target))

    children = list(target.iterdir())
    if len(children) == 1 and children[0].is_dir():
        return children[0], archive_hash
    return target, archive_hash


def _read_csv(path: Path, required: set[str], label: str) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fields = set(reader.fieldnames or [])
        missing = sorted(required - fields)
        if missing:
            raise VoxDeliveryError([f"{label} missing columns: {', '.join(missing)}"])
        return [dict(row) for row in reader]


def _number(value: str, label: str) -> float:
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise VoxDeliveryError([f"{label} must be numeric"]) from exc
    if result < 0:
        raise VoxDeliveryError([f"{label} cannot be negative"])
    return result


def _probe_duration(path: Path, ffprobe: str | None) -> float | None:
    executable = ffprobe or shutil.which("ffprobe")
    if not executable:
        return None
    result = subprocess.run(
        [executable, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=False,
    )
    if result.returncode != 0:
        raise VoxDeliveryError([f"ffprobe failed for audio file: {path.name}"])
    try:
        duration = float(result.stdout.strip())
    except ValueError as exc:
        raise VoxDeliveryError([f"ffprobe returned invalid duration for {path.name}"]) from exc
    if duration <= 0:
        raise VoxDeliveryError([f"Audio duration is not positive: {path.name}"])
    return duration


def _validate_visual_planning_v2_source(
    root: Path,
    manifest: dict[str, Any],
    chapters: dict[str, dict[str, Any]],
    normalized_scenes: list[dict[str, str]],
    assets: list[dict[str, str]],
) -> tuple[list[str], list[str]]:
    """Cross-check an optional preserved Visual Planning v2.0.0 scene plan.

    The B->C normalized CSV remains the runtime input. The richer v2 source is
    retained and compared against it; fields without an execution mapping are
    not discarded or claimed as rendered.
    """
    errors: list[str] = []
    warnings: list[str] = []
    declared = manifest.get("visual_planning_source_path")
    candidates = (
        [str(declared)] if declared else [
            "planning/scene_plan_v2.csv",
            "vox_source/plans/scene_plan_v2.csv",
        ]
    )
    source_path = None
    for candidate in candidates:
        try:
            resolved = _resolve_inside(root, candidate)
        except Exception as exc:
            errors.append(f"Unsafe Visual Planning source path: {exc}")
            return errors, warnings
        if resolved.is_file():
            source_path = resolved
            break
    if source_path is None:
        if declared:
            errors.append("Declared visual_planning_source_path does not exist")
        return errors, warnings

    try:
        with source_path.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            source_rows = [dict(row) for row in reader]
        durations = {
            chapter_id: float(item["duration_seconds"])
            for chapter_id, item in chapters.items()
        }
        adapted = adapt_scene_plan_v2_rows(
            source_rows, str(manifest["visual_model_id"]), durations
        )
        errors.extend(adapted.errors)
        warnings.extend(adapted.warnings)
        if errors:
            return errors, warnings

        source_by_id = {row["scene_id"]: row for row in adapted.rows}
        normalized_by_id = {row["scene_id"]: row for row in normalized_scenes}
        if set(source_by_id) != set(normalized_by_id):
            errors.append("Visual Planning v2 scene IDs differ from normalized B->C scene IDs")
            return errors, warnings

        for scene_id, source in source_by_id.items():
            normalized = normalized_by_id[scene_id]
            for field_name in ("chapter_id", "sequence", "narration_text_exact", "visual_model_id", "approval_status"):
                if str(source[field_name]).strip().lower() != str(normalized[field_name]).strip().lower():
                    errors.append(f"Visual Planning v2 mismatch for {scene_id}.{field_name}")
            for source_field, normalized_field in (("start_time", "start_time"), ("end_time", "end_time")):
                try:
                    if abs(float(source[source_field]) - float(normalized[normalized_field])) > 0.001:
                        errors.append(f"Visual Planning v2 timing mismatch for {scene_id}.{normalized_field}")
                except (TypeError, ValueError):
                    errors.append(f"Invalid normalized timing for {scene_id}.{normalized_field}")

        asset_links_path = root / "planning" / "asset_scene_links.csv"
        asset_scene_links = (
            _read_csv(asset_links_path, {"asset_id", "scene_id"}, "asset_scene_links.csv")
            if asset_links_path.is_file() else []
        )
        relation_errors = validate_asset_references(adapted.rows, assets, asset_scene_links)
        errors.extend(relation_errors)
        if adapted.preserved_uninterpreted_fields:
            warnings.append(
                "Visual Planning v2 advanced fields preserved: "
                + ", ".join(adapted.preserved_uninterpreted_fields)
            )
    except Exception as exc:
        errors.append(f"Could not validate Visual Planning v2 source: {exc}")
    return errors, warnings




def _validate_visual_handoff_index(
    root: Path,
    manifest: dict[str, Any],
    scenes: list[dict[str, str]],
    synthetic_test_fixture: bool,
    allow_synthetic_test_fixture: bool,
    errors: list[str],
    warnings: list[str],
) -> tuple[str, bool]:
    index_value = manifest.get("visual_handoff_index_path")
    specs_value = manifest.get("visual_specs_dir")
    packaged_specs_root = root / "vox_source" / "plans" / "visual_specs"
    has_packaged_specs = (
        packaged_specs_root.is_dir()
        and not packaged_specs_root.is_symlink()
        and any(item.is_file() for item in packaged_specs_root.rglob("*"))
    )
    structured_opt_in = (
        manifest.get("structured_visual_execution") is True
        or bool(index_value)
        or bool(specs_value)
        or bool(manifest.get("visual_spec_mapping_path"))
        or has_packaged_specs
        or (root / "vox_source" / "phase_b_planning" / "scene_visual_specs.json").is_file()
    )
    if not index_value:
        if synthetic_test_fixture and allow_synthetic_test_fixture:
            warnings.append("Visual Handoff Index missing; synthetic test package is not visual-handoff ready")
            return "MISSING", False
        if structured_opt_in:
            errors.append(
                "Structured visual execution was requested, but the Visual Handoff Index is missing"
            )
        else:
            warnings.append(
                "Visual Handoff Index is optional for legacy Vox B-C v1.1.0 deliveries that do not opt into structured visual execution"
            )
        return "MISSING", False
    if not specs_value:
        errors.append("visual_specs_dir is required when visual_handoff_index_path is provided")
        return "INVALID", False

    try:
        index_path = _resolve_inside(root, str(index_value))
        specs_root = _resolve_inside(root, str(specs_value))
    except Exception as exc:
        errors.append(f"Visual Handoff path is invalid: {exc}")
        return "INVALID", False
    if not index_path.is_file():
        errors.append(f"Visual Handoff Index is missing: {index_value}")
        return "MISSING", False
    try:
        index = json.loads(index_path.read_text(encoding="utf-8-sig"))
    except Exception as exc:
        errors.append(f"Visual Handoff Index is invalid JSON: {exc}")
        return "INVALID", False
    if not isinstance(index, dict):
        errors.append("Visual Handoff Index must be a JSON object")
        return "INVALID", False
    if index.get("schema_version") != "1.0.0":
        errors.append("Visual Handoff Index schema_version must be 1.0.0")
    if str(index.get("episode_id", "")) != str(manifest.get("episode_id", "")):
        errors.append("Visual Handoff Index episode_id does not match delivery manifest")
    if str(index.get("visual_model_id", "")) != str(manifest.get("visual_model_id", "")):
        errors.append("Visual Handoff Index visual_model_id does not match delivery manifest")

    index_scenes = index.get("scenes")
    if not isinstance(index_scenes, list):
        errors.append("Visual Handoff Index scenes must be a list")
        return "INVALID", False
    if not specs_root.is_dir():
        any_spec_paths = any(
            isinstance(item, dict) and bool(item.get("visual_spec_path"))
            for item in index_scenes
        )
        if any_spec_paths or not (synthetic_test_fixture and allow_synthetic_test_fixture):
            errors.append(f"Visual specs directory is missing: {specs_value}")
            return "MISSING", False
        warnings.append("Visual specs directory is absent; synthetic fixture has no scene spec files")

    scene_rows = {row.get("scene_id", "").strip(): row for row in scenes}
    index_rows: dict[str, dict[str, Any]] = {}
    for item in index_scenes:
        if not isinstance(item, dict):
            errors.append("Visual Handoff Index scene entries must be objects")
            continue
        scene_id = str(item.get("scene_id", "")).strip()
        if not scene_id or scene_id in index_rows:
            errors.append(f"Visual Handoff Index has missing or duplicate scene_id: {scene_id}")
            continue
        index_rows[scene_id] = item
    if set(index_rows) != set(scene_rows):
        errors.append("Visual Handoff Index scene coverage does not match planning/scene_plan.csv")

    for scene_id, item in index_rows.items():
        row = scene_rows.get(scene_id, {})
        status = str(item.get("spec_status", "INVALID")).upper()
        if status not in {"COMPLETE", "PARTIAL", "MISSING", "INVALID"}:
            errors.append(f"Visual Handoff Index has unknown spec_status for {scene_id}: {status}")
            continue
        relative_value = item.get("visual_spec_path")
        row_relative = str(row.get("visual_spec_path", "")).strip()
        if status == "COMPLETE" and not relative_value:
            errors.append(f"Scene {scene_id} is marked COMPLETE but has no visual_spec_path")
        if status == "MISSING" and relative_value:
            errors.append(f"Scene {scene_id} is marked MISSING but has a visual_spec_path")
        if relative_value:
            if row_relative != str(relative_value):
                errors.append(f"Scene {scene_id} visual_spec_path differs between index and scene_plan.csv")
            try:
                spec_path = _resolve_inside(specs_root, str(relative_value))
            except Exception as exc:
                errors.append(f"Scene {scene_id} visual spec path is invalid: {exc}")
                continue
            if not spec_path.is_file():
                errors.append(f"Scene {scene_id} visual spec file is missing: {relative_value}")
            else:
                expected_hash = str(item.get("visual_spec_sha256") or "").strip()
                if not expected_hash or not _SHA256.fullmatch(expected_hash):
                    errors.append(f"Scene {scene_id} visual spec SHA-256 is missing or invalid")
                elif sha256_file(spec_path).lower() != expected_hash.lower():
                    errors.append(f"Scene {scene_id} visual spec SHA-256 mismatch")
        elif row_relative:
            errors.append(f"Scene {scene_id} has visual_spec_path in scene_plan.csv but not in index")

        if status == "INVALID":
            errors.append(f"Scene {scene_id} has an invalid visual specification")
        elif status != "COMPLETE":
            if synthetic_test_fixture and allow_synthetic_test_fixture:
                warnings.append(f"Scene {scene_id} visual specification is {status}; synthetic test only")
            else:
                errors.append(f"Scene {scene_id} visual specification is {status}; production intake requires COMPLETE")

    summary = index.get("summary")
    if not isinstance(summary, dict):
        errors.append("Visual Handoff Index summary must be an object")
        return "INVALID", False
    overall_status = str(summary.get("status", "INVALID")).upper()
    if overall_status not in {"COMPLETE", "PARTIAL", "MISSING", "INVALID"}:
        errors.append(f"Visual Handoff Index has unknown summary status: {overall_status}")
    statuses = [str(item.get("spec_status", "INVALID")).upper() for item in index_rows.values()]
    computed_status = (
        "INVALID" if "INVALID" in statuses else
        "MISSING" if "MISSING" in statuses else
        "PARTIAL" if "PARTIAL" in statuses else
        "COMPLETE"
    )
    if overall_status != computed_status:
        errors.append("Visual Handoff Index summary status does not match scene records")
    computed_ready = (
        len(index_rows) == len(scene_rows)
        and bool(scene_rows)
        and all(item.get("spec_status") == "COMPLETE" for item in index_rows.values())
    )
    if bool(summary.get("visual_handoff_ready")) != computed_ready:
        errors.append("Visual Handoff Index summary visual_handoff_ready does not match scene records")
    if manifest.get("visual_handoff_status") and str(manifest["visual_handoff_status"]).upper() != overall_status:
        errors.append("delivery_manifest visual_handoff_status differs from Visual Handoff Index")
    if manifest.get("visual_handoff_ready") is not None and bool(manifest["visual_handoff_ready"]) != computed_ready:
        errors.append("delivery_manifest visual_handoff_ready differs from Visual Handoff Index")
    return overall_status, computed_ready


def validate_delivery(
    delivery_root: str | Path,
    archive_sha256: str | None = None,
    ffprobe: str | None = None,
    require_audio_hash: bool = False,
    probe_audio: bool = True,
    allow_synthetic_test_fixture: bool = False,
) -> VoxDelivery:
    root = Path(delivery_root).resolve()
    errors: list[str] = []
    warnings: list[str] = []

    manifest_path = root / "delivery_manifest.json"
    if not manifest_path.is_file():
        raise VoxDeliveryError(["delivery_manifest.json is missing"])
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    except Exception as exc:
        raise VoxDeliveryError([f"delivery_manifest.json is invalid: {exc}"]) from exc

    audit_path = root / "handoff_audit.json"
    audit: dict[str, Any] = {}
    if audit_path.is_file():
        try:
            audit = json.loads(audit_path.read_text(encoding="utf-8-sig"))
        except Exception as exc:
            raise VoxDeliveryError([f"handoff_audit.json is invalid: {exc}"]) from exc
    synthetic_test_fixture = audit.get("classification") == _SYNTHETIC_TEST_CLASSIFICATION
    if manifest.get("test_fixture") is True and not synthetic_test_fixture:
        errors.append("test_fixture manifest flag requires the synthetic handoff audit classification")
    if synthetic_test_fixture and not allow_synthetic_test_fixture:
        errors.append("Synthetic test delivery is blocked by default; pass allow_synthetic_test_fixture=True only in test code. Synthetic packages are never production-eligible.")
    if allow_synthetic_test_fixture and not synthetic_test_fixture:
        errors.append("allow_synthetic_test_fixture=True is valid only for a classified synthetic test package")
    if synthetic_test_fixture and allow_synthetic_test_fixture:
        warnings.append("Synthetic test fixture accepted under explicit test-only override; rights are not cleared and the package is not production-eligible")

    missing = sorted(_REQUIRED_MANIFEST - set(manifest))
    if missing:
        raise VoxDeliveryError([f"Manifest missing fields: {', '.join(missing)}"])
    if str(manifest["delivery_status"]).lower() != "approved":
        errors.append("delivery_status must be approved")
    if manifest["visual_model_id"] not in VISUAL_MODELS:
        errors.append("visual_model_id is not in the current five-model catalog")
    modules = manifest.get("visual_module_ids", [])
    if "FLAT_VECTOR_2D" in modules and manifest["visual_model_id"] != "MIXED_MEDIA_MOTION_GRAPHICS":
        errors.append("FLAT_VECTOR_2D is only valid inside MIXED_MEDIA_MOTION_GRAPHICS")
    if manifest.get("timestamp_basis") != "CHAPTER_LOCAL_SECONDS":
        errors.append("timestamp_basis must be CHAPTER_LOCAL_SECONDS")

    chapters_raw = manifest.get("chapters")
    if not isinstance(chapters_raw, list) or not chapters_raw:
        errors.append("chapters must be a non-empty list")
        chapters_raw = []
    chapters: dict[str, dict[str, Any]] = {}
    measured_offsets: dict[str, float] = {}
    running_offset = 0.0
    for chapter in chapters_raw:
        chapter_id = str(chapter.get("chapter_id", ""))
        if not chapter_id or chapter_id in chapters:
            errors.append(f"Missing or duplicate chapter_id: {chapter_id}")
            continue
        try:
            audio_path = _resolve_inside(root, chapter["audio_path"])
        except Exception as exc:
            errors.append(str(exc))
            continue
        if not audio_path.is_file():
            errors.append(f"Chapter audio is missing: {chapter.get('audio_path')}")
            continue
        declared_duration = _number(chapter.get("duration_seconds"), f"{chapter_id}.duration_seconds")
        measured_duration = _probe_duration(audio_path, ffprobe) if probe_audio else None
        duration = measured_duration if measured_duration is not None else declared_duration
        if measured_duration is None:
            warnings.append(f"Audio duration not independently measured for {chapter_id}; using manifest value")
        elif abs(measured_duration - declared_duration) > 0.15:
            errors.append(f"Declared/measured audio duration mismatch for {chapter_id}")
        audio_hash = chapter.get("audio_sha256")
        actual_hash = sha256_file(audio_path)
        if not audio_hash:
            if require_audio_hash:
                errors.append(f"audio_sha256 is required for chapter {chapter_id}")
            else:
                warnings.append(f"audio_sha256 absent for chapter {chapter_id}")
        elif not _SHA256.fullmatch(str(audio_hash)) or actual_hash.lower() != str(audio_hash).lower():
            errors.append(f"Audio SHA-256 mismatch for chapter {chapter_id}")
        declared_offset = chapter.get("episode_offset_seconds")
        if declared_offset is not None:
            offset = _number(declared_offset, f"{chapter_id}.episode_offset_seconds")
            if measured_duration is not None and abs(offset - running_offset) > 0.15:
                errors.append(f"Chapter offset mismatch for {chapter_id}")
        chapters[chapter_id] = {
            "audio_path": audio_path, "duration_seconds": duration,
            "audio_sha256": actual_hash, "episode_offset_seconds": running_offset,
        }
        measured_offsets[chapter_id] = running_offset
        running_offset += duration

    if synthetic_test_fixture and allow_synthetic_test_fixture:
        warnings.append("Synthetic test delivery bypasses WhisperX package homologation and is never production eligible")
    else:
        expected_hashes = {chapter_id: row["audio_sha256"] for chapter_id, row in chapters.items()}
        wx_gate = validate_whisperx_reference(
            manifest.get("whisperx_alignment"), root,
            episode_id=str(manifest.get("episode_id", "")),
            expected_audio_hashes=expected_hashes,
        )
        if not wx_gate.accepted:
            errors.extend(f"WhisperX gate: {message}" for message in wx_gate.errors)

    def csv_path(key: str) -> Path:
        try:
            value = _resolve_inside(root, str(manifest[key]))
        except Exception as exc:
            raise VoxDeliveryError([str(exc)]) from exc
        if not value.is_file():
            raise VoxDeliveryError([f"Manifest CSV is missing: {manifest[key]}"])
        return value

    try:
        scenes = _read_csv(csv_path("scene_plan_path"), _SCENE_COLUMNS, "scene_plan.csv")
        assets = _read_csv(csv_path("asset_manifest_path"), _ASSET_COLUMNS, "asset_manifest.csv")
        transcript = _read_csv(csv_path("transcript_path"), _TRANSCRIPT_COLUMNS, "transcript_timestamps.csv")
    except VoxDeliveryError:
        raise
    except Exception as exc:
        raise VoxDeliveryError([str(exc)]) from exc

    v2_errors, v2_warnings = _validate_visual_planning_v2_source(
        root, manifest, chapters, scenes, assets
    )
    errors.extend(v2_errors)
    warnings.extend(v2_warnings)

    visual_handoff_status, visual_handoff_ready = _validate_visual_handoff_index(
        root, manifest, scenes, synthetic_test_fixture, allow_synthetic_test_fixture,
        errors, warnings,
    )

    scene_ids: set[str] = set()
    sequences: set[int] = set()
    for row in scenes:
        scene_id = row["scene_id"].strip()
        if not scene_id or scene_id in scene_ids:
            errors.append(f"Missing or duplicate scene_id: {scene_id}")
        scene_ids.add(scene_id)
        chapter_id = row["chapter_id"].strip()
        if chapter_id not in chapters:
            errors.append(f"Scene {scene_id} references unknown chapter {chapter_id}")
            continue
        try:
            sequence = int(row["sequence"])
            start = _number(row["start_time"], f"{scene_id}.start_time")
            end = _number(row["end_time"], f"{scene_id}.end_time")
            if sequence in sequences:
                errors.append(f"Duplicate scene sequence: {sequence}")
            sequences.add(sequence)
            if end <= start or end > chapters[chapter_id]["duration_seconds"] + 0.001:
                errors.append(f"Invalid scene time range: {scene_id}")
        except (ValueError, VoxDeliveryError) as exc:
            errors.append(str(exc))
        if row["visual_model_id"].strip() != manifest["visual_model_id"]:
            errors.append(f"Scene {scene_id} visual model differs from episode model")
        if row["approval_status"].strip().lower() != "approved":
            errors.append(f"Scene {scene_id} is not approved")
        if not row["narration_text_exact"].strip():
            errors.append(f"Scene {scene_id} has no exact narration text")

    asset_ids: set[str] = set()
    for row in assets:
        asset_id = row["asset_id"].strip()
        if not asset_id or asset_id in asset_ids:
            errors.append(f"Missing or duplicate asset_id: {asset_id}")
        asset_ids.add(asset_id)
        if row["scene_id"].strip() not in scene_ids:
            errors.append(f"Asset {asset_id} references unknown scene {row['scene_id']}")
        if row["approval_status"].strip().lower() != "approved":
            errors.append(f"Asset {asset_id} is not approved")
        try:
            asset_path = _resolve_inside(root, row["relative_path"])
            if not asset_path.is_file():
                errors.append(f"Asset file is missing: {row['relative_path']}")
            if not _SHA256.fullmatch(row["sha256"].strip()):
                errors.append(f"Asset {asset_id} has invalid SHA-256")
            elif asset_path.is_file() and sha256_file(asset_path).lower() != row["sha256"].strip().lower():
                errors.append(f"Asset SHA-256 mismatch: {asset_id}")
        except Exception as exc:
            errors.append(str(exc))
        license_status = row.get("license_status", "").strip().upper()
        if _is_unresolved_policy_status(license_status):
            if synthetic_test_fixture and allow_synthetic_test_fixture and license_status == "TEST_ONLY":
                warnings.append(f"Asset {asset_id} has TEST_ONLY rights status; accepted only for synthetic tests")
            else:
                errors.append("Asset " + asset_id + " has unresolved license_status: " + row.get("license_status", ""))

    segment_ids: set[tuple[str, str]] = set()
    for row in transcript:
        chapter_id = row["chapter_id"].strip()
        segment_id = row["segment_id"].strip()
        if chapter_id not in chapters:
            errors.append(f"Transcript segment {segment_id} references unknown chapter {chapter_id}")
            continue
        key = (chapter_id, segment_id)
        if not segment_id or key in segment_ids:
            errors.append(f"Missing or duplicate transcript segment: {key}")
        segment_ids.add(key)
        try:
            start = _number(row["start_time"], f"{segment_id}.start_time")
            end = _number(row["end_time"], f"{segment_id}.end_time")
            if end <= start or end > chapters[chapter_id]["duration_seconds"] + 0.001:
                errors.append(f"Invalid transcript time range: {segment_id}")
        except VoxDeliveryError as exc:
            errors.extend(exc.errors)
        if not row["text_exact"].strip():
            errors.append(f"Transcript segment {segment_id} has empty text_exact")

    planning = root / "planning"
    approval_log_path = planning / "approval_log.csv"
    source_register_path = planning / "source_register.csv"
    approval_log: list[dict[str, str]] = []
    source_register: list[dict[str, str]] = []
    if approval_log_path.is_file():
        approval_log = _read_csv(
            approval_log_path,
            {"approval_id", "episode_id", "scene_id", "asset_id", "stage", "version", "status", "reviewer", "approved_at_utc"},
            "approval_log.csv",
        )
    else:
        legacy_approval = root / "vox_source" / "approvals" / "image_approvals.csv"
        if legacy_approval.is_file():
            approval_log = _read_csv(legacy_approval, set(), "legacy image_approvals.csv")
            warnings.append("Using preserved legacy image_approvals.csv instead of planning/approval_log.csv")
        else:
            errors.append("Approval log missing: provide planning/approval_log.csv or preserved vox_source/approvals/image_approvals.csv")

    if source_register_path.is_file():
        source_register = _read_csv(
            source_register_path,
            {"source_id", "source_type", "source_reference", "license_status", "verification_status"},
            "source_register.csv",
        )
        for source in source_register:
            source_id = source.get("source_id", "").strip() or "UNKNOWN_SOURCE"
            for field_name in ("license_status", "verification_status"):
                value = source.get(field_name, "").strip().upper()
                if _is_unresolved_policy_status(value):
                    if synthetic_test_fixture and allow_synthetic_test_fixture and value == "TEST_ONLY":
                        warnings.append(f"Source {source_id} has {field_name}=TEST_ONLY; accepted only for synthetic tests")
                    else:
                        errors.append("Source " + source_id + " has unresolved " + field_name + ": " + source.get(field_name, ""))
    else:
        legacy_sources = root / "vox_source" / "research" / "source_register.csv"
        if legacy_sources.is_file():
            source_register = _read_csv(legacy_sources, set(), "legacy source_register.csv")
            warnings.append("Using preserved legacy source register")
        else:
            errors.append("Source register missing; provenance and rights audit cannot be completed")

    if not approval_log:
        errors.append("Approval log contains no approval records")
    if approval_log and approval_log[0].get("asset_id") is not None:
        approved_in_log = {
            row.get("asset_id", "").strip()
            for row in approval_log
            if row.get("status", "").strip().lower() == "approved"
            and row.get("reviewer", "").strip()
            and row.get("approved_at_utc", "").strip()
        }
        for asset in assets:
            if asset["asset_id"].strip() not in approved_in_log:
                errors.append(f"Asset {asset['asset_id']} lacks a matching reviewer approval record")

    warnings.append("WhisperX alignment was checked against delivered audio hashes; editorial acceptance remains a human FASE A decision.")
    if errors:
        raise VoxDeliveryError(errors, warnings)

    preserved_files = sorted(
        str(path.relative_to(root)).replace("\\", "/")
        for path in root.rglob("*") if path.is_file()
    )
    report = VoxImportReport(
        episode_id=str(manifest["episode_id"]),
        project_id=str(manifest["project_id"]),
        visual_model_id=str(manifest["visual_model_id"]),
        chapter_count=len(chapters),
        scene_count=len(scenes),
        asset_count=len(assets),
        transcript_segment_count=len(transcript),
        archive_sha256=archive_sha256,
        warnings=warnings,
        preserved_files=preserved_files,
        synthetic_test_fixture=synthetic_test_fixture,
        rights_clearance_gate_passed=not synthetic_test_fixture,
        visual_handoff_status=visual_handoff_status,
        visual_handoff_ready=visual_handoff_ready,
    )
    return VoxDelivery(
        root=root,
        manifest=manifest,
        scenes=scenes,
        assets=assets,
        transcript_segments=transcript,
        approval_log=approval_log,
        source_register=source_register,
        report=report,
    )
