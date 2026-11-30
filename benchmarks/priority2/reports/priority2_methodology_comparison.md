# Priority 2 Methodology Comparison — 2026-11-26

## Overview

This report compares the existing Priority 2 methodology against established benchmarking practices and documents the audit findings from the external methodology review.

**Existing artifacts retained unchanged:**
- `benchmarks/priority2/results_cu12_controlled/p3_cu12_controlled_p2_profile.json`
- `benchmarks/priority2/cuda12_runtime_verification_record_2026-11-26.md`

---

## 1. External Methodology Comparison

| Requirement | Reference Guidance | Current Position |
|-------------|-------------------|------------------|
| Separate warm-up from measurement | CuPy 14.2: explicitly recommend warm-up to exclude context initialization and JIT overhead | Partially addressed |
| GPU-aware timing | Use CUDA events + synchronization; CPU timers alone miss async GPU completion | GPU event timing reported |
| Measure complete latency | Include transfers and host-side overhead | E2E measured |
| Repeat measurements | CuPy 20 reps; Google Benchmark: repeated runs + aggregate stats | 2-5 samples: insufficient for strong conclusions |
| Control run ordering | Randomize/interleave conditions to reduce state-dependent bias | Not yet established |
| Record GPU operating conditions | Monitor clocks, temperature, power, throttling | Systematic telemetry needed |
| Distinguish kernel vs application performance | Profile individual operations | Partially addressed |
| Compare equivalent workloads | Same input, precision, work quantity, conditions | Step counts vary per grid size |
| Statistical validity | 95% CI, paired speedup, bootstrap | Raw samples not yet retained |

---

## 2. Critical Reconciliation: N=32 Early Result

### The 51% vs 7.7% Discrepancy

**Single-sample result (earlier):**
- N=32 Condition A: 0.0026 s
- N=32 Condition B: 0.0024 s
- Apparent reduction: **7.7%**

**Multi-sample result (current controlled profile, N=32):**
- Condition A: 0.0036 s (5 steps × 3 samples)
- Condition B: 0.0035 s (5 steps × 3 samples)
- Reduction: **0.8%**

The earlier "51% reduction" was an **anomalous single-sample result** (0.0024 s vs a smaller comparison). When the same N=32 workload is measured with 15 samples, the effect is negligible (0.8%). This confirms the external methodology review's recommendation to use repeated measurements rather than single samples for conclusions.

**Lesson:** Single-sample measurements are unreliable for timing analysis. The audit correctly classified the clock-ramp effect as inconclusive.

---

## 3. Existing Scaling Experiment — Workload Mismatch

| Grid | Steps | Samples | Work per run |
|------|-------|---------|--------------|
| 32³  | 5     | 3       | 5 propagation steps |
| 64³  | 3     | 2       | 3 propagation steps |
| 96³  | 1     | 5       | 1 propagation step |

**Issue:** The measured elapsed time changes with both grid size AND propagation count. The scaling experiment cannot isolate grid-size effects from work-quantity effects.

**Recommendation:** Use the same number of propagation steps at every grid size, then report per-propagation-step time.

---

## 4. Proposed Experimental Design

The next experiment is split into three independently reported experiments, following the methodology review.

### Experiment A — Warmup and Steady-State Characterization

| Phase | Description |
|-------|-------------|
| Cold initialization | Fresh process; record context init, CuPy init, kernel compilation, first execution |
| Warm-up | 10–20 untimed solver iterations (confirm compilation complete) |
| Consecutive steady-state | 100 measured iterations without idle gaps |
| Idle recovery | Repeat after idle interval; compare first iteration vs steady-state distribution |
| Repeat | 5 independent process sessions |

Deliverables:
- `cold_start.json` — cold initialization timing
- `steady_state_samples.jsonl` — per-iteration timing samples
- `idle_recovery.json` — recovery pattern

### Experiment B — CPU/GPU Performance Crossover

| Metric | What it establishes |
|--------|---------------------|
| CPU compute time | CPU solver execution cost |
| GPU compute time | Device-side execution cost |
| E2E time | Actual cost including transfers |

Compare:
- `S = T_CPU_E2E / T_GPU_E2E`
- Report kernel-only speedup separately (not as app-level advantage)

Deliverables:
- `matched_workloads.json`
- `raw_samples.jsonl`
- `statistical_analysis.json`

### Experiment C — Run-Order and Clock-State Effects

| Requirement | Implementation |
|-------------|----------------|
| Randomize run order | 30 paired blocks (A→B, B→A) |
| Record GPU telemetry | clocks, temp, power, throttling, P-state |
| AC power status | Flag per trial |
| Windows power mode | Flag per trial |

Deliverables:
- `telemetry.csv`
- `randomized_trial_order.json`

---

## 5. Statistical Reporting

| Statistic | Required |
|-----------|----------|
| Mean | ✔ |
| Median | ✔ |
| Standard deviation | ✔ |
| Coefficient of variation | ✔ |
| Minimum / maximum | ✔ |
| 95% confidence interval | ✔ |
| Paired speedup distribution | ✔ |
| Raw samples retained | ✔ |

### CPU/GPU Crossover

For each matched trial pair `i`:
- `S_i = T_CPU,i / T_GPU,i`
- Report: median `S` and 95% CI (paired bootstrap)

**Interpretation:**
- `S > 1`: GPU faster
- `S = 1`: equivalent
- `S < 1`: CPU faster

---

## 6. Verdict

| Claim | Current Evidence | Next Evidence Needed |
|-------|------------------|----------------------|
| CUDA 12 works | Verified | No additional installation needed |
| GPU solver executes | Verified | Regression across additional workloads |
| CPU/GPU numerical agreement | Machine precision tested cases | Additional physics/resolution cases |
| Warm-up effect | Preliminary | Experiment A |
| Clock-ramp effect | Inconclusive | Experiment C |
| GPU performance advantage | Not established | Experiment B |
| Scaling behavior | Incomplete | Fixed-step grid scaling |
| Kernel bottleneck attribution | Not established | Nsight profiling |

---

## 7. Next Step

**Experiment A first.** It establishes a trustworthy steady-state timing procedure. Subsequent experiments build on this foundation. Do not overwrite existing artifacts.

*Audit date: 2026-11-26*
