"""Exercise the public scorer and recorder together using temporary JSON files."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1] / "agent-evaluation" / "scripts"


class HumanScoreCliTest(unittest.TestCase):
    def test_scores_apply_only_to_their_task_or_explicit_run_default(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            scores = root / "scores.jsonl"
            scores.write_text('{"run_id":"with-default","score":2}\n', encoding="utf-8")
            for run_id in ("scoped", "with-default"):
                subprocess.run(
                    [sys.executable, str(SCRIPTS / "record_human_score.py"),
                     "--run-id", run_id, "--task-id", "reviewed", "--score", "4",
                     "--out", str(scores)],
                    check=True, capture_output=True, text=True,
                )

            runs = [{"run_id": run_id, "task_id": task_id}
                    for run_id in ("scoped", "with-default")
                    for task_id in ("reviewed", "unreviewed")]
            runs.append({"run_id": "other", "task_id": "reviewed"})
            inputs = root / "runs.json"
            inputs.write_text(json.dumps(runs), encoding="utf-8")
            report = root / "result.json"
            original_scores = scores.read_text(encoding="utf-8").splitlines()
            expected = {
                ("scoped", "reviewed"): 0.8,
                ("scoped", "unreviewed"): None,
                ("with-default", "reviewed"): 0.8,
                ("with-default", "unreviewed"): 0.4,
                ("other", "reviewed"): None,
            }
            for reversed_scores in (False, True):
                for reversed_runs in (False, True):
                    with self.subTest(reversed_scores=reversed_scores, reversed_runs=reversed_runs):
                        score_lines = original_scores[::-1] if reversed_scores else original_scores
                        scores.write_text("\n".join(score_lines) + "\n", encoding="utf-8")
                        inputs.write_text(json.dumps(runs[::-1] if reversed_runs else runs), encoding="utf-8")
                        subprocess.run(
                            [sys.executable, str(SCRIPTS / "score_runs.py"), "--runs", str(inputs),
                             "--human-scores", str(scores), "--out", str(report)],
                            check=True, capture_output=True, text=True,
                        )
                        result = json.loads(report.read_text(encoding="utf-8"))["runs"]
                        actual = {(r["run_id"], r["task_id"]): r["component_scores"]["human"]
                                  for r in result}
                        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
