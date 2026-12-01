import copy, unittest
from scripts.validate_scene_visual_specs import validate_document

def sample():
    return {
      "schema_version":"1.0.1","episode_id":"EP001","channel_id":"GLOBAL_DOSSIERS",
      "source_handoff_id":"HANDOFF001","visual_model_id":"PAPER_COLLAGE_DOCUMENTARY",
      "scenes":[{
        "scene_id":"SC001","composition_type":"SYNTHETIC_TEST_COMPOSITION","chapter_id":"CH01","start_time_local":0,"end_time_local":4,
        "spatial_mode":"2D","coordinate_space":"NORMALIZED","spec_status":"DRAFT",
        "layers":[{"layer_id":"BG","asset_id":"ASSET_BG","role":"BACKGROUND","z_index":0,
          "source_type":"GENERATED","transform":{"position":{"x":0,"y":0,"z":0},
          "rotation_degrees":{"x":0,"y":0,"z":0},"scale":{"x":1,"y":1,"z":1},"anchor":{"x":0.5,"y":0.5}},
          "alpha_mode":"OPAQUE","bounds":{"x":0,"y":0,"width":1,"height":1}}],
        "camera":{"projection":"2D_ORTHOGRAPHIC","coordinate_space":"NORMALIZED",
          "frame":{"x":0,"y":0,"width":1,"height":1},
          "keyframes":[{"time_seconds":0,"position":{"x":0,"y":0,"z":0},
            "rotation_degrees":{"x":0,"y":0,"z":0},"zoom":1,"interpolation":"LINEAR"}]},
        "transition":{"status":"NOT_REQUIRED"},"text_overlays_status":"NOT_REQUIRED","text_overlays":[],
        "source_intent":{"camera_plan":"Slow push-in requested by Phase B; preserved as source prose."}
      }]
    }

class SceneVisualSpecsTests(unittest.TestCase):
    def test_accepts_explicit_static_spec(self):
        self.assertEqual(validate_document(sample()),[])
    def test_approved_scene_requires_explicit_composition_type(self):
        d=sample()
        d["scenes"][0]["spec_status"]="APPROVED_FOR_PHASE_C"
        d["scenes"][0]["spec_approval_ref"]="APR001"
        d["scenes"][0].pop("composition_type")
        self.assertTrue(any("composition_type" in e for e in validate_document(d)))

    def test_rejects_unknown_layer_asset_field(self):
        d=sample(); d["scenes"][0]["layers"][0]["asset_path"]="guess.png"
        self.assertTrue(any("unknown field 'asset_path'" in e for e in validate_document(d)))
    def test_requires_depth_for_25d(self):
        d=sample(); d["scenes"][0]["spatial_mode"]="2.5D"
        self.assertTrue(any("requires explicit depth" in e for e in validate_document(d)))
    def test_rejects_camera_keyframe_after_scene(self):
        d=sample(); d["scenes"][0]["camera"]["keyframes"][0]["time_seconds"]=5
        self.assertTrue(any("camera keyframe exceeds" in e for e in validate_document(d)))
    def test_rejects_unresolved_camera_target(self):
        d=sample(); d["scenes"][0]["camera"]["target_layer_id"]="NO_SUCH_LAYER"
        self.assertTrue(any("unknown layer" in e for e in validate_document(d)))
    def test_cut_must_have_zero_duration(self):
        d=sample(); d["scenes"][0]["transition"]={"status":"SPECIFIED","type":"CUT","target_scene_id":"SC002","duration_seconds":1}
        d["scenes"].append(copy.deepcopy(d["scenes"][0])); d["scenes"][1]["scene_id"]="SC002"
        self.assertTrue(any("duration must be zero" in e for e in validate_document(d)))
    def test_editorial_wipe_requires_direction_or_mask(self):
        d=sample(); d["scenes"][0]["transition"]={"status":"SPECIFIED","type":"EDITORIAL_WIPE","target_scene_id":"SC002","duration_seconds":0.5}
        d["scenes"].append(copy.deepcopy(d["scenes"][0])); d["scenes"][1]["scene_id"]="SC002"
        self.assertTrue(any("requires direction or mask" in e for e in validate_document(d)))
    def test_text_requires_exact_authority_and_style(self):
        d=sample(); d["scenes"][0]["text_overlays_status"]="SPECIFIED"; d["scenes"][0]["text_overlays"]=[{"overlay_id":"TXT1","text_exact":"Exact","language":"en","source_or_authority":"Approved script","style_ref":"TITLE_CARD","placement":{"x":0.1,"y":0.1,"width":0.8,"height":0.2},"z_index":10,"alignment":"CENTER","overflow_policy":"WRAP_OR_BLOCK_NO_TRUNCATION"}]
        self.assertEqual(validate_document(d),[])
    def test_text_outside_canvas_is_rejected(self):
        d=sample(); d["scenes"][0]["text_overlays"]=[{"overlay_id":"TXT1","text_exact":"Exact","language":"en","source_or_authority":"Approved script","style_ref":"TITLE_CARD","placement":{"x":0.8,"y":0.1,"width":0.4,"height":0.2},"z_index":10,"alignment":"CENTER","overflow_policy":"WRAP_OR_BLOCK_NO_TRUNCATION"}]
        self.assertTrue(any("placement exceeds" in e for e in validate_document(d)))
    def test_duplicate_scene_ids_are_rejected(self):
        d=sample(); d["scenes"].append(copy.deepcopy(d["scenes"][0]))
        self.assertTrue(any("duplicate scene_id" in e for e in validate_document(d)))
    def test_approved_spec_requires_approval_reference(self):
        d=sample(); d["scenes"][0]["spec_status"]="APPROVED_FOR_PHASE_C"
        self.assertTrue(any("requires spec_approval_ref" in e for e in validate_document(d)))
    def test_source_scene_plan_timing_must_match_exactly(self):
        d=sample()
        source=[{"scene_id":"SC001","chapter_id":"CH01","start_time_local":"0","end_time_local":"4","model_id":"PAPER_COLLAGE_DOCUMENTARY"}]
        self.assertEqual(validate_document(d,source_scene_rows=source),[])
        source[0]["end_time_local"]="4.5"
        self.assertTrue(any("end_time_local differs" in e for e in validate_document(d,source_scene_rows=source)))
    def test_every_source_scene_requires_a_structured_spec(self):
        d=sample()
        source=[
          {"scene_id":"SC001","chapter_id":"CH01","start_time_local":"0","end_time_local":"4","model_id":"PAPER_COLLAGE_DOCUMENTARY"},
          {"scene_id":"SC002","chapter_id":"CH01","start_time_local":"4","end_time_local":"8","model_id":"PAPER_COLLAGE_DOCUMENTARY"}
        ]
        self.assertTrue(any("missing structured spec for source scene SC002" in e for e in validate_document(d,source_scene_rows=source)))
    def test_layer_and_mask_assets_must_resolve(self):
        d=sample()
        d["scenes"][0]["layers"][0]["alpha_mode"]="MASK_ASSET"
        d["scenes"][0]["layers"][0]["mask_asset_id"]="MASK_MISSING"
        assets=[{"asset_id":"ASSET_BG","scene_id":"SC001"}]
        errors=validate_document(d,asset_rows=assets)
        self.assertTrue(any("unknown mask_asset_id" in e for e in errors))
    def test_layer_z_order_must_be_deterministic(self):
        d=sample()
        d["scenes"][0]["layers"].append(copy.deepcopy(d["scenes"][0]["layers"][0]))
        d["scenes"][0]["layers"][1]["layer_id"]="BG2"
        self.assertTrue(any("z_index values must be unique" in e for e in validate_document(d)))
    def test_specified_transition_requires_type_and_duration(self):
        d=sample(); d["scenes"][0]["transition"]={"status":"SPECIFIED","target_scene_id":"SC002"}
        d["scenes"].append(copy.deepcopy(d["scenes"][0])); d["scenes"][1]["scene_id"]="SC002"
        errors=validate_document(d)
        self.assertTrue(any("requires a supported type" in e for e in errors))
        self.assertTrue(any("requires numeric duration_seconds" in e for e in errors))
    def test_layer_bounds_must_fit_canvas(self):
        d=sample(); d["scenes"][0]["layers"][0]["bounds"]={"x":0.8,"y":0,"width":0.4,"height":1}
        self.assertTrue(any("layer bounds exceed" in e for e in validate_document(d)))
    def test_text_and_layer_z_order_must_be_globally_unique(self):
        d=sample()
        d["scenes"][0]["text_overlays_status"]="SPECIFIED"
        d["scenes"][0]["text_overlays"]=[{"overlay_id":"TXT1","text_exact":"Exact","language":"en","source_or_authority":"Approved script","style_ref":"TITLE_CARD","placement":{"x":0.1,"y":0.1,"width":0.8,"height":0.2},"z_index":0,"alignment":"CENTER","overflow_policy":"WRAP_OR_BLOCK_NO_TRUNCATION"}]
        self.assertTrue(any("globally unique" in e for e in validate_document(d)))
    def test_episode_channel_and_handoff_must_match_a_to_b(self):
        d=sample()
        handoff={"episode_id":"EP001","channel_id":"GLOBAL_DOSSIERS","handoff_id":"HANDOFF001",
          "from_phase":"A","to_phase":"B","editorial_package_status":"APPROVED_FOR_PHASE_B"}
        self.assertEqual(validate_document(d,handoff_envelope=handoff),[])
        handoff["channel_id"]="FERN"
        self.assertTrue(any("channel_id does not match" in e for e in validate_document(d,handoff_envelope=handoff)))
if __name__ == "__main__": unittest.main()
