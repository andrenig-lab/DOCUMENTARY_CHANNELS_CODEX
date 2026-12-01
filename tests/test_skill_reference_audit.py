import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_skill_references import audit

class SkillReferenceAuditTests(unittest.TestCase):
    def test_existing_reference_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "AGENT_SKILLS" / "demo").mkdir(parents=True)
            (root / "DOCS").mkdir()
            (root / "DOCS" / "guide.md").write_text("# Guide", encoding="utf-8")
            tick = chr(96)
            (root / "AGENT_SKILLS" / "demo" / "SKILL.md").write_text("Read " + tick + "DOCS/guide.md" + tick, encoding="utf-8")
            errors, skills, refs = audit(root)
            self.assertEqual(errors, [])
            self.assertEqual((skills, refs), (1, 1))

    def test_missing_reference_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "AGENT_SKILLS" / "demo").mkdir(parents=True)
            tick = chr(96)
            (root / "AGENT_SKILLS" / "demo" / "SKILL.md").write_text("Read " + tick + "DOCS/missing.md" + tick, encoding="utf-8")
            errors, skills, refs = audit(root)
            self.assertEqual((skills, refs), (1, 1))
            self.assertEqual(len(errors), 1)
            self.assertIn("DOCS/missing.md", errors[0])

if __name__ == "__main__":
    unittest.main()
