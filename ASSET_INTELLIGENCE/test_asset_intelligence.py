import json
import importlib.util
import random
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from dataclasses import dataclass
from pathlib import Path
from unittest.mock import patch

import asset_intelligence as ai
import resolve_internet_archive as ia


class AssetIntelligenceTests(unittest.TestCase):
    def test_wikimedia_license_metadata_stays_pending(self):
        data = {"query": {"pages": [{"title": "File:Example.jpg", "imageinfo": [{
            "url": "https://upload.wikimedia.org/example.jpg", "mime": "image/jpeg",
            "extmetadata": {"LicenseShortName": {"value": "CC BY 4.0"},
                            "LicenseUrl": {"value": "https://creativecommons.org/licenses/by/4.0/"}}
        }]}]}}
        with patch.object(ai, "_get_json", return_value=data):
            result = ai.search_wikimedia("example")
        self.assertEqual(result[0].rights_status, "PENDING")
        self.assertEqual(result[0].download_url, "https://upload.wikimedia.org/example.jpg")

    def test_loc_rights_advisory_is_not_automatic_clearance(self):
        data = {"results": [{"id": "https://www.loc.gov/item/1/", "title": "Photo",
                             "rights": "No known restrictions", "image_url": ["https://tile.loc.gov/x.jpg"]}]}
        with patch.object(ai, "_get_json", return_value=data):
            result = ai.search_loc("photo")
        self.assertEqual(result[0].rights_status, "PENDING")


    def test_loc_film_thumbnail_is_not_treated_as_downloadable_footage(self):
        data = {"results": [{"id": "https://www.loc.gov/item/film1/", "title": "Film",
                             "rights_advisory": "Rights status", "image_url": ["https://tile.loc.gov/thumb.jpg"]}]}
        with patch.object(ai, "_get_json", return_value=data):
            result = ai.search_loc("film", "film-and-videos")
        self.assertEqual(result[0].media_type, "video")
        self.assertIsNone(result[0].download_url)

    def test_ia_search_returns_item_not_unverified_direct_media_url(self):
        data = {"response": {"docs": [{"identifier": "film-1", "title": "Film",
                                       "licenseurl": "https://creativecommons.org/licenses/by/4.0/"}]}}
        with patch.object(ai, "_get_json", return_value=data):
            result = ai.search_internet_archive("film")
        self.assertIsNone(result[0].download_url)
        self.assertEqual(result[0].rights_status, "PENDING")

    def test_openverse_metadata_is_candidate_only(self):
        data = {"results": [{"id": "ov-1", "title": "Archive photo", "url": "https://cdn.example.org/x.jpg",
                             "foreign_landing_url": "https://example.org/item/1", "creator": "Creator",
                             "license": "by", "license_url": "https://creativecommons.org/licenses/by/4.0/",
                             "attribution": "Creator / CC BY 4.0", "width": 200, "height": 100}]}
        with patch.object(ai, "_get_json", return_value=data):
            result = ai.search_openverse("archive photo")
        self.assertEqual(result[0].provider, "openverse")
        self.assertEqual(result[0].source_url, "https://example.org/item/1")
        self.assertEqual(result[0].rights_status, "PENDING")
        self.assertIn("Verify the license", result[0].metadata["rights_note"])
        with self.assertRaises(ValueError):
            ai._allowed(result[0].download_url)

    def test_loc_maps_and_documents_are_classified_separately(self):
        data = {"results": [{"id": "https://www.loc.gov/item/map1/", "title": "Map",
                             "rights": "Rights unknown", "image_url": ["https://tile.loc.gov/map.jpg"]}]}
        with patch.object(ai, "_get_json", return_value=data):
            map_result = ai.search_loc("map", "maps")
            doc_result = ai.search_loc("map", "manuscripts")
        self.assertEqual(map_result[0].media_type, "map")
        self.assertEqual(doc_result[0].media_type, "document")
        self.assertIsNone(map_result[0].download_url)
        self.assertIsNone(doc_result[0].download_url)

    def test_ia_texts_are_documents(self):
        data = {"response": {"docs": [{"identifier": "doc-1", "title": "Document"}]}}
        with patch.object(ai, "_get_json", return_value=data):
            result = ai.search_internet_archive("document", "texts")
        self.assertEqual(result[0].media_type, "document")

    def test_search_filters_map_and_document_catalogs(self):
        with (
            patch.object(ai, "search_wikimedia", return_value=[]),
            patch.object(ai, "search_loc", side_effect=lambda q, collection, limit: [
                ai.Candidate(collection, "loc", collection, collection, "https://www.loc.gov/item/x/",
                             {"maps": "map", "books": "document", "manuscripts": "document",
                              "film-and-videos": "video"}.get(collection, "image"))
            ]),
            patch.object(ai, "search_internet_archive", side_effect=lambda q, media_type, limit: [
                ai.Candidate(media_type, "ia", media_type, media_type, "https://archive.org/details/x",
                             {"movies": "video", "texts": "document"}.get(media_type, media_type))
            ]),
        ):
            maps = ai.search("topic", media_type="map")
            docs = ai.search("topic", media_type="document")
        self.assertTrue(maps["results"])
        self.assertTrue(all(x["media_type"] == "map" for x in maps["results"]))
        self.assertTrue(docs["results"])
        self.assertTrue(all(x["media_type"] == "document" for x in docs["results"]))

    def test_candidate_scoring_never_grants_publication_approval(self):
        scores = {"relevance": 5, "authenticity": 5, "context_match": 5,
                  "source_quality": 5, "visual_value": 5, "license_clarity": 5}
        result = ai.evaluate_candidate(scores, rights_status="PENDING")
        self.assertEqual(result["recommendation"], "STRONG_CANDIDATE")
        self.assertIn("RIGHTS_REVIEW_REQUIRED", result["blockers"])
        self.assertFalse(result["publication_eligible"])

    def test_candidate_scoring_rejects_missing_or_invalid_dimensions(self):
        with self.assertRaises(ValueError):
            ai.evaluate_candidate({"relevance": 5})
        scores = {"relevance": 5, "authenticity": 5, "context_match": 5,
                  "source_quality": 5, "visual_value": 5, "license_clarity": 8}
        with self.assertRaises(ValueError):
            ai.evaluate_candidate(scores)

    def test_search_continues_when_one_provider_fails(self):
        with patch.object(ai, "search_wikimedia", side_effect=RuntimeError("offline")), \
             patch.object(ai, "search_openverse", return_value=[]), \
             patch.object(ai, "search_loc", return_value=[]), \
             patch.object(ai, "search_internet_archive", return_value=[]):
            result = ai.search("test")
        self.assertTrue(any("offline" in warning for warning in result["warnings"]))

    def test_download_allowlist_blocks_unknown_host(self):
        with self.assertRaises(ValueError):
            ai._allowed("https://example.com/image.jpg")

    def test_download_requires_https(self):
        with self.assertRaises(ValueError):
            ai._allowed("http://archive.org/file.mp4")

    def test_inventory_never_auto_approves(self):
        candidate = ai.Candidate("C1", "loc", "1", "Photo", "https://www.loc.gov/item/1/", "image")
        with tempfile.TemporaryDirectory() as tmp:
            path = ai.append_inventory(tmp, candidate)
            row = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(row["approval_status"], "PENDING_REVIEW")
        self.assertRegex(row["asset_id"], r"^ASSET_[a-f0-9]{20}$")
        self.assertEqual(row["workflow_status"], "DISCOVERED")
        self.assertEqual(row["rights_workflow_status"], "RIGHTS_PENDING")
        self.assertEqual(row["rights"]["commercial_use"], "UNKNOWN")

    def test_asset_schema_and_demo_manifest_are_machine_readable(self):
        root = Path(__file__).resolve().parent
        schema = json.loads((root / "asset-record.schema.json").read_text(encoding="utf-8"))
        example = json.loads((root / "examples" / "asset_record.demo.json").read_text(encoding="utf-8"))
        self.assertEqual(schema["title"], "Asset Intelligence Record")
        self.assertIn("asset_id", schema["required"])
        self.assertTrue(example["synthetic_test_fixture"])
        self.assertEqual(example["rights"]["status"], "UNKNOWN")
        self.assertEqual(example["approval_status"], "PENDING_REVIEW")

    @unittest.skipUnless(importlib.util.find_spec("jsonschema"), "Optional JSON Schema validator not installed")
    def test_asset_and_document_schemas_validate(self):
        import jsonschema
        root = Path(__file__).resolve().parent
        record_schema = json.loads((root / "asset-record.schema.json").read_text(encoding="utf-8"))
        document_schema = json.loads((root / "document-index.schema.json").read_text(encoding="utf-8"))
        rights_schema = json.loads((root / "rights-review.schema.json").read_text(encoding="utf-8"))
        example = json.loads((root / "examples" / "asset_record.demo.json").read_text(encoding="utf-8"))
        for schema in (record_schema, document_schema, rights_schema):
            jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.validate(example, record_schema)

    def test_video_cut_requires_hash_bound_rights_and_derivative_permission(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "source.mp4"
            source.write_bytes(b"synthetic test video")
            rights = Path(tmp) / "rights.json"
            rights.write_text(json.dumps({"source_sha256": ai.sha256_file(source),
                                          "rights_status": "PENDING",
                                          "workflow_status": "RIGHTS_PENDING",
                                          "allowed_operations": ["derive_clip"]}), encoding="utf-8")
            with self.assertRaises(PermissionError):
                ai.cut_video_clip(source, Path(tmp) / "clip.mp4", 0, 1, rights)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg/FFprobe not installed")
    def test_video_cut_records_source_and_output_hashes_with_synthetic_fixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, output, rights = root / "source.mp4", root / "clip.mp4", root / "rights.json"
            subprocess.run([shutil.which("ffmpeg"), "-hide_banner", "-loglevel", "error", "-f", "lavfi",
                            "-i", "color=c=black:s=64x64:d=2", "-t", "2", "-c:v", "libx264",
                            "-pix_fmt", "yuv420p", str(source)], capture_output=True, check=True)
            rights.write_text(json.dumps({"source_sha256": ai.sha256_file(source),
                                          "rights_status": "CLEARED", "workflow_status": "RIGHTS_VERIFIED",
                                          "source_url": "https://example.test/synthetic-fixture",
                                          "license_name": "TEST_ONLY", "reviewed_at": "2026-12-02T00:00:00Z",
                                          "reviewer": "unit-test", "allowed_operations": ["derive_clip"],
                                          "test_fixture": True}), encoding="utf-8")
            result = ai.cut_video_clip(source, output, 0.25, 0.75, rights)
            self.assertEqual(result["source_sha256"], ai.sha256_file(source))
            self.assertEqual(result["output_sha256"], ai.sha256_file(output))
            self.assertEqual(result["approval_status"], "PENDING_REVIEW")
            self.assertFalse(result["publication_eligible"])
            self.assertTrue(output.with_suffix(".mp4.provenance.json").exists())

    @unittest.skipUnless(importlib.util.find_spec("pymupdf"), "Optional PyMuPDF runtime not installed")
    def test_pdf_document_index_preserves_page_text_and_source_hash(self):
        import pymupdf
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source.pdf"
            doc = pymupdf.open()
            page = doc.new_page()
            page.insert_text((72, 72), "Northstar Company report dated 2024-03-01")
            xs, ys = [72, 160, 250], [150, 180, 210]
            for x in xs:
                page.draw_line((x, ys[0]), (x, ys[-1]))
            for y in ys:
                page.draw_line((xs[0], y), (xs[-1], y))
            page.insert_text((78, 171), "Year")
            page.insert_text((166, 171), "Revenue")
            page.insert_text((78, 201), "2024")
            page.insert_text((166, 201), "100")
            samples = random.Random(1).randbytes(128 * 128 * 3)
            pix = pymupdf.Pixmap(pymupdf.csRGB, 128, 128, samples, False)
            page.insert_image(pymupdf.Rect(300, 72, 428, 200), pixmap=pix)
            doc.save(source)
            doc.close()
            result = ai.extract_pdf_document(source, root / "out")
            index = json.loads(Path(result["index_path"]).read_text(encoding="utf-8"))
            self.assertEqual(index["source_sha256"], ai.sha256_file(source))
            self.assertEqual(index["pages"][0]["source_page"], 1)
            self.assertIn("2024-03-01", index["pages"][0]["date_mentions"])
            self.assertIn("Northstar Company", index["pages"][0]["candidate_entities"])
            self.assertEqual(index["pages"][0]["tables"][0]["rows"], [["Year", "Revenue"], ["2024", "100"]])
            self.assertEqual(len(index["extracted_images"]), 1)
            self.assertEqual(index["rendered_pages"][0]["approval_status"], "PENDING_REVIEW")
            self.assertEqual(result["approval_status"], "PENDING_REVIEW")

    @unittest.skipUnless(importlib.util.find_spec("pymupdf"), "Optional PyMuPDF runtime not installed")
    def test_pdf_ocr_attempt_is_explicit_when_text_is_missing(self):
        import pymupdf
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "scan.pdf"
            doc = pymupdf.open()
            doc.new_page()
            doc.save(source)
            doc.close()
            result = ai.extract_pdf_document(source, root / "out", ocr=True)
            index = json.loads(Path(result["index_path"]).read_text(encoding="utf-8"))
            self.assertIn(index["pages"][0]["ocr_status"], {"FAILED", "APPLIED_NO_TEXT"})

    def test_core_adapter_preserves_metadata_and_scopes_asset_ids_to_episode(self):
        from documentary_core import Channel, CoreService, Episode
        from core_adapter import register_candidate

        with tempfile.TemporaryDirectory() as tmp:
            service = CoreService(Path(tmp) / "core")
            service.create_channel(Channel("CH_TEST", "Test", "en-US", "PROFILE_TEST"))
            service.create_episode(Episode("EP_TEST_1", "CH_TEST", "Episode 1", "en-US"))
            candidate = {
                "candidate_id": "CAND_001", "provider": "library_of_congress",
                "source_id": "https://www.loc.gov/item/map1/", "title": "Historical map",
                "source_url": "https://www.loc.gov/item/map1/", "media_type": "map",
                "rights_status": "PENDING", "license_name": "Rights advisory",
                "attribution": "Library of Congress", "metadata": {"date": "1900"},
            }
            first = register_candidate(service, "EP_TEST_1", candidate, tmp)
            asset = service.get_entity("assets", first["asset_id"])
            source = service.get_entity("sources", first["source_id"])
            self.assertEqual(asset["asset_type"], "MAP")
            self.assertEqual(asset["rights_status"], "PENDING")
            self.assertEqual(asset["approval_status"], "PENDING_REVIEW")
            self.assertEqual(asset["metadata"]["provider_metadata"]["date"], "1900")
            self.assertEqual(source["metadata"]["attribution"], "Library of Congress")
            self.assertTrue(source["accessed_at"])

            service.create_episode(Episode("EP_TEST_2", "CH_TEST", "Episode 2", "en-US"))
            second = register_candidate(service, "EP_TEST_2", candidate, tmp)
            self.assertEqual(first["source_id"], second["source_id"])
            self.assertNotEqual(first["asset_id"], second["asset_id"])

    def test_ia_resolver_chooses_public_mp4_and_preserves_license(self):
        data = {"metadata": {"title": "Archive Film", "licenseurl": "https://example.org/license"},
                "files": [{"name": "film.xml", "size": "10"},
                          {"name": "film.mp4", "size": "100", "private": "false"}]}
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self, n): return json.dumps(data).encode()
        with patch.object(ia.urllib.request, "urlopen", return_value=Response()):
            result = ia.resolve("film-1")
        self.assertTrue(result["download_url"].endswith("/film.mp4"))
        self.assertEqual(result["rights_status"], "PENDING")

    def test_ia_resolver_rejects_private_only_files(self):
        data = {"metadata": {}, "files": [{"name": "film.mp4", "private": "true"}]}
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self, n): return json.dumps(data).encode()
        with patch.object(ia.urllib.request, "urlopen", return_value=Response()):
            with self.assertRaises(LookupError):
                ia.resolve("film-1")

if __name__ == "__main__":
    unittest.main(verbosity=2)
