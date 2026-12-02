import unittest
import csv
import hashlib
import json
import tempfile
from pathlib import Path

from documentary_core.adapters.vox_bc_v1_1 import validate_delivery

from documentary_core.adapters.editorial_a_b_v1_1 import adapt_editorial_handoff_v1_1
from documentary_core.adapters.visual_planning_v2 import (
    adapt_scene_plan_v2_rows, validate_asset_references,
)


class EditorialABAdapterTests(unittest.TestCase):
    def valid_payload(self):
        return {
            "handoff_id": "A2B-001", "episode_id": "EP-001",
            "from_phase": "A", "to_phase": "B", "schema_version": "1.1.0",
            "artifact_ids": ["script-001", "audio-001"],
            "editorial_package_status": "APPROVED_FOR_PHASE_B",
            "channel_id": "GLOBAL_DOSSIERS", "language": "en-US",
            "thesis": "Documented thesis",
            "dossier": {"original_dossier": {"opaque": True}},
            "sources": [{"source_id": "SRC-1", "url": "https://example.invalid/source"}],
            "claim_ledger": [{"claim_id": "CL-1", "text": "Claim"}],
            "chronology": [{"event_id": "EV-1", "date": "2026-01-01"}],
            "chapters": [{"chapter_id": "CH-1", "title": "Chapter"}],
            "approved_script": {"text": "Approved script", "revision": 4},
            "visual_brief": {"visual_purpose": "Explain evidence"},
            "audio_locked": False,
            "custom_phase_a_field": {"must_survive": [1, 2, 3]},
        }

    def test_valid_payload_is_losslessly_preserved(self):
        payload = self.valid_payload()
        result = adapt_editorial_handoff_v1_1(payload)
        self.assertTrue(result.accepted, result.errors)
        self.assertEqual(result.source_payload, payload)
        self.assertEqual(result.source_payload["custom_phase_a_field"], {"must_survive": [1, 2, 3]})
        self.assertTrue(any("Audio is not locked" in warning for warning in result.warnings))

    def test_invalid_approval_is_rejected_without_mutating_source(self):
        payload = self.valid_payload()
        payload["editorial_package_status"] = "DRAFT"
        before = dict(payload)
        result = adapt_editorial_handoff_v1_1(payload)
        self.assertFalse(result.accepted)
        self.assertEqual(payload, before)
        self.assertTrue(any("APPROVED_FOR_PHASE_B" in error for error in result.errors))


class VisualPlanningV2AdapterTests(unittest.TestCase):
    def row(self):
        return {
            "scene_id": "SC001", "chapter_id": "CH001", "sequence": "1",
            "timestamp_basis": "CHAPTER_LOCAL_SECONDS", "start_time_local": "1.25",
            "end_time_local": "4.5", "episode_offset_seconds": "0",
            "start_time_global": "1.25", "end_time_global": "4.5",
            "narration_text_exact": "Exact approved narration.",
            "narration_segment_ids": "SEG001", "visual_function": "EVIDENCE",
            "visual_claim": "Claim supported by a source", "evidence_required": "PRIMARY_SOURCE",
            "visual_method": "DOCUMENT", "asset_ids": "AS001;AS002",
            "composition_id": "COMP001", "visual_description": "Archival document",
            "onscreen_text": "", "model_id": "ARCHIVAL_INVESTIGATION",
            "continuity_refs": "CONT001", "motion_type": "NONE",
            "motion_rationale": "Hold for reading", "camera_plan": "HOLD",
            "transition": "CUT", "image_approval_status": "APPROVED",
            "animation_prompt_status": "NOT_REQUIRED", "research_status": "VERIFIED",
            "notes": "No reconstruction",
        }

    def test_maps_fields_and_preserves_advanced_fields(self):
        result = adapt_scene_plan_v2_rows(
            [self.row()], "ARCHIVAL_INVESTIGATION", {"CH001": 8.0}
        )
        self.assertFalse(result.errors, result.errors)
        row = result.rows[0]
        self.assertEqual(row["start_time"], "1.250000")
        self.assertEqual(row["end_time"], "4.500000")
        self.assertEqual(row["visual_model_id"], "ARCHIVAL_INVESTIGATION")
        self.assertEqual(row["approval_status"], "approved")
        self.assertEqual(row["source_asset_ids"], ["AS001", "AS002"])
        self.assertEqual(row["narration_ref"], "SEG001")
        self.assertEqual(row["visual_claim"], "Claim supported by a source")
        self.assertIn("visual_claim", result.preserved_uninterpreted_fields)
        self.assertTrue(result.warnings)

    def test_rejects_scene_beyond_measured_chapter_duration(self):
        row = self.row()
        row["end_time_local"] = "9.0"
        result = adapt_scene_plan_v2_rows([row], "ARCHIVAL_INVESTIGATION", {"CH001": 8.0})
        self.assertTrue(result.errors)

    def test_rejects_model_switch_within_episode(self):
        row = self.row()
        row["model_id"] = "CARTOGRAPHIC_EDITORIAL"
        result = adapt_scene_plan_v2_rows([row], "ARCHIVAL_INVESTIGATION")
        self.assertTrue(result.errors)

    def test_rejects_non_chapter_local_timebase(self):
        row = self.row()
        row["timestamp_basis"] = "EPISODE_GLOBAL_SECONDS"
        result = adapt_scene_plan_v2_rows([row], "ARCHIVAL_INVESTIGATION")
        self.assertTrue(result.errors)

    def test_rejects_n_to_n_asset_link_without_explicit_relation_file(self):
        scenes = [
            {"scene_id": "SC001", "source_asset_ids": ["AS001"]},
            {"scene_id": "SC002", "source_asset_ids": ["AS001"]},
        ]
        errors = validate_asset_references(scenes, [{"asset_id": "AS001"}])
        self.assertTrue(any("asset_scene_links.csv" in error for error in errors))

    def test_rejects_unknown_asset_reference(self):
        scenes = [{"scene_id": "SC001", "source_asset_ids": ["MISSING"]}]
        self.assertTrue(validate_asset_references(scenes, []))

    def test_vox_delivery_cross_checks_v2_source_against_normalized_b_c_csv(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "narration").mkdir()
            (root / "planning").mkdir()
            (root / "assets").mkdir()
            (root / "vox_source" / "plans").mkdir(parents=True)

            audio = root / "narration" / "CH001.wav"
            audio.write_bytes(b"contract-test-audio")
            image = root / "assets" / "AS001.png"
            image.write_bytes(b"contract-test-image")
            audio_hash = hashlib.sha256(audio.read_bytes()).hexdigest()
            image_hash = hashlib.sha256(image.read_bytes()).hexdigest()

            manifest = {
                "schema_version": "1.1.0-candidate",
                "project_id": "GD_CONTRACT_TEST",
                "episode_id": "EP_CONTRACT_TEST",
                "visual_model_id": "ARCHIVAL_INVESTIGATION",
                "timestamp_basis": "CHAPTER_LOCAL_SECONDS",
                "chapters": [{
                    "chapter_id": "CH001", "audio_path": "narration/CH001.wav",
                    "duration_seconds": 2.0, "audio_sha256": audio_hash,
                    "episode_offset_seconds": 0.0,
                }],
                "scene_plan_path": "planning/scene_plan.csv",
                "asset_manifest_path": "planning/asset_manifest.csv",
                "transcript_path": "planning/transcript_timestamps.csv",
                "visual_planning_source_path": "vox_source/plans/scene_plan_v2.csv",
                "delivery_status": "approved",
            }
            (root / "delivery_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

            def write_csv(path, headers, rows):
                with path.open("w", encoding="utf-8", newline="") as stream:
                    writer = csv.DictWriter(stream, fieldnames=headers)
                    writer.writeheader()
                    writer.writerows(rows)

            write_csv(root / "planning" / "scene_plan.csv", [
                "scene_id", "chapter_id", "sequence", "start_time", "end_time",
                "narration_text_exact", "visual_function", "visual_model_id", "approval_status",
            ], [{
                "scene_id": "SC001", "chapter_id": "CH001", "sequence": "1",
                "start_time": "0.5", "end_time": "1.5",
                "narration_text_exact": "Exact approved narration.",
                "visual_function": "EVIDENCE", "visual_model_id": "ARCHIVAL_INVESTIGATION",
                "approval_status": "approved",
            }])
            write_csv(root / "planning" / "asset_manifest.csv", [
                "asset_id", "scene_id", "asset_type", "relative_path", "approval_status", "sha256",
                "license_status",
            ], [{
                "asset_id": "AS001", "scene_id": "SC001", "asset_type": "image",
                "relative_path": "assets/AS001.png", "approval_status": "approved",
                "sha256": image_hash, "license_status": "verified",
            }])
            write_csv(root / "planning" / "transcript_timestamps.csv", [
                "chapter_id", "segment_id", "start_time", "end_time", "text_exact",
            ], [{
                "chapter_id": "CH001", "segment_id": "SEG001",
                "start_time": "0.5", "end_time": "1.5",
                "text_exact": "Exact approved narration.",
            }])
            write_csv(root / "planning" / "approval_log.csv", [
                "approval_id", "episode_id", "scene_id", "asset_id", "stage",
                "version", "status", "reviewer", "approved_at_utc",
            ], [{
                "approval_id": "APR001", "episode_id": "EP_CONTRACT_TEST",
                "scene_id": "SC001", "asset_id": "AS001", "stage": "visual_review",
                "version": "1", "status": "approved", "reviewer": "user",
                "approved_at_utc": "2026-11-30T12:00:00Z",
            }])
            write_csv(root / "vox_source" / "plans" / "scene_plan_v2.csv", [
                "scene_id", "chapter_id", "sequence", "timestamp_basis",
                "start_time_local", "end_time_local", "narration_text_exact",
                "narration_segment_ids", "visual_function", "visual_claim",
                "evidence_required", "visual_method", "asset_ids", "composition_id",
                "visual_description", "onscreen_text", "model_id", "continuity_refs",
                "motion_type", "motion_rationale", "camera_plan", "transition",
                "image_approval_status", "animation_prompt_status", "research_status", "notes",
            ], [{
                "scene_id": "SC001", "chapter_id": "CH001", "sequence": "1",
                "timestamp_basis": "CHAPTER_LOCAL_SECONDS", "start_time_local": "0.5",
                "end_time_local": "1.5", "narration_text_exact": "Exact approved narration.",
                "narration_segment_ids": "SEG001", "visual_function": "EVIDENCE",
                "visual_claim": "Claim", "evidence_required": "PRIMARY_SOURCE",
                "visual_method": "DOCUMENT", "asset_ids": "AS001", "composition_id": "COMP001",
                "visual_description": "Archival document", "onscreen_text": "",
                "model_id": "ARCHIVAL_INVESTIGATION", "continuity_refs": "CONT001",
                "motion_type": "NONE", "motion_rationale": "Hold",
                "camera_plan": "HOLD", "transition": "CUT",
                "image_approval_status": "APPROVED", "animation_prompt_status": "NOT_REQUIRED",
                "research_status": "VERIFIED", "notes": "",
            }])

            write_csv(root / "planning" / "source_register.csv", [
                "source_id", "source_type", "source_reference", "license_status", "verification_status",
            ], [{
                "source_id": "SRC_TEST", "source_type": "synthetic_test",
                "source_reference": "SYNTHETIC_TEST_SOURCE", "license_status": "TEST_ONLY",
                "verification_status": "TEST_ONLY",
            }])
            (root / "handoff_audit.json").write_text(json.dumps({
                "classification": "SYNTHETIC_TEST_ONLY_NOT_A_REAL_EPISODE",
            }), encoding="utf-8")

            delivery = validate_delivery(
                root, probe_audio=False, allow_synthetic_test_fixture=True
            )
            self.assertEqual(delivery.report.scene_count, 1)
            self.assertTrue(any("Visual Planning v2 advanced fields preserved" in w for w in delivery.report.warnings))


    def test_rejects_asset_scene_link_mismatch(self):
        scenes = [{"scene_id": "SC001", "source_asset_ids": ["AS001"]}]
        assets = [{"asset_id": "AS001", "scene_id": "SC002"}]
        errors = validate_asset_references(scenes, assets)
        self.assertTrue(any("scene link mismatch" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
