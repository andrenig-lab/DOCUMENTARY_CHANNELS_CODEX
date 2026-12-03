import csv
import hashlib
import json
import os
import shutil
import tempfile
import unittest
import wave
import zipfile
from pathlib import Path

from documentary_core.adapters.vox_bc_export import (
    VoxExportError,
    audit_phase_b_source,
    export_phase_b_to_vox_delivery,
)
from documentary_core.adapters.vox_bc_v1_1 import VoxDeliveryError, extract_delivery_zip, validate_delivery
from tests.whisperx_fixtures import write_released_package


def write_csv(path: Path, headers: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def write_wav(path: Path, seconds: int = 4, sample_rate: int = 8000) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(b"\x00\x00" * sample_rate * seconds)


class VoxExportTests(unittest.TestCase):
    def make_source(self, root: Path) -> tuple[Path, dict]:
        (root / "planning").mkdir(parents=True)
        (root / "assets").mkdir()
        (root / "narration").mkdir()
        image = root / "assets" / "shared-image.png"
        image.write_bytes(b"synthetic image bytes for exporter tests")
        image_hash = hashlib.sha256(image.read_bytes()).hexdigest()
        audio = root / "narration" / "chapter_001.wav"
        write_wav(audio, seconds=4)

        scene_headers = [
            "scene_id", "chapter_id", "sequence", "timestamp_basis",
            "start_time_local", "end_time_local", "episode_offset_seconds",
            "start_time_global", "end_time_global", "narration_text_exact",
            "narration_segment_ids", "visual_function", "visual_claim",
            "evidence_required", "visual_method", "asset_ids", "composition_id",
            "visual_description", "onscreen_text", "model_id", "continuity_refs",
            "motion_type", "motion_rationale", "camera_plan", "transition",
            "image_approval_status", "animation_prompt_status", "research_status", "notes",
        ]
        scene_rows = [
            {
                "scene_id": "SC001", "chapter_id": "CH001", "sequence": "1",
                "timestamp_basis": "CHAPTER_LOCAL_SECONDS", "start_time_local": "0",
                "end_time_local": "2", "episode_offset_seconds": "0",
                "start_time_global": "0", "end_time_global": "2",
                "narration_text_exact": "First exact sentence.",
                "narration_segment_ids": "SEG001", "visual_function": "EVIDENCE",
                "visual_claim": "Synthetic test claim", "evidence_required": "none",
                "visual_method": "ILLUSTRATION", "asset_ids": "AS001",
                "composition_id": "COMP001", "visual_description": "Synthetic fixture",
                "onscreen_text": "", "model_id": "MIXED_MEDIA_MOTION_GRAPHICS",
                "continuity_refs": "", "motion_type": "HOLD",
                "motion_rationale": "test only", "camera_plan": "static",
                "transition": "cut", "image_approval_status": "APPROVED",
                "animation_prompt_status": "NOT_STARTED", "research_status": "TEST_ONLY",
                "notes": "SYNTHETIC_TEST_FIXTURE",
            },
            {
                "scene_id": "SC002", "chapter_id": "CH001", "sequence": "2",
                "timestamp_basis": "CHAPTER_LOCAL_SECONDS", "start_time_local": "2",
                "end_time_local": "4", "episode_offset_seconds": "2",
                "start_time_global": "2", "end_time_global": "4",
                "narration_text_exact": "Second exact sentence.",
                "narration_segment_ids": "SEG002", "visual_function": "EVIDENCE",
                "visual_claim": "Synthetic test claim", "evidence_required": "none",
                "visual_method": "ILLUSTRATION", "asset_ids": "AS001",
                "composition_id": "COMP002", "visual_description": "Synthetic fixture",
                "onscreen_text": "", "model_id": "MIXED_MEDIA_MOTION_GRAPHICS",
                "continuity_refs": "", "motion_type": "HOLD",
                "motion_rationale": "test only", "camera_plan": "static",
                "transition": "cut", "image_approval_status": "APPROVED",
                "animation_prompt_status": "NOT_STARTED", "research_status": "TEST_ONLY",
                "notes": "SYNTHETIC_TEST_FIXTURE",
            },
        ]
        write_csv(root / "planning" / "scene_plan_v2.csv", scene_headers, scene_rows)
        write_csv(root / "planning" / "asset_manifest.csv", [
            "asset_id", "scene_id", "asset_type", "asset_role", "description",
            "source_type", "source_reference", "source_url_or_id", "license_status",
            "prompt_id", "file_name", "relative_path", "file_format", "duration_seconds",
            "visual_model_id", "continuity_group", "approval_status", "sha256", "notes",
            "source_id", "provenance",
        ], [{
            "asset_id": "AS001", "scene_id": "SC001", "asset_type": "image",
            "asset_role": "evidence", "description": "Synthetic fixture image",
            "source_type": "synthetic_test", "source_reference": "test fixture",
            "source_url_or_id": "TEST_ONLY", "license_status": "TEST_ONLY",
            "prompt_id": "PROMPT_TEST", "file_name": image.name,
            "relative_path": "assets/shared-image.png", "file_format": "png",
            "duration_seconds": "", "visual_model_id": "MIXED_MEDIA_MOTION_GRAPHICS",
            "continuity_group": "", "approval_status": "approved",
            "sha256": image_hash, "notes": "SYNTHETIC_TEST_FIXTURE",
            "source_id": "SRC_TEST", "provenance": "SYNTHETIC_TEST_FIXTURE",
        }])
        write_csv(root / "planning" / "transcript_timestamps.csv", [
            "chapter_id", "segment_id", "start_time", "end_time", "text_exact",
        ], [
            {"chapter_id": "CH001", "segment_id": "SEG001", "start_time": "0",
             "end_time": "2", "text_exact": "First exact sentence."},
            {"chapter_id": "CH001", "segment_id": "SEG002", "start_time": "2",
             "end_time": "4", "text_exact": "Second exact sentence."},
        ])
        write_csv(root / "planning" / "approval_log.csv", [
            "approval_id", "episode_id", "scene_id", "asset_id", "stage",
            "version", "status", "reviewer", "approved_at_utc", "decision_notes",
        ], [{
            "approval_id": "APR001", "episode_id": "SYNTHETIC_EPISODE",
            "scene_id": "SC001", "asset_id": "AS001", "stage": "visual_review",
            "version": "1", "status": "approved", "reviewer": "TEST_FIXTURE",
            "approved_at_utc": "2026-12-01T00:00:00Z",
            "decision_notes": "SYNTHETIC_TEST_FIXTURE",
        }])
        write_csv(root / "planning" / "image_approvals.csv", [
            "scene_id", "asset_id", "prompt_version", "generated_file",
            "review_status", "review_notes", "approved_by", "approval_date",
            "approved_sha256",
        ], [{
            "scene_id": "SC001", "asset_id": "AS001", "prompt_version": "TEST",
            "generated_file": "assets/shared-image.png", "review_status": "APPROVED",
            "review_notes": "SYNTHETIC_TEST_FIXTURE", "approved_by": "TEST_FIXTURE",
            "approval_date": "2026-12-01T00:00:00Z", "approved_sha256": image_hash,
        }])
        write_csv(root / "planning" / "continuity_register_v2.csv", [
            "continuity_id", "scene_id", "visual_anchor", "notes",
        ], [{
            "continuity_id": "CONT_TEST", "scene_id": "SC001",
            "visual_anchor": "SYNTHETIC_ONLY", "notes": "PRESERVE_SOURCE_FIXTURE",
        }])
        write_csv(root / "planning" / "animation_plan.csv", [
            "scene_id", "asset_id", "animation_status", "clip_duration_seconds",
            "action", "static_elements", "camera", "parallax",
            "continuity_constraints", "prompt", "approval_status", "notes",
        ], [{
            "scene_id": "SC001", "asset_id": "AS001",
            "animation_status": "PENDING_REVIEW", "clip_duration_seconds": "2",
            "action": "SYNTHETIC_TEST: reveal network lines progressively",
            "static_elements": '["title","document_frame"]',
            "camera": "STATIC", "parallax": "LOW",
            "continuity_constraints": '["Keep labels fixed","Preserve map borders"]',
            "prompt": "SYNTHETIC_TEST_ONLY: animate network lines",
            "approval_status": "PENDING_REVIEW",
            "notes": "SYNTHETIC_TEST_FIXTURE_NOT_AN_APPROVAL",
        }])

        write_csv(root / "planning" / "source_register.csv", [
            "source_id", "source_type", "title", "creator_or_publisher", "url",
            "source_reference", "publication_date", "access_date", "claim_supported",
            "license_status", "verification_status", "notes",
        ], [{
            "source_id": "SRC_TEST", "source_type": "synthetic_test",
            "title": "Synthetic test fixture", "creator_or_publisher": "TEST",
            "url": "", "source_reference": "TEST_ONLY",
            "publication_date": "", "access_date": "2026-12-01",
            "claim_supported": "none", "license_status": "TEST_ONLY",
            "verification_status": "TEST_ONLY", "notes": "NOT_PRODUCTION_EVIDENCE",
        }])

        whisperx_reference, chapter_hashes = write_released_package(
            root, "SYNTHETIC_EPISODE", {"CH001": "narration/chapter_001.wav"},
            text_by_chapter={"CH001": "First exact sentence. Second exact sentence."},
            duration_by_chapter={"CH001": 4.0},
        )
        handoff = {
            "handoff_id": "HANDOFF_SYNTHETIC_A_B",
            "episode_id": "SYNTHETIC_EPISODE",
            "from_phase": "A",
            "to_phase": "B",
            "schema_version": "1.1.0",
            "contract_version": "1.2.0",
            "artifact_ids": ["EDITORIAL_PACKAGE_SYNTHETIC"],
            "editorial_package_status": "APPROVED_FOR_PHASE_B",
            "channel_id": "GLOBAL_DOSSIERS_TEST_CHANNEL",
            "language": "en-US",
            "thesis": {"text": "Synthetic test thesis"},
            "dossier": {"id": "DOSSIER_SYNTHETIC"},
            "sources": [{"source_id": "SRC_TEST"}],
            "claim_ledger": {"claims": ["synthetic claim"]},
            "chronology": {"events": ["synthetic event"]},
            "chapters": [{"chapter_id": "CH001"}],
            "approved_script": {"text": "Synthetic script"},
            "visual_brief": {"direction": "Synthetic test only"},
            "audio_locked": True,
            "audio_sha256": hashlib.sha256(audio.read_bytes()).hexdigest(),
            "audio_hashes": chapter_hashes,
            "whisperx_alignment": whisperx_reference,
            "audio_duration_seconds": 4.0,
        }
        handoff_path = root / "handoff" / "a_to_b_handoff.json"
        handoff_path.parent.mkdir(parents=True, exist_ok=True)
        handoff_path.write_text(json.dumps(handoff, indent=2), encoding="utf-8")

        config = {
            "project_id": "GLOBAL_DOSSIERS_TEST",
            "episode_id": "SYNTHETIC_EPISODE",
            "visual_model_id": "MIXED_MEDIA_MOTION_GRAPHICS",
            "visual_module_ids": ["FLAT_VECTOR_2D"],
            "editorial_gate": {
                "status": "APPROVED", "approved_by": "TEST_FIXTURE",
                "approved_at_utc": "2026-12-01T00:00:00Z",
            },
            "audio_gate": {
                "status": "LOCKED", "approved_by": "TEST_FIXTURE",
                "approved_at_utc": "2026-12-01T00:00:00Z",
            },
            "visual_plan_gate": {
                "status": "APPROVED", "approved_by": "TEST_FIXTURE",
                "approved_at_utc": "2026-12-01T00:00:00Z",
            },
            "handoff_gate": {
                "status": "APPROVED", "approved_by": "TEST_FIXTURE",
                "approved_at_utc": "2026-12-01T00:00:00Z",
            },
            "chapters": [{
                "chapter_id": "CH001", "audio_path": "narration/chapter_001.wav",
            }],
            "test_fixture": True,
        }
        visual_specs = root / "planning" / "visual_specs"
        visual_specs.mkdir(parents=True, exist_ok=True)
        for scene_id, composition_id in (("SC001", "COMP001"), ("SC002", "COMP002")):
            (visual_specs / f"{composition_id}.json").write_text(json.dumps({
                "scene_id": scene_id,
                "composition_id": composition_id,
                "composition_type": "MIXED_MEDIA_COMPOSITION",
                "layers": [
                    {"id": "background", "z_index": 0, "type": "background"},
                    {"id": "evidence", "z_index": 1, "type": "asset", "asset_id": "AS001"},
                ],
                "keyframes": [{"time": 0.0, "property": "opacity", "value": 1.0}],
                "camera": {"family": "STATIC", "movement": "none"},
                "motion": {"family": "HOLD", "style": "hold"},
                "transition": {"family": "CUT", "duration_seconds": 0.0},
            }, ensure_ascii=False, indent=2), encoding="utf-8")
        return root, config

    def test_dry_run_is_read_only_and_reports_shared_asset_links(self):
        with tempfile.TemporaryDirectory() as folder:
            root, config = self.make_source(Path(folder) / "source")
            before = {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in root.rglob("*") if p.is_file()}
            result = audit_phase_b_source(root, config)
            after = {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                     for p in root.rglob("*") if p.is_file()}
            self.assertEqual(result["status"], "SYNTHETIC_TEST_READY")
            self.assertEqual(result["shared_asset_links"], 1)
            self.assertEqual(before, after)

    def test_legacy_export_without_structured_visual_specs_omits_visual_handoff_index(self):
        with tempfile.TemporaryDirectory() as folder:
            source, config = self.make_source(Path(folder) / "source")
            shutil.rmtree(source / "planning" / "visual_specs")
            output = Path(folder) / "legacy_delivery.zip"
            export_phase_b_to_vox_delivery(source, config, output)
            with zipfile.ZipFile(output, "r") as archive:
                manifest = json.loads(archive.read("delivery_manifest.json").decode("utf-8"))
                self.assertFalse(manifest["structured_visual_execution"])
                self.assertNotIn("visual_handoff_index_path", manifest)
                self.assertNotIn("vox_source/plans/VISUAL_HANDOFF_INDEX.json", archive.namelist())

    def test_export_builds_valid_delivery_and_explicit_shared_asset_link(self):
        with tempfile.TemporaryDirectory() as folder:
            root, config = self.make_source(Path(folder) / "source")
            audio_before = hashlib.sha256((root / "narration" / "chapter_001.wav").read_bytes()).hexdigest()
            image_before = hashlib.sha256((root / "assets" / "shared-image.png").read_bytes()).hexdigest()
            output = Path(folder) / "out" / "delivery.zip"
            result = export_phase_b_to_vox_delivery(root, config, output)
            self.assertEqual(audio_before, hashlib.sha256((root / "narration" / "chapter_001.wav").read_bytes()).hexdigest())
            self.assertEqual(image_before, hashlib.sha256((root / "assets" / "shared-image.png").read_bytes()).hexdigest())
            self.assertEqual(result["status"], "SYNTHETIC_TEST_PACKAGE_VALIDATED")
            self.assertTrue(output.is_file())
            with zipfile.ZipFile(output) as archive:
                self.assertEqual(archive.getinfo("narration/CH001.wav").compress_type, zipfile.ZIP_STORED)
                self.assertEqual(archive.getinfo("assets/AS001.png").compress_type, zipfile.ZIP_STORED)
                self.assertEqual(archive.getinfo("delivery_manifest.json").compress_type, zipfile.ZIP_DEFLATED)
            extracted = Path(folder) / "extracted"
            delivery_root, archive_hash = extract_delivery_zip(output, extracted)
            delivery = validate_delivery(delivery_root, archive_sha256=archive_hash,
                                         require_audio_hash=True, probe_audio=False, allow_synthetic_test_fixture=True)
            manifest = json.loads((delivery_root / "delivery_manifest.json").read_text(encoding="utf-8"))
            audit = json.loads((delivery_root / "handoff_audit.json").read_text(encoding="utf-8"))
            self.assertEqual(audit["classification"], "SYNTHETIC_TEST_ONLY_NOT_A_REAL_EPISODE")
            self.assertNotIn(b"\\r\\n", (delivery_root / "delivery_manifest.json").read_bytes())
            self.assertNotIn(b"\\r\\n", (delivery_root / "handoff_audit.json").read_bytes())
            self.assertNotIn("source_audio_path", manifest["chapters"][0])
            self.assertEqual(manifest["channel_id"], "GLOBAL_DOSSIERS_TEST_CHANNEL")
            self.assertEqual(manifest["source_handoff_id"], "HANDOFF_SYNTHETIC_A_B")
            self.assertTrue((delivery_root / "handoff" / "a_to_b_handoff.json").is_file())
            self.assertEqual(delivery.report.scene_count, 2)
            self.assertTrue(delivery.report.synthetic_test_fixture)
            self.assertFalse(delivery.report.rights_clearance_gate_passed)
            self.assertEqual(delivery.report.visual_handoff_status, "COMPLETE")
            self.assertTrue(delivery.report.visual_handoff_ready)
            visual_index_path = delivery_root / manifest["visual_handoff_index_path"]
            visual_index = json.loads(visual_index_path.read_text(encoding="utf-8"))
            self.assertEqual(visual_index["summary"]["complete_spec_count"], 2)
            with (delivery_root / "planning" / "scene_plan.csv").open(
                "r", encoding="utf-8-sig", newline=""
            ) as stream:
                scene_rows = list(csv.DictReader(stream))
            self.assertEqual(scene_rows[0]["visual_spec_path"], "COMP001.json")
            self.assertTrue(
                (delivery_root / manifest["visual_specs_dir"] / scene_rows[0]["visual_spec_path"]).is_file()
            )
            self.assertEqual(
                audit["visual_handoff_index_sha256"],
                hashlib.sha256(visual_index_path.read_bytes()).hexdigest(),
            )
            self.assertEqual(delivery.report.asset_count, 1)
            self.assertEqual(delivery.scenes[0]["narration_ref"], "SEG001")
            self.assertEqual(delivery.scenes[1]["narration_ref"], "SEG002")
            with (delivery_root / "planning" / "asset_scene_links.csv").open(
                encoding="utf-8", newline=""
            ) as stream:
                links = list(csv.DictReader(stream))
            self.assertEqual(links, [{"asset_id": "AS001", "scene_id": "SC002"}])
            self.assertTrue((delivery_root / "vox_source" / "plans" / "scene_plan.csv").is_file())
            self.assertTrue((delivery_root / "vox_source" / "plans" / "asset_manifest.csv").is_file())
            self.assertTrue((delivery_root / "vox_source" / "approvals" / "image_approvals.csv").is_file())
            self.assertTrue((delivery_root / "vox_source" / "research" / "source_register.csv").is_file())
            self.assertTrue((delivery_root / "vox_source" / "inputs" / "transcript_timestamps.csv").is_file())
            self.assertTrue((delivery_root / "vox_source" / "phase_b_planning" / "continuity_register_v2.csv").is_file())
            animation_sidecar = delivery_root / "vox_source" / "plans" / "animation_plan.csv"
            self.assertTrue(animation_sidecar.is_file())
            with animation_sidecar.open(encoding="utf-8-sig", newline="") as stream:
                animation_rows = list(csv.DictReader(stream))
            self.assertEqual(animation_rows[0]["action"], "SYNTHETIC_TEST: reveal network lines progressively")
            artifact_dir = os.environ.get("VOX_EXPORT_TEST_ARTIFACT_DIR")
            if artifact_dir:
                target_dir = Path(artifact_dir)
                target_dir.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(output, target_dir / "vox-bc-export-synthetic.zip")

    def test_export_is_deterministic_for_unchanged_source(self):
        with tempfile.TemporaryDirectory() as folder:
            root, config = self.make_source(Path(folder) / "source")
            first = Path(folder) / "one.zip"
            second = Path(folder) / "two.zip"
            export_phase_b_to_vox_delivery(root, config, first)
            export_phase_b_to_vox_delivery(root, config, second)
            self.assertEqual(hashlib.sha256(first.read_bytes()).hexdigest(),
                             hashlib.sha256(second.read_bytes()).hexdigest())

    def test_unknown_visual_function_blocks_export(self):
        with tempfile.TemporaryDirectory() as folder:
            root, config = self.make_source(Path(folder) / "source")
            path = root / "planning" / "scene_plan_v2.csv"
            text = path.read_text(encoding="utf-8").replace("EVIDENCE", "ILLUSTRATE")
            path.write_text(text, encoding="utf-8")
            result = audit_phase_b_source(root, config)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertTrue(any("unknown visual_function" in e for e in result["errors"]))

    def test_unknown_visual_method_blocks_export(self):
        with tempfile.TemporaryDirectory() as folder:
            root, config = self.make_source(Path(folder) / "source")
            path = root / "planning" / "scene_plan_v2.csv"
            text = path.read_text(encoding="utf-8").replace("ILLUSTRATION", "AI_IMAGE")
            path.write_text(text, encoding="utf-8")
            result = audit_phase_b_source(root, config)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertTrue(any("unknown visual_method" in e for e in result["errors"]))

    def test_unknown_motion_type_blocks_export(self):
        with tempfile.TemporaryDirectory() as folder:
            root, config = self.make_source(Path(folder) / "source")
            path = root / "planning" / "scene_plan_v2.csv"
            text = path.read_text(encoding="utf-8").replace("HOLD", "PAN_ZOOM")
            path.write_text(text, encoding="utf-8")
            result = audit_phase_b_source(root, config)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertTrue(any("unknown motion_type" in e for e in result["errors"]))

    def test_missing_a_to_b_handoff_blocks_export(self):
        with tempfile.TemporaryDirectory() as folder:
            root, config = self.make_source(Path(folder) / "source")
            (root / "handoff" / "a_to_b_handoff.json").unlink()
            result = audit_phase_b_source(root, config)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertTrue(any("A-to-B handoff envelope" in e for e in result["errors"]))

    def test_a_to_b_episode_mismatch_blocks_export(self):
        with tempfile.TemporaryDirectory() as folder:
            root, config = self.make_source(Path(folder) / "source")
            path = root / "handoff" / "a_to_b_handoff.json"
            payload = json.loads(path.read_text(encoding="utf-8"))
            payload["episode_id"] = "OTHER_EPISODE"
            path.write_text(json.dumps(payload), encoding="utf-8")
            result = audit_phase_b_source(root, config)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertTrue(any("episode_id does not match" in e for e in result["errors"]))

    def test_missing_channel_id_in_a_to_b_handoff_blocks_export(self):
        with tempfile.TemporaryDirectory() as folder:
            root, config = self.make_source(Path(folder) / "source")
            path = root / "handoff" / "a_to_b_handoff.json"
            payload = json.loads(path.read_text(encoding="utf-8"))
            payload["channel_id"] = ""
            path.write_text(json.dumps(payload), encoding="utf-8")
            result = audit_phase_b_source(root, config)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertTrue(any("channel_id" in e for e in result["errors"]))

    def test_missing_explicit_editorial_gate_blocks_export(self):
        with tempfile.TemporaryDirectory() as folder:
            root, config = self.make_source(Path(folder) / "source")
            config.pop("editorial_gate")
            result = audit_phase_b_source(root, config)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertTrue(any("editorial_gate" in e for e in result["errors"]))

    def test_asset_approval_hash_mismatch_blocks_export(self):
        with tempfile.TemporaryDirectory() as folder:
            root, config = self.make_source(Path(folder) / "source")
            path = root / "planning" / "image_approvals.csv"
            text = path.read_text(encoding="utf-8").replace(
                hashlib.sha256((root / "assets" / "shared-image.png").read_bytes()).hexdigest(),
                "0" * 64,
            )
            path.write_text(text, encoding="utf-8")
            result = audit_phase_b_source(root, config)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertTrue(any("approved_sha256" in e for e in result["errors"]))

    def test_narration_mismatch_blocks_export(self):
        with tempfile.TemporaryDirectory() as folder:
            root, config = self.make_source(Path(folder) / "source")
            path = root / "planning" / "transcript_timestamps.csv"
            text = path.read_text(encoding="utf-8").replace(
                "First exact sentence.", "Changed sentence."
            )
            path.write_text(text, encoding="utf-8")
            result = audit_phase_b_source(root, config)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertTrue(any("does not match" in e for e in result["errors"]))

    def test_missing_wav_blocks_export(self):
        with tempfile.TemporaryDirectory() as folder:
            root, config = self.make_source(Path(folder) / "source")
            (root / "narration" / "chapter_001.wav").unlink()
            result = audit_phase_b_source(root, config)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertTrue(result["errors"])

    def test_non_wav_audio_is_explicitly_rejected_in_v1(self):
        with tempfile.TemporaryDirectory() as folder:
            root, config = self.make_source(Path(folder) / "source")
            (root / "narration" / "chapter_001.wav").rename(
                root / "narration" / "chapter_001.mp3"
            )
            config["chapters"][0]["audio_path"] = "narration/chapter_001.mp3"
            result = audit_phase_b_source(root, config)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertTrue(result["errors"])

    def test_unresolved_rights_block_non_fixture_export(self):
        with tempfile.TemporaryDirectory() as folder:
            root, config = self.make_source(Path(folder) / "source")
            config.pop("test_fixture")
            result = audit_phase_b_source(root, config)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertTrue(any("unresolved license_status" in e for e in result["errors"]))

    def test_transcript_segment_outside_scene_timing_blocks_export(self):
        with tempfile.TemporaryDirectory() as folder:
            root, config = self.make_source(Path(folder) / "source")
            path = root / "planning" / "transcript_timestamps.csv"
            text = path.read_text(encoding="utf-8").replace(
                "SEG001,0,2,First exact sentence.",
                "SEG001,1,3,First exact sentence.",
            )
            path.write_text(text, encoding="utf-8")
            result = audit_phase_b_source(root, config)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertTrue(any("falls outside scene" in e for e in result["errors"]))

    def test_unassigned_transcript_segment_blocks_export(self):
        with tempfile.TemporaryDirectory() as folder:
            root, config = self.make_source(Path(folder) / "source")
            path = root / "planning" / "transcript_timestamps.csv"
            with path.open("a", encoding="utf-8") as stream:
                stream.write("CH001,SEG003,3,3.5,Unassigned extra words.\\n")
            result = audit_phase_b_source(root, config)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertTrue(any("not assigned to any scene" in e for e in result["errors"]))

    def test_existing_output_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as folder:
            root, config = self.make_source(Path(folder) / "source")
            output = Path(folder) / "delivery.zip"
            output.write_bytes(b"existing")
            with self.assertRaises(FileExistsError):
                export_phase_b_to_vox_delivery(root, config, output)
            self.assertEqual(output.read_bytes(), b"existing")


    def test_synthetic_delivery_requires_explicit_test_only_override(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root, config = self.make_source(Path(folder) / "source")
            output = Path(folder) / "out" / "delivery.zip"
            export_phase_b_to_vox_delivery(root, config, output)
            delivery_root, archive_hash = extract_delivery_zip(
                output, Path(folder) / "extracted"
            )
            with self.assertRaises(VoxDeliveryError) as caught:
                validate_delivery(
                    delivery_root,
                    archive_sha256=archive_hash,
                    require_audio_hash=True,
                    probe_audio=False,
                )
            self.assertTrue(any("Synthetic test delivery is blocked by default" in e for e in caught.exception.errors))

    def test_test_only_rights_status_cannot_pass_as_real_delivery(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root, config = self.make_source(Path(folder) / "source")
            output = Path(folder) / "out" / "delivery.zip"
            export_phase_b_to_vox_delivery(root, config, output)
            delivery_root, archive_hash = extract_delivery_zip(
                output, Path(folder) / "extracted"
            )
            audit_path = delivery_root / "handoff_audit.json"
            audit = json.loads(audit_path.read_text(encoding="utf-8"))
            audit["classification"] = "REAL_EPISODE"
            audit_path.write_text(json.dumps(audit), encoding="utf-8")
            with self.assertRaises(VoxDeliveryError) as caught:
                validate_delivery(
                    delivery_root,
                    archive_sha256=archive_hash,
                    require_audio_hash=True,
                    probe_audio=False,
                )
            self.assertTrue(any("unresolved license_status" in e for e in caught.exception.errors))


if __name__ == "__main__":
    unittest.main()
