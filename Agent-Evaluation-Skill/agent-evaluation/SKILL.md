---
name: agent-evaluation
description: Design and run outcome-based evaluation for task agents, multi-agent systems, prompts, Skills, models and harness versions. Use when comparing releases or skill-on/off, auditing failure traces, measuring accepted task cost and latency, defining independent acceptance gates, or scoring JSON/JSONL execution records. Skip for an ordinary one-off answer or a simple existing unit test.
---

# Agent Evaluation

## Select the smallest sufficient evaluation

- **Quick diagnostic** (one failure, low-risk change): inspect the actual output and available execution evidence, apply the task acceptance criteria, identify the cheapest discriminating next test. Do not build a benchmark unless the decision requires one.
- **Comparison or release decision**: freeze a representative task suite, model/harness versions, tools, task permissions, budgets and evaluator before running. For Skill upgrades compare no skill, existing version and candidate in matched fresh contexts. Read `references/paired-skill-evaluation.md`.
- **Multi-agent or long-running workflow**: use `references/swarm-org-evaluation-2026-11-23.md` for accepted business work units, coordination overhead, and independent acceptance. Require evidence of completed turns/work units and terminal status; partial grading evidence is not a pass.

## Evaluation workflow

1. Define intended task deliverable, independent acceptance oracle, disallowed outcomes and the evidence needed to decide. Separate instruction adherence from actual task success. Freeze release thresholds; do not adjust them to make a candidate win.
2. Match workloads, inputs, versions, reasoning settings, tool access, context/memory, time and budget. Vary only the factor being tested; allow alternate order and modest replication (3–5 paired repeats for stochastic pilots, more as required by uncertainty/risk). Keep the held-out evaluation distinct from skill authoring data.
3. Preserve attempt-level terminal state and task artifacts. Count failed, timed-out, cancelled or missing attempts in the planned denominator; retain partial validator evidence as diagnostic only. Measure accepted work per wall time and total cost per accepted work, not just cheap successful examples. If zero accepted, report total cost and mark per-accepted cost undefined.
4. Score in three layers: (a) exact telemetry such as tokens/cost/time/retries, (b) deterministic or independent acceptance gates, (c) blinded human preference when subjective quality matters. Read `references/metric-taxonomy.md` for definitions and `references/human-preference.md` when subjective judgment is required. Never infer missing telemetry from a narrative or zero-fill it.
5. Classify release eligibility independently from weighted ranking: missing mandatory evidence, incomplete turns, missing planned attempts or any false hard gate block release. Ordinary task acceptance failures stay in the planned denominator and must satisfy the frozen pass-rate threshold; unverified completion never counts as accepted. Do not let averages compensate for those conditions. Report uncertainty and configuration-specific tradeoffs. Only expand the verification scope if the changed contract, task risk or observed regression warrants it.
6. Preserve observable failure evidence: timestamp/event or artifact, expected operation, observed deviation, first divergent checkpoint and plausible alternative explanation. Cite evidence rather than private reasoning or invented root causes; allow unknown/multiple causes, distinguish operational failures from wrong deliverables. Propose repair and minimal replay. For external side effects, reconcile observed receipts first and do not repeat confirmed writes.

## Tools and outputs

- Use `references/task-suite-design.md` when building a representative suite and `references/run-record-schema.md` when normalizing records.
- Score existing JSON/JSONL runs using `scripts/score_runs.py` with `python scripts/score_runs.py --runs path/to/runs --out summary.json`. Use `--print-default-config` to customize the legacy composite weights (35% quantitative, 45% gates, 20% human). The legacy run-weighted mean is retained for compatibility; use the task-macro mean and explicit pass/eligibility fields for comparisons.
- For a new paired Skill/model/harness evaluation use `scripts/compare_paired.py` with `python scripts/compare_paired.py --plan plan.json --runs runs.jsonl --out comparison.json`. See the exact contract in the paired evaluation reference. Its pass counts are separate from the legacy composite; no model calls are made by either script.
- For manual preference use `scripts/record_human_score.py`: `python scripts/record_human_score.py --artifact path/to/trace.md --run-id run-001 --task-id task-001 --out human_scores.jsonl`. Score the same frozen artifacts using a rubric and anonymized arm labels.
- Structural and script checks: `python scripts/validate_skill.py .`, `python scripts/score_runs.py --self-test`, `python scripts/compare_paired.py --self-test`. Run only check(s) applicable to changes. Tool or harness availability and version must be verified before recommending commands.

For formal evaluation, return frozen task/scenario inventory, model/harness/skill identities, rubric and held-out set, planned vs observed attempts, accepted rates per task/arm, paired differences and uncertainty, telemetry coverage, total cost/accepted cost, first failure evidence, and adopt/retain/repair decision with rollback. A successful structural test is not evidence of performance improvement.
