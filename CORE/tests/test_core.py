import tempfile
import unittest
from pathlib import Path

from documentary_core.capabilities import (
    CapabilityRegistry, EngineCapability, EngineSelectionError,
)
from documentary_core.event_store import EventStore
from documentary_core.models import ArtifactRef, Episode
from documentary_core.states import InvalidTransition, transition
from documentary_core.validation import (
    ValidationError, validate_artifact, validate_episode,
)
from documentary_core.workspace import EpisodeWorkspace


class CoreTests(unittest.TestCase):
    def test_episode_validation(self):
        episode = Episode("ep_001", "ch_001", "Pilot", "en-US")
        validate_episode(episode)
        with self.assertRaises(ValidationError):
            validate_episode(Episode("x", "ch_001", "Pilot", "en-US"))

    def test_audio_lock_guard(self):
        episode = Episode("ep_001", "ch_001", "Pilot", "en-US",
                          status="IDEA", audio_locked=True)
        with self.assertRaises(ValidationError):
            validate_episode(episode)

    def test_state_transition(self):
        self.assertEqual(transition("episode", "IDEA", "PITCH_APPROVED"),
                         "PITCH_APPROVED")
        with self.assertRaises(InvalidTransition):
            transition("episode", "AUDIO_LOCKED", "SCRIPT_DRAFT")

    def test_event_store_replay(self):
        with tempfile.TemporaryDirectory() as folder:
            store = EventStore(Path(folder) / "events.jsonl")
            event = store.append("episode", "ep_001", "EPISODE_CREATED",
                                 {"title": "Pilot"})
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

    def test_capability_selection_is_explicit(self):
        registry = CapabilityRegistry([
            EngineCapability("ffmpeg", frozenset({"encode", "concat"})),
            EngineCapability("draft", frozenset({"encode"}), status="UNVERIFIED"),
        ])
        selected = registry.select({"encode", "concat"}, preferred=["ffmpeg"])
        self.assertEqual(selected.engine_id, "ffmpeg")
        with self.assertRaises(EngineSelectionError):
            registry.select({"semantic_alignment"})

    def test_artifact_validation(self):
        artifact = ArtifactRef(
            "asset_001", "ep_001", "image", "assets/image.png",
            "a" * 64, "1.0.0",
        )
        validate_artifact(artifact)
        artifact.relative_path = "../outside.png"
        with self.assertRaises(ValidationError):
            validate_artifact(artifact)


if __name__ == "__main__":
    unittest.main()