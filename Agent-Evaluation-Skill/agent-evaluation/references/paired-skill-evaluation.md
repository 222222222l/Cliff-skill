# Paired Skill evaluation and release evidence (2026-12-09)

## Why a dedicated comparison

A relevant Skill can harm the same task under a different model/harness. SkillsBench reports focused modules can help; SWE-Skills-Bench reports many software-engineering skills provide no measurable improvement and sometimes increase cost. Therefore prior assumptions about stronger models are not acceptance evidence.

Sources (author papers/preprints, not validation of this repository):
- https://arxiv.org/abs/2602.12670 (SkillsBench)
- https://arxiv.org/abs/2603.15401 (SWE-Skills-Bench)
- https://arxiv.org/abs/2610.08875 (cross-harness downstream utility)
- https://arxiv.org/abs/2608.11888 (skill-induced failure and over-procedure)
- https://arxiv.org/abs/2612.10794 (failure-centric evaluation; preliminary study; use observable event evidence, not unsupported root-cause assertions)
- https://agentskills.io/skill-creation/evaluating-skills (evaluation fixtures and comparison workflow)
- https://github.com/microsoft/waza/releases/tag/v0.42.2 (partial validation is evidence, not a successful overall grade; verify installed version; [newer tag v0.42.3](https://github.com/microsoft/waza/releases/tag/v0.42.3) released 2026-12-08)
- https://github.com/google/agents-cli/blob/main/docs/src/guide/evaluation.md (external evaluator; verify version, metric config and complete multi-turn traces). The [1.17.0 release notes](https://github.com/google/agents-cli/blob/main/RELEASE_NOTES.md) document runtime-specific multi-turn limitations and shorter framework-routed skills; verify support before adoption.
Inspect upstream license, release documentation, expected inputs, command help and actual tool access before optional integration. These are design references, not bundled dependencies.

## Practical protocol

1. Sample real user tasks with objective or clear acceptance evidence, including near-neighbor tasks which should not load the Skill, long-turn cases, unavailable tools, incorrect stale guidance and costly over-validation.
2. Freeze a run plan; pair each `task_id` and repeat ID across arms (typically no-skill, old, candidate). Match input snapshot, model/harness/reasoning version, tools, authorized scope and budget; clear state between attempts. If testing different models, use separate strata and do not pool misleading averages. Randomize arm order. Start small and expand if gains/harms are uncertain. Track trigger accuracy using the actual SKILL.md-open event, not self-report. A forced-on experiment measures downstream utility, not routing quality.
3. Freeze evaluator and independent acceptance rubric before authoring. For objective work test final artifacts. For subjective work blind arm labels and randomize presentation; retain rubric/scorer versions, raw outputs, and reviewer disagreement. A plan or self-assessment cannot replace completion proof.
4. Count all planned attempts, including missing attempts. Keep failed validators' partial reports, absent thresholds, missing turns and timeouts distinct; an overall operational failure cannot pass. Do not discard failures to compute successful-only cost. Reconcile external receipts before retrying.
5. Compare acceptance rates within tasks (macro average), paired deltas, trigger accuracy, missing evidence, total cost, cost/accepted task, latency, tool calls and instruction adherence. Record important safety/correctness gates independently. For tail latency report sample count and uncertainty; do not assign precise P95 from three samples. Analyze divergent artifacts and actual events rather than hidden reasoning.
6. Adopt only if hard gates and predeclared candidate thresholds pass. If task pass remains equal, require meaningful cost/latency savings and no safety degradation on representative tasks. If a targeted domain is helped and similar tasks hurt, tighten trigger/conditions instead of enabling globally. If stronger models deliver equivalent outcomes without a generic skill, mark consolidation or retirement candidate rather than automatically deleting.

## Local comparator

The tool verifies a declared grid of paired attempts and summarizes evidence. It does not execute agents, score subjective quality or infer task truth. Build the plan before running and use non-secret references/hashes. Store raw trace/artifact content separately; redact secrets.

```json
{
  "arms": ["none", "old", "candidate"],
  "baseline_arm": "old",
  "candidate_arm": "candidate",
  "tasks": [{"task_id": "fixture-1", "pair_ids": ["1", "2", "3"], "required_checks": ["verified_completion", "acceptance_passed", "no_critical_risk"], "expected_turns": 2}],
  "condition_id": "frozen-model-harness-input-permissions-budget-v1",
  "min_pass_rate": 0.8,
  "min_delta": 0.0,
  "max_cost_ratio": 1.0
}
```

Each JSONL record must have `arm`, `task_id`, `pair_id`, `condition_id`, `status` (completed, failed, cancelled, timeout), `turns_completed`, `evidence_ref` (independent acceptance artifact), `checks` (strict boolean values), and `metrics.cost_usd` (finite nonnegative measured value). Optional fields include `metrics.wall_time_s`, `metrics.total_tokens`, `metrics.tool_calls`, `trace_ref` and `skill_read` (observed activation). Per task, declare `required_checks` for ordinary acceptance criteria, `hard_checks` for non-negotiable constraints, and expected turn count. Every hard check must pass in every candidate attempt regardless of configured pass-rate threshold. The three minimum checks in the example are always required, even if omitted in plan. No `evidence_ref`, wrong/missing condition, missing declared check, failed or incomplete attempt denies acceptance. An explicit false hard check, a missing run, or absent required evidence blocks candidate release; declared nonfatal acceptance failures remain measured in pass-rate thresholds. Duplicate/unknown attempt keys are malformed and rejected. Missing cost yields an incomplete cost comparison; no numeric substitute. Release readiness requires complete observed grid and all declared thresholds; the result is a screening decision, not automatic release authorization.

```bash
python scripts/compare_paired.py --plan plan.json --runs runs.jsonl --out comparison.json
python scripts/compare_paired.py --self-test
```
