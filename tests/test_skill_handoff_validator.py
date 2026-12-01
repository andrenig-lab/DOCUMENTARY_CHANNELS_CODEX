import unittest

from scripts.validate_skill_handoff import validate_handoff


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
    def test_approved_a_to_b_handoff_is_valid(self):
        self.assertEqual(validate_handoff(make_handoff()), [])

    def test_a_to_b_requires_explicit_editorial_approval(self):
        payload = make_handoff(approval={"status": "PENDING", "approver_ref": None})
        payload["handoff_status"] = "BLOCKED"
        payload["advance_state"] = False
        payload["block_reasons"] = ["Editorial approval pending."]
        self.assertTrue(any("requires APPROVED_FOR_PHASE_B" in e for e in validate_handoff(payload)))

    def test_b_to_c_requires_approved_visual_delivery(self):
        payload = make_handoff(
            from_skill="phase-b-visual-intelligence",
            to_skill="phase-c-execution",
            owning_phase="FASE_B",
            approval={"status": "PENDING", "approver_ref": None},
            metadata={"visual_model_id": "PAPER_COLLAGE_DOCUMENTARY"}
        )
        payload["handoff_status"] = "BLOCKED"
        payload["advance_state"] = False
        payload["block_reasons"] = ["Visual plan or assets not approved."]
        self.assertTrue(any("requires APPROVED_FOR_PHASE_C" in e for e in validate_handoff(payload)))

    def test_blocked_handoff_cannot_advance_state(self):
        payload = make_handoff(handoff_status="BLOCKED", block_reasons=["Missing source audio."])
        errors = validate_handoff(payload)
        self.assertTrue(any("cannot have pending/rejected approval or unresolved" in e for e in errors))
        payload["approval"] = {"status": "PENDING", "approver_ref": None}
        payload["advance_state"] = True
        errors = validate_handoff(payload)
        self.assertTrue(any("cannot advance downstream state" in e for e in errors))

    def test_unresolved_questions_require_query_or_block(self):
        payload = make_handoff(unresolved_questions=["Which chapter audio is authoritative?"])
        self.assertTrue(any("READY handoff cannot" in e for e in validate_handoff(payload)))

    def test_global_dossiers_accepts_only_five_canonical_models(self):
        payload = make_handoff(metadata={"visual_model_id": "SIXTH_STYLE"})
        self.assertTrue(any("five canonical models" in e for e in validate_handoff(payload)))

    def test_flat_vector_is_only_a_mixed_media_module(self):
        payload = make_handoff(metadata={
            "visual_model_id": "PAPER_COLLAGE_DOCUMENTARY",
            "visual_module_id": "FLAT_VECTOR_2D"
        })
        self.assertTrue(any("only within MIXED_MEDIA" in e for e in validate_handoff(payload)))

    def test_fern_is_not_assigned_global_dossiers_model(self):
        payload = make_handoff(channel_id="FERN", metadata={
            "visual_model_id": "ARCHIVAL_INVESTIGATION"
        })
        self.assertTrue(any("must not inherit" in e for e in validate_handoff(payload)))

    def test_fern_can_have_undecided_visual_direction(self):
        payload = make_handoff(channel_id="FERN", metadata={"visual_direction_status": "NOT_DEFINED"})
        self.assertEqual(validate_handoff(payload), [])

    def test_phase_c_cannot_change_approved_narration(self):
        payload = make_handoff(
            from_skill="phase-c-execution", to_skill="render-and-qc",
            owning_phase="FASE_C",
            metadata={"attempts_to_modify_approved_narration": True}
        )
        self.assertTrue(any("cannot modify approved narration" in e for e in validate_handoff(payload)))

    def test_source_artifact_hash_must_be_valid_when_present(self):
        payload = make_handoff(source_artifacts=[{
            "artifact_id": "A1", "path": "a.json", "version": "1.0", "sha256": "bad"
        }])
        self.assertTrue(any("sha256 must be 64" in e for e in validate_handoff(payload)))

    def test_unknown_metadata_is_preserved_by_contract_design(self):
        payload = make_handoff(metadata={
            "visual_model_id": "PAPER_COLLAGE_DOCUMENTARY",
            "future_extension": {"owner": "phase_b", "value": 42}
        })
        self.assertEqual(validate_handoff(payload), [])


if __ (name__ == "__main__"):
    unittest.main()
