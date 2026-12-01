import unittest

from scripts.validate_scene_composition import validate_document, validate_scene


def make_scene(**overrides):
    scene = {
        "schema_version": "1.2.1",
        "episode_id": "GD_TEST_001",
        "scene_id": "SC001",
        "channel_id": "GLOBAL_DOSSIERS",
        "source_handoff_id": "HANDOFF_A_B_001",
        "chapter_id": "CH01",
        "sequence": 1,
        "timestamp_basis": "CHAPTER_LOCAL_SECONDS",
        "start_time_local": 0.0,
        "end_time_local": 4.0,
        "narration_text_exact": "The exact approved narration excerpt.",
        "visual_model_id": "PAPER_COLLAGE_DOCUMENTARY",
        "visual_intent": {
            "visual_function": "EXPLAIN",
            "visual_claim": "A paper composition explains the relationship.",
            "visual_method": "EDITORIAL_COMPOSITION",
            "motion_rationale": "A short reveal clarifies the relationship."
        },
        "composition": {
            "spatial_mode": "2D",
            "layers": [
                {
                    "layer_id": "BG",
                    "role": "BACKGROUND",
                    "z_index": 0,
                    "source_type": "GENERATED",
                    "alpha_status": "OPAQUE",
                    "relative_path": "assets/bg.png"
                }
            ]
        },
        "motion": {
            "intent_type": "HOLD",
            "camera_family": "STATIC",
            "element_actions": [],
            "static_fallback": True
        },
        "acceptance_criteria": ["The main idea is legible."]
    }
    scene.update(overrides)
    return scene


class SceneCompositionValidatorTests(unittest.TestCase):
    def test_accepts_valid_global_dossiers_scene(self):
        self.assertEqual(validate_scene(make_scene()), [])

    def test_rejects_unknown_visual_function(self):
        scene = make_scene(visual_intent={
            "visual_function": "ILLUSTRATE",
            "visual_claim": "A visual claim.",
            "visual_method": "EDITORIAL_COMPOSITION",
            "motion_rationale": "Clarify the idea."
        })
        errors = validate_scene(scene)
        self.assertTrue(any("visual_function" in error and "allowed enum" in error for error in errors))

    def test_rejects_unknown_visual_method(self):
        scene = make_scene(visual_intent={
            "visual_function": "EXPLAIN",
            "visual_claim": "A visual claim.",
            "visual_method": "AI_IMAGE",
            "motion_rationale": "Clarify the idea."
        })
        errors = validate_scene(scene)
        self.assertTrue(any("visual_method" in error and "allowed enum" in error for error in errors))

    def test_rejects_channel_id_drift_within_episode(self):
        first = make_scene()
        second = make_scene(scene_id="SC002", sequence=2, channel_id="OTHER_CHANNEL")
        errors = validate_document([first, second])
        self.assertTrue(any("channel_id drift" in error for error in errors))

    def test_episode_envelope_channel_and_handoff_match_each_scene(self):
        scene = make_scene()
        document = {
            "episode_id": "GD_TEST_001",
            "channel_id": "GLOBAL_DOSSIERS",
            "source_handoff_id": "HANDOFF_A_B_001",
            "scenes": [scene]
        }
        self.assertEqual(validate_document(document), [])

    def test_rejects_scene_channel_mismatch_with_episode_envelope(self):
        scene = make_scene(channel_id="OTHER_CHANNEL")
        document = {
            "episode_id": "GD_TEST_001",
            "channel_id": "GLOBAL_DOSSIERS",
            "source_handoff_id": "HANDOFF_A_B_001",
            "scenes": [scene]
        }
        errors = validate_document(document)
        self.assertTrue(any("channel_id does not match" in error for error in errors))

    def test_rejects_invalid_chapter_local_interval(self):
        errors = validate_scene(make_scene(start_time_local=5.0, end_time_local=4.0))
        self.assertTrue(any("scene interval" in error for error in errors))

    def test_rejects_flat_vector_outside_mixed_media(self):
        scene = make_scene(visual_module_ids=["FLAT_VECTOR_2D"])
        errors = validate_scene(scene)
        self.assertTrue(any("only inside MIXED_MEDIA" in error for error in errors))

    def test_rejects_model_drift_inside_episode(self):
        first = make_scene()
        second = make_scene(scene_id="SC002", sequence=2, visual_model_id="ARCHIVAL_INVESTIGATION")
        errors = validate_document([first, second])
        self.assertTrue(any("model lock violated" in error for error in errors))

    def test_rejects_generative_video_without_approved_base_image(self):
        scene = make_scene(motion={
            "intent_type": "HOLD",
            "mode": "GENERATIVE_VIDEO",
            "camera_family": "STATIC",
            "duration_seconds": 4.0,
            "element_actions": [],
            "static_fallback": True
        })
        errors = validate_scene(scene)
        self.assertTrue(any("APPROVED base image" in error for error in errors))

    def test_rejects_global_dossiers_generated_clip_over_five_seconds(self):
        scene = make_scene(
            approval={
                "image_status": "APPROVED",
                "approved_image_asset_id": "ASSET001",
                "approved_image_sha256": "a" * 64
            },
            motion={
                "mode": "GENERATIVE_VIDEO",
                "camera_family": "STATIC",
                "duration_seconds": 6.0,
                "base_image_asset_id": "ASSET001",
                "base_image_sha256": "a" * 64,
                "element_actions": [],
                "static_fallback": True
            }
        )
        errors = validate_scene(scene)
        self.assertTrue(any("<= 5 seconds" in error for error in errors))

    def test_rejects_unsafe_asset_path(self):
        scene = make_scene(composition={
            "spatial_mode": "2D",
            "layers": [{
                "layer_id": "BG",
                "role": "BACKGROUND",
                "z_index": 0,
                "source_type": "GENERATED",
                "alpha_status": "OPAQUE",
                "relative_path": "../outside.png"
            }]
        })
        errors = validate_scene(scene)
        self.assertTrue(any("unsafe relative_path" in error for error in errors))

    def test_fern_is_not_forced_into_global_dossiers_model_catalog(self):
        scene = make_scene(channel_id="FERN", visual_model_id=None)
        self.assertEqual(validate_scene(scene), [])

    def test_rejects_invalid_layer_role_using_schema(self):
        scene = make_scene(composition={
            "spatial_mode": "2D",
            "layers": [{
                "layer_id": "BG", "role": "UNSUPPORTED_ROLE", "z_index": 0,
                "source_type": "GENERATED", "alpha_status": "OPAQUE"
            }]
        })
        errors = validate_scene(scene)
        self.assertTrue(any("allowed enum" in error for error in errors))

    def test_rejects_unknown_root_field_using_schema(self):
        errors = validate_scene(make_scene(unmapped_execution_hint="run this"))
        self.assertTrue(any("unknown field 'unmapped_execution_hint'" in error for error in errors))

    def test_rejects_overlapping_scenes_in_same_chapter(self):
        first = make_scene()
        second = make_scene(
            scene_id="SC002", sequence=2,
            start_time_local=3.0, end_time_local=6.0
        )
        errors = validate_document([first, second])
        self.assertTrue(any("overlaps SC001" in error for error in errors))

    def test_rejects_duplicate_sequence_in_same_chapter(self):
        first = make_scene()
        second = make_scene(scene_id="SC002", sequence=1, start_time_local=4.0, end_time_local=6.0)
        errors = validate_document([first, second])
        self.assertTrue(any("duplicate sequence 1" in error for error in errors))

    def test_schema_date_time_requires_iso_8601(self):
        scene = make_scene(approval={
            "image_status": "PENDING_REVIEW",
            "approved_at": "not-a-date"
        })
        errors = validate_scene(scene)
        self.assertTrue(any("ISO 8601 date-time" in error for error in errors))

    def test_rejects_boolean_timestamps(self):
        errors = validate_scene(make_scene(start_time_local=True))
        self.assertTrue(any("$.start_time_local: expected type number" in error for error in errors))

    def test_rejects_non_string_asset_paths_without_crashing(self):
        scene = make_scene(composition={
            "spatial_mode": "2D",
            "layers": [{
                "layer_id": "BG", "role": "BACKGROUND", "z_index": 0,
                "source_type": "GENERATED", "alpha_status": "OPAQUE",
                "relative_path": 123
            }]
        })
        errors = validate_scene(scene)
        self.assertTrue(any("relative_path must be a string" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
