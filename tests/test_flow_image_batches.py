import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "ASSET_INTELLIGENCE"))
sys.path.insert(0, str(ROOT / "CORE"))
sys.path.insert(0, str(ROOT / "tests"))

import flow_image_batches as flow
import asset_intelligence as ai
from whisperx_fixtures import write_released_package


def scenes(count=3):
    text = "INSERT ALL SCENES\n\n" + "\n\n".join(
        f"SCENE {i:03d} - Self-contained English prompt {i}, archival still, no motion." for i in range(1, count + 1))
    text += "\n\n" + flow.FINAL_INSTRUCTION
    metadata = {f"{i:03d}": {"asset_id": f"ASSET_{i:03d}", "asset_role": "HERO", "visual_model_id": "ARCHIVAL_INVESTIGATION"} for i in range(1, count + 1)}
    return flow.parse_insert_all_scenes(text, "EP_TEST", metadata)


def image_file(path):
    from PIL import Image
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (2, 2), (24, 40, 80)).save(path, format="JPEG")
    return path


class FlowImageBatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.episode_root = self.root / "episode"
        _, _ = write_released_package(self.episode_root, "EP_TEST", {"CH01": "audio/CH01.wav"})
        self.whisperx_package = self.episode_root / "analysis/whisperx_alignment_package.json"

    def _runner(self, journal, output, submit, wait, download, model):
        return flow.FlowBatchOrchestrator(journal, output, submit, wait, download, model,
            episode_root=self.episode_root, whisperx_package=self.whisperx_package)

    def tearDown(self): self.tmp.cleanup()

    def test_150_scenes_make_eight_batches_of_twenty(self):
        batches = flow.make_batches(scenes(150))
        self.assertEqual(len(batches), 8)
        self.assertEqual([len(x) for x in batches], [20] * 7 + [10])

    def test_last_batch_is_partial(self):
        self.assertEqual(len(flow.make_batches(scenes(21))[1]), 1)

    def test_prompts_are_preserved_exactly(self):
        parsed = scenes(1)[0]
        self.assertEqual(parsed.prompt, "Self-contained English prompt 1, archival still, no motion.")

    def test_scene_and_asset_ids_are_preserved(self):
        one = scenes(1)[0]
        self.assertEqual((one.scene_id, one.asset_id), ("001", "ASSET_001"))

    def test_provider_limit_reduces_operational_batch_size(self):
        self.assertEqual([len(x) for x in flow.make_batches(scenes(5), provider_limit=2)], [2, 2, 1])

    def test_request_is_static_image_nano_banana_one_variant_zero_cap(self):
        req = flow.flow_request("P", scenes(1), "Nano Banana 2.1")
        self.assertEqual(req["scenes"][0]["type"], "image")
        self.assertEqual(req["scenes"][0]["variants"], 1)
        self.assertEqual(req["scenes"][0]["max_credits"], 0)
        self.assertNotIn("narration", req)
        self.assertNotIn("video", req["scenes"][0])

    def test_non_nano_model_is_rejected(self):
        with self.assertRaises(ValueError): flow.flow_request("P", scenes(1), "Veo")

    def test_job_mapping_uses_scene_id_not_completion_order(self):
        ss = scenes(2)
        jobs = [{"id": "j2", "scene": "scene-02"}, {"id": "j1", "scene": "scene-01"}]
        mapped = flow._match_jobs(ss, jobs)
        self.assertEqual(mapped["001"]["id"], "j1")
        self.assertEqual(mapped["002"]["id"], "j2")

    def test_ambiguous_job_mapping_fails_closed(self):
        with self.assertRaises(ValueError): flow._match_jobs(scenes(1), [{"id": "j1", "scene": "other"}])

    def _provider(self, no_files=False):
        source = image_file(self.root / "provider" / "image.jpg")
        counts = {"submit": 0, "wait": 0, "download": 0}
        def submit(project, scenes):
            counts["submit"] += 1
            return {"jobs": [{"id": f"job-{i:02d}", "scene": f"scene-{i:02d}", "prompt": s["prompt"]}
                              for i, s in enumerate(scenes, 1)]}
        def wait(job_ids):
            counts["wait"] += 1
            jobs = [{"id": jid, "status": "done", "files": [] if no_files else [str(source)], "credits": 0}
                    for jid in reversed(job_ids)]
            return {"jobs": jobs}
        def download(assets, project, quality):
            counts["download"] += 1
            return {"files": [str(source)]}
        return submit, wait, download, counts

    def test_association_and_copy_by_job_id(self):
        submit, wait, dl, _ = self._provider()
        result = self._runner(self.root / "journal.json", self.root / "out", submit, wait, dl, "Nano Banana 2.1").run("EP_TEST", scenes(2))
        self.assertEqual([r["job_id"] for r in result["scenes"]], ["job-01", "job-02"])

    def test_partial_download_uses_flow_download_fallback(self):
        submit, wait, dl, count = self._provider(no_files=True)
        result = self._runner(self.root / "j.json", self.root / "out", submit, wait, dl, "Nano Banana 2.1").run("EP_TEST", scenes(1))
        self.assertEqual(count["download"], 1)
        self.assertEqual(result["scenes"][0]["request_state"], "VALIDATED")

    def test_resume_after_completed_validation_does_not_resubmit(self):
        submit, wait, dl, count = self._provider()
        journal = self.root / "j.json"
        self._runner(journal, self.root / "out", submit, wait, dl, "Nano Banana 2.1").run("EP_TEST", scenes(1))
        self._runner(journal, self.root / "out", lambda **kw: self.fail("duplicate submit"), wait, dl, "Nano Banana 2.1").run("EP_TEST", scenes(1))
        self.assertEqual(count["submit"], 1)

    def test_ambiguous_submit_is_not_retried(self):
        journal = self.root / "j.json"
        def broken(**kw): raise TimeoutError("uncertain submit")
        runner = self._runner(journal, self.root / "out", broken, lambda **kw: {}, lambda **kw: {}, "Nano Banana 2.1")
        with self.assertRaises(TimeoutError): runner.run("EP_TEST", scenes(1))
        with self.assertRaises(RuntimeError): runner.run("EP_TEST", scenes(1))

    def test_interrupted_wait_resumes_existing_job_without_regeneration(self):
        submit, _, dl, count = self._provider()
        journal = self.root / "j.json"
        def interrupted(**kw): raise TimeoutError("wait interrupted")
        with self.assertRaises(TimeoutError): self._runner(journal, self.root / "out", submit, interrupted, dl, "Nano Banana 2.1").run("EP_TEST", scenes(1))
        source = image_file(self.root / "resume.jpg")
        wait = lambda job_ids: {"jobs": [{"id": job_ids[0], "status": "done", "files": [str(source)], "credits": 0}]}
        self._runner(journal, self.root / "out", lambda **kw: self.fail("must resume existing job"), wait, dl, "Nano Banana 2.1").run("EP_TEST", scenes(1))
        self.assertEqual(count["submit"], 1)

    def test_ambiguous_download_is_not_repeated_automatically(self):
        submit, wait, _, _ = self._provider(no_files=True)
        journal = self.root / "j.json"
        def broken_download(**kw): raise TimeoutError("download response lost")
        with self.assertRaises(TimeoutError): self._runner(journal, self.root / "out", submit, wait, broken_download, "Nano Banana 2.1").run("EP_TEST", scenes(1))
        with self.assertRaises(RuntimeError): self._runner(journal, self.root / "out", submit, wait, lambda **kw: self.fail("duplicate download"), "Nano Banana 2.1").run("EP_TEST", scenes(1))

    def test_failed_provider_job_is_not_automatically_resubmitted(self):
        submit, _, dl, count = self._provider()
        journal = self.root / "j.json"
        failed_wait = lambda job_ids: {"jobs": [{"id": job_ids[0], "status": "failed", "files": []}]}
        with self.assertRaises(RuntimeError): self._runner(journal, self.root / "out", submit, failed_wait, dl, "Nano Banana 2.1").run("EP_TEST", scenes(1))
        with self.assertRaises(RuntimeError): self._runner(journal, self.root / "out", lambda **kw: self.fail("no retry"), failed_wait, dl, "Nano Banana 2.1").run("EP_TEST", scenes(1))
        self.assertEqual(count["submit"], 1)

    def test_failed_later_batch_preserves_prior_batch(self):
        ss = scenes(2); count = 0
        source = image_file(self.root / "source.jpg")
        def submit(project, scenes):
            nonlocal count; count += 1
            if count == 2: raise RuntimeError("batch two failure")
            return {"jobs": [{"id": "j", "scene": "scene-01", "prompt": scenes[0]["prompt"]}]}
        def wait(job_ids): return {"jobs": [{"id": "j", "status": "done", "files": [str(source)]}]}
        with self.assertRaises(RuntimeError): self._runner(self.root / "j.json", self.root / "out", submit, wait, lambda **kw: {}, "Nano Banana").run("EP_TEST", ss, batch_size=1)
        state = json.loads((self.root / "j.json").read_text())
        self.assertEqual(state["scenes"][0]["request_state"], "VALIDATED")
        self.assertEqual(state["scenes"][1]["request_state"], "NEEDS_REVIEW")

    def test_rename_uses_real_extension_and_official_fields(self):
        self.assertEqual(flow.final_name(scenes(1)[0], "JPEG"), "GD_EP_TEST_001_HERO_v001.jpg")

    def test_copy_preserves_sha256(self):
        source = image_file(self.root / "source.jpg")
        info = flow.inspect_image(source)
        target = self.root / flow.final_name(scenes(1)[0], info["format"])
        shutil = __import__("shutil"); shutil.copy2(source, target)
        self.assertEqual(flow.sha256_file(source), flow.sha256_file(target))

    def test_no_episode_sidecar_registration_is_allowed_without_core(self):
        source = image_file(self.root / "generated.jpg")
        record = ai.append_generated_image(self.root / "inventory", source, episode_id=None, scene_id=None,
            asset_id="ASSET_01234567890123456789", prompt="still life", provider="google_flow", tool="flow_generate",
            job_id="job-1", model="Nano Banana", credits_reported=0)
        self.assertIsNone(record["episode_id"])
        self.assertEqual(record["approval_status"], "PENDING_REVIEW")
        self.assertEqual(record["generation"]["generated_at_status"], "NOT_RETURNED_BY_JOB")

    def test_real_episode_core_registration_preserves_pending_and_hash(self):
        from documentary_core import Channel, CoreService, Episode
        from core_adapter import register_generated_image
        source = image_file(self.root / "episode" / "image.jpg")
        digest = flow.sha256_file(source)
        service = CoreService(self.root / "core")
        service.create_channel(Channel("CH_TEST", "Test", "en", "VP_TEST"))
        service.create_episode(Episode("EP_TEST", "CH_TEST", "Test", "en"))
        result = register_generated_image(service, "EP_TEST", "001", "ASSET_001", source, self.root / "episode",
            {"job_id": "job-1", "prompt": "test image", "sha256": digest, "provider": "google_flow", "model": "Nano Banana"})
        asset = service.get_entity("assets", result["asset_id"])
        self.assertEqual(asset["approval_status"], "PENDING_REVIEW")
        self.assertEqual(asset["sha256"], digest)
        again = register_generated_image(service, "EP_TEST", "001", "ASSET_001", source, self.root / "episode",
            {"job_id": "job-1", "prompt": "test image", "sha256": digest, "provider": "google_flow", "model": "Nano Banana"})
        self.assertEqual(again, result)

    def test_sidecar_inventory_registration_is_idempotent(self):
        source = image_file(self.root / "generated.jpg")
        kwargs = dict(episode_id=None, scene_id=None, asset_id="ASSET_01234567890123456789", prompt="still life",
            provider="google_flow", tool="flow_generate", job_id="job-1", model="Nano Banana", credits_reported=0)
        first = ai.append_generated_image(self.root / "inventory", source, **kwargs)
        second = ai.append_generated_image(self.root / "inventory", source, **kwargs)
        self.assertEqual(first, second)
        self.assertEqual(len((self.root / "inventory" / "asset_inventory.jsonl").read_text().splitlines()), 1)

    def test_animation_image_to_video_not_approved_has_no_compiled_prompt(self):
        row = {"scene_id": "001", "asset_id": "A", "motion_strategy": "IMAGE_TO_VIDEO", "sha256": "a"*64, "narrative_rationale": "Selective reveal supports the beat.",
               "approval_status": "PENDING_REVIEW", "i2v_prompt": "animate this"}
        result = flow.build_animation_manifest([row])[0]
        self.assertIsNone(result["compiled_prompt"])
        self.assertEqual(flow.compile_i2v_prompts([result]), "")

    def test_approved_i2v_compiles_with_image_hash_and_five_second_cap(self):
        row = {"scene_id": "001", "asset_id": "A", "motion_strategy": "IMAGE_TO_VIDEO", "sha256": "a"*64, "narrative_rationale": "A restrained camera move clarifies depth.",
               "approved_sha256": "a"*64, "approval_status": "APPROVED", "i2v_prompt": "A single slow camera push.", "planned_duration_seconds": 8}
        result = flow.build_animation_manifest([row])
        text = flow.compile_i2v_prompts(result)
        self.assertIn("BASE_SHA256 " + "a"*64, text)
        self.assertIn("DURATION 5s", text)

    def test_hold_strategy_produces_no_i2v_prompt(self):
        row = {"scene_id": "001", "asset_id": "A", "motion_strategy": "HOLD", "narrative_rationale": "Still evidence should remain readable.", "approval_status": "PENDING_REVIEW"}
        self.assertEqual(flow.compile_i2v_prompts(flow.build_animation_manifest([row])), "")

    def test_output_manifest_marks_pending_review(self):
        state = {"scenes": [{"sequence": 1, "scene_id": "001", "asset_id": "A", "batch_id": "B", "job_id": "J",
            "file_path": None, "format": None, "width": None, "height": None, "size_bytes": None, "sha256": None,
            "request_state": "PENDING", "download_state": "PENDING"}]}
        path = self.root / "image_generation_manifest.csv"
        flow.write_image_manifest(state, path)
        self.assertIn("PENDING_REVIEW", path.read_text(encoding="utf-8-sig"))


if __name__ == "__main__": unittest.main()
