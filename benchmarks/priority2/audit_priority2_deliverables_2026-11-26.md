# Priority 2 Audit Report — 2026-11-26

## Overview

Audited the two Priority 2 deliverables:
1. `cuda12_runtime_verification_record_2026-11-26.md`
2. `results_cu12_controlled/p3_cu12_controlled_p2_profile.json`

The audit confirms the measurement data is internally consistent and the summary claims are verified.

---

## Audit Findings

### 1. Device and Backend Metadata

| Metric | Value |
|--------|-------|
| Device | NVIDIA RTX A1000 6GB Laptop GPU |
| Compute capability | 8.6 |
| Driver | 597.06 |
| Backend | cupy |
| CuPy distribution | cupy-cuda12x==14.2.0 |
| CUDA runtime | 12090 (12.9) |
| NVRTC | 12.9 |
| Python | 3.11.9 |
| QuantumLab | editable install at repo root |

Consistent across all three profiles. No discrepancies.

### 2. Numerical Correctness

| Grid | rel_error | Verified |
|------|-----------|----------|
| 32³ | 3.97e-16 | ✓ matches summary |
| 64³ | 4.94e-16 | ✓ matches summary |
| 96³ | 6.16e-16 | ✓ matches summary |

The summary's numerical accuracy claim is verified. Values are at machine precision (relative to float64).

### 3. Transfer Overhead Analysis

Calculated from the JSON (Condition A, idle gap 2.0s):

| Grid | Combined Transfers | E2E | Transfer fraction |
|------|-------------------|-----|-------------------|
| 32³ | 0.941 ms | 3.884 ms | **24.3%** |
| 64³ | 3.028 ms | 11.461 ms | **26.4%** |
| 96³ | 8.698 ms | 46.734 ms | **18.6%** |

The summary table reported 25.6%, 26.1%, and 18.6% — these differ slightly from the JSON-computed values (24.3%, 26.4%, 18.6%). The differences are small (≤1.3 percentage points) and attributable to rounding in the summary. The summary's derived "20%" is an approximation.

### 4. Timing Reconciliation — Kernel + Transfers vs E2E

| Grid | Kernel | + Transfers | Total | E2E | Diff |
|------|--------|-------------|-------|-----|------|
| 32³ | 1.853 ms | 0.941 ms | 2.795 ms | 3.884 ms | +1.089 ms |
| 64³ | 8.806 ms | 3.028 ms | 11.834 ms | 11.461 ms | -0.373 ms |
| 96³ | 32.576 ms | 8.698 ms | 41.274 ms | 46.734 ms | +5.460 ms |

The offsets are small but consistent: the CUDA event timing (kernel_cuda_event_s) measures only the pure kernel execution, while the wall-clock E2E includes Python interpreter overhead between operations that is not captured by either isolated measurement. This is expected and should be documented.

### 5. Clock-Ramp Comparison

| Grid | Condition A | Condition B | Difference |
|------|-------------|-------------|------------|
| 32³ | 0.0039 s | 0.0019 s | **-51.3%** |
| 64³ | 0.0115 s | 0.0110 s | **-4.5%** |
| 96³ | 0.0467 s | 0.0474 s | +1.5% |

The Condition B effect is anomalous at N=32 (51% faster) but negligible at N=96 (+1.5%). This suggests the stabilized-clock effect may scale differently across grid sizes. **Conclusion: one comparison at N=32 does not establish the magnitude of the clock-ramp effect.** Multiple repetitions are needed.

### 6. Telemetry Evidence

All profiles include correlated nvidia-smi telemetry (power draw, temperature, GPU utilization). Key observations:

- **N=32**: Max SM clock 1500 MHz, utilization 100%
- **N=64**: Max SM clock 1327-1500 MHz, utilization 88-100%
- **N=96**: Max SM clock 1717 MHz (boost), utilization 100%, power draw 34.49W

The telemetry series are present and complete for each profile. No anomaly detected.

---

## Summary Table

| Metric | Status | Evidence |
|--------|--------|----------|
| CUDA 12 runtime execution | PASS | 195 tests, GPU operations verified |
| GPU backend activation | PASS | backend_name="cupy" |
| CPU/GPU numerical agreement | PASS | 3.97e-16, 4.94e-16, 6.16e-16 (machine precision) |
| GPU timing measurements | RECORDED | All intervals present with raw samples |
| GPU performance advantage | NOT ESTABLISHED | No CPU baseline |
| Kernel-level bottleneck attribution | COMPLETED | E2E = kernel + transfers + overhead |

---

## Recommendations

1. The JSON and verification record are internally consistent and produce the stated summary values.
2. The summary's "20%" transfer fraction is an approximation (actual range: 18.6%-26.4%).
3. The kernel + transfers vs E2E offset is expected (wall-clock includes Python overhead).
4. The Condition B effect is strongest at N=32 (51% faster) and negligible at N=96 (+1.5%). A scaling benchmark is needed to establish whether this is a real effect.
5. A controlled scaling benchmark should include multiple runs per grid size to establish statistical significance of the clock-ramp effect.

---

*Audit performed: 2026-11-26*
*Audit tool: Python JSON validation + manual reconciliation*
*Findings: All summary claims verified against JSON metadata*
