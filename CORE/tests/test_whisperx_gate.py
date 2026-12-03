from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "CORE"))
sys.path.insert(0, str(ROOT / "scripts"))
from documentary_core.whisperx_gate import make_whisperx_reference, validate_whisperx_package
from run_whisperx_alignment import release_package


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class WhisperXGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "editorial").mkdir()
        (self.root / "audio").mkdir()
        (self.root / "analysis").mkdir()
        self.script = self.root / "editorial" / "approved.md"
        self.script.write_text("Hello world.", encoding="utf-8")
        self.approved_text = self.root / "editorial" / "chapter-1.txt"
        self.approved_text.write_text("Hello world.", encoding="utf-8")
        self.audio = self.root / "audio" / "chapter-1.wav"
        with wave.open(str(self.audio), "wb") as audio:
            audio.setnchannels(1); audio.setsampwidth(2); audio.setframerate(16000)
            audio.writeframes(b"\0\0" * 16000)
        self.package_path = self.root / "analysis" / "whisperx_alignment_package.json"
        self._write_package()

    def tearDown(self):
        self.tmp.cleanup()

    def _write_package(self, **changes):
        transcript = self.root / "analysis" / "transcript.json"
        alignment = self.root / "analysis" / "alignment.json"
        comparison = self.root / "analysis" / "comparison.json"
        transcript_data = {"audio_sha256": digest(self.audio), "chapter_id": "CH001", "recognized_text": "Hello world."}
        alignment_data = {"audio_sha256": digest(self.audio), "chapter_id": "CH001", "words": [
            {"word": "Hello", "start": 0.1, "end": 0.4, "segment_id": "SEG_001_0001"},
            {"word": "world.", "start": 0.5, "end": 0.9, "segment_id": "SEG_001_0001"}], "unaligned_words": []}
        comparison_data = {"audio_sha256": digest(self.audio), "chapter_id": "CH001", "approved_script_version": "v1.0.0", "status": "MATCHED", "operations": []}
        for path, data in ((transcript, transcript_data), (alignment, alignment_data), (comparison, comparison_data)):
            path.write_text(json.dumps(data), encoding="utf-8")
        package = {
            "schema_version": "1.0.0", "package_id": "WX_EP_TEST_001", "episode_id": "EP_TEST_001",
            "approved_script": {"version": "v1.0.0", "path": "editorial/approved.md", "sha256": digest(self.script)},
            "tool": {"name": "WhisperX", "version": "3.8.6"},
            "processing": {"asr_model": "large-v3", "device": "cpu", "compute_type": "int8", "batch_size": 8},
            "processed_at": "2026-12-03T12:00:00+00:00", "transcription_status": "COMPLETED",
            "alignment_status": "COMPLETED", "comparison_status": "MATCHED",
            "approval_status": "APPROVED_FOR_PHASE_B",
            "approval": {"decision": "APPROVE_MATCHED", "approver_ref": "approval:fa", "approved_at": "2026-12-03T12:05:00+00:00", "uncertain_items_reviewed": True},
            "audio_files": [{"audio_id": "AUDIO_001", "chapter_id": "CH001", "audio_path": "audio/chapter-1.wav",
                "audio_sha256": digest(self.audio), "duration_seconds": 1.0, "sample_rate": 16000, "channels": 1,
                "language": "en", "transcription_status": "COMPLETED", "alignment_status": "COMPLETED",
                "approved_text": {"path": "editorial/chapter-1.txt", "sha256": digest(self.approved_text)},
                "transcript": {"path": "analysis/transcript.json", "sha256": digest(transcript)},
                "alignment": {"path": "analysis/alignment.json", "sha256": digest(alignment)},
                "comparison": {"path": "analysis/comparison.json", "sha256": digest(comparison)},
                "word_count": 2, "aligned_word_count": 2, "unaligned_word_count": 0,
                "uncertain_items": {"segments": [], "word_ids": []}}]}
        package.update(changes)
        self.package_path.write_text(json.dumps(package, indent=2), encoding="utf-8")

    def test_released_word_aligned_package_passes_and_reference_is_hash_bound(self):
        result = validate_whisperx_package(self.package_path, self.root, expected_episode_id="EP_TEST_001")
        self.assertTrue(result.accepted, result.errors)
        reference = make_whisperx_reference(result, "analysis/whisperx_alignment_package.json")
        self.assertEqual(reference["audio_hashes"], {"CH001": digest(self.audio)})
        self.assertEqual(reference["script_version"], "v1.0.0")

    def test_missing_audio_blocks_gate(self):
        self.audio.unlink()
        result = validate_whisperx_package(self.package_path, self.root)
        self.assertFalse(result.accepted)
        self.assertTrue(any("audio: required file is missing" in error for error in result.errors))

    def test_audio_mutation_invalidates_old_alignment(self):
        self.audio.write_bytes(b"new approved audio")
        result = validate_whisperx_package(self.package_path, self.root)
        self.assertFalse(result.accepted)
        self.assertTrue(any("audio hash changed" in error for error in result.errors))

    def test_phrase_only_alignment_does_not_pass_word_level_gate(self):
        package = json.loads(self.package_path.read_text(encoding="utf-8"))
        package["audio_files"][0]["word_count"] = 2
        package["audio_files"][0]["aligned_word_count"] = 1
        package["audio_files"][0]["unaligned_word_count"] = 1
        alignment_path = self.root / "analysis" / "alignment.json"
        alignment_path.write_text(json.dumps({"audio_sha256": digest(self.audio), "words": [
            {"word": "Hello world.", "start": 0.1, "end": 0.9, "segment_id": "SEG_001_0001"}]}), encoding="utf-8")
        package["audio_files"][0]["alignment"]["sha256"] = digest(alignment_path)
        self.package_path.write_text(json.dumps(package), encoding="utf-8")
        result = validate_whisperx_package(self.package_path, self.root)
        self.assertFalse(result.accepted)
        self.assertTrue(any("every transcribed word" in error for error in result.errors))

    def test_missing_word_timestamp_blocks_gate(self):
        package = json.loads(self.package_path.read_text(encoding="utf-8"))
        alignment_path = self.root / "analysis" / "alignment.json"
        alignment = json.loads(alignment_path.read_text(encoding="utf-8"))
        alignment["words"][0]["start"] = None
        alignment_path.write_text(json.dumps(alignment), encoding="utf-8")
        package["audio_files"][0]["alignment"]["sha256"] = digest(alignment_path)
        self.package_path.write_text(json.dumps(package), encoding="utf-8")
        result = validate_whisperx_package(self.package_path, self.root)
        self.assertFalse(result.accepted)
        self.assertTrue(any("invalid word timestamps" in error for error in result.errors))

    def test_unresolved_editorial_difference_blocks_release(self):
        self._write_package(comparison_status="REVIEW_REQUIRED", approval={"decision": "APPROVE_MATCHED", "approver_ref": "approval:fa", "approved_at": "2026-12-03T12:05:00+00:00", "uncertain_items_reviewed": True})
        result = validate_whisperx_package(self.package_path, self.root)
        self.assertFalse(result.accepted)
        self.assertTrue(any("explicit decision or block Phase B" in error for error in result.errors))

    def test_stale_package_hash_reference_blocks(self):
        result = validate_whisperx_package(self.package_path, self.root, expected_package_sha256="0" * 64)
        self.assertFalse(result.accepted)
        self.assertTrue(any("package SHA-256" in error for error in result.errors))

    def test_word_alignment_text_must_match_recognized_transcript(self):
        alignment_path = self.root / "analysis" / "alignment.json"
        alignment = json.loads(alignment_path.read_text(encoding="utf-8"))
        alignment["words"][1]["word"] = "else"
        alignment_path.write_text(json.dumps(alignment), encoding="utf-8")
        package = json.loads(self.package_path.read_text(encoding="utf-8"))
        package["audio_files"][0]["alignment"]["sha256"] = digest(alignment_path)
        self.package_path.write_text(json.dumps(package), encoding="utf-8")
        result = validate_whisperx_package(self.package_path, self.root)
        self.assertFalse(result.accepted)
        self.assertTrue(any("does not reproduce the recognized transcript" in error for error in result.errors))

    def test_one_phrase_timestamp_cannot_cover_multiple_words(self):
        package = json.loads(self.package_path.read_text(encoding="utf-8"))
        alignment_path = self.root / "analysis" / "alignment.json"
        alignment_path.write_text(json.dumps({"audio_sha256": digest(self.audio), "chapter_id": "CH001",
            "words": [{"word": "Hello world.", "start": 0.1, "end": 0.9, "segment_id": "SEG_001_0001"}]}), encoding="utf-8")
        package["audio_files"][0].update(word_count=1, aligned_word_count=1, unaligned_word_count=0)
        package["audio_files"][0]["alignment"]["sha256"] = digest(alignment_path)
        self.package_path.write_text(json.dumps(package), encoding="utf-8")
        result = validate_whisperx_package(self.package_path, self.root)
        self.assertFalse(result.accepted)
        self.assertTrue(any("exactly one recognized word" in error for error in result.errors))

    def test_accept_audio_as_is_requires_new_fase_a_text_matching_recognition(self):
        package = json.loads(self.package_path.read_text(encoding="utf-8"))
        package["approval_status"] = "PENDING_REVIEW"
        package["comparison_status"] = "REVIEW_REQUIRED"
        comparison_path = self.root / "analysis" / "comparison.json"
        comparison = json.loads(comparison_path.read_text(encoding="utf-8"))
        comparison.update(status="REVIEW_REQUIRED", approved_script_version="v1.0.0")
        comparison_path.write_text(json.dumps(comparison), encoding="utf-8")
        package["audio_files"][0]["comparison"]["sha256"] = digest(comparison_path)
        self.package_path.write_text(json.dumps(package), encoding="utf-8")
        new_text = self.root / "editorial" / "approved_v1_1.md"
        new_text.write_text("Hello world.", encoding="utf-8")
        report = release_package(self.package_path, self.root, decision="ACCEPT_AUDIO_AS_IS",
            approver_ref="approval:FASE_A", notes="Human review recorded",
            authorized_reference="editorial/approved_v1_1.md", authorized_version="v1.1.0",
            reference_approval_ref="phase-a:approval-v1.1.0", uncertain_reviewed=True)
        self.assertEqual(report["status"], "APPROVED_FOR_PHASE_B")
        released = json.loads(self.package_path.read_text(encoding="utf-8"))
        self.assertEqual(released["approved_script"]["version"], "v1.1.0")
        self.assertEqual(released["superseded_script"]["version"], "v1.0.0")


if __name__ == "__main__":
    unittest.main()
