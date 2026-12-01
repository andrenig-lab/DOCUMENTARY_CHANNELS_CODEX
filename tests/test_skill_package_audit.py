import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_skill_packages import audit

class SkillPackageAuditTests(unittest.TestCase):
    def make_skill(self, root: Path, name: str, body: str) -> None:
        folder = root / "AGENT_SKILLS" / name
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_text(
            f"---\nname: {name}\ndescription: A sufficiently long description for this skill.\n---\n\n{body}",
            encoding="utf-8",
        )

    def test_valid_package_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_skill(root, "demo-skill", "## Purpose\n## Preconditions\n## Workflow\n## Acceptance\n## Output\n## Failure handling\n## Example\n")
            errors, gaps, checked = audit(root)
            self.assertEqual(errors, [])
            self.assertEqual(gaps, [])
            self.assertEqual(checked, 1)

    def test_literal_newline_escape_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_skill(root, "demo-skill", "## Purpose\n## Output\n## Acceptance\n## Example\n\nBroken literal \\n sequence")
            errors, _, _ = audit(root)
            self.assertTrue(any("literal backslash-n" in e for e in errors))

    def test_missing_operational_sections_are_reported_as_gaps(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_skill(root, "demo-skill", "## Purpose\n## Output\n")
            errors, gaps, _ = audit(root)
            self.assertEqual(errors, [])
            self.assertGreaterEqual(len(gaps), 3)

if __name__ == "__main__":
    unittest.main()
