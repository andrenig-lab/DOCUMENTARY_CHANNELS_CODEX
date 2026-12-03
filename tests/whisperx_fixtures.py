"""Test-only helper for realistic, hash-bound WhisperX package fixtures."""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from documentary_core.whisperx_gate import make_whisperx_reference, validate_whisperx_package


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_released_package(
    episode_root: Path,
    episode_id: str,
    audio_paths: dict[str, str],
    *,
    text_by_chapter: dict[str, str] | None = None,
    duration_by_chapter: dict[str, float] | None = None,
) -> tuple[dict[str, Any], dict[str, str]]:
    episode_root.mkdir(parents=True, exist_ok=True)
    base_text = "The archive records the final journey."
    text_by_chapter = text_by_chapter or {chapter_id: base_text for chapter_id in audio_paths}
    duration_by_chapter = duration_by_chapter or {chapter_id: 6.0 for chapter_id in audio_paths}
    script_path = episode_root / "editorial" / "approved_script.md"
    script_path.parent.mkdir(parents=True, exist_ok=True)
    script_text = "\n\n".join(text_by_chapter[chapter_id] for chapter_id in audio_paths)
    script_path.write_text(script_text, encoding="utf-8")
    rows = []
    for index, (chapter_id, audio_relative) in enumerate(audio_paths.items(), 1):
        # Keep the same Windows path spelling as episode_root: resolving may
        # canonicalize the profile directory to its 8.3 alias on some hosts.
        audio_path = episode_root / audio_relative
        if not audio_path.is_file():
            audio_path.parent.mkdir(parents=True, exist_ok=True)
            audio_path.write_bytes(b"approved-audio-fixture-" + chapter_id.encode("utf-8"))
        approved_path = episode_root / "editorial" / f"{chapter_id}.txt"
        approved_path.write_text(text_by_chapter[chapter_id], encoding="utf-8")
        words = re.findall(r"[\w]+(?:['’][\w]+)?", text_by_chapter[chapter_id], re.UNICODE)
        count = len(words)
        duration = duration_by_chapter[chapter_id]
        aligned = []
        segment_id = f"SEG_{chapter_id}_0001"
        for word_index, word in enumerate(words):
            start = min(duration - 0.02, 0.05 + word_index * min(0.3, duration / max(count + 1, 2)))
            end = min(duration - 0.01, start + max(0.01, min(0.2, duration / max(count + 1, 2))))
            aligned.append({"word_id": f"WORD_{chapter_id}_{word_index+1:06d}", "word": word,
                            "start": start, "end": end, "segment_id": segment_id,
                            "chapter_id": chapter_id, "audio_id": f"AUDIO_{chapter_id}",
                            "score": 0.9, "alignment_status": "ALIGNED"})
        audio_hash = _sha(audio_path)
        artifact_dir = episode_root / "analysis" / "whisperx" / "artifacts"
        artifact_dir.mkdir(parents=True, exist_ok=True)
        refs = {}
        payloads = {
            "transcript": {"episode_id": episode_id, "chapter_id": chapter_id, "audio_sha256": audio_hash,
                           "recognized_text": text_by_chapter[chapter_id]},
            "alignment": {"episode_id": episode_id, "chapter_id": chapter_id, "audio_sha256": audio_hash,
                           "timestamp_basis": "CHAPTER_LOCAL_SECONDS", "words": aligned, "unaligned_words": []},
            "comparison": {"episode_id": episode_id, "chapter_id": chapter_id, "audio_sha256": audio_hash,
                           "approved_script_version": "1.0.0",
                           "status": "MATCHED", "operations": []},
        }
        for kind, payload in payloads.items():
            artifact_path = artifact_dir / f"{chapter_id}.{kind}.json"
            artifact_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            refs[kind] = {"path": artifact_path.relative_to(episode_root).as_posix(), "sha256": _sha(artifact_path)}
        rows.append({"audio_id": f"AUDIO_{chapter_id}", "chapter_id": chapter_id,
                     "audio_path": audio_path.relative_to(episode_root).as_posix(), "audio_sha256": audio_hash,
                     "duration_seconds": duration, "sample_rate": 16000, "channels": 1, "language": "en",
                     "transcription_status": "COMPLETED", "alignment_status": "COMPLETED",
                     "approved_text": {"path": approved_path.relative_to(episode_root).as_posix(), "sha256": _sha(approved_path)},
                     **refs, "word_count": count, "aligned_word_count": count, "unaligned_word_count": 0,
                     "uncertain_items": {"segments": [], "word_ids": []}})
    package_path = episode_root / "analysis" / "whisperx_alignment_package.json"
    package = {"schema_version": "1.0.0", "package_id": f"WX_{episode_id}_FIXTURE", "episode_id": episode_id,
               "approved_script": {"version": "1.0.0", "path": script_path.relative_to(episode_root).as_posix(), "sha256": _sha(script_path)},
               "tool": {"name": "WhisperX", "version": "3.8.6"},
               "processing": {"asr_model": "fixture-only", "device": "cpu", "compute_type": "int8", "batch_size": 1},
               "processed_at": datetime.now(timezone.utc).isoformat(), "transcription_status": "COMPLETED",
               "alignment_status": "COMPLETED", "comparison_status": "MATCHED", "approval_status": "APPROVED_FOR_PHASE_B",
               "approval": {"decision": "APPROVE_MATCHED", "approver_ref": "approval:TEST_FIXTURE",
                            "approved_at": datetime.now(timezone.utc).isoformat(), "uncertain_items_reviewed": True},
               "audio_files": rows}
    package_path.write_text(json.dumps(package, ensure_ascii=False, indent=2), encoding="utf-8")
    result = validate_whisperx_package(package_path, episode_root, expected_episode_id=episode_id)
    if not result.accepted:
        raise AssertionError("Test WhisperX fixture is invalid: " + "; ".join(result.errors))
    reference = make_whisperx_reference(result, package_path.relative_to(episode_root).as_posix())
    return reference, {row["chapter_id"]: row["audio_sha256"] for row in rows}
