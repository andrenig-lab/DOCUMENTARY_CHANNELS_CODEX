import unittest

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

    def test_rejects_asset_scene_link_mismatch(self):
        scenes = [{"scene_id": "SC001", "source_asset_ids": ["AS001"]}]
        assets = [{"asset_id": "AS001", "scene_id": "SC002"}]
        errors = validate_asset_references(scenes, assets)
        self.assertTrue(any("scene link mismatch" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
