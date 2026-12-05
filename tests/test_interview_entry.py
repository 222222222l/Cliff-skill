"""Follow the documented interview-skill entry points without a model or network."""

import re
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

    def test_module_links_open_from_an_installed_skill(self):
        targets = markdown_targets(SKILL / "README.md")
        self.assertIn(SKILL / "new-chat-starter.md", targets)
        for target in targets:
            with self.subTest(target=target.name):
                self.assertTrue(target.is_file(), str(target))
                self.assertTrue(target.read_text(encoding="utf-8").strip())


if __name__ == "__main__":
    unittest.main()
