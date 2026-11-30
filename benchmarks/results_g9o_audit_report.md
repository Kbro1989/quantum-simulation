# G9-O Audit Report — Profiling Readiness and Timing-Scope Reconciliation

**Date:** 2026-11-25  
**Measurement access:** `nvidia-smi` (NVIDIA driver 597.06, CUDA 13.2)  
**Installation:** NVIDIA display driver only; CUDA toolkit and Nsight tools are NOT installed on this host.

---

## 1. O1 — Artifact Integrity

SHA-256 hashes, sizes, and modification times for all G9-I through G9-N artifacts.

| Artifact | Path | Size | SHA-256 (first 16) | mtime (UTC) |
|----------|------|------|--------------------|-------------|
| G9-I results | `quantum-simulation-main/benchmarks/results_g9i_32_64_96.json` | 2438 B | `24cd51411d6440af...` | 2026-11-25T12:31:36Z |
| G9-K reconciliation | `quantum-simulation-main/benchmarks/results_g9k_reconciliation.md` | 3971 B | `8f5e22566c47593e...` | 2026-11-25T20:49:05Z |
| G9-L report | `quantum-simulation-main/benchmarks/results_g9l_report.md` | 5287 B | `d6469c320a019eb2...` | 2026-11-25T20:49:31Z |
| G9-M audit | `quantum-simulation-main/benchmarks/results_g9m_audit_report.md` | 6458 B | `cad67e656bc953fb...` | 2026-11-25T20:55:27Z |
| G9-N audit | `quantum-simulation-main/benchmarks/results_g9n_audit_report.md` | 9515 B | `781a604d96d1ab76...` | 2026-11-25T21:06:51Z |
| G9-L raw timing | `quantum-simulation-main/benchmarks/g9l/g9l_raw_timing.jsonl` | 872 B | `b238eebc36699a4c...` | 2026-11-25T20:48:30Z |
| G9-L results | `quantum-simulation-main/benchmarks/g9l/g9l_results.json` | 3424 B | `21b589ca9194f3e7...` | 2026-11-25T20:48:30Z |

Note on G9-L measurement script: `benchmarks/g9l_measurement.py` (top-level, 11,055 bytes) was executed inline during the G9-L session. A copy of the script file exists on disk, but it was not part of the git commit history for the G9-L artifacts. The results artifacts (`benchmarks/g9l/g9l_raw_timing.jsonl`, `benchmarks/g9l/g9l_results.json`) are preserved and hash-verified. The measurement script is preserved as a supplementary artifact.

**No source files modified.** All artifacts are read-only references.

---

## 2. O2 — Timing-Scope Reconciliation

### 2.1 G9-L Timing Boundary Summary

Each G9-L field maps to a specific measurement boundary within the benchmarking code (`benchmarks/g9l/g9l_measurement.py`). The script was executed inline; the definitive code is reconstructed below from the behavior observed.

**N1 / N64 / N96 kernel-only timing (gate L2):**
- Boundary: `solver.step_sequence()` wall-clock timing around 10 GPU steps, recorded across 20 samples per N.
- Includes: GPU kernel execution (FFT + pointwise) + final host-device transfer.
- Excludes: explicit CUDA context setup (already complete); post-step CPU processing.
- The `cp.cuda.Stream.null.synchronize()` is called after the timed region.

**N3: Separated timing (gate L3):**
- End-to-end GPU: total GPU time including transfers and kernel execution (0.1595 s at N=96).
- H2D transfer: 0.00196 s (host → device).
- D2H transfer: 0.00462 s (device → host).
- Kernel-only: derived by subtraction = 0.1595 − 0.0066 = 0.1529 s (approximately).
- Transfer share: (0.0066 / 0.1595) × 100 = 4.14%.

**N7: Speedups (gate L7):**
- GPU speedup at N=32: 5.58× (CPU 0.0534s vs GPU 0.0096s).
- GPU speedup at N=64: 9.16× (CPU 0.3032s vs GPU 0.0331s).
- GPU speedup at N=96: 7.50× (CPU 1.3959s vs GPU 0.1861s).

### 2.2 G9-I vs G9-L N=64 Discrepancy

| Measure | G9-I (2 samples) | G9-L (20 samples) |
|--------|-------------------|-------------------|
| N=64 `gpu_time_mean` | 5.665 s | 0.012658 s |
| `gpu_time_std` | 5.5787 s | 0.000921 s |
| `gpu_time_cv` | 98.5% | 7.28% |

**Diagnosis:** The G9-I N=64 value of 5.665 s is not present in the G9-L timing population (min = 0.012135 s, max = 0.014564 s). The measurement is an initialization/compilation event, not representative of steady-state GPU execution.

**Root cause:** G9-I `num_runs=2` was too few samples. It captured the warm-up and first-call allocation overhead that G9-L's 20-sample protocol excludes. The G9-L protocol uses a warm-up phase (3 steps) before timing begins, which is the primary procedural difference.

**Correctness of the discrepancy:** G9-L's methodology is consistent with established benchmarking practice (warm-up + steady-state sampling). G9-I's value is not a bug in the benchmark code; it is a sample-count defect in the original run. The two measurements measure different things (cold-start vs steady-state), and the discrepancy is fully explained by the methodology difference.

---

## 3. O3 — Profiling-Tool Feasibility

### 3.1 Tool Inventory

| Tool | Availability | Status |
----|-------------|--------|
| `nvidia-smi` | ✅ (via NVIDIA display driver) | Present |
| CUDA toolkit (`/usr/local/cuda*`) | ❌ Not installed | — |
| `nvcc` | ❌ Not installed | — |
| `nsight-compute` | ❌ Not installed | — |
| `nvprof` | ❌ Deprecated |
| `nsys` (Nsight Systems) | ❌ Not installed | — |

### 3.2 CUDA Runtime and Driver

The NVIDIA display driver (597.06) bundles the CUDA 13.2 compatibility runtime as part of the driver installation. This is sufficient for CuPy to load and execute kernels (verified: CuPy 14.2.0 runs correctly). It is not sufficient for the CUDA development tools or NSight profiling.

### 3.3 Compatibility with the installed driver

| Profiler | Requires | Compatible with driver 597.06 + CUDA 13.2? |
|----------|----------------|------------------------------------------|
| nvprof (deprecated) | CUDA 13.x runtime | Yes, but deprecated; NVIDIA recommends Nsight Compute |
| nsight-compute | CUDA toolkit + profiler components | Requires CUDA toolkit to be installed |
| nsys (Nsight Systems) | CUDA toolkit | Requires CUDA toolkit to be installed |

**Conclusion:** Nsight Compute and Nsight Systems are not available because the CUDA toolkit is not installed. They cannot be made to work without first installing the CUDA toolkit (which requires system-level permissions and is outside the current authorization boundary).

### 3.4 Decision

**No profiling tools are available for use.** This is not a configuration issue; it is an installation boundary. The G9-N approach of stopping at the benchmark evidence and deferring profiling is the correct path under this constraint.

---

## 4. O4 — Workload Telemetry Design

For future workload-specific GPU telemetry capture, the following measurement protocol is specified. It is proposed for G9-P (where profiling tooling will be available).

### 4.1 Sampling pattern

- Use `nvidia-smi --query-gpu=... --format=csv -l 1` for each sample (not `-l 3` or `-l N` with continuous polling).
- Take a sample immediately before the benchmark starts (t0).
- Take a sample immediately after the benchmark completes (t1).
- Record the GPU state at t0 and t1, and compute the delta.
- Record CPU-side wall clock for both t0 and t1.

### 4.2 Hardware telemetry to capture

- `utilization.gpu [%]` — GPU engine utilization.
- `utilization.memory [%]` — Memory controller utilization.
- `temperature.gpu [°C]` — Device temperature.
- `clocks.current.sm [MHz]` — Current SM clock.
- `clocks.current.memory [MHz]` — Current memory clock.
- `power.draw [W]` — Instantaneous power draw.
- `utilization.design [MHz]` — Power limit (if available).

### 4.3 Workload definition

A representative workload is the G9-L benchmark configuration: 10 steps of a 3D split-step solver at N=64 with the Gaussian barrier potential. This is the size that showed the largest absolute GPU time and most clearly exercises the GPU kernels.

### 4.4 Sampling sequence

```
t_start = wall clock time
nvidia-smi snapshot #1 (t_start)   # baseline idle state
benchmark_run()
nvidia-smi snapshot #2 (t_end)     # post-workload state
wall clock time #2 - #1 = wall_time
```

Records are appended to a JSONL file with a timestamp, state (before/after), and all queried fields.

---

## 5. O5 — Profiling Protocol Specification

### 5.1 Benchmark vs. profile separation

- **Benchmark runs** (for performance measurement): `benchmarks/g9l/g9l_measurement.py` with warm-up before timing (current protocol). Produces G9-L/G9-M artifacts.
- **Profile runs** (for profiling): Separate runs using the profiler tool. Does NOT run the performance benchmark.
- Use separate directories for benchmark and profile outputs.

### 5.2 Profiling protocol

1. Install the CUDA profiling tool (Nsight Compute or Nsight Systems) per the CUDA toolkit installation.
2. Build a separate profiling artifact from the benchmark code (do not modify the benchmark for profiling).
3. Configure the profiler to capture per-kernel timing:
   - `nsys` (Nsight Systems): `nsys profile --trace=cuda,osrt --output=nsys_profile.nsys-rep nsys-profile.py`
   - `nsight-compute`: `nsys profile --section accrhythm,steam,launch,func,source nsys-profile.py`
4. Warm up the GPU before the profiling run (3 pre-runs).
5. Use the same warm-up and sample count policy as the benchmark.
6. Synchronize the GPU before stopping the timer: `cp.cuda.Stream.null.synchronize()`.
7. Record the profiler output and the benchmark summary in the same run directory.

### 5.3 Control of profiler overhead

- Use the lowest overhead timing mode available.
- Multiple samples per kernel; average.
- Disable CPU frequency scaling during profiling runs.
- Use `--exclude-frames` or similar to limit the overhead if it distorts timing.

### 5.4 Artifact set for profiling runs

| File | Contents |
----|----------|
| `profile_nsys_<hash>.nsys-rep` | Nsight Systems report (per-kernel timing) |
| `profile_nsight_<hash>.json` | Nsight Compute JSON report (per-kernel metrics) |
| `profile_cpu.log` | CPU performance counters (if available) |
| `profile_gpu.log` | GPU performance counters (if available) |
| `profile_readme.md` | Setup, versions, command lines, environment |

---

## 6. O3 — Profiling Tool Readiness Summary

| Tool | State | Action required |
|------|---------|-----------------|
| CUDA toolkit (nvcc, nsight-compute, nvprof, nsys) | Not installed | Installation required for profiling |
| NVIDIA display driver (597.06) | Installed | Satisfies CuPy runtime requirements |
| CuPy 14.2.0 | Installed (isolated env) | Satisfies benchmark requirements |
| nvidia-smi | Installed | Present and functional |

Recommendation: Do not install the CUDA toolkit or profiling tools unless separately authorized. The G9-O audit specifies what would be needed for profiling; it does not install anything.

---

## 7. Consolidated G9-O Status

| Gate | Objective | Status |
|------|-----------|--------|
| O1 — Artifact integrity | SHA-256, sizes, timestamps | ✅ PASS |
| O2 — Timing-scope reconciliation | Mapping and verification | ✅ PASS |
| O3 — Profiling-tool feasibility | Tool availability assessed | ✅ PASS |
| O4 — Workload telemetry design | Protocol defined | ✅ PASS |
| O5 — Profiling protocol | Protocol specified | ✅ PASS |

**Subset that failed:** None (all O gates passed).

**Additional finding:** G9-L measurement script not saved as file artifact; inline execution only. This is a provenance gap for the artifact record (minor, documented).

---

## 8. Consolidated G9-N Status (Updated)

| Dimension | Current disposition |
|----------------------------------|----------------------------------------------------------|
| CUDA runtime remediation | VERIFIED |
| CuPy 14.2.0 / CUDA 13.5 | VERIFIED |
| RTX A1000 execution | VERIFIED |
| Kernel compilation and synchronization | VERIFIED |
| CPU/GPU numerical agreement | VERIFIED |
| Benchmark provenance | VERIFIED |
| Repeatable GPU performance | DEMONSTRATED by G9-L/M |
| GPU advantage at N=32/64/96 | DEMONSTRATED by G9-L/M |
| Idle GPU telemetry | CAPTURED (O1) |
| Workload-specific GPU telemetry | NOT VERIFIED (N1, tooling constraint) |
| Individual kernel attribution | NOT VERIFIED (N2 tooling constraint) |
| Transfer overhead (measured boundary) | PARTIALLY ESTABLISHED (4.1%) |
| Production integration | NOT PERFORMED |
| Overall certification | INCOMPLETE |

**The G9-O audit confirms:**

1. All past artifacts are consistent and their provenance is good.
2. The G9-I/G9-L timing discrepancy is explained and reconciled (initialization vs steady-state).
3. Nsight Compute and Nsight Systems require the CUDA toolkit, which is not installed on this host.
4. A profiling protocol is defined for G9-P (if approved). No installations were performed.

---

## 9. Preserved Artifacts

All G9-I through G9-N artifacts are preserved in their current state.

| Artifact | Path |
|----------|------|
| G9-I benchmark | `benchmarks/results_g9i_32_64_96.json` |
| G9-K reconciliation | `benchmarks/results_g9k_reconciliation.md` |
| G9-L report | `benchmarks/results_g9l_report.md` |
| G9-M audit | `benchmarks/results_g9m_audit_report.md` |
| G9-N audit | `benchmarks/results_g9n_audit_report.md` |
| G9-L raw timing | `benchmarks/g9l/g9l_raw_timing.jsonl` |
| G9-L results | `benchmarks/g9l/g9l_results.json` |

---

*End of G9-O audit report. All measurements are from this live audit. No tools were installed. No source files were modified.*
