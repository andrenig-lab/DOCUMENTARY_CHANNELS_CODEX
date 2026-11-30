import json
import unittest
from pathlib import Path


class SchemaTests(unittest.TestCase):
    def test_all_core_schema_files_are_valid_json(self):
        root = Path(__file__).resolve().parents[2] / "SCHEMAS" / "core" / "v1.0.0"
        files = sorted(root.glob("*.schema.json"))
        self.assertGreaterEqual(len(files), 15)
        for path in files:
            with self.subTest(schema=path.name):
                with path.open("r", encoding="utf-8") as stream:
                    schema = json.load(stream)
                self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
                self.assertEqual(schema["type"], "object")

    def test_engine_registry_matches_versioned_envelope(self):
        root = Path(__file__).resolve().parents[2]
        path = root / "ENGINES" / "registry" / "engines.json"
        with path.open("r", encoding="utf-8") as stream:
            registry = json.load(stream)
        self.assertEqual(registry["schema_version"], "1.0.0")
        self.assertTrue(registry["engines"])
        self.assertTrue(all("engine_id" in engine for engine in registry["engines"]))


if __name__ == "__main__":
    unittest.main()