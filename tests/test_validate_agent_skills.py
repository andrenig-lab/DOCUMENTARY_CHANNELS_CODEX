from pathlib import Path
import tempfile
import unittest

from scripts.validate_agent_skills import validate_root, validate_skill


class ValidateAgentSkillsTests(unittest.TestCase):
    def test_valid_skill_passes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            skill = root / "AGENT_SKILLS" / "sample-skill"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text(
                "---\nname: sample-skill\ndescription: A sufficiently detailed skill description.\n---\n\n# Sample\n",
                encoding="utf-8",
            )
            errors, checked = validate_root(root)
            self.assertEqual(errors, [])
            self.assertEqual(checked, 1)

    def test_directory_and_name_must_match(self):
        with tempfile.TemporaryDirectory() as temp:
            skill = Path(temp) / "sample-skill"
            skill.mkdir()
            (skill / "SKILL.md").write_text(
                "---\nname: other-skill\ndescription: A sufficiently detailed skill description.\n---\n",
                encoding="utf-8",
            )
            errors = validate_skill(skill)
            self.assertTrue(any("does not match directory" in e for e in errors))

    def test_missing_frontmatter_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            skill = Path(temp) / "sample-skill"
            skill.mkdir()
            (skill / "SKILL.md").write_text("# No frontmatter\n", encoding="utf-8")
            errors = validate_skill(skill)
            self.assertTrue(any("frontmatter" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
