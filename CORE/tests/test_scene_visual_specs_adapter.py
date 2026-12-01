import copy
import unittest

from documentary_core.adapters.scene_visual_specs_v1_0 import attach_structured_visual_specs


class StructuredVisualSpecAdapterTests(unittest.TestCase):
    def setUp(self):
        self.timeline = {
            "episode_id": "EP001",
            "scenes": [{
                "scene_id": "SC001",
                "chapter_id": "CH01",
                "source_fields": {"visual_claim": "Keep this source field"},
            }],
        }
        self.source_rows = [{
            "scene_id": "SC001", "chapter_id": "CH01",
            "start_time_local": "0", "end_time_local": "4",
            "model_id": "ARCHIVAL_INVESTIGATION",
        }]
        self.sidecar = {
            "schema_version": "1.0.0",
            "episode_id": "EP001",
            "channel_id": "GLOBAL_DOSSIERS",
            "source_handoff_id": "HANDOFF001",
            "visual_model_id": "ARCHIVAL_INVESTIGATION",
            "scenes": [{
                "scene_id": "SC001", "chapter_id": "CH01",
                "start_time_local": 0, "end_time_local": 4,
                "spec_status": "APPROVED_FOR_PHASE_C",
                "spec_approval_ref": "APR001",
                "layers": [{
                    "layer_id": "LAYER01", "asset_id": "ASSET01",
                    "z_index": 0,
                    "transform": {"position": {"x": 0, "y": 0, "z": 0}},
                }],
                "camera": {"projection": "2D_ORTHOGRAPHIC", "keyframes": []},
            }],
        }
        self.expected = {
            "expected_episode_id": "EP001",
            "expected_channel_id": "GLOBAL_DOSSIERS",
            "expected_handoff_id": "HANDOFF001",
            "expected_visual_model_id": "ARCHIVAL_INVESTIGATION",
        }

    def adapt(self, timeline=None, sidecar=None, source_rows=None):
        return attach_structured_visual_specs(
            timeline or self.timeline,
            sidecar or self.sidecar,
            self.source_rows if source_rows is None else source_rows,
            **self.expected,
        )

    def test_attaches_exact_scene_record_without_rewriting_fields(self):
        before = copy.deepcopy(self.sidecar["scenes"][0])
        result = self.adapt()
        self.assertTrue(result.accepted, result.errors)
        attached = result.timeline["scenes"][0]["source_fields"]["structured_visual_spec"]
        self.assertEqual(attached, before)
        self.assertEqual(result.timeline["scenes"][0]["source_fields"]["visual_claim"], "Keep this source field")
        self.assertEqual(result.status, "STRUCTURED_SPEC_ATTACHED_NOT_EXECUTED")
        self.assertEqual(result.mapping_report[0]["operation"], "OPAQUE_COPY_NO_TRANSFORMATION")

    def test_rejects_unapproved_scene(self):
        sidecar = copy.deepcopy(self.sidecar)
        sidecar["scenes"][0]["spec_status"] = "DRAFT"
        result = self.adapt(sidecar=sidecar)
        self.assertFalse(result.accepted)
        self.assertTrue(any("not APPROVED_FOR_PHASE_C" in e for e in result.errors))

    def test_rejects_provenance_drift(self):
        sidecar = copy.deepcopy(self.sidecar)
        sidecar["channel_id"] = "FERN"
        result = self.adapt(sidecar=sidecar)
        self.assertFalse(result.accepted)
        self.assertTrue(any("channel_id does not match" in e for e in result.errors))

    def test_rejects_scene_timing_drift(self):
        sidecar = copy.deepcopy(self.sidecar)
        sidecar["scenes"][0]["end_time_local"] = 4.5
        result = self.adapt(sidecar=sidecar)
        self.assertFalse(result.accepted)
        self.assertTrue(any("end_time_local differs" in e for e in result.errors))

    def test_rejects_missing_scene(self):
        sidecar = copy.deepcopy(self.sidecar)
        sidecar["scenes"] = []
        result = self.adapt(sidecar=sidecar)
        self.assertFalse(result.accepted)

    def test_rejects_existing_payload_overwrite(self):
        timeline = copy.deepcopy(self.timeline)
        timeline["scenes"][0]["source_fields"]["structured_visual_spec"] = {"old": True}
        result = self.adapt(timeline=timeline)
        self.assertFalse(result.accepted)
        self.assertTrue(any("refusing to overwrite" in e for e in result.errors))

    def test_rejects_locked_model_mismatch(self):
        source = copy.deepcopy(self.source_rows)
        source[0]["model_id"] = "CARTOGRAPHIC_EDITORIAL"
        result = self.adapt(source_rows=source)
        self.assertFalse(result.accepted)
        self.assertTrue(any("source model_id differs" in e for e in result.errors))


if __name__ == "__main__":
    unittest.main(verbosity=2)
