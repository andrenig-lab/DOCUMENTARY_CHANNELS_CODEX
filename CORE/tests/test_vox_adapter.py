import csv
import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from tests.whisperx_fixtures import write_released_package

from documentary_core.adapters.vox_bc_v1_1 import (
    VoxDeliveryError, extract_delivery_zip, validate_delivery,
)


def write_csv(path: Path, headers: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


class VoxAdapterTests(unittest.TestCase):
    def make_delivery(self, root: Path) -> Path:
        (root / "narration").mkdir(parents=True)
        (root / "assets").mkdir()
        (root / "planning").mkdir()
        audio = root / "narration" / "chapter_001.wav"
        audio.write_bytes(b"test audio bytes")
        image = root / "assets" / "image.png"
        image.write_bytes(b"test image bytes")

        audio_hash = hashlib.sha256(audio.read_bytes()).hexdigest()
        image_hash = hashlib.sha256(image.read_bytes()).hexdigest()
        wx_reference, _ = write_released_package(
            root, "EP_TEST_001", {"CH001": "narration/chapter_001.wav"},
            text_by_chapter={"CH001": "A verified narration sentence."},
            duration_by_chapter={"CH001": 10.0},
        )
        manifest = {
            "schema_version": "1.2.0-candidate",
            "project_id": "GLOBAL_DOSSIERS",
            "episode_id": "EP_TEST_001",
            "visual_model_id": "MIXED_MEDIA_MOTION_GRAPHICS",
            "visual_module_ids": ["FLAT_VECTOR_2D"],
            "timestamp_basis": "CHAPTER_LOCAL_SECONDS",
            "chapters": [{
                "chapter_id": "CH001",
                "audio_path": "narration/chapter_001.wav",
                "duration_seconds": 10.0,
                "episode_offset_seconds": 0.0,
                "audio_sha256": audio_hash,
            }],
            "whisperx_alignment": wx_reference,
            "scene_plan_path": "planning/scene_plan.csv",
            "asset_manifest_path": "planning/asset_manifest.csv",
            "transcript_path": "planning/transcript_timestamps.csv",
            "delivery_status": "approved",
        }
        (root / "delivery_manifest.json").write_text(
            json.dumps(manifest), encoding="utf-8"
        )
        write_csv(root / "planning" / "scene_plan.csv", [
            "scene_id", "chapter_id", "sequence", "start_time", "end_time",
            "narration_text_exact", "visual_function", "visual_model_id",
            "asset_ids", "approval_status",
        ], [{
            "scene_id": "SC001", "chapter_id": "CH001", "sequence": "1",
            "start_time": "0", "end_time": "5",
            "narration_text_exact": "A verified narration sentence.",
            "visual_function": "EVIDENCE", "visual_model_id": "MIXED_MEDIA_MOTION_GRAPHICS",
            "asset_ids": "AS001", "approval_status": "approved",
        }])
        write_csv(root / "planning" / "asset_manifest.csv", [
            "asset_id", "scene_id", "asset_type", "relative_path",
            "approval_status", "sha256", "license_status",
        ], [{
            "asset_id": "AS001", "scene_id": "SC001", "asset_type": "image",
            "relative_path": "assets/image.png", "approval_status": "approved",
            "sha256": image_hash, "license_status": "verified",
        }])
        write_csv(root / "planning" / "transcript_timestamps.csv", [
            "chapter_id", "segment_id", "start_time", "end_time", "text_exact",
        ], [{
            "chapter_id": "CH001", "segment_id": "SEG001",
            "start_time": "0", "end_time": "5",
            "text_exact": "A verified narration sentence.",
        }])
        write_csv(root / "planning" / "approval_log.csv", [
            "approval_id", "episode_id", "scene_id", "asset_id", "stage",
            "version", "status", "reviewer", "approved_at_utc", "decision_notes",
        ], [{
            "approval_id": "APR001", "episode_id": "EP_TEST_001",
            "scene_id": "SC001", "asset_id": "AS001", "stage": "visual_review",
            "version": "1", "status": "approved", "reviewer": "user",
            "approved_at_utc": "2026-11-30T12:00:00Z", "decision_notes": "approved",
        }])
        write_csv(root / "planning" / "source_register.csv", [
            "source_id", "source_type", "source_reference", "license_status",
            "verification_status",
        ], [{
            "source_id": "SRC001", "source_type": "archive",
            "source_reference": "local test fixture", "license_status": "verified",
            "verification_status": "verified",
        }])
        return root

    def test_valid_delivery(self):
        with tempfile.TemporaryDirectory() as folder:
            root = self.make_delivery(Path(folder) / "delivery")
            result = validate_delivery(root, require_audio_hash=True, probe_audio=False)
            self.assertEqual(result.report.episode_id, "EP_TEST_001")
            self.assertEqual(result.report.scene_count, 1)
            self.assertEqual(result.report.asset_count, 1)

    def test_unindexed_packaged_visual_specs_are_not_treated_as_legacy(self):
        with tempfile.TemporaryDirectory() as folder:
            root = self.make_delivery(Path(folder) / "delivery")
            specs = root / "vox_source" / "plans" / "visual_specs"
            specs.mkdir(parents=True)
            (specs / "SC001.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(VoxDeliveryError) as caught:
                validate_delivery(root, require_audio_hash=True, probe_audio=False)
            self.assertTrue(any("Structured visual execution was requested" in e
                                for e in caught.exception.errors))

    def test_invalid_scene_outside_chapter_duration(self):
        with tempfile.TemporaryDirectory() as folder:
            root = self.make_delivery(Path(folder) / "delivery")
            scene_path = root / "planning" / "scene_plan.csv"
            text = scene_path.read_text(encoding="utf-8").replace(",0,5,", ",0,15,")
            scene_path.write_text(text, encoding="utf-8")
            with self.assertRaises(VoxDeliveryError):
                validate_delivery(root, probe_audio=False)

    def _make_two_scene_shared_asset_delivery(self, root: Path, *, include_link: bool) -> None:
        normalized_fields = [
            "scene_id", "chapter_id", "sequence", "start_time", "end_time",
            "narration_text_exact", "visual_function", "visual_model_id",
            "asset_ids", "approval_status",
        ]
        normalized_rows = [
            {"scene_id": "SC001", "chapter_id": "CH001", "sequence": "1",
             "start_time": "0", "end_time": "5",
             "narration_text_exact": "A verified narration sentence.",
             "visual_function": "EVIDENCE", "visual_model_id": "MIXED_MEDIA_MOTION_GRAPHICS",
             "asset_ids": "AS001", "approval_status": "approved"},
            {"scene_id": "SC002", "chapter_id": "CH001", "sequence": "2",
             "start_time": "5", "end_time": "10",
             "narration_text_exact": "A second verified narration sentence.",
             "visual_function": "EVIDENCE", "visual_model_id": "MIXED_MEDIA_MOTION_GRAPHICS",
             "asset_ids": "AS001", "approval_status": "approved"},
        ]
        write_csv(root / "planning" / "scene_plan.csv", normalized_fields, normalized_rows)
        v2_fields = [
            "scene_id", "chapter_id", "sequence", "timestamp_basis",
            "start_time_local", "end_time_local", "narration_text_exact",
            "visual_function", "visual_method", "model_id", "image_approval_status", "asset_ids",
        ]
        v2_rows = [
            {"scene_id": "SC001", "chapter_id": "CH001", "sequence": "1",
             "timestamp_basis": "CHAPTER_LOCAL_SECONDS", "start_time_local": "0",
             "end_time_local": "5", "narration_text_exact": "A verified narration sentence.",
             "visual_function": "EVIDENCE", "visual_method": "DOCUMENT", "model_id": "MIXED_MEDIA_MOTION_GRAPHICS",
             "image_approval_status": "APPROVED", "asset_ids": "AS001"},
            {"scene_id": "SC002", "chapter_id": "CH001", "sequence": "2",
             "timestamp_basis": "CHAPTER_LOCAL_SECONDS", "start_time_local": "5",
             "end_time_local": "10", "narration_text_exact": "A second verified narration sentence.",
             "visual_function": "EVIDENCE", "visual_method": "DOCUMENT", "model_id": "MIXED_MEDIA_MOTION_GRAPHICS",
             "image_approval_status": "APPROVED", "asset_ids": "AS001"},
        ]
        write_csv(root / "planning" / "scene_plan_v2.csv", v2_fields, v2_rows)
        if include_link:
            write_csv(root / "planning" / "asset_scene_links.csv",
                      ["asset_id", "scene_id"],
                      [{"asset_id": "AS001", "scene_id": "SC002"}])

    def test_shared_asset_across_scenes_requires_explicit_link_file(self):
        with tempfile.TemporaryDirectory() as folder:
            root = self.make_delivery(Path(folder) / "delivery")
            self._make_two_scene_shared_asset_delivery(root, include_link=False)
            with self.assertRaises(VoxDeliveryError) as caught:
                validate_delivery(root, require_audio_hash=True, probe_audio=False)
            self.assertTrue(any("asset_scene_links.csv" in e for e in caught.exception.errors))

    def test_shared_asset_across_scenes_passes_with_explicit_link_file(self):
        with tempfile.TemporaryDirectory() as folder:
            root = self.make_delivery(Path(folder) / "delivery")
            self._make_two_scene_shared_asset_delivery(root, include_link=True)
            result = validate_delivery(root, require_audio_hash=True, probe_audio=False)
            self.assertEqual(result.report.scene_count, 2)
            self.assertEqual(result.report.asset_count, 1)

    def test_timestamp_basis_is_mandatory_for_phase_c_intake(self):
        with tempfile.TemporaryDirectory() as folder:
            root = self.make_delivery(Path(folder) / "delivery")
            manifest_path = root / "delivery_manifest.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            manifest.pop("timestamp_basis")
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaises(VoxDeliveryError) as caught:
                validate_delivery(root, require_audio_hash=True, probe_audio=False)
            self.assertTrue(any("timestamp_basis must be CHAPTER_LOCAL_SECONDS" in e
                                for e in caught.exception.errors))

    def test_zip_path_traversal_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            folder_path = Path(folder)
            archive = folder_path / "bad.zip"
            with zipfile.ZipFile(archive, "w") as zipped:
                zipped.writestr("../escape.txt", "not allowed")
            with self.assertRaises(ValueError):
                extract_delivery_zip(archive, folder_path / "out")


if __name__ == "__main__":
    unittest.main()
