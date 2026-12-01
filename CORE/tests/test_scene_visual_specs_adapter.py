import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from documentary_core.adapters.scene_visual_specs_v1_0 import prepare_runtime_visual_specs


class RuntimeVisualSpecAdapterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.output = self.root / "visual_specs"
        self.sidecar = {
            "schema_version": "1.0.1",
            "episode_id": "EP001",
            "channel_id": "GLOBAL_DOSSIERS",
            "source_handoff_id": "HANDOFF001",
            "visual_model_id": "ARCHIVAL_INVESTIGATION",
            "scenes": [{
                "scene_id": "SC001", "composition_type": "SYNTHETIC_TEST_COMPOSITION", "chapter_id": "CH01",
                "start_time_local": 0, "end_time_local": 4,
                "spatial_mode": "2D", "coordinate_space": "NORMALIZED",
                "spec_status": "APPROVED_FOR_PHASE_C", "spec_approval_ref": "APR001",
                "layers": [{
                    "layer_id": "LAYER01", "asset_id": "ASSET01", "role": "HERO",
                    "z_index": 0, "source_type": "ARCHIVAL",
                    "transform": {
                        "position": {"x": 0, "y": 0, "z": 0},
                        "rotation_degrees": {"x": 0, "y": 0, "z": 0},
                        "scale": {"x": 1, "y": 1, "z": 1},
                        "anchor": {"x": 0.5, "y": 0.5},
                    },
                    "alpha_mode": "OPAQUE",
                    "keyframes": [{
                        "time_seconds": 0,
                        "transform": {
                            "position": {"x": 0, "y": 0, "z": 0},
                            "rotation_degrees": {"x": 0, "y": 0, "z": 0},
                            "scale": {"x": 1, "y": 1, "z": 1},
                            "anchor": {"x": 0.5, "y": 0.5},
                        },
                        "interpolation": "LINEAR",
                    }],
                }],
                "camera": {
                    "projection": "2D_ORTHOGRAPHIC", "coordinate_space": "NORMALIZED",
                    "frame": {"x": 0, "y": 0, "width": 1, "height": 1},
                    "keyframes": [{
                        "time_seconds": 0,
                        "position": {"x": 0, "y": 0, "z": 0},
                        "rotation_degrees": {"x": 0, "y": 0, "z": 0},
                        "zoom": 1, "interpolation": "LINEAR",
                    }],
                },
                "transition": {"status": "NOT_REQUIRED"},
                "text_overlays_status": "SPECIFIED",
                "text_overlays": [{
                    "overlay_id": "TXT1", "text_exact": "ARCHIVE RECORD",
                    "language": "en", "source_or_authority": "Approved narration",
                    "style_ref": "DOCUMENTARY_LABEL",
                    "placement": {"x": 0.1, "y": 0.1, "width": 0.8, "height": 0.2},
                    "z_index": 2, "alignment": "LEFT",
                    "overflow_policy": "WRAP_OR_BLOCK_NO_TRUNCATION",
                }],
                "source_intent": {"camera_plan": "STATIC", "animation_plan_refs": []},
            }],
        }
        self.source_rows = [{
            "scene_id": "SC001", "chapter_id": "CH01",
            "start_time_local": "0", "end_time_local": "4",
            "model_id": "ARCHIVAL_INVESTIGATION", "camera_plan": "STATIC",
            "motion_type": "HOLD", "motion_rationale": "",
        }]
        self.asset_rows = [{"asset_id": "ASSET01", "scene_id": "SC001"}]
        self.handoff = {
            "episode_id": "EP001", "channel_id": "GLOBAL_DOSSIERS",
            "handoff_id": "HANDOFF001", "from_phase": "A", "to_phase": "B",
            "editorial_package_status": "APPROVED_FOR_PHASE_B",
        }

    def tearDown(self):
        self.tmp.cleanup()

    def prepare(self, sidecar=None, source_rows=None, asset_rows=None, handoff=None):
        return prepare_runtime_visual_specs(
            sidecar or self.sidecar,
            self.source_rows if source_rows is None else source_rows,
            self.asset_rows if asset_rows is None else asset_rows,
            handoff or self.handoff,
            self.output,
            expected_visual_model_id="ARCHIVAL_INVESTIGATION",
        )

    def test_writes_runtime_spec_and_mapping(self):
        result = self.prepare()
        self.assertTrue(result.accepted, result.errors)
        runtime = json.loads((self.output / "SC001.json").read_text(encoding="utf-8"))
        self.assertEqual(runtime["scene_id"], "SC001")
        self.assertEqual(runtime["layers"], self.sidecar["scenes"][0]["layers"])
        self.assertEqual(runtime["camera"], self.sidecar["scenes"][0]["camera"])
        self.assertEqual(runtime["text_overlays"], self.sidecar["scenes"][0]["text_overlays"])
        self.assertEqual(runtime["structured_visual_spec"], self.sidecar["scenes"][0])
        self.assertEqual(len(runtime["keyframes"]), 2)
        mapping = json.loads(Path(result.mapping_path).read_text(encoding="utf-8"))
        self.assertEqual(mapping["scenes"][0]["runtime_spec_file"], "SC001.json")
        self.assertEqual(mapping["scenes"][0]["chapter_id"], "CH01")
        self.assertEqual(mapping["scenes"][0]["start_time_local"], 0)
        self.assertEqual(mapping["scenes"][0]["end_time_local"], 4)
        self.assertEqual(mapping["scenes"][0]["camera_family"], "STATIC")
        self.assertEqual(mapping["scenes"][0]["transition_family"], "CUT")

    def test_adds_capabilities_for_text_and_layer_keyframes(self):
        result = self.prepare()
        runtime = json.loads((self.output / "SC001.json").read_text(encoding="utf-8"))
        self.assertIn("FEATURE:TEXT_OVERLAYS", runtime["required_engine_capabilities"])
        self.assertIn("FEATURE:LAYER_KEYFRAMES", runtime["required_engine_capabilities"])

    def test_blocks_approved_scene_without_explicit_composition_type(self):
        sidecar = json.loads(json.dumps(self.sidecar))
        sidecar["scenes"][0].pop("composition_type")
        result = self.prepare(sidecar=sidecar)
        self.assertFalse(result.accepted)
        self.assertTrue(any("explicit composition_type is required" in error for error in result.errors))

    def test_blocks_unapproved_scene(self):
        sidecar = json.loads(json.dumps(self.sidecar))
        sidecar["scenes"][0]["spec_status"] = "DRAFT"
        result = self.prepare(sidecar=sidecar)
        self.assertFalse(result.accepted)
        self.assertTrue(any("not APPROVED_FOR_PHASE_C" in e for e in result.errors))

    def test_blocks_asset_not_linked_to_scene(self):
        result = self.prepare(asset_rows=[{"asset_id": "ASSET01", "scene_id": "SC999"}])
        self.assertFalse(result.accepted)
        self.assertTrue(any("not linked to this scene" in e for e in result.errors))

    def test_blocks_channel_provenance_drift(self):
        sidecar = json.loads(json.dumps(self.sidecar))
        sidecar["channel_id"] = "FERN"
        result = self.prepare(sidecar=sidecar)
        self.assertFalse(result.accepted)
        self.assertTrue(any("channel_id" in e for e in result.errors))

    def test_blocks_scene_timing_drift(self):
        sidecar = json.loads(json.dumps(self.sidecar))
        sidecar["scenes"][0]["end_time_local"] = 4.5
        result = self.prepare(sidecar=sidecar)
        self.assertFalse(result.accepted)
        self.assertTrue(any("end_time_local differs" in e for e in result.errors))

    def test_blocks_blocked_transition(self):
        sidecar = json.loads(json.dumps(self.sidecar))
        sidecar["scenes"][0]["transition"] = {"status": "BLOCKED"}
        result = self.prepare(sidecar=sidecar)
        self.assertFalse(result.accepted)
        self.assertTrue(any("transition is BLOCKED" in e for e in result.errors))

    def test_shared_asset_scene_links_support_multiple_scenes(self):
        sidecar = json.loads(json.dumps(self.sidecar))
        second = json.loads(json.dumps(sidecar["scenes"][0]))
        second["scene_id"] = "SC002"
        second["start_time_local"] = 4
        second["end_time_local"] = 8
        second["spec_approval_ref"] = "APR002"
        sidecar["scenes"].append(second)
        source_rows = list(self.source_rows) + [{
            "scene_id": "SC002", "chapter_id": "CH01",
            "start_time_local": "4", "end_time_local": "8",
            "model_id": "ARCHIVAL_INVESTIGATION", "camera_plan": "STATIC",
            "motion_type": "HOLD", "motion_rationale": "",
        }]
        result = prepare_runtime_visual_specs(
            sidecar, source_rows, self.asset_rows, self.handoff, self.output,
            expected_visual_model_id="ARCHIVAL_INVESTIGATION",
            asset_scene_links=[{"asset_id": "ASSET01", "scene_id": "SC002"}],
        )
        self.assertTrue(result.accepted, result.errors)
        self.assertTrue((self.output / "SC001.json").is_file())
        self.assertTrue((self.output / "SC002.json").is_file())
        self.assertEqual(result.scene_count, 2)

    def test_preparation_cli_accepts_exporter_asset_scene_links(self):
        repo_root = Path(__file__).resolve().parents[2]
        sidecar_path = self.root / "scene_visual_specs.json"
        scene_plan_path = self.root / "scene_plan_v2.csv"
        asset_manifest_path = self.root / "asset_manifest.csv"
        asset_links_path = self.root / "asset_scene_links.csv"
        handoff_path = self.root / "a_to_b_handoff.json"
        sidecar_path.write_text(json.dumps(self.sidecar), encoding="utf-8")
        handoff_path.write_text(json.dumps(self.handoff), encoding="utf-8")
        with scene_plan_path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=[
                "scene_id", "chapter_id", "start_time_local", "end_time_local",
                "model_id", "camera_plan", "motion_type", "motion_rationale",
            ])
            writer.writeheader()
            writer.writerows(self.source_rows)
        with asset_manifest_path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=["asset_id", "scene_id", "scene_ids"])
            writer.writeheader()
            writer.writerows(self.asset_rows)
        with asset_links_path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=["asset_id", "scene_id"])
            writer.writeheader()
            writer.writerow({"asset_id": "ASSET01", "scene_id": "SC001"})
        output_dir = self.root / "cli_visual_specs"
        mapping_path = self.root / "cli_mapping.json"
        result = subprocess.run([
            sys.executable, str(repo_root / "scripts" / "prepare_runtime_visual_specs.py"),
            "--sidecar", str(sidecar_path),
            "--scene-plan", str(scene_plan_path),
            "--asset-manifest", str(asset_manifest_path),
            "--asset-scene-links", str(asset_links_path),
            "--handoff", str(handoff_path),
            "--output-dir", str(output_dir),
            "--mapping", str(mapping_path),
        ], cwd=repo_root, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((output_dir / "SC001.json").is_file())
        self.assertTrue(mapping_path.is_file())

    def test_refuses_stale_output_directory(self):
        self.output.mkdir()
        (self.output / "stale.json").write_text("{}")
        result = self.prepare()
        self.assertFalse(result.accepted)
        self.assertTrue(any("must be empty" in e for e in result.errors))


if __name__ == "__main__":
    unittest.main(verbosity=2)
