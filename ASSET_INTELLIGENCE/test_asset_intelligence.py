import json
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
