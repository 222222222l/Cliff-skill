---
name: optimize-ai-infra
description: Diagnose end-to-end training, inference and AI serving performance, MFU, GPU utilization, memory/OOM, low throughput, tail latency, communication, local model/backend compatibility and kernel bottlenecks. Use proactively when a user reports these problems or an agent itself observes material sustained degradation during authorized work. Skip one-off warm-up effects, simple framework definitions and routine successful runs.
---

# Optimize AI Infra

## Choose the path

- **Local-model feasibility or backend comparison**: use [local-inference-and-serving.md](references/local-inference-and-serving.md) for memory budgeting, hardware/backend compatibility, representative prompt lengths and quality/performance verification.
- **Training throughput, scaling and MFU**: use [training-mfu-playbook.md](references/training-mfu-playbook.md) for useful work, precision-matched dense peak, continuous full-step timing, rank skew, numerical and recovery gates.
- **Measured investigation of unexplained degradation**: use [diagnostic-framework.md](references/diagnostic-framework.md); consult [profiling-playbooks.md](references/profiling-playbooks.md) only for the necessary trace/measurements and [expert-guidance.md](references/expert-guidance.md) for low-level decisions.
- **Non-technical advice**: prefer a plain-language classification and reversible mature runtime/configuration options; read [novice-guidance.md](references/novice-guidance.md) when needed.
- **Agent/implementation handoff**: use [agent-execution-contract.md](references/agent-execution-contract.md) for the plan schema and evidence gates.

Diagnose in proportion to the user-visible issue. Don't load every reference or run all profilers. If an autonomous run shows a sustained regression, OOM/capacity threat, repeated stalls or materially abnormal costs, capture evidence. A nonblocking incident can remain a recorded recommendation; preserve artifacts and stop risky iteration when stability, cost or task completion is threatened. Keep the parent task and authorized scope. Advice and plan-only work are read-only; repair only within actual user authorization.

## Minimal diagnostic workflow

1. **Define target and feasible evidence.** Identify hardware/driver/CUDA/runtime/library/model revisions, relevant batch/shape/context and concurrency, quality target, and the user-visible measure. Training: useful tokens/s, samples/s, time-to-quality, step time or MFU. Inference: prefill/decode separately, end-to-end latency, TTFT, TPOT/ITL, p50/p95/p99 as sample counts allow, goodput meeting quality/SLO, memory and cost per accepted request. Ask only for indispensable missing facts. Never misrepresent lack of accelerator or restricted environment as a benchmark.
2. **Measure the narrowest supported loss.** Use predeclared representative inputs, compare identical workload and numerical constraints, distinguish cold/JIT and warmed runs, retain slow runs, align GPU time and host wall time. Distinguish (a) queue/batch/KV/allocator/capacity; (b) host/Python/data/tokenization/storage/HtoD; (c) graph breaks/launch/synchronization; (d) kernel/operator memory or compute limits; (e) communication and slow ranks. Read existing logs/traces first. Low nvidia-smi utilization, reserved memory, or a large allocation alone cannot establish root cause.
3. **Verify a small decision hypothesis.** Choose the cheapest controlled experiment likely to discriminate it, state expected observation and counterevidence. For an implementation claim compare matched repeats and validate at the artifact level. Use the minimum profiler appropriate to the evidence; avoid profiler-assisted timing as production throughput and use kernel-specific profiling only after finding a critical-path candidate. Distinguish CPU launch gaps, GPU execution, collective arrival skew and overlap; do not sum durations into wall time.
4. **Rank changes by realized end-to-end value.** Eliminate correctness issues, redundant transfers/sync, leaks and pathological settings first. Verify current mature compiler, runtime, serving engine or fused library compatibility, license, hardware and quality before recommending a version. Then tune batching, concurrency, sequence distributions, cache/precision and overlap; only restructure operators or custom kernels if a stable material bottleneck remains. For an exclusive critical-path share p and local speedup s, run `python scripts/estimate_impact.py --share <0..1> --speedup <>=1>` to estimate 1/((1-p)+p/s). This is a conditional ceiling, not proof and not valid if p is double-counted overlap.
5. **Verify proportionately and stop.** Define pass/fail on genuine workload, endpoints and quality before changes. Measured adoption requires representative throughput/latency, allocated/reserved & non-framework memory, numerical/quality, long-tail and recovery gates where relevant, cost and rollback. Small read-only advice does not require a full stress suite; high-risk config and precision/attention changes do. Reject if failure/quality worsens or end-to-end loses despite improved microbenchmark. Continue only while the next hypothesis has material expected value.

## Response contract

Return the likely layer, observed evidence and unknowns, ranked next measurements and changes, estimated vs measured improvement clearly separated, compatibility/quality tradeoffs, stop and rollback conditions. If tools are unavailable, mark experiment as planned and provide the exact minimal fixture or measurements required rather than fabricating a result. Do not request unrelated data or make external/production changes without authority.

For accepted optimizations report versions, input distribution, warm/cold window, repeated baseline/candidate outcomes including failures, scope of quality acceptance, actual accepted throughput and costs. For training, never use nominal/padded/dummy work, frozen-encoder FLOPs or incompatible sparse/precision peaks to inflate MFU; for inference, never equate advertised context, quantized weights alone or a single short completion with a feasible target context, full service quality or sustained goodput.

Run the package's structural check after modifying resources: `python scripts/validate_skill.py .`. A structural pass is not measured runtime performance.
