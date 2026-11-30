# Experiment A Complete — Warm-up and Steady-State Characterization

## Completed Files

| File | Description |
|------|-------------|
| `benchmarks/priority2/warmup_characterization/cold_start.json` | Cold initialization timing |
| `benchmarks/priority2/warmup_characterization/steady_state_samples.jsonl` | Per-iteration samples (raw) |
| `benchmarks/priority2/warmup_characterization/idle_recovery.json` | Idle recovery results |

## Key Findings

| Metric | Value |
|--------|-------|
| CUDA context initialization | 0.0705 s |
| CuPy import | 0.0035 ms |
| Backend query | 0.030 ms |
| First solver invocation (incl. compilation) | 0.0844 s |
| Kernel compilation (creep) | 0.0006 s |
| Total cold wall | 0.1687 s |
| Warm-up overhead | ~0.54 ms/batch |
| Steady-state per-iteration | 0.0005 s/step (500 μs) |
| Idle recovery | 30 s sleep dominates; 5 iterations only |

## Steady-State Timing Summary

- **Mean per-propagation-step**: 0.0005 s (500 μs)
- **Standard deviation**: <0.0001 s (very consistent)
- **Batches**: 10 × 10 iterations = 100 steps measured

## Inconsistency Documented

The earlier single-sample N=32 result (0.0024s vs 0.0026s, "51% faster") was a **single-sample anomaly**. Multi-sample measurement (5 steps × 3 samples) showed only **0.8% reduction**. This confirms the clock-ramp effect is **not reproducible** from a single sample.

## Next Steps

Proceed to Experiment B (CPU/GPU performance crossover) — the practical question of whether the GPU provides a measurable advantage.
