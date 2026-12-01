import sys
import unittest
from unittest.mock import patch
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from documentary_core.adapters.renderer_bridge_v0_1 import build_renderer_visual_plan, _build_renderer_visual_plan_from_validated, write_renderer_visual_plan, RendererBridgeError
from documentary_core.adapters.vox_bc_v1_1 import VoxDelivery, VoxImportReport, VoxDeliveryError


def fixture():
    scene = {
        "scene_id": "SC001", "chapter_id": "CH001", "sequence": 1,
        "timing": {"local_start_seconds": 0, "local_end_seconds": 5, "duration_seconds": 5},
        "visual_model_id": "ARCHIVAL_INVESTIGATION", "visual_module_ids": [],
        "composition": "EDITORIAL_CARD", "composition_status": "PLANNED",
        "asset_approval_status": "approved", "asset_ids": ["A1"],
        "layers": [{"layer_id": "L1", "asset_id": "A1", "type": "image",
                    "x": 0.1, "y": 0.1, "width": 0.8, "height": 0.8,
                    "z_index": 1, "fit": "contain"}],
        "text_overlays": [], "text_overlays_status": "NOT_REQUIRED",
        "spatial_mode": "2D", "coordinate_space": "NORMALIZED",
        "camera": {"family": "STATIC", "specification": {
            "projection": "2D_ORTHOGRAPHIC", "coordinate_space": "NORMALIZED",
            "frame": {"x": 0, "y": 0, "width": 1, "height": 1},
            "keyframes": [{"time_seconds": 0, "position": {"x": 0, "y": 0, "z": 0},
                           "rotation_degrees": {"x": 0, "y": 0, "z": 0}, "zoom": 1}],
        }},
        "motion": {"family": "HOLD"}, "transition": {"family": "CUT"},
        "keyframes": [
            {"target_type": "CAMERA", "target_id": "CAMERA_MAIN", "time_seconds": 0},
            {"target_type": "LAYER", "target_id": "L1", "time_seconds": 0},
        ],
        "onscreen_text": "",
    }
    composition = {"status": "COMPOSITION_PLAN_VALIDATED", "render_ready": False,
                   "project_id": "P1", "episode_id": "E1", "scenes": [scene]}
    timeline = {"status": "BUILT", "project_id": "P1", "episode_id": "E1", "timestamp_basis": "CHAPTER_LOCAL_SECONDS",
                "chapters": [{"chapter_id": "CH001", "measured_duration_seconds": 5}],
                "scenes": [{"scene_id": "SC001", "chapter_id": "CH001",
                            "local_start_seconds": 0, "local_end_seconds": 5,
                            "duration_seconds": 5, "visual_model_id": "ARCHIVAL_INVESTIGATION",
                            "approval_status": "approved"}]}
    registry = {"status": "VALIDATED", "project_id": "P1", "episode_id": "E1",
                "assets": [{"asset_id": "A1", "render_eligible": True, "hash_verified": True,
                            "approval_integrity": "CONTENT_HASH_VERIFIED", "license_status": "CLEARED",
                            "sha256": "a" * 64, "scene_ids": ["SC001"]}],
                "asset_scene_links": [{"asset_id": "A1", "scene_id": "SC001"}]}
    report = VoxImportReport(
        episode_id="E1", project_id="P1", visual_model_id="ARCHIVAL_INVESTIGATION",
        chapter_count=1, scene_count=1, asset_count=1, transcript_segment_count=1,
        synthetic_test_fixture=False, rights_clearance_gate_passed=True,
    )
    delivery = VoxDelivery(
        root=Path("."), manifest={"delivery_status": "approved", "project_id": "P1",
                                  "episode_id": "E1", "visual_model_id": "ARCHIVAL_INVESTIGATION"},
        scenes=[], assets=[{"asset_id": "A1", "sha256": "a" * 64, "license_status": "CLEARED"}],
        transcript_segments=[], approval_log=[], source_register=[], report=report,
    )
    return composition, timeline, registry, delivery


class RendererBridgeTests(unittest.TestCase):
    def test_maps_explicit_legacy_geometry_without_claiming_render_ready(self):
        result = _build_renderer_visual_plan_from_validated(*fixture())
        self.assertEqual(result.status, "RENDERER_INPUTS_PREPARED_NOT_RENDERED")
        self.assertFalse(result.render_ready)
        scene = result.renderer_visual_plan["scenes"][0]
        self.assertEqual(scene["layers"][0]["width"], 0.8)
        self.assertEqual(scene["layers"][0]["z_index"], 1)
        self.assertFalse(result.renderer_visual_plan["render_ready"])

    def test_synthetic_fixture_is_blocked_even_if_rights_flag_is_true(self):
        args = fixture()
        args[3].report.synthetic_test_fixture = True
        result = _build_renderer_visual_plan_from_validated(*args)
        self.assertIn("SYNTHETIC_FIXTURE_BLOCKED", [x["code"] for x in result.blocking_issues])

    def test_rights_gate_false_blocks(self):
        args = fixture()
        args[3].report.rights_clearance_gate_passed = False
        result = _build_renderer_visual_plan_from_validated(*args)
        self.assertIn("RIGHTS_GATE_FAILED", [x["code"] for x in result.blocking_issues])

    def test_nested_transform_and_missing_geometry_block_without_guessing(self):
        args = fixture()
        layer = args[0]["scenes"][0]["layers"][0]
        for key in ("x", "y", "width", "height"):
            layer.pop(key)
        layer["transform"] = {"position": {"x": 0.5, "y": 0.5},
                              "scale": {"x": 1, "y": 1}, "anchor": {"x": 0.5, "y": 0.5}}
        result = _build_renderer_visual_plan_from_validated(*args)
        codes = [x["code"] for x in result.blocking_issues]
        self.assertIn("LAYER_TRANSFORM_UNSUPPORTED", codes)
        self.assertIn("LAYER_GEOMETRY_AMBIGUOUS", codes)

    def test_text_overlay_array_blocks_instead_of_being_dropped(self):
        args = fixture()
        scene = args[0]["scenes"][0]
        scene["text_overlays_status"] = "SPECIFIED"
        scene["text_overlays"] = [{"overlay_id": "T1", "text_exact": "KEEP ME"}]
        result = _build_renderer_visual_plan_from_validated(*args)
        self.assertIn("TEXT_OVERLAYS_UNSUPPORTED", [x["code"] for x in result.blocking_issues])

    def test_unverified_asset_hash_blocks(self):
        args = fixture()
        args[2]["assets"][0]["hash_verified"] = False
        result = _build_renderer_visual_plan_from_validated(*args)
        self.assertIn("ASSET_HASH_NOT_VERIFIED", [x["code"] for x in result.blocking_issues])

    def test_camera_keyframes_and_non_hold_motion_block(self):
        args = fixture()
        scene = args[0]["scenes"][0]
        scene["camera"]["specification"]["keyframes"].append({"time_seconds": 5, "zoom": 1.2})
        scene["keyframes"].append({"target_type": "CAMERA", "target_id": "CAMERA_MAIN", "time_seconds": 5})
        scene["motion"]["family"] = "PARALLAX"
        result = _build_renderer_visual_plan_from_validated(*args)
        codes = [x["code"] for x in result.blocking_issues]
        self.assertIn("CAMERA_KEYFRAMES_UNSUPPORTED", codes)
        self.assertIn("MOTION_REQUIRES_APPROVED_VIDEO", codes)

    def test_incomplete_visual_coverage_against_measured_audio_blocks(self):
        args = fixture()
        args[0]["scenes"][0]["timing"]["local_end_seconds"] = 4
        args[0]["scenes"][0]["timing"]["duration_seconds"] = 4
        args[1]["scenes"][0]["local_end_seconds"] = 4
        args[1]["scenes"][0]["duration_seconds"] = 4
        result = _build_renderer_visual_plan_from_validated(*args)
        self.assertIn("SCENE_AUDIO_DURATION_MISMATCH", [x["code"] for x in result.blocking_issues])

    def test_timeline_drift_blocks(self):
        args = fixture()
        args[1]["scenes"][0]["duration_seconds"] = 4
        result = _build_renderer_visual_plan_from_validated(*args)
        self.assertIn("SCENE_TIMING_MISMATCH", [x["code"] for x in result.blocking_issues])

    def test_unknown_asset_blocks(self):
        args = fixture()
        args[0]["scenes"][0]["asset_ids"] = ["MISSING"]
        result = _build_renderer_visual_plan_from_validated(*args)
        self.assertIn("ASSET_UNKNOWN", [x["code"] for x in result.blocking_issues])

    def test_missing_fit_policy_blocks(self):
        args = fixture()
        args[0]["scenes"][0]["layers"][0].pop("fit")
        result = _build_renderer_visual_plan_from_validated(*args)
        self.assertIn("LAYER_FIT_POLICY_UNSPECIFIED", [x["code"] for x in result.blocking_issues])

    def test_alpha_mask_depth_video_and_constraints_block(self):
        args = fixture()
        layer = args[0]["scenes"][0]["layers"][0]
        layer.update({"alpha_mode": "SOURCE_ALPHA", "mask_asset_id": "MASK1",
                      "depth": 0.5, "depth_unit": "NORMALIZED",
                      "source_type": "VIDEO", "constraints": ["KEEP_IN_FRAME"]})
        result = _build_renderer_visual_plan_from_validated(*args)
        codes = [x["code"] for x in result.blocking_issues]
        self.assertIn("LAYER_ALPHA_MODE_UNSUPPORTED", codes)
        self.assertIn("LAYER_MASK_UNSUPPORTED", codes)
        self.assertIn("LAYER_DEPTH_UNSUPPORTED", codes)
        self.assertIn("VIDEO_LAYER_UNSUPPORTED", codes)
        self.assertIn("LAYER_CONSTRAINTS_UNSUPPORTED", codes)

    def test_non_2d_spatial_mode_and_world_coordinates_block(self):
        args = fixture()
        args[0]["scenes"][0]["spatial_mode"] = "3D"
        args[0]["scenes"][0]["coordinate_space"] = "WORLD_UNITS"
        result = _build_renderer_visual_plan_from_validated(*args)
        codes = [x["code"] for x in result.blocking_issues]
        self.assertIn("SPATIAL_MODE_UNSUPPORTED", codes)
        self.assertIn("COORDINATE_SPACE_UNSUPPORTED", codes)

    def test_non_static_camera_family_and_perspective_block(self):
        args = fixture()
        args[0]["scenes"][0]["camera"]["family"] = "PUSH_IN"
        args[0]["scenes"][0]["camera"]["specification"]["projection"] = "PERSPECTIVE"
        result = _build_renderer_visual_plan_from_validated(*args)
        codes = [x["code"] for x in result.blocking_issues]
        self.assertIn("CAMERA_FAMILY_UNSUPPORTED", codes)
        self.assertIn("CAMERA_PROJECTION_UNSUPPORTED", codes)

    def test_delivery_and_registry_asset_hash_mismatch_blocks(self):
        args = fixture()
        args[2]["assets"][0]["sha256"] = "b" * 64
        result = _build_renderer_visual_plan_from_validated(*args)
        self.assertIn("ASSET_SOURCE_HASH_MISMATCH", [x["code"] for x in result.blocking_issues])

    def test_delivery_project_or_episode_mismatch_blocks(self):
        args = fixture()
        args[1]["episode_id"] = "OTHER_EPISODE"
        result = _build_renderer_visual_plan_from_validated(*args)
        self.assertIn("SOURCE_EPISODE_MISMATCH", [x["code"] for x in result.blocking_issues])

    def test_public_entrypoint_runs_project_owned_delivery_validator(self):
        args = fixture()
        with patch(
            "documentary_core.adapters.renderer_bridge_v0_1.validate_delivery",
            return_value=args[3],
        ) as validator:
            result = build_renderer_visual_plan(args[0], args[1], args[2], Path("."))
        validator.assert_called_once_with(
            Path("."), archive_sha256=None, ffprobe=None,
            probe_audio=True, allow_synthetic_test_fixture=False,
        )
        self.assertEqual(result.status, "RENDERER_INPUTS_PREPARED_NOT_RENDERED")

    def test_public_entrypoint_blocks_delivery_validation_failure(self):
        args = fixture()
        error = VoxDeliveryError(["synthetic or invalid package"])
        with patch(
            "documentary_core.adapters.renderer_bridge_v0_1.validate_delivery",
            side_effect=error,
        ):
            result = build_renderer_visual_plan(args[0], args[1], args[2], Path("."))
        self.assertEqual(result.status, "BLOCKED")
        self.assertIn("VOX_DELIVERY_INVALID", [x["code"] for x in result.blocking_issues])

    def test_writer_refuses_blocked_result(self):
        args = fixture()
        args[3].report.rights_clearance_gate_passed = False
        result = _build_renderer_visual_plan_from_validated(*args)
        with self.assertRaises(RendererBridgeError):
            write_renderer_visual_plan(result, Path("blocked.json"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
