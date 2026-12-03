import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "ASSET_INTELLIGENCE"))
sys.path.insert(0, str(ROOT / "CORE"))
sys.path.insert(0, str(ROOT / "tests"))
import flow_image_batches as flow
from whisperx_fixtures import write_released_package


def tool_result(payload):
    return {"isError": False, "content": [{"type": "text", "text": json.dumps(payload)}]}


class FlowMcpBridgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.input = self.root / "scenes.txt"
        self.metadata = self.root / "metadata.json"
        self.journal = self.root / "journal.json"
        self.output = self.root / "output"
        self.inventory = self.root / "inventory"
        self.episode_root = self.root / "episode"
        reference, _ = write_released_package(self.episode_root, "TEST_FLOW_BRIDGE", {"CH01": "audio/CH01.wav"})
        self.whisperx_package = self.episode_root / reference["path"]
        count = 5
        self.input.write_text("INSERT ALL SCENES\n\n" + "\n\n".join(
            f"SCENE {i:03d} - A static test image for scene {i}, no text, no logos." for i in range(1, count+1))
            + "\n\n" + flow.FINAL_INSTRUCTION, encoding="utf-8")
        self.metadata.write_text(json.dumps({f"{i:03d}": {"asset_id": f"ASSET_{i:020x}", "asset_role": "TEST", "visual_model_id": "ARCHIVAL_INVESTIGATION"}
            for i in range(1, count+1)}), encoding="utf-8")
        flow.initialize_bridge(self.input, self.metadata, self.journal, episode_id="TEST_FLOW_BRIDGE",
            output_dir=self.output, inventory_dir=self.inventory, model="Nano Banana 2.1", batch_size=20, batch_sizes=[2,3],
            episode_root=self.episode_root, whisperx_package=self.whisperx_package)

    def tearDown(self): self.tmp.cleanup()

    def test_prepare_persists_submitting_before_returning_real_tool_args(self):
        request = flow.prepare_mcp_batch(self.journal, 1)
        journal = json.loads(self.journal.read_text())
        self.assertEqual([r["request_state"] for r in journal["scenes"][:2]], ["SUBMITTING", "SUBMITTING"])
        self.assertEqual([r["request_state"] for r in journal["scenes"][2:]], ["PENDING"] * 3)
        self.assertEqual(len(request["scenes"]), 2)
        self.assertTrue(all(s["type"] == "image" and s["max_credits"] == 0 and s["variants"] == 1 for s in request["scenes"]))

    def test_audio_mutation_blocks_submission_before_journal_changes(self):
        source_audio = self.episode_root / "audio/CH01.wav"
        source_audio.write_bytes(b"audio-changed-after-WhisperX")
        with self.assertRaises(RuntimeError):
            flow.prepare_mcp_batch(self.journal, 1)
        journal = json.loads(self.journal.read_text())
        self.assertEqual([r["request_state"] for r in journal["scenes"][:2]], ["PENDING", "PENDING"])

    def test_record_actual_mcp_response_and_resume_by_job_id(self):
        flow.prepare_mcp_batch(self.journal, 1)
        jobs = [{"id": "job-b", "scene": "scene-02", "prompt": "second", "status": "queued"},
                {"id": "job-a", "scene": "scene-01", "prompt": "first", "status": "running"}]
        flow.record_mcp_submission(self.journal, 1, tool_result({"jobs": jobs}))
        next_wait = flow.wait_request(self.journal, 1)
        self.assertEqual(next_wait["job_ids"], ["job-a", "job-b"])
        journal=json.loads(self.journal.read_text())
        self.assertEqual(journal["scenes"][0]["submission_evidence_source"],"flow_generate_response")
        flow.record_mcp_wait(self.journal, 1, tool_result({"finished": False, "jobs": [
            {"id": "job-b", "status": "done", "credits": 0, "files": []},
            {"id": "job-a", "status": "running", "credits": 0, "files": []}]}))
        self.assertEqual(flow.wait_request(self.journal, 1)["job_ids"], ["job-a"])

    def test_real_result_shape_with_files_finalizes_then_allows_next_batch(self):
        from PIL import Image
        flow.prepare_mcp_batch(self.journal, 1)
        scenes = flow._scenes_from_journal(json.loads(self.journal.read_text()))[:2]
        flow.record_mcp_submission(self.journal, 1, tool_result({"jobs": [
            {"id": "a", "scene": "scene-01", "prompt": scenes[0].prompt},
            {"id": "b", "scene": "scene-02", "prompt": scenes[1].prompt}]}))
        paths=[]
        for i in range(2):
            p=self.root/f"scene-{i+1:02d}.jpeg"; Image.new("RGB",(64,64),(35+70*i,50,90)).save(p,"JPEG"); paths.append(str(p))
        flow.record_mcp_wait(self.journal,1,tool_result({"finished":True,"jobs":[
            {"id":"b","status":"done","credits":0,"files":[paths[1]]},
            {"id":"a","status":"done","credits":0,"files":[paths[0]]}]}))
        final=flow.finalize_mcp_batch(self.journal,1)
        self.assertTrue((self.output/"image_generation_manifest.csv").is_file())
        csv_text=(self.output/"image_generation_manifest.csv").read_text(encoding="utf-8-sig")
        self.assertEqual(csv_text.count("PENDING_REVIEW"),5)
        self.assertTrue(all(r.get("registration_state")=="REGISTERED" for r in final["scenes"][:2]))
        request=flow.prepare_mcp_batch(self.journal,2)
        self.assertEqual(len(request["scenes"]),3)

    def test_missing_path_uses_observed_assets_then_download_response(self):
        from PIL import Image
        flow.prepare_mcp_batch(self.journal,1)
        ss=flow._scenes_from_journal(json.loads(self.journal.read_text()))[:2]
        title1="TEST_FLOW_BRIDGE_TEST_FLOW_BRIDGE-B001-scene-01"
        title2="TEST_FLOW_BRIDGE_TEST_FLOW_BRIDGE-B001-scene-02"
        flow.record_mcp_submission(self.journal,1,tool_result({"jobs":[
            {"id":"a","scene":"scene-01","prompt":ss[0].prompt},
            {"id":"b","scene":"scene-02","prompt":ss[1].prompt}]}))
        flow.record_mcp_wait(self.journal,1,tool_result({"finished":True,"jobs":[
            {"id":"a","status":"done","credits":0,"files":[],"note":f"renamed in Flow to {title1}"},
            {"id":"b","status":"done","credits":0,"files":[],"note":f"renamed in Flow to {title2}"}]}))
        flow.record_mcp_assets(self.journal,1,tool_result([{"name":title1,"kind":"image"},{"name":title2,"kind":"image"}]))
        requests=flow.prepare_mcp_downloads(self.journal,1)
        self.assertEqual([x["args"]["assets"][0] for x in requests],[title1,title2])
        self.assertEqual(requests[0]["args"]["quality"],"original")
        local=[]
        for i in range(2):
            p=self.root/f"dl-{i}.jpeg"; Image.new("RGB",(64,64),(30+80*i,25,180)).save(p,"JPEG"); local.append(p)
        for i,scene in enumerate(["001","002"]):
            flow.record_mcp_download(self.journal,1,scene,tool_result({"files":[str(local[i])]}))
        final=flow.finalize_mcp_batch(self.journal,1)
        self.assertEqual([r["request_state"] for r in final["scenes"][:2]],["VALIDATED","VALIDATED"])

    def test_ambiguous_mcp_response_is_persisted_and_never_reprepared(self):
        flow.prepare_mcp_batch(self.journal,1)
        with self.assertRaises(ValueError): flow.record_mcp_submission(self.journal,1,tool_result({"jobs":[{"id":"only-one","scene":"scene-01"}]}))
        self.assertEqual({r["request_state"] for r in json.loads(self.journal.read_text())["scenes"][:2]},{"NEEDS_REVIEW"})
        with self.assertRaises(RuntimeError): flow.prepare_mcp_batch(self.journal,1)

    def test_mcp_error_envelope_is_not_treated_as_success(self):
        flow.prepare_mcp_batch(self.journal,1)
        with self.assertRaises(RuntimeError): flow.record_mcp_submission(self.journal,1,{"isError":True,"content":[]})
        self.assertEqual({r["request_state"] for r in json.loads(self.journal.read_text())["scenes"][:2]},{"NEEDS_REVIEW"})

    def test_positive_reported_cost_blocks_journal_progression(self):
        flow.prepare_mcp_batch(self.journal,1)
        jobs=[{"id":"a","scene":"scene-01","credits":1},{"id":"b","scene":"scene-02","credits":0}]
        with self.assertRaises(RuntimeError): flow.record_mcp_submission(self.journal,1,tool_result({"jobs":jobs}))
        self.assertEqual({r["request_state"] for r in json.loads(self.journal.read_text())["scenes"][:2]},{"NEEDS_REVIEW"})


if __name__ == "__main__": unittest.main()
