from __future__ import annotations

import copy
import csv
import hashlib
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "CORE"))
sys.path.insert(0, str(ROOT / "CORE" / "scripts"))
sys.path.insert(0, str(ROOT / "scripts"))

from export_phase_b_with_visual_specs import (
    StructuredVisualExportError,
    export_phase_b_with_structured_visual_specs,
)
from verify_vox_export_against_fase_c import validate_structured_visual_package
from test_scene_visual_specs_adapter import RuntimeVisualSpecAdapterTests
from test_vox_export import VoxExportTests


class StructuredSidecarExportIntegrationTests(unittest.TestCase):
    def _source_and_config(self, root: Path):
        source, config = VoxExportTests().make_source(root / "source")
        # The base exporter fixture includes legacy per-scene specs. This
        # integration case opts into the structured sidecar path instead.
        legacy_specs = source / "planning" / "visual_specs"
        if legacy_specs.exists():
            shutil.rmtree(legacy_specs)
        return source, config

    def _sidecar_for_source(self, source: Path) -> dict:
        fixture = RuntimeVisualSpecAdapterTests()
        fixture.setUp()
        try:
            sidecar = copy.deepcopy(fixture.sidecar)
        finally:
            fixture.tearDown()

        handoff = json.loads((source / "handoff" / "a_to_b_handoff.json").read_text(encoding="utf-8"))
        sidecar.update({
            "episode_id": handoff["episode_id"],
            "channel_id": handoff["channel_id"],
            "source_handoff_id": handoff["handoff_id"],
            "visual_model_id": "MIXED_MEDIA_MOTION_GRAPHICS",
        })
        first = sidecar["scenes"][0]
        first.update({
            "scene_id": "SC001",
            "chapter_id": "CH001",
            "start_time_local": 0,
            "end_time_local": 2,
            "spec_approval_ref": "APR_SC001",
        })
        for layer in first["layers"]:
            layer["asset_id"] = "AS001"

        second = copy.deepcopy(first)
        second.update({
            "scene_id": "SC002",
            "chapter_id": "CH001",
            "start_time_local": 2,
            "end_time_local": 4,
            "spec_approval_ref": "APR_SC002",
        })
        sidecar["scenes"] = [first, second]
        return sidecar

    def test_structured_sidecar_becomes_packaged_complete_visual_handoff(self):
        with tempfile.TemporaryDirectory() as folder:
            source, config = self._source_and_config(Path(folder))
            original_scene_plan = (source / "planning" / "scene_plan_v2.csv").read_bytes()
            sidecar = self._sidecar_for_source(source)
            sidecar_path = source / "planning" / "scene_visual_specs.json"
            sidecar_path.write_text(
                json.dumps(sidecar, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            original_sidecar = sidecar_path.read_bytes()
            original_audio = (source / "narration" / "chapter_001.wav").read_bytes()
            output = Path(folder) / "delivery.zip"

            result = export_phase_b_with_structured_visual_specs(source, config, output)

            self.assertEqual(result["visual_handoff_status"], "COMPLETE")
            self.assertTrue(result["visual_handoff_ready"])
            self.assertFalse(result["render_ready"])
            self.assertEqual(result["structured_visual_specs"]["scene_count"], 2)
            self.assertTrue(output.is_file())
            self.assertEqual(
                (source / "planning" / "scene_plan_v2.csv").read_bytes(),
                original_scene_plan,
            )
            self.assertFalse((source / "planning" / "visual_specs").exists())
            self.assertEqual(sidecar_path.read_bytes(), original_sidecar)
            self.assertEqual((source / "narration" / "chapter_001.wav").read_bytes(), original_audio)

            artifact_dir = os.environ.get("VOX_EXPORT_TEST_ARTIFACT_DIR")
            if artifact_dir:
                target_dir = Path(artifact_dir)
                target_dir.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(output, target_dir / "vox-bc-export-structured-sidecar.zip")

            import zipfile
            with zipfile.ZipFile(output, "r") as archive:
                manifest = json.loads(archive.read("delivery_manifest.json").decode("utf-8"))
                audit = json.loads(archive.read("handoff_audit.json").decode("utf-8"))
                index = json.loads(archive.read(manifest["visual_handoff_index_path"]).decode("utf-8"))
                mapping_bytes = archive.read(manifest["visual_spec_mapping_path"])
                mapping = json.loads(mapping_bytes.decode("utf-8"))
                self.assertTrue(manifest["structured_visual_execution"])
                self.assertEqual(
                    audit["visual_spec_mapping_sha256"],
                    hashlib.sha256(mapping_bytes).hexdigest(),
                )
                self.assertEqual(index["summary"]["complete_spec_count"], 2)
                self.assertEqual(mapping["scene_count"], 2)
                self.assertEqual(
                    manifest["visual_spec_mapping_path"],
                    "vox_source/plans/visual_specs/visual_spec_mapping.json",
                )
                for scene in index["scenes"]:
                    self.assertEqual(scene["spec_status"], "COMPLETE")
                    self.assertTrue(scene["visual_spec_sha256"])

            probe_extract = Path(folder) / "probe_delivery"
            with zipfile.ZipFile(output, "r") as archive:
                archive.extractall(probe_extract)
            probe_manifest = json.loads((probe_extract / "delivery_manifest.json").read_text(encoding="utf-8"))
            probe_audit = json.loads((probe_extract / "handoff_audit.json").read_text(encoding="utf-8"))
            structured = validate_structured_visual_package(probe_extract, probe_manifest, probe_audit)
            self.assertEqual(structured["scene_count"], 2)
            self.assertEqual(structured["mapping"]["status"], "RUNTIME_VISUAL_SPECS_PREPARED_NOT_EXECUTED")

    def test_unapproved_structured_scene_blocks_without_mutating_source(self):
        with tempfile.TemporaryDirectory() as folder:
            source, config = self._source_and_config(Path(folder))
            sidecar = self._sidecar_for_source(source)
            sidecar["scenes"][1]["spec_status"] = "DRAFT"
            (source / "planning" / "scene_visual_specs.json").write_text(
                json.dumps(sidecar), encoding="utf-8"
            )
            original_scene_plan = (source / "planning" / "scene_plan_v2.csv").read_bytes()
            output = Path(folder) / "blocked.zip"

            with self.assertRaises(StructuredVisualExportError):
                export_phase_b_with_structured_visual_specs(source, config, output)

            self.assertFalse(output.exists())
            self.assertEqual(
                (source / "planning" / "scene_plan_v2.csv").read_bytes(),
                original_scene_plan,
            )
            self.assertFalse((source / "planning" / "visual_specs").exists())

    def test_sidecar_scene_timing_drift_blocks_before_export(self):
        with tempfile.TemporaryDirectory() as folder:
            source, config = self._source_and_config(Path(folder))
            sidecar = self._sidecar_for_source(source)
            sidecar["scenes"][0]["end_time_local"] = 2.25
            (source / "planning" / "scene_visual_specs.json").write_text(
                json.dumps(sidecar), encoding="utf-8"
            )
            output = Path(folder) / "timing-drift.zip"

            with self.assertRaises(StructuredVisualExportError):
                export_phase_b_with_structured_visual_specs(source, config, output)

            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
