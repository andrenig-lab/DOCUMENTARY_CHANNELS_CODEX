#!/usr/bin/env python3
"""Transcribe received chapter audio and align WhisperX words to that audio."""
from __future__ import annotations

import argparse
import difflib
import hashlib
import importlib.metadata
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "CORE"))

from documentary_core.whisperx_gate import sha256_file, validate_whisperx_package

TOKEN = re.compile(r"[\w]+(?:['’][\w]+)?", re.UNICODE)
SUPPORTED_AUDIO_SUFFIXES = {".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg", ".opus", ".wma"}


def _tokens(text: str) -> list[str]:
    return [token.casefold() for token in TOKEN.findall(text)]


def _atomic_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def _episode_file(root: Path, relative: str, label: str) -> Path:
    if not isinstance(relative, str) or not relative.strip():
        raise ValueError(f"{label}: relative path is required")
    path = (root / relative).resolve()
    try:
        path.relative_to(root.resolve())
    except ValueError as exc:
        raise ValueError(f"{label}: path escapes episode root: {relative}") from exc
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"{label}: file is missing or empty: {relative}")
    return path


def _probe_audio(path: Path) -> dict[str, Any]:
    executable = shutil.which("ffprobe")
    if not executable:
        raise RuntimeError("ffprobe is required to validate source audio duration and stream metadata")
    result = subprocess.run(
        [executable, "-v", "error", "-show_entries", "format=duration:stream=codec_type,sample_rate,channels", "-of", "json", str(path)],
        capture_output=True, text=True, check=False, timeout=60,
    )
    if result.returncode:
        raise RuntimeError(f"ffprobe rejected audio {path.name}: {result.stderr.strip()}")
    data = json.loads(result.stdout)
    streams = [stream for stream in data.get("streams", []) if stream.get("codec_type") == "audio"]
    if len(streams) != 1:
        raise RuntimeError(f"Expected exactly one audio stream in {path.name}; found {len(streams)}")
    duration = float(data.get("format", {}).get("duration", 0))
    sample_rate = int(streams[0].get("sample_rate", 0))
    channels = int(streams[0].get("channels", 0))
    if duration <= 0 or sample_rate <= 0 or channels <= 0:
        raise RuntimeError(f"ffprobe returned incomplete audio metadata for {path.name}")
    return {"duration_seconds": duration, "sample_rate": sample_rate, "channels": channels}


def _compare(approved: str, recognized: str) -> dict[str, Any]:
    expected, observed = _tokens(approved), _tokens(recognized)
    matcher = difflib.SequenceMatcher(a=expected, b=observed, autojunk=False)
    operations = []
    for tag, a0, a1, b0, b1 in matcher.get_opcodes():
        if tag != "equal":
            operations.append({"operation": tag.upper(), "approved_tokens": expected[a0:a1], "recognized_tokens": observed[b0:b1],
                               "approved_token_range": [a0, a1], "recognized_token_range": [b0, b1]})
    if not operations:
        status = "MATCHED" if approved.strip() == recognized.strip() else "PUNCTUATION_ONLY"
    else:
        status = "REVIEW_REQUIRED"
    return {"status": status, "approved_text": approved, "recognized_text": recognized,
            "approved_word_count": len(expected), "recognized_word_count": len(observed),
            "operations": operations}


def _find_subsequence(haystack: list[str], needle: list[str], start: int) -> int | None:
    if not needle:
        return start
    for index in range(start, len(haystack) - len(needle) + 1):
        if haystack[index:index + len(needle)] == needle:
            return index + len(needle)
    return None


def _write_run(episode_root: Path, input_manifest: Path, output_dir: Path, asr_model: str,
               device: str, compute_type: str, batch_size: int, models_dir: Path) -> dict[str, Any]:
    try:
        input_path = input_manifest if input_manifest.is_absolute() else episode_root / input_manifest
        input_path = input_path.resolve()
        input_path.relative_to(episode_root.resolve())
        spec = json.loads(input_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        raise ValueError(f"Cannot read audio alignment input manifest: {exc}") from exc
    if spec.get("schema_version") != "1.0.0" or not spec.get("episode_id"):
        raise ValueError("Audio alignment input manifest must use schema_version 1.0.0 and include episode_id")
    if spec.get("status") != "APPROVED_AUDIO_RECEIVED":
        raise ValueError("Audio manifest must explicitly record APPROVED_AUDIO_RECEIVED before WhisperX runs")
    script = spec.get("approved_script")
    if not isinstance(script, dict) or not script.get("version"):
        raise ValueError("Approved script version/path/hash are required")
    script_path = _episode_file(episode_root, script.get("path"), "Approved script")
    script_hash = sha256_file(script_path)
    if script.get("sha256", "").casefold() != script_hash.casefold():
        raise ValueError("Approved script SHA-256 differs from the audio manifest")
    full_script_tokens = _tokens(script_path.read_text(encoding="utf-8"))
    chapters = spec.get("chapters")
    if not isinstance(chapters, list) or not chapters:
        raise ValueError("Audio manifest has no required chapter audio files")
    chapter_ids = [item.get("chapter_id") for item in chapters if isinstance(item, dict)]
    if len(chapter_ids) != len(chapters) or len(set(chapter_ids)) != len(chapter_ids):
        raise ValueError("Audio manifest chapter entries are malformed or duplicated")
    preflight = []
    script_cursor = 0
    for chapter in chapters:
        chapter_id = str(chapter["chapter_id"])
        if chapter.get("status") != "APPROVED":
            raise ValueError(f"Audio chapter {chapter_id} is not marked APPROVED in the manifest")
        audio_path = _episode_file(episode_root, chapter.get("audio_path"), f"Audio {chapter_id}")
        if audio_path.suffix.casefold() not in SUPPORTED_AUDIO_SUFFIXES:
            raise ValueError(f"Audio format {audio_path.suffix or '(no extension)'} is not supported for {chapter_id}")
        audio_hash = sha256_file(audio_path)
        if not chapter.get("audio_sha256") or chapter["audio_sha256"].casefold() != audio_hash.casefold():
            raise ValueError(f"Audio SHA-256 must match the approved input manifest for {chapter_id}")
        approved_text_path = _episode_file(episode_root, chapter.get("approved_text_path"), f"Approved chapter text {chapter_id}")
        approved_text = approved_text_path.read_text(encoding="utf-8")
        if not _tokens(approved_text):
            raise ValueError(f"Approved chapter text is empty: {chapter_id}")
        text_hash = sha256_file(approved_text_path)
        if not chapter.get("approved_text_sha256") or chapter["approved_text_sha256"].casefold() != text_hash.casefold():
            raise ValueError(f"Approved chapter text SHA-256 must match the input manifest for {chapter_id}")
        next_cursor = _find_subsequence(full_script_tokens, _tokens(approved_text), script_cursor)
        if next_cursor is None:
            raise ValueError(f"Approved chapter text {chapter_id} is not present in order in the hash-pinned approved script")
        script_cursor = next_cursor
        language = str(chapter.get("language") or spec.get("language") or "")
        if len(language) < 2:
            raise ValueError(f"Language is required for audio chapter {chapter_id}")
        preflight.append({"audio_path": audio_path, "audio_hash": audio_hash,
                          "approved_text_path": approved_text_path, "approved_text": approved_text,
                          "language": language, "metadata": _probe_audio(audio_path)})
    output_path = (episode_root / output_dir).resolve() if not output_dir.is_absolute() else output_dir.resolve()
    output_path.relative_to(episode_root.resolve())
    models_dir = models_dir.resolve()
    models_dir.mkdir(parents=True, exist_ok=True)
    for key, value in (("TORCH_HOME", models_dir / "torch"), ("HF_HOME", models_dir / "huggingface"), ("NLTK_DATA", models_dir / "nltk")):
        import os
        os.environ.setdefault(key, str(value))

    import whisperx
    import torch
    if device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA was requested but torch.cuda.is_available() is false")
    model = whisperx.load_model(asr_model, device=device, compute_type=compute_type, download_root=str(models_dir))
    package_id = f"WHISPERX_{spec['episode_id']}_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
    rows = []
    aggregate_status = "MATCHED"
    alignment_status = "COMPLETED"
    for chapter, source in zip(chapters, preflight):
        chapter_id = str(chapter["chapter_id"])
        audio_id = str(chapter.get("audio_id") or f"AUDIO_{chapter_id}")
        audio_path, audio_hash = source["audio_path"], source["audio_hash"]
        approved_text_path, approved_text = source["approved_text_path"], source["approved_text"]
        audio_metadata, language = source["metadata"], source["language"]
        audio = whisperx.load_audio(str(audio_path))
        if sha256_file(audio_path).casefold() != audio_hash.casefold():
            raise RuntimeError(f"Audio changed during WhisperX execution for {chapter_id}; no valid package can be released")
        duration = len(audio) / whisperx.audio.SAMPLE_RATE
        if duration <= 0 or abs(duration - audio_metadata["duration_seconds"]) > max(0.15, audio_metadata["duration_seconds"] * 0.01):
            raise RuntimeError(f"WhisperX decode duration differs from ffprobe for {chapter_id}")
        recognized = model.transcribe(audio, batch_size=batch_size, language=language)
        transcript_segments = recognized.get("segments", [])
        if not transcript_segments:
            raise RuntimeError(f"WhisperX transcription produced no segments for {chapter_id}")
        actual_language = str(recognized.get("language") or language)
        align_model, align_metadata = whisperx.load_align_model(
            language_code=actual_language, device=device, model_dir=str(models_dir / "align")
        )
        aligned = whisperx.align(
            transcript_segments, align_model, align_metadata, audio, device,
            return_char_alignments=False,
        )
        transcript_text = " ".join(str(segment.get("text", "")).strip() for segment in transcript_segments).strip()
        comparison = _compare(approved_text, transcript_text)
        if comparison["status"] == "REVIEW_REQUIRED": aggregate_status = "REVIEW_REQUIRED"
        elif comparison["status"] == "PUNCTUATION_ONLY" and aggregate_status == "MATCHED": aggregate_status = "PUNCTUATION_ONLY"

        aligned_segments = aligned.get("segments", [])
        segment_rows = []
        for seg_index, segment in enumerate(aligned_segments, 1):
            segment_rows.append({"segment_id": f"SEG_{chapter_id}_{seg_index:04d}", "start": segment.get("start"),
                                 "end": segment.get("end"), "text": segment.get("text", "")})
        raw_words = aligned.get("word_segments", [])
        word_rows = []
        for word_index, word in enumerate(raw_words, 1):
            start, end = word.get("start"), word.get("end")
            segment_id = None
            if isinstance(start, (int, float)) and isinstance(end, (int, float)):
                mid = (float(start) + float(end)) / 2
                match_index = next((i for i, segment in enumerate(aligned_segments, 1)
                                    if isinstance(segment.get("start"), (int, float))
                                    and isinstance(segment.get("end"), (int, float))
                                    and float(segment["start"]) - 0.05 <= mid <= float(segment["end"]) + 0.05), None)
                if match_index is not None:
                    segment_id = f"SEG_{chapter_id}_{match_index:04d}"
            word_rows.append({"word_id": f"WORD_{chapter_id}_{word_index:06d}", "word": str(word.get("word", "")).strip(),
                              "start": start if isinstance(start, (int, float)) else None,
                              "end": end if isinstance(end, (int, float)) else None,
                              "segment_id": segment_id, "chapter_id": chapter_id, "audio_id": audio_id,
                              "score": word.get("score"), "alignment_status": "ALIGNED" if start is not None and end is not None else "UNALIGNED"})

        transcript_tokens = _tokens(transcript_text)
        word_token_map = []
        aligned_tokens = []
        for word_index, word in enumerate(word_rows):
            for token in _tokens(word["word"]):
                word_token_map.append(word_index)
                aligned_tokens.append(token)
        matcher = difflib.SequenceMatcher(a=transcript_tokens, b=aligned_tokens, autojunk=False)
        aligned_token_indices: set[int] = set()
        matched_token_pairs: list[tuple[int, int]] = []
        for a0, b0, size in matcher.get_matching_blocks():
            for offset in range(size):
                word_index = word_token_map[b0 + offset]
                word = word_rows[word_index]
                if word["alignment_status"] == "ALIGNED" and word.get("segment_id"):
                    aligned_token_indices.add(a0 + offset)
                    matched_token_pairs.append((a0 + offset, b0 + offset))
        unaligned_words = [{"word_index": i + 1, "word": token, "start": None, "end": None,
                            "alignment_status": "UNALIGNED"} for i, token in enumerate(transcript_tokens)
                           if i not in aligned_token_indices]
        word_count = len(transcript_tokens)
        aligned_count = len(aligned_token_indices)
        if aligned_count != word_count or len(word_rows) != word_count:
            alignment_status = "PARTIAL"
        uncertain_segments = [
            {"segment_id": f"SEG_{chapter_id}_{i:04d}", "text": segment.get("text", ""),
             "avg_logprob": segment.get("avg_logprob"), "no_speech_prob": segment.get("no_speech_prob")}
            for i, segment in enumerate(transcript_segments, 1)
            if (isinstance(segment.get("avg_logprob"), (int, float)) and segment["avg_logprob"] < -1.0)
            or (isinstance(segment.get("no_speech_prob"), (int, float)) and segment["no_speech_prob"] > 0.5)
        ]
        uncertain_words = [word["word_id"] for word in word_rows if isinstance(word.get("score"), (int, float)) and word["score"] < 0.25]

        stem = re.sub(r"[^A-Za-z0-9_-]", "_", audio_id)
        transcript_file = output_path / "transcripts" / f"{stem}.json"
        alignment_file = output_path / "alignments" / f"{stem}.json"
        comparison_file = output_path / "comparisons" / f"{stem}.json"
        transcript_payload = {"episode_id": spec["episode_id"], "audio_id": audio_id, "chapter_id": chapter_id,
                              "audio_path": chapter["audio_path"], "audio_sha256": audio_hash,
                              "language": actual_language, "recognized_text": transcript_text,
                              "segments": transcript_segments, "uncertain_segments": uncertain_segments}
        alignment_payload = {"episode_id": spec["episode_id"], "audio_id": audio_id, "chapter_id": chapter_id,
                             "audio_sha256": audio_hash, "timestamp_basis": "CHAPTER_LOCAL_SECONDS",
                             "segments": segment_rows, "words": word_rows, "unaligned_words": unaligned_words,
                             "word_count": word_count, "aligned_word_count": aligned_count,
                             "unaligned_word_count": word_count - aligned_count,
                             "uncertain_word_ids": uncertain_words}
        comparison_payload = {"episode_id": spec["episode_id"], "chapter_id": chapter_id,
                              "approved_script_version": script["version"], "audio_sha256": audio_hash,
                              **comparison}
        _atomic_json(transcript_file, transcript_payload)
        _atomic_json(alignment_file, alignment_payload)
        _atomic_json(comparison_file, comparison_payload)
        relative = lambda path: path.resolve().relative_to(episode_root.resolve()).as_posix()
        rows.append({"audio_id": audio_id, "chapter_id": chapter_id, "audio_path": relative(audio_path),
                     "audio_sha256": audio_hash, **audio_metadata, "language": actual_language,
                     "transcription_status": "COMPLETED", "alignment_status": "COMPLETED" if aligned_count == word_count and len(word_rows) == word_count else "PARTIAL",
                     "approved_text": {"path": relative(approved_text_path), "sha256": sha256_file(approved_text_path)},
                     "transcript": {"path": relative(transcript_file), "sha256": sha256_file(transcript_file)},
                     "alignment": {"path": relative(alignment_file), "sha256": sha256_file(alignment_file)},
                     "comparison": {"path": relative(comparison_file), "sha256": sha256_file(comparison_file)},
                     "word_count": word_count, "aligned_word_count": aligned_count,
                     "unaligned_word_count": word_count - aligned_count,
                     "uncertain_items": {"segments": uncertain_segments, "word_ids": uncertain_words}})

    tool_version = importlib.metadata.version("whisperx")
    package = {"schema_version": "1.0.0", "package_id": package_id, "episode_id": spec["episode_id"],
               "approved_script": {"version": script["version"], "path": script["path"], "sha256": script_hash},
               "tool": {"name": "WhisperX", "version": tool_version},
               "processing": {"asr_model": asr_model, "device": device, "compute_type": compute_type,
                              "batch_size": batch_size, "language_policy": "per-chapter from approved audio manifest"},
               "processed_at": datetime.now(timezone.utc).isoformat(),
               "transcription_status": "COMPLETED", "alignment_status": alignment_status,
               "comparison_status": aggregate_status, "approval_status": "PENDING_REVIEW", "approval": None,
               "audio_files": rows}
    package_file = output_path / "whisperx_alignment_package.json"
    if sha256_file(script_path).casefold() != script_hash.casefold():
        raise RuntimeError("Approved script changed during WhisperX execution; package is invalid")
    for row in rows:
        if sha256_file(episode_root / row["audio_path"]).casefold() != row["audio_sha256"].casefold():
            raise RuntimeError(f"Audio changed during WhisperX execution: {row['chapter_id']}")
    _atomic_json(package_file, package)
    return {"status": "PENDING_REVIEW", "package_path": package_file.as_posix(),
            "package_sha256": sha256_file(package_file), "episode_id": package["episode_id"],
            "transcription_status": package["transcription_status"], "alignment_status": alignment_status,
            "comparison_status": aggregate_status,
            "word_count": sum(row["word_count"] for row in rows),
            "aligned_word_count": sum(row["aligned_word_count"] for row in rows),
            "unaligned_word_count": sum(row["unaligned_word_count"] for row in rows)}


def release_package(package_file: Path, episode_root: Path, *, decision: str, approver_ref: str,
                    notes: str, authorized_reference: str | None = None,
                    authorized_version: str | None = None, reference_approval_ref: str | None = None,
                    uncertain_reviewed: bool = False) -> dict[str, Any]:
    package_file = package_file if package_file.is_absolute() else episode_root / package_file
    package_file = package_file.resolve()
    package = json.loads(package_file.read_text(encoding="utf-8"))
    if package.get("approval_status") != "PENDING_REVIEW":
        raise ValueError("Only a pending WhisperX package can be released or blocked")
    if not approver_ref.strip():
        raise ValueError("A human approver reference is required")
    total_uncertain = sum(len(row.get("uncertain_items", {}).get("segments", [])) +
                          len(row.get("uncertain_items", {}).get("word_ids", [])) for row in package.get("audio_files", []))
    if total_uncertain and not uncertain_reviewed:
        raise ValueError("WhisperX reported uncertain segments/words; review them before release")
    if decision == "APPROVE_MATCHED":
        if package.get("comparison_status") not in {"MATCHED", "PUNCTUATION_ONLY"}:
            raise ValueError("APPROVE_MATCHED cannot release substantive script/audio differences")
    elif decision == "ACCEPT_AUDIO_AS_IS":
        if package.get("comparison_status") != "REVIEW_REQUIRED":
            raise ValueError("ACCEPT_AUDIO_AS_IS is only for a package with substantive differences")
        if not authorized_reference or not authorized_version or not reference_approval_ref:
            raise ValueError("Accepting audio as-is requires a new FASE A-authorized text reference, version and approval reference")
        if authorized_version == package["approved_script"]["version"]:
            raise ValueError("Accepting audio as-is requires a new FASE A script version")
        ref_path = _episode_file(episode_root, authorized_reference, "Authorized narration reference")
        authorized = {"path": ref_path.relative_to(episode_root.resolve()).as_posix(),
                      "sha256": sha256_file(ref_path), "script_version": authorized_version,
                      "phase_a_approval_ref": reference_approval_ref}
        package["superseded_script"] = package["approved_script"]
        package["approved_script"] = {"version": authorized_version, "path": authorized["path"],
                                      "sha256": authorized["sha256"]}
        package["comparison_status"] = "RESOLVED"
    elif decision in {"REGENERATE_AUDIO", "RETURN_TO_PHASE_A"}:
        package["approval_status"] = "BLOCKED"
        package["approval"] = {"decision": decision, "approver_ref": approver_ref,
                               "approved_at": datetime.now(timezone.utc).isoformat(), "notes": notes}
        _atomic_json(package_file, package)
        return {"status": "BLOCKED", "package_sha256": sha256_file(package_file), "approval": package["approval"]}
    else:
        raise ValueError("Unsupported WhisperX release decision")
    approval = {"decision": decision, "approver_ref": approver_ref,
                "approved_at": datetime.now(timezone.utc).isoformat(), "notes": notes,
                "uncertain_items_reviewed": uncertain_reviewed}
    if decision == "ACCEPT_AUDIO_AS_IS":
        approval["authorized_text_reference"] = authorized
    package["approval"] = approval
    package["approval_status"] = "APPROVED_FOR_PHASE_B"
    _atomic_json(package_file, package)
    result = validate_whisperx_package(package_file, episode_root, expected_episode_id=package["episode_id"])
    if not result.accepted:
        package["approval_status"] = "BLOCKED"
        _atomic_json(package_file, package)
        raise ValueError("Package failed post-release validation: " + "; ".join(result.errors))
    return {"status": "APPROVED_FOR_PHASE_B", "package_sha256": result.package_sha256,
            "package_id": package["package_id"], "episode_id": package["episode_id"]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="Transcribe actual audio, align words and compare against approved FASE A text")
    run.add_argument("--episode-root", type=Path, required=True)
    run.add_argument("--audio-manifest", required=True)
    run.add_argument("--output-dir", default="analysis/whisperx")
    run.add_argument("--asr-model", default="large-v3")
    run.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    run.add_argument("--compute-type", default="int8")
    run.add_argument("--batch-size", type=int, default=8)
    run.add_argument("--models-dir", type=Path)
    release = commands.add_parser("release", help="Record explicit human decision and approve or block the package")
    release.add_argument("--episode-root", type=Path, required=True)
    release.add_argument("--package", required=True)
    release.add_argument("--decision", choices=("APPROVE_MATCHED", "ACCEPT_AUDIO_AS_IS", "REGENERATE_AUDIO", "RETURN_TO_PHASE_A"), required=True)
    release.add_argument("--approver-ref", required=True)
    release.add_argument("--notes", default="")
    release.add_argument("--authorized-reference")
    release.add_argument("--authorized-version")
    release.add_argument("--reference-approval-ref")
    release.add_argument("--uncertain-items-reviewed", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "run":
            episode_root = args.episode_root.resolve(strict=True)
            models_dir = args.models_dir or (episode_root / "cache" / "whisperx-models")
            report = _write_run(episode_root, Path(args.audio_manifest), Path(args.output_dir), args.asr_model,
                                args.device, args.compute_type, args.batch_size, models_dir)
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 0 if report["alignment_status"] == "COMPLETED" else 2
        report = release_package(args.package, args.episode_root.resolve(strict=True), decision=args.decision,
                                 approver_ref=args.approver_ref, notes=args.notes,
                                 authorized_reference=args.authorized_reference,
                                 authorized_version=args.authorized_version,
                                 reference_approval_ref=args.reference_approval_ref,
                                 uncertain_reviewed=args.uncertain_items_reviewed)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if report["status"] == "APPROVED_FOR_PHASE_B" else 2
    except Exception as exc:
        error = {"status": "FAILED", "error": str(exc)}
        print(json.dumps(error, ensure_ascii=False, indent=2), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
