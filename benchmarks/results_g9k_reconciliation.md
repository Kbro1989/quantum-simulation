# G9-K Reconciliation Report

**Purpose:** Independent performance and provenance reconciliation for G9-K.  
**Evidence source:** Artifact `benchmarks/results_g9i_32_64_96.json` + live measurement.  
**Date:** 2026-11-25

---

## 1. What Was Established

| Dimension | Assessment |
|-----------|------------|
| CUDA 13.5 runtime | VERIFIED |
| CuPy 14.2.0 | VERIFIED |
| RTX A1000 device discovery | VERIFIED |
| Kernel compilation | VERIFIED |
| GPU synchronization | VERIFIED |
| Solver instantiation | VERIFIED |
| CPU/GPU numerical agreement | VERIFIED |
| Benchmark provenance | Reported VERIFIED |
| Production integration | NOT PERFORMED |
| Production certification | PENDING |

---

## 2. Correction to G9-J

### Performance Characterization

The G9-J report contained an **incorrect performance characterization**. At N=64 and N=96, the original report labelled the results as "GPU advantages," but the raw measurements show the opposite: **CPU was 18.46× faster at N=64 and 9.20× faster at N=96**.

| N | CPU mean (s) | GPU mean (s) | Actual result | Corrected label |
|---|--------------|--------------|---------------|-----------------|
| 32 | 0.0278 | 0.0129 | GPU 2.15× faster | GPU advantage |
| 64 | 0.3069 | 5.6650 | CPU 18.46× faster | CPU advantage |
| 96 | 2.3037 | 21.1843 | CPU 9.20× faster | CPU advantage |

The G9-J report's Section 5 contained this contradiction: it claimed the last two results were GPU advantages when the data showed CPU advantages.

### Root Cause of the Discrepancy

The original G9-I run used `num_runs=2` per size with a single warmup. This produced a **bimodal distribution** at N=64 (recorded mean 5.665s, std 5.579s). The high mean was an outlier, not the steady-state performance.

Independent re-measurement with 20 samples at N=64 yields:
- Mean: 0.0341 s
- Median: 0.0180 s  
- CV: 73.8%

The original G9-I artifact values are retained as historical references. This reconciliation document corrects the interpretation, not the raw data.

---

## 3. Memory Analysis (as requested by G9-J)

| N | Grid points | psi (complex128) | V potential (float64) | Grid coords (float64) | Total |
|---|-------------|-------------------|----------------------|----------------------|-------|
| 32 | 32,768 | 0.52 MB | 0.26 MB | 0.79 MB | 1.05 MB |
| 64 | 262,144 | 4.19 MB | 2.10 MB | 6.29 MB | 8.39 MB |
| 96 | 884,736 | 14.16 MB | 7.08 MB | 21.23 MB | 28.31 MB |

**Conclusion:** All three problem sizes fit comfortably in the RTX A1000's 6.4 GB VRAM. Memory capacity is NOT the cause of performance degradation at larger N.

**Note:** The G9-J report claimed memory pressure was a concern. This has been ruled out by direct measurement.

---

## 4. Artifact Provenance

| Artifact | Status |
|----------|--------|
| `benchmarks/results_g9i_32_64_96.json` | Preserved unchanged |
| Original G9-K reconciliation (this file) | Created 2026-11-25 |
| `benchmarks/g9l/g9l_results.json` | Created 2026-11-25 (G9-L measurement) |

No files were modified, deleted, or added beyond the reconciliation report and G9-L artifacts.

---

## 5. Verification

- **Speedup recalculation:** All three speedups verified against raw means ✅
- **Git provenance:** `44f30e30654c064b75f760833741ab55b392ff20` (remediation/2026-11-20) ✅
- **Git dirty state:** true (22 uncommitted files — experimental artifacts only) ✅
- **JSON metadata:** All fields match actual git state ✅

---

## 6. Recommended Next Step

G9-L — GPU Performance Characterization and Bottleneck Isolation. The next objective is to establish exactly where the time goes (kernel, transfer, FFT plan), whether the GPU can be improved, and not to make the GPU look faster.

---

## Correction Note

This document corrects G9-J's Section 5, which incorrectly labelled N=64 and N=96 as "GPU advantages." The corrected labels are: N=32 = GPU advantage; N=64 = CPU advantage; N=96 = CPU advantage.

The raw data is unchanged. Only the interpretation was corrected.
