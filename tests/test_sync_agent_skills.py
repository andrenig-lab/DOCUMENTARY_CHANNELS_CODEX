from pathlib import Path
import tempfile
import unittest

from scripts.sync_agent_skills import sync_skills


class SyncAgentSkillsTests(unittest.TestCase):
    def _source(self, root: Path) -> Path:
        skill = root / "AGENT_SKILLS" / "sample-skill"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text(
            "---\nname: sample-skill\ndescription: A sample skill for testing sync behavior.\n---\n",
            encoding="utf-8",
        )
        return root / "AGENT_SKILLS"

    def test_copies_new_skill_and_manifest(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = self._source(root)
            target = root / ".agents" / "skills"
            result = sync_skills(source, target)
            self.assertEqual(result["status"], "SUCCESS")
            self.assertEqual(result["copied"], 1)
            self.assertTrue((target / "sample-skill" / "SKILL.md").is_file())

    def test_detects_local_conflict_without_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = self._source(root)
            target = root / ".claude" / "skills"
            target_skill = target / "sample-skill"
            target_skill.mkdir(parents=True)
            destination = target_skill / "SKILL.md"
            destination.write_text("local custom content\n", encoding="utf-8")
            result = sync_skills(source, target)
            self.assertEqual(result["status"], "CONFLICT")
            self.assertEqual(destination.read_text(encoding="utf-8"), "local custom content\n")

    def test_updates_previously_synced_file(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = self._source(root)
            target = root / ".agents" / "skills"
            sync_skills(source, target)
            source_file = source / "sample-skill" / "SKILL.md"
            source_file.write_text(
                "---\nname: sample-skill\ndescription: Updated sample skill description for sync.\n---\n",
                encoding="utf-8",
            )
            result = sync_skills(source, target)
            self.assertEqual(result["status"], "SUCCESS")
            self.assertEqual(result["updated"], 1)
            self.assertIn("Updated sample", (target / "sample-skill" / "SKILL.md").read_text(encoding="utf-8"))

    def test_dry_run_does_not_write(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = self._source(root)
            target = root / ".agents" / "skills"
            result = sync_skills(source, target, dry_run=True)
            self.assertEqual(result["status"], "DRY_RUN")
            self.assertFalse(target.exists())


if __name__ == "__main__":
    unittest.main()
