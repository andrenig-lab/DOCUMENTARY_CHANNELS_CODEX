"""Filesystem-verifiable release gate for WhisperX alignment packages."""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

_SHA256 = re.compile(r"^[a-fA-F0-9]{64}$")
_TOKEN = re.compile(r"[\w]+(?:['’][\w]+)?", re.UNICODE)


@dataclass
class WhisperXGateResult:
    accepted: bool
    errors: list[str] = field(default_factory=list)
    package: dict[str, Any] = field(default_factory=dict)
    package_sha256: str | None = None


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _inside(root: Path, relative: str, label: str, errors: list[str]) -> Path | None:
    if not isinstance(relative, str) or not relative.strip():
        errors.append(f"{label}: relative path is required")
        return None
    candidate = (root / relative).resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        errors.append(f"{label}: path escapes episode root: {relative}")
        return None
    if not candidate.is_file():
        errors.append(f"{label}: required file is missing: {relative}")
        return None
    return candidate


def validate_whisperx_package(
    package_path: str | Path,
    episode_root: str | Path,
    *,
    expected_episode_id: str | None = None,
    expected_package_sha256: str | None = None,
    expected_audio_hashes: dict[str, str] | None = None,
) -> WhisperXGateResult:
    """Validate release approval, all source/artifact hashes and word timing."""
    root = Path(episode_root).resolve()
    errors: list[str] = []
    package_file = Path(package_path)
    if not package_file.is_absolute():
        package_file = root / package_file
    package_file = package_file.resolve()
    try:
        package_file.relative_to(root)
    except ValueError:
        return WhisperXGateResult(False, ["WhisperX package path escapes episode root"])
    if not package_file.is_file():
        return WhisperXGateResult(False, [f"WhisperX package is missing: {package_file}"])
    package_hash = sha256_file(package_file)
    if expected_package_sha256 and package_hash.casefold() != expected_package_sha256.casefold():
        errors.append("WhisperX package SHA-256 differs from the handoff reference")
    try:
        package = json.loads(package_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return WhisperXGateResult(False, [f"WhisperX package cannot be read: {exc}"], package_sha256=package_hash)
    if not isinstance(package, dict):
        return WhisperXGateResult(False, ["WhisperX package must be a JSON object"], package_sha256=package_hash)

    if package.get("schema_version") != "1.0.0":
        errors.append("WhisperX package schema_version must be 1.0.0")
    episode_id = package.get("episode_id")
    if not isinstance(episode_id, str) or not episode_id:
        errors.append("WhisperX package episode_id is required")
    if expected_episode_id and episode_id != expected_episode_id:
        errors.append("WhisperX package episode_id does not match the handoff")
    if package.get("transcription_status") != "COMPLETED":
        errors.append("WhisperX transcription is not COMPLETED; run real-audio transcription")
    if package.get("alignment_status") != "COMPLETED":
        errors.append("WhisperX word alignment is not COMPLETED; run word-level alignment")
    if package.get("approval_status") != "APPROVED_FOR_PHASE_B":
        errors.append("WhisperX package is not approved for Phase B")

    script = package.get("approved_script")
    if not isinstance(script, dict):
        errors.append("Approved script version/hash reference is missing")
    else:
        if not isinstance(script.get("version"), str) or not script["version"].strip():
            errors.append("Approved script version is required")
        if not _SHA256.fullmatch(str(script.get("sha256", ""))):
            errors.append("Approved script SHA-256 is invalid")
        script_path = _inside(root, script.get("path"), "Approved script", errors)
        if script_path and sha256_file(script_path).casefold() != str(script.get("sha256", "")).casefold():
            errors.append("Approved script has changed since WhisperX comparison")

    comparison = package.get("comparison_status")
    approval = package.get("approval")
    if not isinstance(approval, dict):
        errors.append("WhisperX release approval record is required")
    else:
        if not approval.get("approver_ref") or not approval.get("approved_at"):
            errors.append("WhisperX release requires an approver and timestamp")
        decision = approval.get("decision")
        if comparison in {"MATCHED", "PUNCTUATION_ONLY"} and decision != "APPROVE_MATCHED":
            errors.append("A matching transcript requires an explicit APPROVE_MATCHED release decision")
        elif comparison == "REVIEW_REQUIRED":
            if decision != "ACCEPT_AUDIO_AS_IS":
                errors.append("Substantive script/audio differences require an explicit decision or block Phase B")
            else:
                reference = approval.get("authorized_text_reference")
                if not isinstance(reference, dict):
                    errors.append("Accepting audio as-is requires a new authorized reference text")
                else:
                    ref_path = _inside(root, reference.get("path"), "Authorized text reference", errors)
                    if not _SHA256.fullmatch(str(reference.get("sha256", ""))):
                        errors.append("Authorized text reference SHA-256 is invalid")
                    elif ref_path and sha256_file(ref_path).casefold() != reference["sha256"].casefold():
                        errors.append("Authorized text reference changed after release")
                    if reference.get("script_version") == (script or {}).get("version"):
                        errors.append("Accepting audio as-is requires a new FASE A script version")
        elif comparison not in {"MATCHED", "PUNCTUATION_ONLY", "REVIEW_REQUIRED", "RESOLVED"}:
            errors.append("Transcript comparison is missing or invalid")
        elif comparison == "RESOLVED":
            if decision != "ACCEPT_AUDIO_AS_IS":
                errors.append("Resolved transcript comparison lacks an ACCEPT_AUDIO_AS_IS decision")
            reference = approval.get("authorized_text_reference")
            if not isinstance(reference, dict):
                errors.append("Resolved comparison requires a new authorized reference text")
            else:
                ref_path = _inside(root, reference.get("path"), "Authorized text reference", errors)
                digest = reference.get("sha256")
                if not _SHA256.fullmatch(str(digest or "")):
                    errors.append("Authorized text reference SHA-256 is invalid")
                elif ref_path and sha256_file(ref_path).casefold() != digest.casefold():
                    errors.append("Authorized text reference changed after release")
                if not reference.get("phase_a_approval_ref"):
                    errors.append("Authorized text reference lacks its FASE A approval reference")
                if reference.get("script_version") != (script or {}).get("version"):
                    errors.append("Resolved authorized reference must be the current approved script version")
                if reference.get("path") != (script or {}).get("path") or reference.get("sha256") != (script or {}).get("sha256"):
                    errors.append("Resolved authorized reference must equal the current approved script artifact")
        if approval.get("uncertain_items_reviewed") is not True:
            uncertain = False
            for row in package.get("audio_files", []):
                items = row.get("uncertain_items") if isinstance(row, dict) else None
                if isinstance(items, dict) and (items.get("segments") or items.get("word_ids")):
                    uncertain = True
                    break
            if uncertain:
                errors.append("Uncertain WhisperX segments/words have not been reviewed")

    audio_rows = package.get("audio_files")
    if not isinstance(audio_rows, list) or not audio_rows:
        errors.append("WhisperX package must contain every required chapter audio")
        audio_rows = []
    seen_chapters: set[str] = set()
    actual_hashes: dict[str, str] = {}
    recognized_texts: list[str] = []
    chapter_comparison_statuses: list[str] = []
    for index, row in enumerate(audio_rows):
        prefix = f"audio_files[{index}]"
        if not isinstance(row, dict):
            errors.append(f"{prefix}: entry must be an object")
            continue
        chapter_id = row.get("chapter_id")
        audio_id = row.get("audio_id")
        if not isinstance(chapter_id, str) or not chapter_id:
            errors.append(f"{prefix}: chapter_id is required")
        elif chapter_id in seen_chapters:
            errors.append(f"{prefix}: duplicate chapter_id {chapter_id}")
        else:
            seen_chapters.add(chapter_id)
        if not isinstance(audio_id, str) or not audio_id:
            errors.append(f"{prefix}: audio_id is required")
        audio_hash = row.get("audio_sha256")
        if not _SHA256.fullmatch(str(audio_hash or "")):
            errors.append(f"{prefix}: audio SHA-256 is invalid")
        audio_path = _inside(root, row.get("audio_path"), f"{prefix} audio", errors)
        if audio_path:
            current = sha256_file(audio_path)
            if current.casefold() != str(audio_hash or "").casefold():
                errors.append(f"{prefix}: audio hash changed; rerun WhisperX for {row.get('audio_path')}")
            if chapter_id:
                actual_hashes[chapter_id] = current
        if row.get("alignment_status") != "COMPLETED":
            errors.append(f"{prefix}: word alignment is incomplete")
        duration = row.get("duration_seconds")
        if not isinstance(duration, (int, float)) or isinstance(duration, bool) or duration <= 0:
            errors.append(f"{prefix}: measured positive audio duration is required")

        artifact_data: dict[str, Any] = {}
        for artifact_field in ("approved_text", "transcript", "alignment", "comparison"):
            artifact = row.get(artifact_field)
            if not isinstance(artifact, dict):
                errors.append(f"{prefix}: {artifact_field} artifact reference is missing")
                continue
            ref_path = _inside(root, artifact.get("path"), f"{prefix} {artifact_field}", errors)
            digest = artifact.get("sha256")
            if not _SHA256.fullmatch(str(digest or "")):
                errors.append(f"{prefix}: {artifact_field} SHA-256 is invalid")
            elif ref_path and sha256_file(ref_path).casefold() != digest.casefold():
                errors.append(f"{prefix}: {artifact_field} artifact hash mismatch")
            if ref_path:
                try:
                    artifact_data[artifact_field] = json.loads(ref_path.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError) as exc:
                    if artifact_field == "approved_text":
                        artifact_data[artifact_field] = ref_path.read_text(encoding="utf-8")
                    else:
                        errors.append(f"{prefix}: {artifact_field} artifact is invalid JSON: {exc}")
        for artifact_field in ("transcript", "alignment", "comparison"):
            artifact = artifact_data.get(artifact_field)
            if isinstance(artifact, dict) and artifact.get("audio_sha256") != audio_hash:
                errors.append(f"{prefix}: {artifact_field} is not bound to the current audio hash")
            if isinstance(artifact, dict) and chapter_id and artifact.get("chapter_id") != chapter_id:
                errors.append(f"{prefix}: {artifact_field} belongs to another chapter")
            if artifact_field == "comparison" and isinstance(artifact, dict):
                expected_version = (package.get("superseded_script") or {}).get("version") if comparison == "RESOLVED" else (script or {}).get("version")
                if artifact.get("approved_script_version") != expected_version:
                    errors.append(f"{prefix}: comparison artifact is not tied to the script version it evaluated")
        transcript_payload = artifact_data.get("transcript")
        if isinstance(transcript_payload, dict):
            recognized_text = str(transcript_payload.get("recognized_text", ""))
            recognized_texts.append(recognized_text)
            approved_text = artifact_data.get("approved_text", "")
            if isinstance(approved_text, dict):
                approved_text = approved_text.get("text", "")
            if isinstance(approved_text, str) and comparison != "RESOLVED":
                approved_tokens = [token.casefold() for token in _TOKEN.findall(approved_text)]
                recognized_tokens = [token.casefold() for token in _TOKEN.findall(recognized_text)]
                if approved_tokens == recognized_tokens:
                    derived = "MATCHED" if approved_text.strip() == recognized_text.strip() else "PUNCTUATION_ONLY"
                else:
                    derived = "REVIEW_REQUIRED"
                chapter_comparison_statuses.append(derived)
                comparison_payload = artifact_data.get("comparison")
                if isinstance(comparison_payload, dict) and comparison_payload.get("status") != derived:
                    errors.append(f"{prefix}: comparison artifact status differs from its approved-text/transcript contents")
        try:
            aligned = artifact_data.get("alignment", {}).get("words", [])
            if not isinstance(aligned, list):
                raise TypeError
            word_count = row.get("word_count")
            aligned_count = row.get("aligned_word_count")
            unaligned_count = row.get("unaligned_word_count")
            if not all(isinstance(v, int) and not isinstance(v, bool) for v in (word_count, aligned_count, unaligned_count)):
                raise TypeError
            if word_count <= 0 or aligned_count != word_count or unaligned_count != 0 or len(aligned) != word_count:
                errors.append(f"{prefix}: every transcribed word must have a word-level alignment")
            transcript_text = artifact_data.get("transcript", {}).get("recognized_text", "")
            transcript_tokens = [token.casefold() for token in _TOKEN.findall(str(transcript_text))]
            aligned_tokens = [token.casefold() for word in aligned if isinstance(word, dict)
                              for token in _TOKEN.findall(str(word.get("word", "")))]
            if transcript_tokens != aligned_tokens:
                errors.append(f"{prefix}: word alignment text does not reproduce the recognized transcript")
            if len(transcript_tokens) != word_count:
                errors.append(f"{prefix}: word_count does not equal the recognized transcript token count")
            previous_start = -1.0
            for word_index, word in enumerate(aligned):
                if not isinstance(word, dict):
                    errors.append(f"{prefix}: aligned word {word_index} is malformed")
                    continue
                start, end = word.get("start"), word.get("end")
                if (not isinstance(word.get("word"), str) or not word["word"].strip()
                    or not isinstance(word.get("segment_id"), str) or not word["segment_id"]
                    or not isinstance(start, (int, float)) or isinstance(start, bool)
                    or not isinstance(end, (int, float)) or isinstance(end, bool)
                    or start < 0 or end <= start or end > float(duration) + 0.05
                    or start < previous_start):
                    errors.append(f"{prefix}: invalid word timestamps/segment reference at word {word_index}")
                    break
                if len(_TOKEN.findall(word["word"])) != 1:
                    errors.append(f"{prefix}: alignment record {word_index} must time exactly one recognized word")
                    break
                previous_start = float(start)
        except TypeError:
            errors.append(f"{prefix}: word counts or alignment word list are invalid")

    if expected_audio_hashes is not None:
        if set(expected_audio_hashes) != set(actual_hashes):
            errors.append("WhisperX audio chapter set differs from the handoff audio set")
        for chapter_id, expected in expected_audio_hashes.items():
            if actual_hashes.get(chapter_id, "").casefold() != str(expected).casefold():
                errors.append(f"WhisperX audio hash for {chapter_id} differs from the handoff")
    if comparison != "RESOLVED" and chapter_comparison_statuses:
        if "REVIEW_REQUIRED" in chapter_comparison_statuses:
            derived_comparison = "REVIEW_REQUIRED"
        elif "PUNCTUATION_ONLY" in chapter_comparison_statuses:
            derived_comparison = "PUNCTUATION_ONLY"
        else:
            derived_comparison = "MATCHED"
        if comparison != derived_comparison:
            errors.append("Package comparison_status differs from the audio-vs-approved-text comparison")
    if comparison == "RESOLVED" and isinstance(script, dict):
        current_script = _inside(root, script.get("path"), "Current approved script", errors)
        if current_script:
            script_tokens = [token.casefold() for token in _TOKEN.findall(current_script.read_text(encoding="utf-8"))]
            transcript_tokens = [token.casefold() for text in recognized_texts for token in _TOKEN.findall(text)]
            if script_tokens != transcript_tokens:
                errors.append("New FASE A-approved script does not match the recognized audio transcript")
    return WhisperXGateResult(not errors, errors, package, package_hash)


def validate_whisperx_reference(
    reference: Any,
    episode_root: str | Path,
    *,
    episode_id: str,
    expected_audio_hashes: dict[str, str] | None = None,
) -> WhisperXGateResult:
    if not isinstance(reference, dict):
        return WhisperXGateResult(False, ["A handoff must reference an approved WhisperX package"])
    if reference.get("approval_status") != "APPROVED_FOR_PHASE_B":
        return WhisperXGateResult(False, ["WhisperX reference is not APPROVED_FOR_PHASE_B"])
    result = validate_whisperx_package(
        reference.get("path", ""), episode_root,
        expected_episode_id=episode_id,
        expected_package_sha256=reference.get("sha256"),
        expected_audio_hashes=expected_audio_hashes,
    )
    if result.package.get("package_id") != reference.get("package_id"):
        result.errors.append("WhisperX package_id differs from the handoff reference")
    if result.package.get("approved_script", {}).get("version") != reference.get("script_version"):
        result.errors.append("WhisperX script version differs from the handoff reference")
    package_audio_hashes = {row.get("chapter_id"): row.get("audio_sha256")
                            for row in result.package.get("audio_files", []) if isinstance(row, dict)}
    if reference.get("audio_hashes") != package_audio_hashes:
        result.errors.append("WhisperX audio hashes differ from the handoff reference")
    result.accepted = not result.errors
    return result


def make_whisperx_reference(result: WhisperXGateResult, relative_package_path: str) -> dict[str, Any]:
    if not result.accepted or not result.package_sha256:
        raise ValueError("Cannot create a Phase B reference for a blocked WhisperX package")
    return {
        "package_id": result.package["package_id"],
        "path": relative_package_path,
        "sha256": result.package_sha256,
        "approval_status": "APPROVED_FOR_PHASE_B",
        "audio_hashes": {row["chapter_id"]: row["audio_sha256"] for row in result.package["audio_files"]},
        "script_version": result.package["approved_script"]["version"],
    }
