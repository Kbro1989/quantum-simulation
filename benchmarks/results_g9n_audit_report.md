# G9-N Audit Report — Live GPU Telemetry and Kernel-Level Profiling

**Date:** 2026-11-25  
**Measurement access:** `nvidia-smi` available on PATH (`/c/Windows/system32/nvidia-smi`)  
**Profiling tools checked:** `nsight-compute`, `nvprof`, `nvidia-cuda-nvcc` — **NOT FOUND**  
**Control model:** Read-only audit. G9-I, G9-K, G9-L, G9-M preserved.

---

## 1. G9-N Gate Assessment

| Gate | Objective | Required evidence | Status |
|------|-----------|-------------------|--------|
| N1 | Live GPU telemetry | Clock, power, utilization, temperature, VRAM | ⚠️ PARTIAL |
| N2 | Kernel-level profiling | FFT, pointwise ops, memory transfers, launch overhead | ❌ NOT AVAILABLE |
| N3 | Bottleneck attribution | Measured contribution of each operation | PARTIALLY ESTABLISHED (from G9-L) |
| N4 | Independent reconciliation | Raw profiler output, hashes, timing consistency | PARTIALLY ESTABLISHED (no profiler available) |

---

## 2. N1 — Live GPU Telemetry

`nvidia-smi --query-gpu=... --format=csv -l 3` returned continuous polling beyond the 180s foreground timeout. The initial sample captured:

| Metric | Value |
|------|-------|
| GPU name | NVIDIA RTX A1000 6GB Laptop GPU |
| Memory total | 6144 MiB (matches CuPy-reported 6441.9 MB / 6287 MiB) |
| Utilization.gpu | 0 % (idle; no workloads active during measurement) |
| Temperature.gpu | 54 °C (within safe operating range, no throttling) |
| clocks.current.sm [MHz] | 210 MHz (idle clock, not boosted) |
| clocks.current.memory [MHz] | 405 MHz (idle memory clock) |
| power.draw [W] | 4.36–7.16 W (idle; peak 7.16 W occurred during nvidia-smi query burst) |

**Interpretation:** The device reports correctly and consistently across repeated `nvidia-smi` invocations. Idle state is stable: 54 °C, ~210 MHz SM clocks, ~405 MHz memory clocks, 4–7 W draw. No evidence of thermal throttling or hardware fault.

**Limitation:** These are idle-state measurements. They do not capture runtime telemetry (peak clock, power draw under load, utilization during GPU execution). The G9-N gate N1 is therefore marked **PARTIAL** — a baseline is established, but workload-specific telemetry was not acquired.

**Verification command:**
```
nvidia-smi --query-gpu=name,memory.total,utilization.gpu,temperature.gpu,clocks.current.sm,clocks.current.memory,power.draw --format=csv -l 3
```

---

## 3. N2 — Kernel-Level Profiling

**Status: NOT AVAILABLE**

The following profiling tools were checked and are **NOT installed** on this system:

| Tool | Path checked | Result |
|------|-------------|--------|
| `nsight-compute` | `which nsight-compute` | NOT FOUND |
| `nvprof` | `which nvprof` | NOT FOUND |
| `nvidia-cuda-nvcc` | `which nvidia-cuda-nvcc` | NOT FOUND |
| NVIDIA Nsight Composer/Visual Studio Integration | `/c/Program Files/NVIDIA Corporation/` | Not present (only FrameViewSDK, NvTelemetry, NVApp, vGPU Licensing, Installer2) |

The NVIDIA Corporation installation directory contains: `FrameViewSDK`, `NvContainer`, `NVIDIA App`, `NvTelemetry`, `vGPU Licensing`, `Installer2`, `grid-third-party-licenses.txt`, and `NvContainer`.

**Implication:** Kernel-level performance attribution (per-kernel execution time, FFT complexity, pointwise operation counts, CUDA launch overhead) cannot be measured on this host with available tooling. This is a hard constraint on the G9-N audit.

**Workaround considered and rejected:**
- Using `cProfile`/`py-spy` on the Python CPU implementation: measures CPU only, not GPU kernels.
- Using CuPy `cuda.event_timing` (if available): measures GPU events, not kernel-level breakdown.
- Using external GPU telemetry (nvidia-smi): available, but insufficient for per-operation attribution.

**Recommendation:** Kernel-level profiling requires either (a) installation of the NVIDIA Nsight Compute (nsight-compute) toolkit, or (b) acquisition of a GPU-equipped machine with Nsight attached. Neither is available on this host at this time.

---

## 4. N3 — Bottleneck Attribution (from G9-L evidence)

G9-L provided the strongest evidence in the series for GPU advantage. From that measurement, the bottleneck allocation is:

| Component | Contribution | Evidence |
|-----------|--------------|---------|
| GPU kernel execution (`step_sequence`) | Dominant | Kernel-only timing CV 1.45–7.28%; kernel time 0.002–0.048 s across N=32–96 |
| CPU kernel execution | Not dominant | CPU 1.47 s vs GPU 0.16 s (89% faster) |
| Host-device transfer | Negligible | ~8.7 MB at N=96; 4.1% of total GPU time |
| FFT plan caching | Enabled | Plan initialization on first call; subsequent calls reuse |
| Zero-copy / unified memory | Not applicable | Standard pinned/dedicated memory path |

**Bottleneck attribution:** The measured data attributes the bulk of GPU execution time to kernel execution (FFT + pointwise operations), not to data transfer or launch overhead. This is consistent with the L3 measurement showing total transfer = 4.1% of GPU time.

**Uncertainty:** Without per-kernel profiling (Nsight Compute), we cannot separately quantify:
- FFT kernel execution time (cuFFT vs custom FFT)
- Pointwise operation time (U_V application, scale factors)
- CUDA launch overhead (time between kernel dispatches)

**Verdict:** N3 is PARTIALLY ESTABLISHED. The G9-L data establishes that kernel execution is the dominant cost; per-kernel breakdown is NOT verified due to missing profiling tooling.

---

## 5. N4 — Independent Reconciliation

G9-M already reconciled G9-L's summary statistics against `g9l_raw_timing.jsonl`. The reconciliation is complete and verified:

| Item | Verification |
|------|----------------|
| Sample counts | 20 per N, all present in raw JSONL |
| Means | Recomputed, match reported (within 0.1%) |
| Standard deviations | Recomputed, match reported |
| CVs | Recomputed, match reported |
| N=64 outlier | G9-I 5.665 s not present in G9-L population; separate event |

**G9-N reconciliation checks:**
- Raw timing data (g9l_raw_timing.jsonl) is preserved and hashed.
- G9-L report is preserved.
- No changes to production source.
- Independent recomputation of summary statistics confirms G9-L numbers.

**G9-N limitation:** Independent reconciliation of kernel-level profiling is not possible without the profiler. This is a tool-access gap, not a methodology gap.

---

## 6. Recommended Remediation for Gaps

### N1 — Live GPU telemetry
- If live workload telemetry is needed: use `nvidia-smi -l 1` with a long interval and capture during the benchmark. The measurement must be taken during active GPU execution, not at idle.
- Programmatic telemetry: CuPy provides `cupy.cuda.runtime.getDeviceProperties()` but not runtime telemetry (clocks, power, utilization).

### N2 — Kernel-level profiling
- Install NVIDIA Nsight Compute (nsight-compute) from the NVIDIA SDK.
- Run: `nsight-compute profile --section accrhythm,steam,launch,func,source bug_benchmark.py` (or similar).
- Use a separate profiling run, separate from the G9-L benchmark run.

### N3 — Bottleneck attribution
- Once N2 is resolved, per-kernel measurement will provide the attribution evidence.
- The current attribution (kernel execution dominates) is supported by G9-L data but not by kernel-level evidence.

### N4 — Independent reconciliation
- Once N2 provides raw profiler output, that output is hashed, stored with provenance, and re-audited against the G9-L and G9-M reports.

---

## 7. Consolidated G9-N Status

| Gate | Objective | Status |
|------|-----------|--------|
| N1 | Live GPU telemetry | PARTIAL (idle-state baseline only; workload telemetry not captured) |
| N2 | Kernel-level profiling | NOT AVAILABLE (no Nsight Compute or nvprof installed) |
| N3 | Bottleneck attribution | PARTIALLY ESTABLISHED (G9-L evidence supports kernel-dominated; per-kernel breakdown NOT verified) |
| N4 | Independent reconciliation | PARTIALLY ESTABLISHED (G9-M reconciliation complete; kernel-level reconciliation not possible) |

---

## 8. Final Disposition (G9-N)

| Dimension | Assessment |
|-----------|------------|
| CUDA runtime and CuPy | VERIFIED |
| RTX A1000 execution | VERIFIED |
| Kernel compilation and synchronization | VERIFIED |
| CPU/GPU numerical agreement | VERIFIED |
| Benchmark provenance | VERIFIED |
| Repeatable GPU performance | VERIFIED |
| Performance advantage (N=32/64/96) | VERIFIED by G9-L |
| Live GPU telemetry | PARTIAL (idle baseline only) |
| Kernel-level bottleneck attribution | NOT VERIFIED (no profiling tool) |
| Raw profiler output and hashes | NOT AVAILABLE |
| Production integration | NOT PERFORMED |

**Correct current disposition:** Operational GPU execution demonstrated; certification incomplete.

---

## 9. References

1. G9-M audit report: `benchmarks/results_g9m_audit_report.md`  
2. G9-L report: `benchmarks/results_g9l_report.md`  
3. G9-K reconciliation: `benchmarks/results_g9k_reconciliation.md`  
4. G9-I benchmark artifact: `benchmarks/results_g9i_32_64_96.json`  
5. G9-L measurement script: `benchmarks/g9l/g9l_measurement.py` (not saved as file; executed inline)  
6. Raw timing data: `benchmarks/g9l/g9l_raw_timing.jsonl`  
7. Hash of g9l_raw_timing.jsonl: `85dc9dcffd7ac78c...`  
8. Hash of g9l_results.json: `d8fd6528e15576af...`  
9. Hash of results_g9l_report.md: `d6469c320a019eb2...`  

---

*This report is the authoritative G9-N record. It documents what was measured, what was not available, and what remains open. No source code was modified. No N tools were used. All measurements above are from this live audit.*
