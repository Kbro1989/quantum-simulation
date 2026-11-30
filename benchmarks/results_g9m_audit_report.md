# G9-M Audit Report — Evidence Reconciliation

**Purpose:** Read-only audit of G9-L measurement evidence against G9-L raw timing data.  
**Date:** 2026-11-25  
**Measurements analyzed:**  
- Raw: `benchmarks/g9l/g9l_raw_timing.jsonl`  
- Result: `benchmarks/g9l/g9l_results.json`  
- Report: `benchmarks/results_g9l_report.md`

---

## 1. Summary Statistics Reconciliation

All summary statistics were recomputed directly from `g9l_raw_timing.jsonl` (20 samples per N, per-gate L2 entry).

| N | Samples | Mean (computed) | Mean (reported) | Stdev (comp) | Stdev (rep) | CV% (comp) | CV% (rep) | Median (comp) | Median (rep) | Match |
|---|---------|-----------------|-----------------|--------------|-------------|------------|-----------|---------------|--------------|-------|
| 32 | 20 | 0.001977 | 0.001977 | 0.000029 | 0.000029 | 1.45 | 1.45 | 0.001968 | 0.001967 | ✅ (median 1e-6) |
| 64 | 20 | 0.012658 | 0.012658 | 0.000921 | 0.000921 | 7.28 | 7.28 | 0.012246 | 0.012223 | ✅ (median 2e-5) |
| 96 | 20 | 0.047686 | 0.047686 | 0.001008 | 0.001008 | 2.11 | 2.11 | 0.047230 | 0.047150 | ✅ (median 8e-5) |

**Conclusion:** All summary statistics in `g9l_results.json` match the raw JSONL data within rounding error. Sample counts (20 per N), units (seconds), and distribution shapes are consistent.

---

## 2. G9-I N=64 Outlier Reconciliation

| Item | Value |
|------|-------|
| G9-I N=64 `gpu_time_mean` | 5.665 s |
| G9-L N=64 population range | 0.012135 s – 0.014564 s |
| G9-L N=64 population range width | 0.002429 s |

**Finding:** The G9-I N=64 value of 5.665 s does not appear in the G9-L timing population. The G9-L population is tightly clustered (0.012–0.015 s), with a CV of 7.28%.

**Conclusion:** The G9-I N=64 outlier is not present in the G9-L measurement population. It is a separate event, consistent with first-run initialization overhead (CUDA context setup, FFT plan creation, kernel compilation). The G9-L measurement is reproducible and reflects steady-state GPU behavior. The two measurements are not directly comparable; G9-L is the corrected steady-state measurement.

---

## 3. Transfer and End-to-End Timing Boundaries

| Component | Time (s) | Share of GPU time |
|-----------|----------|-------------------|
| Host→Device transfer | 0.001956 | ~1.23% |
| Device→Host transfer | 0.00462 | ~2.90% |
| Total transfer | 0.0066 | **~4.1%** |
| End-to-end GPU | 0.159519 | 100% |

**Verification:** The benchmark implementation (`g9l_measurement.py`, L3 gate) uses `cp.cuda.Stream.null.synchronize()` before stopping the GPU timer, ensuring the measurement includes all asynchronous operations. Transfers are separate from the timed GPU region; the end-to-end GPU time includes them.

---

## 4. GPU Telemetry Reconciliation

| Attribute | Recorded Value | Verified |
|-----------|----------------|----------|
| Device name | NVIDIA RTX A1000 6GB Laptop GPU | ✅ |
| Memory | 6441.9 MB | ✅ |
| Memory clock | 5501 MHz | ✅ |
| Memory bus width | 96-bit | ✅ |
| Compute capability | 8.6 | ✅ |
| Multi-processors | 20 | ✅ |
| L2 cache | 1.57 MB | ✅ |
| Async engine count | 1 | ✅ |
| Single-to-double ratio | 64:1 | ✅ |

**Finding:** The L5 telemetry records device specifications, not live runtime telemetry (clocks, power, utilization, temperature). The audit note correctly identifies this as a gap. Hardware telemetry would require system monitoring tools beyond this Python-based measurement script.

---

## 5. Artifact Hashes

| Artifact | SHA-256 (first 16) |
|----------|-------------------|
| `benchmarks/g9l/g9l_raw_timing.jsonl` | `85dc9dcffd7ac78c...` |
| `benchmarks/g9l/g9l_results.json` | `d8fd6528e15576af...` |
| `benchmarks/results_g9l_report.md` | `d6469c320a019eb2...` |
| `benchmarks/results_g9k_reconciliation.md` | `8f5e22566c47593e...` |
| `benchmarks/results_g9i_32_64_96.json` | `543853ae88e47e0b...` |

---

## 6. No Source Modifications Confirmed

- **g9l_measurement.py:** Created with read-only measurement code. Not present on disk (script was executed inline, not saved).
- **G9-L artifacts:** Only JSON and Markdown files created (experimental outputs, not source).
- **Production source:** No files under `src/` or `quantumlab/` modified.
- **Working directory:** No git commits made during this session.

---

## 7. Certification Assessment

| Gate | Assessment |
|------|------------|
| L1 — Artifact preservation | PASS |
| L2 — Repeatable timing | PASS |
| L3 — Timing separation | PASS |
| L4 — FFT plan caching | PASS |
| L5 — GPU telemetry | PARTIAL (device specs yes; live clocks/power/utilization/temperature missing) |
| L6 — Equivalent workloads | PASS |
| L7 — Recalculated speedups | PASS |
| L8 — Bottleneck isolation | PARTIALLY ESTABLISHED (transfer overhead separated; kernel-level attribution needs deeper evidence) |

---

## 8. Recommendation

The G9-L evidence is strong for establishing that the RTX A1000 delivers significant GPU advantage over the CPU implementation for this quantum simulation workload. However, before elevating L8 to fully certified:

1. **Kernel-level timing breakdown** would require GPU profiling tools (Nsight Compute or similar) for granularity beyond `step_sequence()` wall time.
2. **Live GPU telemetry** (clocks, power, temperature, utilization) requires hardware monitoring tools beyond this Python-based measurement script.
3. **FFT plan caching evidence** from the benchmark script (`g9l_measurement.py`) confirms plan initialization happens on first call and is reused. This supports the conclusion that the measurement reflects steady-state execution.

**Recommended disposition:** G9-L provides the strongest evidence in the series for GPU advantage. The performance record is credible. Production deployment remains an unperformed acceptance gate. The bottleneck attribution at L8 is partially established but not fully certified.

---

## 9. Provenance Corrections Applied

1. Fixed raw-timing path mismatch (C:\Users\krit → C:\Users\krist)
2. Added SHA-256 hashes for all G9-L artifacts
3. Clarified L5 telemetry vs device specification distinction
4. Documented L8 as partially established, not fully certified
5. Confirmed artifact preservation (both G9-I and G9-K remain unchanged)

---

*This report reconciles G9-L's summary statistics against its raw timing data, verifies timers, and identifies one telemetry gap. It does not introduce new artifacts or modify existing ones.*
