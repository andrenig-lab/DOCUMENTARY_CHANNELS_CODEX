from __future__ import annotations

import csv
import hashlib
import json
import shutil
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from typing import Any

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))
if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from documentary_core.adapters.vox_bc_export import export_phase_b_to_vox_delivery
from documentary_core.adapters.visual_planning_v2 import adapt_scene_plan_v2_rows
from test_vox_export import VoxExportTests

from documentary_core.adapters.vox_bc_v1_1 import (
    VoxDeliveryError,
    extract_delivery_zip,
    validate_delivery,
)
from documentary_core.adapters.editorial_a_b_v1_1 import adapt_editorial_handoff_v1_1
from documentary_core.models import Channel, Episode
from documentary_core.service import CoreService
from scripts.validate_skill_handoff import validate_handoff as validate_skill_handoff
from tests.whisperx_fixtures import write_released_package
from documentary_core.adapters.editorial_a_b_v1_2 import adapt_editorial_handoff_v1_2


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_csv(path: Path, columns: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


class DocumentaryPipelineIntegrationTests(unittest.TestCase):
    """Cross-component simulation; no agent runtime, provider, or renderer is invoked."""

    episode_id = "GD_IT_001"
    channel_id = "GLOBAL_DOSSIERS"
    model_id = "ARCHIVAL_INVESTIGATION"
    narration = "The archive reveals how the decision changed the course of events."
    audio_bytes = b"synthetic-approved-audio-fixture-v1"
    image_bytes = b"synthetic-approved-image-fixture-v1"

    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.core = CoreService(self.root / "core")
        self.core.create_channel(
            Channel(self.channel_id, "Global Dossiers", "en-US", "vox")
        )
        self.core.create_episode(
            Episode(self.episode_id, self.channel_id, "Integration fixture", "en-US")
        )
        self.audio_sha256 = digest(self.audio_bytes)
        self.wx_episode_root = self.root / "phase_a"
        audio_file = self.wx_episode_root / "narration" / "CH001.wav"
        audio_file.parent.mkdir(parents=True, exist_ok=True)
        audio_file.write_bytes(self.audio_bytes)
        self.wx_reference, self.audio_hashes = write_released_package(
            self.wx_episode_root, self.episode_id, {"CH001": "narration/CH001.wav"},
            text_by_chapter={"CH001": self.narration}, duration_by_chapter={"CH001": 6.0},
        )

    def tearDown(self) -> None:
        self.temp.cleanup()

    def editorial_payload(self) -> dict[str, Any]:
        return {
            "handoff_id": "A2B_IT_001",
            "episode_id": self.episode_id,
            "from_phase": "A",
            "to_phase": "B",
            "schema_version": "1.1.0",
            "contract_version": "1.2.0",
            "artifact_ids": ["EDITORIAL_PACKAGE_IT_001", "AUDIO_CH001"],
            "editorial_package_status": "APPROVED_FOR_PHASE_B",
            "channel_id": self.channel_id,
            "language": "en-US",
            "thesis": "A documented decision produced a consequential institutional change.",
            "dossier": {"dossier_id": "DOSSIER_IT_001", "version": "1.0.0"},
            "sources": [{"source_id": "SRC_IT_001", "url": "https://example.invalid/source"}],
            "claim_ledger": [{"claim_id": "CLAIM_IT_001", "status": "SUPPORTED"}],
            "chronology": [{"event_id": "EVENT_IT_001", "date": "2020-01-01"}],
            "chapters": [{"chapter_id": "CH001", "title": "The decision"}],
            "approved_script": {"text": self.narration, "version": "1.0.0"},
            "visual_brief": {"purpose": "Show the primary archival evidence."},
            "audio_locked": True,
            "audio_sha256": self.audio_sha256,
            "audio_hashes": self.audio_hashes,
            "whisperx_alignment": self.wx_reference,
            "audio_duration_seconds": 6.0,
            "custom_editorial_extension": {"must_be_preserved": True},
        }

    def skill_handoff(
        self,
        handoff_id: str,
        channel_id: str,
        owning_phase: str,
        from_skill: str,
        to_skill: str,
        approval_status: str,
        artifact_path: str,
        artifact_hash: str,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        approved = approval_status in {
            "APPROVED", "APPROVED_FOR_PHASE_B", "APPROVED_FOR_PHASE_C"
        }
        return {
            "schema_version": "1.0.0",
            "handoff_id": handoff_id,
            "episode_id": self.episode_id,
            "channel_id": channel_id,
            "from_skill": from_skill,
            "to_skill": to_skill,
            "owning_phase": owning_phase,
            "requested_outcome": "Transfer the approved artifact to the next production stage.",
            "source_artifacts": [{
                "artifact_id": f"ART_{handoff_id}",
                "path": artifact_path,
                "version": "1.0.0",
                "sha256": artifact_hash,
            }],
            "contract_refs": ["DOCUMENTARY_CHANNELS_A_B_v1.1.0"],
            "approval": {
                "status": approval_status,
                "approver_ref": "approval:integration-fixture" if approved else None,
            },
            "unresolved_questions": [],
            "risks": [],
            "constraints": ["Approved narration/audio is immutable."],
            "requested_output": {
                "artifact_type": "visual_plan" if owning_phase == "FASE_A" else "phase_c_delivery",
                "destination": "phase_b/visual_plan" if owning_phase == "FASE_A" else "phase_c/intake",
            },
            "acceptance_criteria": ["Source artifacts and approvals remain traceable."],
            "handoff_status": "READY" if approved else "BLOCKED",
            "block_reasons": [] if approved else ["Required approval is pending."],
            "advance_state": approved,
            "metadata": metadata or {},
        }

    def build_delivery_zip(self, base: Path, asset_approval: str = "approved") -> Path:
        source = base / "delivery_source"
        audio_path = source / "narration" / "CH001.wav"
        image_path = source / "assets" / "ASSET_001.png"
        audio_path.parent.mkdir(parents=True, exist_ok=True)
        image_path.parent.mkdir(parents=True, exist_ok=True)
        audio_path.write_bytes(self.audio_bytes)
        # Transport the exact A→B WhisperX package and hash-bound artifacts.
        for artifact_dir in (self.wx_episode_root / "editorial", self.wx_episode_root / "analysis"):
            shutil.copytree(artifact_dir, source / artifact_dir.name)
        image_path.write_bytes(self.image_bytes)

        audio_hash = digest(self.audio_bytes)
        image_hash = digest(self.image_bytes)
        manifest = {
            "schema_version": "1.1.0-candidate",
            "project_id": self.channel_id,
            "episode_id": self.episode_id,
            "visual_model_id": self.model_id,
            "timestamp_basis": "CHAPTER_LOCAL_SECONDS",
            "chapters": [{
                "chapter_id": "CH001",
                "audio_path": "narration/CH001.wav",
                "duration_seconds": 6.0,
                "episode_offset_seconds": 0.0,
                "audio_sha256": audio_hash,
            }],
            "whisperx_alignment": self.wx_reference,
            "scene_plan_path": "planning/scene_plan.csv",
            "asset_manifest_path": "planning/asset_manifest.csv",
            "transcript_path": "planning/transcript_timestamps.csv",
            "visual_planning_source_path": "planning/scene_plan_v2.csv",
            "delivery_status": "approved",
        }
        (source / "delivery_manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        write_csv(source / "planning" / "scene_plan.csv", [
            "scene_id", "chapter_id", "sequence", "start_time", "end_time",
            "narration_text_exact", "visual_function", "visual_model_id",
            "asset_ids", "approval_status",
        ], [{
            "scene_id": "SC001",
            "chapter_id": "CH001",
            "sequence": "1",
            "start_time": "0.5",
            "end_time": "4.5",
            "narration_text_exact": self.narration,
            "visual_function": "EVIDENCE",
            "visual_model_id": self.model_id,
            "asset_ids": "ASSET_001",
            "approval_status": "approved",
        }])

        write_csv(source / "planning" / "asset_manifest.csv", [
            "asset_id", "scene_id", "asset_type", "relative_path",
            "approval_status", "sha256", "license_status",
        ], [{
            "asset_id": "ASSET_001",
            "scene_id": "SC001",
            "asset_type": "image",
            "relative_path": "assets/ASSET_001.png",
            "approval_status": asset_approval,
            "sha256": image_hash,
            "license_status": "verified",
        }])

        write_csv(source / "planning" / "transcript_timestamps.csv", [
            "chapter_id", "segment_id", "start_time", "end_time", "text_exact",
        ], [{
            "chapter_id": "CH001",
            "segment_id": "SEG001",
            "start_time": "0.5",
            "end_time": "4.5",
            "text_exact": self.narration,
        }])

        write_csv(source / "planning" / "approval_log.csv", [
            "approval_id", "episode_id", "scene_id", "asset_id", "stage",
            "version", "status", "reviewer", "approved_at_utc",
        ], [{
            "approval_id": "APR001",
            "episode_id": self.episode_id,
            "scene_id": "SC001",
            "asset_id": "ASSET_001",
            "stage": "visual_review",
            "version": "1",
            "status": asset_approval,
            "reviewer": "integration-fixture",
            "approved_at_utc": "2026-12-01T00:00:00Z",
        }])

        write_csv(source / "planning" / "source_register.csv", [
            "source_id", "source_type", "source_reference",
            "license_status", "verification_status",
        ], [{
            "source_id": "SRC_IT_001",
            "source_type": "archive",
            "source_reference": "Synthetic integration fixture",
            "license_status": "verified",
            "verification_status": "verified",
        }])

        (source / "handoff_audit.json").write_text(json.dumps({
            "classification": "SYNTHETIC_TEST_ONLY_NOT_A_REAL_EPISODE",
        }), encoding="utf-8")

        v2_columns = [
            "scene_id", "chapter_id", "sequence", "timestamp_basis",
            "start_time_local", "end_time_local", "narration_text_exact",
            "narration_segment_ids", "visual_function", "visual_claim",
            "evidence_required", "visual_method", "asset_ids", "composition_id",
            "visual_description", "onscreen_text", "model_id", "continuity_refs",
            "motion_type", "motion_rationale", "camera_plan", "transition",
            "image_approval_status", "animation_prompt_status", "research_status", "notes",
        ]
        write_csv(source / "planning" / "scene_plan_v2.csv", v2_columns, [{
            "scene_id": "SC001",
            "chapter_id": "CH001",
            "sequence": "1",
            "timestamp_basis": "CHAPTER_LOCAL_SECONDS",
            "start_time_local": "0.5",
            "end_time_local": "4.5",
            "narration_text_exact": self.narration,
            "narration_segment_ids": "SEG001",
            "visual_function": "EVIDENCE",
            "visual_claim": "The archival record supports the narrated claim.",
            "evidence_required": "PRIMARY_SOURCE",
            "visual_method": "DOCUMENT",
            "asset_ids": "ASSET_001",
            "composition_id": "COMP001",
            "visual_description": "A legible archival document on a neutral surface.",
            "onscreen_text": "",
            "model_id": self.model_id,
            "continuity_refs": "CONT001",
            "motion_type": "NONE",
            "motion_rationale": "Hold long enough to inspect the evidence.",
            "camera_plan": "HOLD",
            "transition": "CUT",
            "image_approval_status": "APPROVED",
            "animation_prompt_status": "NOT_REQUIRED",
            "research_status": "VERIFIED",
            "notes": "Synthetic fixture; not a real episode.",
        }])

        archive = base / "approved_delivery.zip"
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as zipped:
            for path in sorted(source.rglob("*")):
                if path.is_file():
                    zipped.write(path, path.relative_to(source).as_posix())
        return archive

    def test_approved_global_dossiers_episode_crosses_a_b_and_b_c_intake(self) -> None:
        editorial = self.editorial_payload()

        # FASE A -> FASE B: phase contract and portable Skill envelope.
        adapted = adapt_editorial_handoff_v1_2(editorial, episode_root=self.wx_episode_root)
        self.assertTrue(adapted.accepted, adapted.errors)
        self.assertEqual(adapted.source_payload, editorial)
        self.core.record_handoff(editorial, actor="phase_a", episode_root=self.wx_episode_root)

        a_to_b_skill = self.skill_handoff(
            "SKILL_A2B_IT_001", self.channel_id, "FASE_A",
            "phase-a-editorial", "phase-b-visual-intelligence",
            "APPROVED_FOR_PHASE_B", "editorial/audio/CH001.wav",
            self.audio_sha256, {"audio_locked": True, "audio_hashes": self.audio_hashes,
                                 "whisperx_alignment": self.wx_reference},
        )
        self.assertEqual(validate_skill_handoff(a_to_b_skill, episode_root=self.wx_episode_root), [])

        # FASE B: one episode-level model is locked and mapped to the delivery.
        archive = self.build_delivery_zip(self.root / "phase_b")
        extracted, archive_hash = extract_delivery_zip(
            archive, self.root / "phase_c" / "extracted"
        )
        delivery = validate_delivery(
            extracted,
            archive_sha256=archive_hash,
            require_audio_hash=True,
            probe_audio=False, allow_synthetic_test_fixture=True,
        )
        self.assertEqual(delivery.report.episode_id, self.episode_id)
        self.assertEqual(delivery.report.visual_model_id, self.model_id)
        self.assertEqual(delivery.report.scene_count, 1)
        self.assertIn("planning/scene_plan_v2.csv", delivery.report.preserved_files)
        self.assertTrue(any("advanced fields preserved" in warning for warning in delivery.report.warnings))

        # B -> C: both portable orchestration and phase delivery gates must pass.
        b_to_c_skill = self.skill_handoff(
            "SKILL_B2C_IT_001", self.channel_id, "FASE_B",
            "phase-b-visual-intelligence", "phase-c-execution",
            "APPROVED_FOR_PHASE_C", "phase_b/approved_delivery.zip",
            digest(archive.read_bytes()),
            {"visual_model_id": self.model_id, "audio_locked": True,
             "audio_hashes": self.audio_hashes,
             "whisperx_alignment": self.wx_reference},
        )
        self.assertEqual(validate_skill_handoff(b_to_c_skill, episode_root=extracted), [])

        phase_handoff = {
            "handoff_id": "B2C_IT_001",
            "episode_id": self.episode_id,
            "from_phase": "B",
            "to_phase": "C",
            "schema_version": "1.1.0",
            "contract_version": "1.2.0",
            "artifact_ids": ["APPROVED_DELIVERY_IT_001"],
            "visual_plan_status": "APPROVED",
            "visual_model_locked": True,
            "visual_model_id": self.model_id,
            "audio_locked": True,
            "audio_sha256": self.audio_sha256,
            "audio_hashes": self.audio_hashes,
            "whisperx_alignment": self.wx_reference,
            "audio_duration_seconds": 6.0,
            "scene_plan_complete": True,
            "asset_approvals_complete": True,
            "rights_review_complete": True,
        }
        self.core.record_handoff(phase_handoff, actor="phase_b", episode_root=extracted)

        self.assertEqual(
            self.core.get_entity("handoffs", "A2B_IT_001"), editorial
        )
        self.assertEqual(
            self.core.get_entity("handoffs", "B2C_IT_001"), phase_handoff
        )
        audio_after_intake = (extracted / "narration" / "CH001.wav").read_bytes()
        self.assertEqual(digest(audio_after_intake), self.audio_sha256)

    def test_b_to_c_intake_rejects_unapproved_asset(self) -> None:
        archive = self.build_delivery_zip(self.root / "blocked_asset", asset_approval="pending")
        extracted, archive_hash = extract_delivery_zip(
            archive, self.root / "blocked_asset" / "extracted"
        )
        with self.assertRaises(VoxDeliveryError):
            validate_delivery(
                extracted,
                archive_sha256=archive_hash,
                require_audio_hash=True,
                probe_audio=False, allow_synthetic_test_fixture=True,
            )

    def test_b_to_c_intake_detects_audio_mutation_after_approval(self) -> None:
        archive = self.build_delivery_zip(self.root / "mutated_audio")
        extracted, archive_hash = extract_delivery_zip(
            archive, self.root / "mutated_audio" / "extracted"
        )
        audio_path = extracted / "narration" / "CH001.wav"
        audio_path.write_bytes(b"changed-after-editorial-approval")
        with self.assertRaises(VoxDeliveryError) as caught:
            validate_delivery(
                extracted,
                archive_sha256=archive_hash,
                require_audio_hash=True,
                probe_audio=False, allow_synthetic_test_fixture=True,
            )
        self.assertTrue(any("Audio SHA-256 mismatch" in error for error in caught.exception.errors))

    def test_fern_can_remain_undefined_but_cannot_inherit_global_dossiers_model(self) -> None:
        fern_handoff = self.skill_handoff(
            "FERN_SKILL_A2B_IT_001", "FERN", "FASE_A",
            "phase-a-editorial", "phase-b-visual-intelligence",
            "APPROVED_FOR_PHASE_B", "editorial/fern_package.json",
            "b" * 64, {"visual_direction_status": "NOT_DEFINED"},
        )
        errors = validate_skill_handoff(fern_handoff)
        self.assertTrue(any("approved audio" in error for error in errors))
        self.assertTrue(any("episode_root" in error for error in errors))

        fern_handoff["metadata"]["visual_model_id"] = self.model_id
        errors = validate_skill_handoff(fern_handoff)
        self.assertTrue(any("Fern handoff must not inherit" in error for error in errors))


    def test_skill_handoff_blocks_missing_phase_approvals_and_audio_mutation(self) -> None:
        pending_a_to_b = self.skill_handoff(
            "PENDING_A2B", self.channel_id, "FASE_A",
            "phase-a-editorial", "phase-b-visual-intelligence",
            "PENDING", "editorial/package.json", "a" * 64,
        )
        errors = validate_skill_handoff(pending_a_to_b)
        self.assertTrue(any("A-to-B handoff requires" in error for error in errors))
        self.assertTrue(any("READY handoff" in error for error in errors) is False)

        pending_b_to_c = self.skill_handoff(
            "PENDING_B2C", self.channel_id, "FASE_B",
            "phase-b-visual-intelligence", "phase-c-execution",
            "PENDING", "phase_b/delivery.zip", "b" * 64,
        )
        errors = validate_skill_handoff(pending_b_to_c)
        self.assertTrue(any("B-to-C handoff requires" in error for error in errors))

        phase_c_mutation = self.skill_handoff(
            "C_MUTATION", self.channel_id, "FASE_C",
            "phase-c-execution", "phase-c-execution",
            "APPROVED", "phase_c/render.mp4", "c" * 64,
            {"attempts_to_modify_approved_narration": True},
        )
        errors = validate_skill_handoff(phase_c_mutation)
        self.assertTrue(any("cannot modify approved narration/audio" in error for error in errors))

    def test_visual_model_change_inside_episode_is_rejected(self) -> None:
        archive = self.build_delivery_zip(self.root / "model_drift")
        extracted, archive_hash = extract_delivery_zip(
            archive, self.root / "model_drift" / "extracted"
        )
        plan_path = extracted / "planning" / "scene_plan_v2.csv"
        with plan_path.open("r", encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            columns = reader.fieldnames
            rows = list(reader)
        rows[0]["model_id"] = "CARTOGRAPHIC_EDITORIAL"
        write_csv(plan_path, columns, rows)
        with self.assertRaises(VoxDeliveryError) as caught:
            validate_delivery(
                extracted, archive_sha256=archive_hash,
                require_audio_hash=True, probe_audio=False, allow_synthetic_test_fixture=True,
            )
        self.assertTrue(any("differs from the locked episode model" in error for error in caught.exception.errors))

    def test_visual_plan_text_mismatch_is_rejected(self) -> None:
        archive = self.build_delivery_zip(self.root / "text_drift")
        extracted, archive_hash = extract_delivery_zip(
            archive, self.root / "text_drift" / "extracted"
        )
        plan_path = extracted / "planning" / "scene_plan_v2.csv"
        with plan_path.open("r", encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            columns = reader.fieldnames
            rows = list(reader)
        rows[0]["narration_text_exact"] = "This text does not match the approved narration."
        write_csv(plan_path, columns, rows)
        with self.assertRaises(VoxDeliveryError) as caught:
            validate_delivery(
                extracted, archive_sha256=archive_hash,
                require_audio_hash=True, probe_audio=False, allow_synthetic_test_fixture=True,
            )
        self.assertTrue(any("narration_text_exact" in error for error in caught.exception.errors))

    def test_zip_path_traversal_is_rejected_before_extraction(self) -> None:
        archive = self.root / "unsafe.zip"
        with zipfile.ZipFile(archive, "w") as zipped:
            zipped.writestr("../outside.txt", "must not escape")
        with self.assertRaises(ValueError):
            extract_delivery_zip(archive, self.root / "unsafe_extracted")
        self.assertFalse((self.root / "outside.txt").exists())


    def test_integrated_synthetic_a_b_visual_planning_export_and_b_c_flow(self) -> None:
        """Exercise the repository adapters/contracts as one synthetic episode flow.

        This is not an agent-runtime, external-provider, exact external Preflight,
        renderer, or real-episode test.
        """
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            fixture_source, config = VoxExportTests().make_source(root / "phase_b_source")
            handoff_path = fixture_source / "handoff" / "a_to_b_handoff.json"
            editorial = json.loads(handoff_path.read_text(encoding="utf-8"))
            episode_id = editorial["episode_id"]
            channel_id = editorial["channel_id"]
            model_id = config["visual_model_id"]
            audio_path = fixture_source / "narration" / "chapter_001.wav"
            audio_hash = digest(audio_path.read_bytes())

            # FASE A -> FASE B: validate the approved editorial contract and preserve it.
            adapted = adapt_editorial_handoff_v1_2(editorial, episode_root=fixture_source)
            self.assertTrue(adapted.accepted, adapted.errors)
            self.assertEqual(adapted.source_payload, editorial)
            self.assertEqual(adapted.envelope["audio_hashes"], editorial["audio_hashes"])

            core = CoreService(root / "core")
            core.create_channel(Channel(channel_id, "Global Dossiers Test", "en-US", "vox"))
            core.create_episode(Episode(episode_id, channel_id, "Synthetic integration", "en-US"))
            core.record_handoff(editorial, actor="phase_a", episode_root=fixture_source)

            def skill_transfer(
                handoff_id: str,
                from_skill: str,
                to_skill: str,
                owning_phase: str,
                approval_status: str,
                artifact_path: str,
                artifact_hash: str,
            ) -> dict[str, Any]:
                return {
                    "schema_version": "1.0.0",
                    "handoff_id": handoff_id,
                    "episode_id": episode_id,
                    "channel_id": channel_id,
                    "from_skill": from_skill,
                    "to_skill": to_skill,
                    "owning_phase": owning_phase,
                    "requested_outcome": "Transfer the approved synthetic artifact to the next phase.",
                    "source_artifacts": [{
                        "artifact_id": f"ART_{handoff_id}",
                        "path": artifact_path,
                        "version": "1.0.0",
                        "sha256": artifact_hash,
                    }],
                    "contract_refs": ["DOCUMENTARY_CHANNELS_A_B_v1.1.0", "VOX_B_C_v1.1.0"],
                    "approval": {
                        "status": approval_status,
                        "approver_ref": "approval:SYNTHETIC_TEST_FIXTURE",
                    },
                    "unresolved_questions": [],
                    "risks": [],
                    "constraints": ["Approved narration/audio is immutable."],
                    "requested_output": {
                        "artifact_type": "visual_plan" if owning_phase == "FASE_A" else "phase_c_delivery",
                        "destination": "phase_b/visual_plan" if owning_phase == "FASE_A" else "phase_c/intake",
                    },
                    "acceptance_criteria": ["Preserve source artifact identity and approval state."],
                    "handoff_status": "READY",
                    "block_reasons": [],
                    "advance_state": True,
                    "metadata": {"synthetic_fixture": True, "visual_model_id": model_id,
                                 "audio_locked": True, "audio_hashes": editorial["audio_hashes"],
                                 "whisperx_alignment": editorial["whisperx_alignment"]},
                }

            a_to_b_skill = skill_transfer(
                "SKILL_A2B_SYNTHETIC",
                "phase-a-editorial",
                "phase-b-visual-intelligence",
                "FASE_A",
                "APPROVED_FOR_PHASE_B",
                "handoff/a_to_b_handoff.json",
                digest(handoff_path.read_bytes()),
            )
            self.assertEqual(validate_skill_handoff(a_to_b_skill, episode_root=fixture_source), [])

            # FASE B: run the actual Visual Planning v2 adapter on the source scene plan.
            with (fixture_source / "planning" / "scene_plan_v2.csv").open(
                encoding="utf-8", newline=""
            ) as stream:
                source_scenes = list(csv.DictReader(stream))
            visual_plan = adapt_scene_plan_v2_rows(
                source_scenes, model_id, {"CH001": 4.0}
            )
            self.assertEqual(visual_plan.errors, [])
            self.assertEqual(len(visual_plan.rows), 2)
            self.assertEqual(
                [row["narration_ref"] for row in visual_plan.rows],
                ["SEG001", "SEG002"],
            )
            self.assertTrue(visual_plan.preserved_uninterpreted_fields)

            # FASE B -> FASE C: export through the real repository exporter.
            delivery_zip = root / "phase_c" / "synthetic_delivery.zip"
            export_result = export_phase_b_to_vox_delivery(
                fixture_source, config, delivery_zip
            )
            self.assertEqual(export_result["status"], "SYNTHETIC_TEST_PACKAGE_VALIDATED")
            self.assertTrue(delivery_zip.is_file())

            extracted, archive_hash = extract_delivery_zip(
                delivery_zip, root / "phase_c" / "extracted"
            )
            delivery = validate_delivery(
                extracted,
                archive_sha256=archive_hash,
                require_audio_hash=True,
                probe_audio=False, allow_synthetic_test_fixture=True,
            )
            self.assertEqual(delivery.report.episode_id, episode_id)
            self.assertEqual(delivery.report.visual_model_id, model_id)
            self.assertEqual(delivery.report.scene_count, 2)
            self.assertEqual(
                [scene["narration_ref"] for scene in delivery.scenes],
                ["SEG001", "SEG002"],
            )

            b_to_c_skill = skill_transfer(
                "SKILL_B2C_SYNTHETIC",
                "phase-b-visual-intelligence",
                "phase-c-execution",
                "FASE_B",
                "APPROVED_FOR_PHASE_C",
                "phase_c/synthetic_delivery.zip",
                digest(delivery_zip.read_bytes()),
            )
            self.assertEqual(validate_skill_handoff(b_to_c_skill, episode_root=extracted), [])

            phase_handoff = {
                "handoff_id": "B2C_SYNTHETIC",
                "episode_id": episode_id,
                "from_phase": "B",
                "to_phase": "C",
                "schema_version": "1.1.0",
                "contract_version": "1.2.0",
                "artifact_ids": ["SYNTHETIC_DELIVERY"],
                "visual_plan_status": "APPROVED",
                "visual_model_locked": True,
                "visual_model_id": model_id,
                "audio_locked": True,
                "audio_sha256": audio_hash,
                "audio_hashes": editorial["audio_hashes"],
                "whisperx_alignment": editorial["whisperx_alignment"],
                "audio_duration_seconds": 4.0,
                "scene_plan_complete": True,
                "asset_approvals_complete": True,
                "rights_review_complete": True,
            }
            core.record_handoff(phase_handoff, actor="phase_b", episode_root=extracted)

            self.assertEqual(core.get_entity("handoffs", editorial["handoff_id"]), editorial)
            self.assertEqual(core.get_entity("handoffs", "B2C_SYNTHETIC"), phase_handoff)
            self.assertEqual(digest(audio_path.read_bytes()), audio_hash)
            self.assertEqual(
                digest((extracted / "narration" / "CH001.wav").read_bytes()),
                audio_hash,
            )



if __name__ == "__main__":
    unittest.main()
