"""Synthetic, offline unit tests; these never execute skill code or models."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import validate_skill_evals as validator


class StaticValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.skill = self.root / 'test-skill'
        (self.skill / 'evals' / 'files').mkdir(parents=True)
        (self.skill / 'evals' / 'files' / 'input.txt').write_text('synthetic fixture', encoding='utf-8')
        (self.skill / 'references').mkdir()
        (self.skill / 'references' / 'guide.md').write_text('# Guide', encoding='utf-8')
        self.manifest = self.skill / 'SKILL.md'
        self.evals = self.skill / 'evals' / 'evals.json'
        self.write_manifest()
        self.suite = {'skill_name': 'test-skill', 'evals': [{'id': 1, 'prompt': 'Solve the task.', 'expected_output': 'A checked artifact.', 'files': ['evals/files/input.txt']}]}
        self.write_suite()

    def write_manifest(self, front='name: test-skill\ndescription: Use when testing.\n', body='See [Guide](references/guide.md#section).\n'):
        self.manifest.write_text('---\n' + front + '---\n' + body, encoding='utf-8')

    def write_suite(self):
        self.evals.write_text(json.dumps(self.suite), encoding='utf-8')

    def check(self, **kwargs):
        issues, _ = validator.validate_skill(self.manifest, **kwargs)
        return [issue.message for issue in issues if issue.severity == 'error']

    def test_valid(self):
        self.assertEqual(self.check(), [])

    def test_valid_folded_and_quoted_scalars(self):
        self.write_manifest('name: "test-skill" # comment\ndescription: >-\n  Use for several\n  activities: where necessary.\n')
        self.assertEqual(self.check(), [])
        self.write_manifest("name: 'test-skill'\ndescription: 'A skill''s purpose: review.'\n")
        self.assertEqual(self.check(), [])

    def test_invalid_frontmatter(self):
        for front in ('description: good\n', 'name: test-skill\n', 'name: Invalid--Name\ndescription: good\n', 'name: test-skill\ndescription: []\n', 'name: test-skill\ndescription: \n', 'name: test-skill\nname: another\ndescription: good\n'):
            with self.subTest(front=front):
                self.write_manifest(front)
                self.assertTrue(self.check())

    def test_markdown_links_and_anchors(self):
        self.write_manifest(body='[External](https://example.org/missing)\n[Anchor](#heading)\n[Guide][g]\n[g]: references/guide.md\nUse `references/guide.md`.\n```sh\n[Example](references/not-real.md)\n```\n')
        self.assertEqual(self.check(), [])

    def test_missing_and_escaped_links(self):
        self.write_manifest(body='[Bad](references/not-there.md)\n[Escape](%2e%2e/file.md)\n[Drive](C:/Users/other.txt)\n')
        errors = self.check()
        self.assertTrue(any('not exist' in e for e in errors), errors)
        self.assertTrue(any('traversal' in e for e in errors), errors)
        self.assertTrue(any('path is not allowed' in e for e in errors), errors)

    def test_invalid_json(self):
        for data in ('{broken', '{"skill_name":"test-skill","evals":[],"evals":[]}', '{"skill_name":"test-skill","evals":NaN}'):
            with self.subTest(data=data):
                self.evals.write_text(data, encoding='utf-8')
                self.assertTrue(self.check())

    def test_wrong_skill_name_or_empty_suite(self):
        self.suite['skill_name'] = 'another-skill'
        self.suite['evals'] = []
        self.write_suite()
        self.assertEqual(len(self.check()), 2)

    def test_id_uniqueness_and_prompt_fields(self):
        self.suite['evals'].extend([{'id': 1, 'prompt': ' ', 'expected_output': None}, {'id': True, 'prompt': 'Task', 'expected_output': 'Done'}, {'id': 4, 'prompt': 'Task', 'expected_output': 'Done', 'files': 'not-a-list'}])
        self.write_suite()
        errors = self.check()
        for expected in ('duplicate case id', 'prompt must', 'expected_output must', 'id must', 'files must'):
            self.assertTrue(any(expected in e for e in errors), errors)

    def test_fixture_path_safety(self):
        self.suite['evals'][0]['files'] = ['../outside.txt', '/etc/passwd', 'C:/Users/file.txt', 'https://example.org/file.txt', 'evals/files/no_such.txt', 'evals/files', 'evals\\files\\input.txt']
        self.write_suite()
        self.assertEqual(len(self.check()), 7)

    def test_symlink_escape(self):
        outside = self.root / 'outside.txt'
        outside.write_text('do not read', encoding='utf-8')
        symlink = self.skill / 'evals' / 'files' / 'escape.txt'
        try:
            symlink.symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest('symlink unavailable')
        self.suite['evals'][0]['files'] = ['evals/files/escape.txt']
        self.write_suite()
        self.assertTrue(any('outside skill root' in e for e in self.check()))

    def test_symlinked_eval_file_is_not_opened(self):
        self.evals.unlink()
        outside = self.root / 'external.json'
        outside.write_text('{not valid!}', encoding='utf-8')
        try:
            self.evals.symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest('symlink unavailable')
        self.assertTrue(any('outside skill root' in e for e in self.check()))

    def test_missing_eval_suite(self):
        self.evals.unlink()
        self.assertTrue(self.check())
        self.assertEqual(self.check(allow_missing_evals=True), [])

    def test_cli_report_distinguishes_model_status(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            status = validator.main(['--json', str(self.root)])
        report = json.loads(output.getvalue())
        self.assertEqual(status, 0)
        self.assertEqual(report['skills_checked'], 1)
        self.assertEqual(report['eval_cases_checked'], 1)
        self.assertEqual(report['static_validation'], 'PASS')
        self.assertEqual(report['model_eval_status'], 'NOT_RUN')

    def test_cli_failure_when_no_skill(self):
        directory = self.root / 'empty'
        directory.mkdir()
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(validator.main([str(directory)]), 1)

    def test_no_skill_scripts_executed(self):
        (self.skill / 'scripts').mkdir()
        code = self.skill / 'scripts' / 'evil.py'
        code.write_text('raise Exception("never execute")', encoding='utf-8')
        self.write_manifest(body='See [script](scripts/evil.py)')
        self.assertEqual(self.check(), [])


if __name__ == '__main__':
    unittest.main()
