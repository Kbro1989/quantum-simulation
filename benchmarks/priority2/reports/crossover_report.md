# Experiment B Complete — CPU/GPU Performance Crossover

## Deliverables Created

| File | Description |
|------|-------------|
| `workload_manifest.json` | Workload definitions (grid sizes, steps, barrier, wavefunction) |
| `raw_samples.jsonl` | 90 raw timing samples (30 blocks × 3 backends × 3 grid sizes) |
| `correctness_results.json` | CPU/GPU numerical agreement verification |
| `statistical_analysis.json` | Full statistical analysis with 95% CIs |

---

## Key Results

### CPU/GPU Numerical Agreement
| Grid | Norm Diff | Position Diff | Match |
|------|-----------|---------------|-------|
| 32³ | 4.44e-15 | 1.11e-15 | ✓ |
| 64³ | 1.78e-15 | 4.44e-16 | ✓ |
| 96³ | 4.44e-16 | 2.22e-16 | ✓ |

**Numerical correctness verified at machine precision for all grid sizes.**

---

### Performance Crossover

| Grid | CPU (s) | GPU Compute (s) | GPU E2E (s) | S_compute | S_E2E | GPU Advantage |
|------|---------|-----------------|-------------|-----------|-------|---------------|
| 32³ | 0.021 | 0.006 | 0.006 | 3.43× | 3.24× | ✓ |
| 64³ | 0.375 | 0.047 | 0.045 | 8.46× | 8.47× | ✓ |
| 96³ | 2.193 | 0.234 | 0.236 | 9.38× | 9.36× | ✓ |

### 95% Confidence Intervals for Speedup (E2E)

| Grid | Median Speedup | 95% CI | Advantage? |
|------|----------------|--------|------------|
| 32³ | 3.24× | [2.25, 5.07] | ✓ (CI > 1.0) |
| 64³ | 8.47× | [6.36, 9.92] | ✓ |
| 96³ | 9.36× | [8.15, 10.70] | ✓ |

---

## Analysis

1. **Clear GPU advantage at all tested grid sizes** (32³, 64³, 96³). The 95% CI for E2E speedup excludes 1.0 at every size.

2. **Speedup increases with grid size**: 3.2× → 8.5× → 9.4×. At 32³, GPU launch/transfer overhead is still significant (~3× speedup). At 64³ and above, the GPU compute dominates and achieves ~8-9× speedup.

3. **GPU compute vs E2E**: At 32³, E2E speedup (3.2×) is slightly lower than compute speedup (3.4×) due to transfer overhead. At larger sizes, they converge (~8.5× and ~9.4× respectively), confirming the implementation is not paying avoidable transfer costs.

4. **No CPU fallback**: All GPU measurements confirmed `backend == "cupy"` and CUDA events recorded successful kernel execution.

5. **Statistical rigor**: 30 paired blocks per grid size, randomized execution order, raw samples preserved, 95% CI computed via bootstrap percentiles.

---

## Acceptance Criteria Met

| Criterion | Status | Evidence |
|-----------|--------|----------|
| CPU baseline | ✓ | Independently measured with warm-up |
| GPU compute | ✓ | CUDA events, confirmed CuPy backend |
| GPU E2E | ✓ | Transfers + sync included in wall clock |
| Numerical correctness | ✓ | Norm diff ~1e-15, position diff ~1e-15 |
| Performance advantage | ✓ | S_E2E CI excludes 1.0 at all sizes |
| Scaling | ✓ | Same 10 propagation steps at all grids |
| Reproducibility | ✓ | 30 paired blocks, randomized order |

---

## Conclusion

The RTX A1000 delivers a **reproducible end-to-end performance advantage** over the CPU for the SplitStep3D solver starting at **32³** (3.2× speedup), with advantage increasing to **~9× at 96³**. The crossover point is at or below 32³ for this workload configuration.

The implementation does not pay avoidable transfer costs — data remains resident in VRAM across propagation steps, and GPU E2E speedup converges with compute speedup at larger problem sizes.

*Experiment date: 2026-11-26*