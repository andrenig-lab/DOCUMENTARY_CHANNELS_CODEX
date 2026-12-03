import tempfile
import unittest
from pathlib import Path

from documentary_core.capabilities import (
    CapabilityRegistry, EngineCapability, EngineSelectionError,
)
from documentary_core.event_store import EventStore
from documentary_core.handoff import validate_handoff
from documentary_core.models import Approval, ArtifactRef, Channel, EditorialQuery, Episode
from documentary_core.service import CoreService, HandoffRejected
from documentary_core.states import InvalidTransition, transition
from documentary_core.validation import ValidationError, validate_artifact, validate_episode
from documentary_core.workspace import EpisodeWorkspace


class CoreTests(unittest.TestCase):
    def test_episode_validation(self):
        validate_episode(Episode("ep_001", "ch_001", "Pilot", "en-US"))
        with self.assertRaises(ValidationError):
            validate_episode(Episode("x", "ch_001", "Pilot", "en-US"))

    def test_locked_audio_requires_fingerprint_and_duration(self):
        episode = Episode("ep_001", "ch_001", "Pilot", "en-US",
                           status="AUDIO_LOCKED", audio_locked=True)
        with self.assertRaises(ValidationError):
            validate_episode(episode)
        episode.audio_artifact_id = "aud_001"
        episode.audio_sha256 = "a" * 64
        episode.audio_duration_seconds = 512.4
        validate_episode(episode)

    def test_state_transition(self):
        self.assertEqual(transition("episode", "IDEA", "PITCH_APPROVED"), "PITCH_APPROVED")
        with self.assertRaises(InvalidTransition):
            transition("episode", "AUDIO_LOCKED", "SCRIPT_DRAFT")

    def test_event_store_replay(self):
        with tempfile.TemporaryDirectory() as folder:
            store = EventStore(Path(folder) / "events.jsonl")
            event = store.append("episode", "ep_001", "EPISODE_CREATED", {"title": "Pilot"})
            replay = list(store.read_all())
            self.assertEqual(len(replay), 1)
            self.assertEqual(replay[0].event_id, event.event_id)

    def test_workspace_atomic_json_and_hash(self):
        with tempfile.TemporaryDirectory() as folder:
            workspace = EpisodeWorkspace(folder, "channel_1", "episode_1")
            workspace.initialize()
            path = workspace.write_json("editorial/package.json", {"version": 1})
            self.assertEqual(workspace.read_json("editorial/package.json"), {"version": 1})
            self.assertEqual(len(workspace.sha256(path)), 64)
            with self.assertRaises(ValueError):
                workspace.write_json("../escape.json", {"bad": True})

    def test_capability_selection_is_explicit_persistent_and_cost_bounded(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "registry.json"
            registry = CapabilityRegistry([
                EngineCapability("ffmpeg", frozenset({"encode", "concat"})),
                EngineCapability("premium", frozenset({"encode", "concat", "premium_render"}),
                                 cost_tier="HIGH"),
                EngineCapability("draft", frozenset({"encode"}), status="UNVERIFIED"),
            ])
            registry.save(path)
            loaded = CapabilityRegistry.load(path)
            self.assertEqual(
                loaded.select({"encode", "concat"}, preferred=["ffmpeg"]).engine_id,
                "ffmpeg",
            )
            with self.assertRaises(EngineSelectionError):
                loaded.select({"semantic_alignment"})
            with self.assertRaises(EngineSelectionError):
                loaded.select({"premium_render"}, max_cost_tier="LOW")

    def test_artifact_validation_rejects_path_traversal(self):
        artifact = ArtifactRef("asset_001", "ep_001", "image", "assets/image.png",
                                "a" * 64, "1.0.0")
        validate_artifact(artifact)
        for unsafe in ("../outside.png", "..\\outside.png", "C:\\temp\\outside.png"):
            artifact.relative_path = unsafe
            with self.assertRaises(ValidationError):
                validate_artifact(artifact)

    def test_core_service_lifecycle_and_recovery(self):
        with tempfile.TemporaryDirectory() as folder:
            core = CoreService(folder)
            core.create_channel(Channel("ch_001", "Global Dossiers", "en-US", "vox"))
            core.create_episode(Episode("ep_001", "ch_001", "Pilot", "en-US"))
            changed = core.transition_episode("ep_001", "PITCH_APPROVED", actor="user")
            self.assertEqual(changed.status, "PITCH_APPROVED")
            self.assertEqual(core.get_episode("ep_001").version, 2)
            core._record_path("episodes", "ep_001").unlink()
            recovered = core.recover_episode("ep_001")
            self.assertEqual(recovered.status, "PITCH_APPROVED")
            self.assertEqual(recovered.version, 2)

    def test_approval_is_explicit_and_logged(self):
        with tempfile.TemporaryDirectory() as folder:
            core = CoreService(folder)
            approval = Approval("approval_001", "asset", "asset_001", "APPROVED",
                                "user", "Visual review passed")
            core.record_approval(approval)
            events = core.events.for_aggregate("asset", "asset_001")
            self.assertEqual(events[0].event_type, "APPROVAL_RECORDED")

    def test_phase_handoff_requires_explicit_gates_and_persists(self):
        invalid = validate_handoff({
            "handoff_id": "handoff_001", "episode_id": "ep_001",
            "from_phase": "B", "to_phase": "C", "schema_version": "1.0.0",
            "artifact_ids": ["artifact_001"],
        })
        self.assertFalse(invalid.accepted)
        self.assertTrue(invalid.errors)
        payload = {
            "handoff_id": "handoff_003", "episode_id": "ep_001",
            "from_phase": "A", "to_phase": "B", "schema_version": "1.0.0",
            "artifact_ids": ["artifact_001"], "editorial_package_status": "APPROVED_FOR_PHASE_B",
            "channel_id": "ch_001", "language": "en-US", "thesis": "Test thesis",
            "dossier": {"ref": "dossier_001"}, "sources": ["source_001"],
            "claim_ledger": ["claim_001"], "chronology": ["event_001"],
            "chapters": ["chapter_001"], "approved_script": "approved script",
            "visual_brief": {"purpose": "visual planning"},
            "audio_locked": True, "audio_sha256": "c" * 64,
            "audio_duration_seconds": 500.0,
        }
        self.assertFalse(validate_handoff(payload).accepted)
        self.assertTrue(any("episode_root" in error for error in validate_handoff(payload).errors))
        with tempfile.TemporaryDirectory() as folder:
            core = CoreService(folder)
            with self.assertRaises(HandoffRejected):
                core.record_handoff(payload, actor="phase_a")


    def test_core_rejects_path_like_record_ids(self):
        with tempfile.TemporaryDirectory() as folder:
            core = CoreService(folder)
            with self.assertRaises(ValueError):
                core._record_path("episodes", "../outside")

    def test_editorial_query_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            core = CoreService(folder)
            core.create_channel(Channel("ch_001", "Global Dossiers", "en-US", "vox"))
            core.create_episode(Episode("ep_001", "ch_001", "Pilot", "en-US"))
            query = EditorialQuery(
                "query_001", "ep_001", "B", "A", ["claim_001"],
                "Please verify the source supporting this claim.",
            )
            core.open_editorial_query(query, actor="phase_b")
            answered = core.answer_editorial_query(
                "query_001", "The source confirms the claim.", actor="phase_a"
            )
            self.assertEqual(answered["status"], "ANSWERED")
            closed = core.close_editorial_query("query_001", actor="phase_b")
            self.assertEqual(closed["status"], "CLOSED")
            events = core.events.for_aggregate("editorial_query", "query_001")
            self.assertEqual(
                [event.event_type for event in events],
                ["ENTITY_REGISTERED", "EDITORIAL_QUERY_OPENED",
                 "EDITORIAL_QUERY_ANSWERED", "EDITORIAL_QUERY_CLOSED"],
            )

    def test_editorial_query_cannot_close_before_answer(self):
        with tempfile.TemporaryDirectory() as folder:
            core = CoreService(folder)
            core.create_channel(Channel("ch_002", "Fern Channel", "en-US", "fern"))
            core.create_episode(Episode("ep_002", "ch_002", "Pilot", "en-US"))
            query = EditorialQuery(
                "query_002", "ep_002", "C", "B", ["scene_001"],
                "The approved scene cannot be rendered with the available engine.",
            )
            core.open_editorial_query(query, actor="phase_c")
            with self.assertRaises(InvalidTransition):
                core.close_editorial_query("query_002", actor="phase_b")


if __name__ == "__main__":
    unittest.main()
