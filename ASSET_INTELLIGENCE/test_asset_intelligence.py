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
