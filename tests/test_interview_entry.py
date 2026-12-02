"""Follow the documented interview-skill entry points without a model or network."""

import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "organizational-intelligence-engineering-skill" / "organizational-intelligence-interview"


def markdown_targets(readme):
    return [readme.parent / target for target in
            re.findall(r"\[[^\]]+\]\(([^)]+)\)", readme.read_text(encoding="utf-8"))]


class InterviewEntryTest(unittest.TestCase):
    def test_catalogs_link_to_the_module(self):
        for name in ("README.md", "README.en.md"):
            with self.subTest(catalog=name):
                self.assertIn(SKILL / "README.md", markdown_targets(ROOT / name))

    def test_installed_question_bank_against_offline_turn_fixture(self):
        # Read the same installed files a host would load. No model is invoked.
        with tempfile.TemporaryDirectory() as tmp:
            installed = Path(tmp) / ".agents" / "skills" / SKILL.name
            shutil.copytree(SKILL, installed)
            starter = (installed / "new-chat-starter.md").read_text(encoding="utf-8")
            self.assertIn("$" + installed.name, starter)
            self.assertIn("name: " + installed.name, (installed / "SKILL.md").read_text(encoding="utf-8"))
            bank = (installed / "interview-bank.md").read_text(encoding="utf-8")
            prompts = re.findall(r"^\d+\. (.+)$", bank, re.MULTILINE)
            self.assertTrue(prompts)
            for prompt in prompts:
                with self.subTest(prompt=prompt):
                    self.assertLessEqual(prompt.count("？") + prompt.count("?"), 1)

            fixture = ROOT / "tests/fixtures/interview-turns.zh.json"
            turns = json.loads(fixture.read_text(encoding="utf-8"))
            self.assertEqual([t["role"] for t in turns], ["user", "assistant", "user", "assistant"])
            self.assertIn("$" + installed.name, turns[0]["content"])
            self.assertTrue(turns[2]["content"].strip())
            opening, continuation = bank.split("1. ", 1)[1].splitlines()[:2]
            self.assertEqual(opening, turns[1]["content"])
            self.assertEqual(continuation.strip(), "- 作答后可追问：" + turns[3]["content"])

    def test_module_links_open_from_an_installed_skill(self):
        targets = markdown_targets(SKILL / "README.md")
        self.assertIn(SKILL / "new-chat-starter.md", targets)
        for target in targets:
            with self.subTest(target=target.name):
                self.assertTrue(target.is_file(), str(target))
                self.assertTrue(target.read_text(encoding="utf-8").strip())


if __name__ == "__main__":
    unittest.main()
