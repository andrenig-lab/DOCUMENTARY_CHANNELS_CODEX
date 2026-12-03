import unittest
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "CORE"))
sys.path.insert(0, str(ROOT / "tests"))
from scripts.validate_skill_handoff import validate_handoff
from whisperx_fixtures import write_released_package


def make_handoff(**overrides):
    payload = {
        "schema_version": "1.0.0",
        "handoff_id": "HO_TEST_001",
        "episode_id": "GD_TEST_001",
        "channel_id": "GLOBAL_DOSSIERS",
        "from_skill": "phase-a-editorial",
        "to_skill": "phase-b-visual-intelligence",
        "owning_phase": "FASE_A",
        "requested_outcome": "Create a narration-led visual plan.",
        "source_artifacts": [
            {"artifact_id": "EDITORIAL_001", "path": "editorial/package.json",
             "version": "1.0.0", "sha256": "a" * 64}
        ],
        "contract_refs": ["DOCUMENTARY_CHANNELS_A_B_v1.1.0"],
        "approval": {"status": "APPROVED_FOR_PHASE_B", "approver_ref": "approval:editorial-owner"},
        "unresolved_questions": [],
        "risks": [],
        "constraints": ["Approved narration/audio is immutable."],
        "requested_output": {"artifact_type": "visual_plan", "destination": "phase_b/visual_plan.json"},
        "acceptance_criteria": ["All scenes map to approved narration segments."],
        "handoff_status": "READY",
        "block_reasons": [],
        "advance_state": True,
        "metadata": {"visual_model_id": "PAPER_COLLAGE_DOCUMENTARY"}
    }
    payload.update(overrides)
    return payload


class SkillHandoffContractTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.episode_root = Path(self.tmp.name)
        self.wx_ref, self.audio_hashes = write_released_package(
            self.episode_root, "GD_TEST_001", {"CH001": "audio/CH001.wav"})

    def tearDown(self):
        self.tmp.cleanup()

    def _make(self, **kwargs):
        payload = make_handoff(**kwargs)
        payload["metadata"].update(audio_locked=True, audio_hashes=self.audio_hashes,
                                   whisperx_alignment=self.wx_ref)
        return payload

    def _validate(self, payload):
        return validate_handoff(payload, episode_root=self.episode_root)

    def test_approved_a_to_b_handoff_is_valid(self):
        self.assertEqual(self._validate(self._make()), [])

    def test_a_to_b_requires_explicit_editorial_approval(self):
        payload = self._make(approval={"status": "PENDING", "approver_ref": None})
        payload["handoff_status"] = "BLOCKED"
        payload["advance_state"] = False
        payload["block_reasons"] = ["Editorial approval pending."]
        self.assertTrue(any("requires APPROVED_FOR_PHASE_B" in e for e in self._validate(payload)))

    def test_b_to_c_requires_approved_visual_delivery(self):
        payload = self._make(
            from_skill="phase-b-visual-intelligence",
            to_skill="phase-c-execution",
            owning_phase="FASE_B",
            approval={"status": "PENDING", "approver_ref": None},
            metadata={"visual_model_id": "PAPER_COLLAGE_DOCUMENTARY"}
        )
        payload["handoff_status"] = "BLOCKED"
        payload["advance_state"] = False
        payload["block_reasons"] = ["Visual plan or assets not approved."]
        self.assertTrue(any("requires APPROVED_FOR_PHASE_C" in e for e in self._validate(payload)))

    def test_blocked_handoff_cannot_advance_state(self):
        payload = self._make(
            handoff_status="BLOCKED",
            block_reasons=["Missing source audio."],
            advance_state=False
        )
        self.assertEqual(self._validate(payload), [])
        payload["approval"] = {"status": "PENDING", "approver_ref": None}
        payload["advance_state"] = True
        errors = self._validate(payload)
        self.assertTrue(any("cannot advance downstream state" in e for e in errors))

    def test_unresolved_questions_require_query_or_block(self):
        payload = self._make(unresolved_questions=["Which chapter audio is authoritative?"])
        self.assertTrue(any("READY handoff cannot" in e for e in self._validate(payload)))

    def test_global_dossiers_accepts_only_five_canonical_models(self):
        payload = self._make(metadata={"visual_model_id": "SIXTH_STYLE"})
        self.assertTrue(any("five canonical models" in e for e in self._validate(payload)))

    def test_flat_vector_is_only_a_mixed_media_module(self):
        payload = self._make(metadata={
            "visual_model_id": "PAPER_COLLAGE_DOCUMENTARY",
            "visual_module_id": "FLAT_VECTOR_2D"
        })
        self.assertTrue(any("only within MIXED_MEDIA" in e for e in self._validate(payload)))

    def test_fern_is_not_assigned_global_dossiers_model(self):
        payload = self._make(channel_id="FERN", metadata={
            "visual_model_id": "ARCHIVAL_INVESTIGATION"
        })
        self.assertTrue(any("must not inherit" in e for e in self._validate(payload)))

    def test_fern_can_have_undecided_visual_direction(self):
        payload = self._make(channel_id="FERN", metadata={"visual_direction_status": "NOT_DEFINED"})
        self.assertEqual(self._validate(payload), [])

    def test_phase_c_cannot_change_approved_narration(self):
        payload = self._make(
            from_skill="phase-c-execution", to_skill="render-and-qc",
            owning_phase="FASE_C",
            metadata={"attempts_to_modify_approved_narration": True}
        )
        self.assertTrue(any("cannot modify approved narration" in e for e in self._validate(payload)))

    def test_source_artifact_hash_must_be_valid_when_present(self):
        payload = self._make(source_artifacts=[{
            "artifact_id": "A1", "path": "a.json", "version": "1.0", "sha256": "bad"
        }])
        self.assertTrue(any("sha256 must be 64" in e for e in self._validate(payload)))

    def test_unknown_metadata_is_preserved_by_contract_design(self):
        payload = self._make(metadata={
            "visual_model_id": "PAPER_COLLAGE_DOCUMENTARY",
            "future_extension": {"owner": "phase_b", "value": 42}
        })
        self.assertEqual(self._validate(payload), [])


if __name__ == "__main__":
    unittest.main()
