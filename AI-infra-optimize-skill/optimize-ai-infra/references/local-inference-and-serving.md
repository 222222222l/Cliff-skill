# Local-model and service feasibility (2026-12-09)

## 1. Compatibility is a measured tuple, not a model name

For local deployment (e.g. 12 GiB VRAM + 32 GiB RAM desktop) establish:

- Actual checkpoint architecture, variant, dense/active versus total parameters, tokenizer/chat template, artifact quantization format, weight file size, tensor types and backend/model commit. For MoE, active parameters determine much of compute, but expert weights still require storage; not all experts fit just because few are active per token.
- OS, usable VRAM after other processes, host *available* RAM, CPU instruction set, GPU compute capability, driver/CUDA/PyTorch/runtime versions, PCIe topology and disk. Check backend official model/format/hardware support at specific revision; confirm feature availability with local version/help or documented APIs.
- Context window supported by the checkpoint does not imply feasible target prompt length. Budget GPU-resident weights, KV cache (layers × local KV heads × head dimension × 2 K/V × bytes/element × tokens, adjusted for actual architecture/cache/page/quantization), activation/temporary workspace, allocator, CUDA context, fragmentation and serving overhead. Prefix sharing and sliding-window/MLA/cache compression change the formula; obtain model/backend-specific metadata and verify observed memory.
- Quantization bit-width is only an estimate for weights, not complete process memory; use actual artifact sizes, metadata and overhead. Offloaded weights/KV and CPU execution consume host RAM and transfer bandwidth; verify peak host RAM and swap as well as VRAM. Leave headroom for long prompts/rare shapes rather than targeting full capacity.

A feasible configuration starts successfully and handles target context and completion distribution without OOM, swap thrash, incorrect templates or quality loss. If actual artifacts/backend are unconfirmed, give tiers (fits, conditional, not supported, unknown) with assumptions, not a precise speed or context claim.

## 2. Benchmark both interactive and served usage

Run only when authorized and available; otherwise produce a version-verified plan. Freeze actual model artifact and prompt suite (short, median, long, difficult context; include target maximum), sampling policy, max output tokens, precision, batch/concurrency, cache policy, driver/runtime, warm-up, SLO and quality checks. For a fair quantization comparison use same tasks/prompts/tokenization and evaluate output quality against a known higher-fidelity reference; retain failed/OOM cases.

Separate load/JIT, prefill/TTFT, active decoding (tokens/s, TPOT or ITL), queue and end-to-end completion. Interpret metrics according to client/server instrumentation. Throughput alone rewards over-batching; report completed requests whose quality and latency satisfy thresholds per time or total cost (goodput); retain all attempted requests and errors in the denominator. Report p50/p95/p99 only with enough observations and note sample/repetition uncertainty; never extrapolate from a short prompt or fresh-only run. Measure caches both cold and representative warm states. Track peak VRAM/RAM, context, input/output tokens, actual model version and power/thermal constraints where applicable.

Test a bounded grid starting with conservative context/batch then only expand while measurements satisfy budget. When no GPU is available, stop at analytical estimates or dry-run compatibility; do not label estimates measured.

## 3. Source selection and migration

Choose native runtime/backend support for checkpoint format and platform before custom code. Compare llama.cpp/GGUF style local execution, relevant GPU-resident or paged-KV serving engines (vLLM/SGLang or supported equivalents), and framework execution according to actual architecture, quantization, hardware, operating constraints and license; don't assume all format/kernel paths work across releases. Inspect pinned upstream releases, model cards, compatibility matrices, benchmark definitions and license. Distinguish source releases and author benchmark claims from directly reproduced results. Do not automatically replace a working deployment on a new-release claim.

Primary method references, retrieved 2026-12-09 (not local benchmark evidence):
- https://docs.vllm.ai/en/stable/benchmarking/cli/ — backend-specific client TTFT and TPOT definitions. Check installed CLI/help before use.
- https://docs.mlcommons.org/inference/ — benchmark scenarios use prescribed workloads, quality and latency constraints; compare like scenarios.
- https://docs.pytorch.org/tutorials/recipes/recipes/profiler_recipe.html — CPU/CUDA activities and trace scope; use short representative traces separately from timing.
- https://github.com/ggml-org/llama.cpp — official backend/format documentation and supported hardware. Verify compatibility at pinned revision.
- https://arxiv.org/abs/2608.11888 and https://arxiv.org/abs/2610.08875 — avoid forcing heavyweight diagnostic procedures when a cheaper applicable one suffices.

Treat public tooling as references, not required dependencies. The user-owned training MFU playbook is preserved for specialized training work.
