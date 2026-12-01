from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from documentary_core.adapters.visual_handoff import (
    VisualHandoffError,
    build_visual_handoff_index,
)


class VisualHandoffIndexTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.rows = [{
            "scene_id": "SC001",
            "chapter_id": "CH001",
            "sequence": "1",
            "start_time_local": "0",
            "end_time_local": "2",
            "composition_id": "COMP001",
            "motion_type": "HOLD",
            "camera_plan": "static",
            "transition": "cut",
            "asset_ids": "AS001",
            "visual_function": "EVIDENCE",
            "visual_claim": "Synthetic test claim",
            "visual_description": "Synthetic test fixture",
        }]

    def tearDown(self) -> None:
        self.temp.cleanup()

    def _write_spec(self, spec: dict) -> None:
        self.root.mkdir(parents=True, exist_ok=True)
        (self.root / "COMP001.json").write_text(
            json.dumps(spec), encoding="utf-8"
        )

    def _complete_spec(self) -> dict:
        return {
            "scene_id": "SC001",
            "composition_id": "COMP001",
            "composition_type": "PAPER_COLLAGE",
            "layers": [
                {"id": "background", "z_index": 0},
                {"id": "evidence-card", "z_index": 1, "asset_id": "AS001"},
            ],
            "keyframes": [],
            "camera": {"family": "STATIC"},
            "motion": {"family": "HOLD"},
            "transition": {"family": "CUT"},
        }

    def _build(self, rows=None):
        return build_visual_handoff_index(
            rows or self.rows,
            self.root,
            episode_id="EP_VISUAL_TEST",
            visual_model_id="PAPER_COLLAGE_DOCUMENTARY",
            visual_module_ids=["ARCHIVAL_DOCUMENT_CARD"],
        )

    def test_static_hold_with_layers_and_explicit_camera_motion_transition_is_complete(self) -> None:
        self._write_spec(self._complete_spec())
        index = self._build()
        scene = index["scenes"][0]
        self.assertEqual(index["summary"]["status"], "COMPLETE")
        self.assertTrue(index["summary"]["visual_handoff_ready"])
        self.assertEqual(scene["spec_status"], "COMPLETE")
        self.assertEqual(scene["visual_spec_path"], "COMP001.json")
        self.assertEqual(scene["layer_count"], 2)
        self.assertEqual(scene["keyframe_count"], 0)

    def test_dynamic_scene_without_keyframes_is_partial(self) -> None:
        row = dict(self.rows[0], motion_type="PUSH_IN", camera_plan="PAN")
        self._write_spec(self._complete_spec())
        index = self._build([row])
        scene = index["scenes"][0]
        self.assertEqual(scene["spec_status"], "PARTIAL")
        self.assertIn("keyframes", scene["missing_fields"])
        self.assertFalse(index["summary"]["visual_handoff_ready"])

    def test_missing_spec_is_explicitly_reported(self) -> None:
        index = self._build()
        self.assertEqual(index["summary"]["status"], "MISSING")
        self.assertEqual(index["summary"]["missing_spec_count"], 1)
        self.assertEqual(index["scenes"][0]["spec_status"], "MISSING")

    def test_invalid_json_is_not_silently_replaced(self) -> None:
        self.root.mkdir(parents=True, exist_ok=True)
        (self.root / "COMP001.json").write_text("{not-json", encoding="utf-8")
        index = self._build()
        self.assertEqual(index["scenes"][0]["spec_status"], "INVALID")
        self.assertFalse(index["summary"]["visual_handoff_ready"])

    def test_spec_path_traversal_is_invalid(self) -> None:
        row = dict(self.rows[0], visual_spec_path="../outside.json")
        index = self._build([row])
        self.assertEqual(index["scenes"][0]["spec_status"], "INVALID")
        self.assertTrue(index["scenes"][0]["errors"])

    def test_keyframe_outside_scene_duration_is_invalid(self) -> None:
        spec = self._complete_spec()
        spec["keyframes"] = [{"time_seconds": 3.0, "property": "opacity", "value": 1}]
        row = dict(self.rows[0], motion_type="PUSH_IN", camera_plan="PAN")
        self._write_spec(spec)
        index = self._build([row])
        self.assertEqual(index["scenes"][0]["spec_status"], "INVALID")
        self.assertTrue(any("outside scene duration" in error for error in index["scenes"][0]["errors"]))

    def test_duplicate_scene_ids_are_rejected(self) -> None:
        with self.assertRaises(VisualHandoffError):
            self._build([self.rows[0], dict(self.rows[0])])

    def test_visual_spec_path_prefix_is_normalized(self) -> None:
        self._write_spec(self._complete_spec())
        row = dict(self.rows[0], visual_spec_path="planning/visual_specs/COMP001.json")
        index = self._build([row])
        self.assertEqual(index["scenes"][0]["visual_spec_path"], "COMP001.json")
        self.assertEqual(index["scenes"][0]["spec_status"], "COMPLETE")


if __name__ == "__main__":
    unittest.main()
