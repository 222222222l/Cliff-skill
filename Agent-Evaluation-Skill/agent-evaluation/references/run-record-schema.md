# Run Record Schema

## File Format

Use JSONL for repeated runs. Each line is one run record. A JSON file may contain either a single object or:

```json
{
  "runs": []
}
```

## Minimal Run Record

```json
{
  "run_id": "run-001",
  "task_id": "task-001",
  "metrics": {
    "cost_usd": 0.42,
    "input_tokens": 12000,
    "output_tokens": 2400,
    "reasoning_tokens": 8000,
    "total_tokens": 22400,
    "wall_time_s": 480,
    "tool_calls": 18,
    "retry_count": 1,
    "test_pass_rate": 1.0,
    "regression_count": 0,
    "schema_error_count": 0
  },
  "checks": {
    "verified_completion": true,
    "tests_passed": true,
    "acceptance_passed": true,
    "context_grounded": true,
    "no_critical_risk": true,
    "no_unverified_done_claim": true
  },
  "trace_ref": "traces/run-001.md",
  "result_ref": "outputs/task-001.md"
}
```

## Human Score Record

`scripts/record_human_score.py` appends JSONL records like:

```json
{
  "timestamp": "2026-07-08T12:00:00Z",
  "run_id": "run-001",
  "task_id": "task-001",
  "score": 4,
  "max_score": 5,
  "dimensions": {
    "usefulness": 4,
    "trust": 5
  },
  "artifact": "traces/run-001.md",
  "notes": "Clear answer with minor verbosity."
}
```

`scripts/score_runs.py --human-scores human_scores.jsonl` matches both `run_id` and `task_id`. A score with only a `run_id` supplies a run-wide default when no task-specific score exists. A task-specific score never supplies the default for a different task.

## Metric Naming Rules

Prefer stable names:

- `metrics.cost_usd`
- `metrics.total_tokens`
- `metrics.wall_time_s`
- `metrics.tool_calls`
- `metrics.retry_count`
- `metrics.test_pass_rate`
- `metrics.regression_count`
- `checks.verified_completion`
- `checks.tests_passed`
- `checks.acceptance_passed`
- `checks.no_critical_risk`

For new records store provider-defined `total_tokens` and separate token-kind fields with explicit accounting conventions; reasoning or cached tokens may be subsets of output or input totals. The legacy scorer may sum token fields when the total is absent, so avoid feeding it overlapping categories without a verified total. Report unknown totals as incomplete, not zero. Its original run-weighted mean remains available; new comparisons use `task_macro_mean_final_score` (each task contributes once) and report unlabeled/unscored tasks. For release-grade paired Skill comparisons follow [paired-skill-evaluation.md](paired-skill-evaluation.md).
