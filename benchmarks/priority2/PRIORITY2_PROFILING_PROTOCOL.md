# Priority 2 — GPU Execution & Measurement Certification Protocol

**Status:** Prepared and syntax/verify-ready following Priority 3 completion  
**Controlled Target Environment (CUDA 12.x):**  
`https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20\.venv_p3_cu12_runtime\Scripts\python.exe` (`PYTHONNOUSERSITE=1`)  
**Preserved Remediation Comparison Epoch (CUDA 13.x — immutable):**  
`C:\Users\krist\AppData\Local\Microsoft\WindowsApps\PythonSoftwareFoundation.Python.3.11_qbz5n2kfra8p0\python.exe`

> [!IMPORTANT]
> `.venv_p3_audit` (built strictly from bare `pyproject.toml -e ".[gpu,dev]"`) cannot execute GPU kernels because `cupy-cuda12x` without `[ctk]` lacks `cudart`, `nvrtc`, and `cufft` DLLs/headers on this driver-only host. Therefore Priority 2 uses `.venv_p3_cu12_runtime` (the clean, isolated, audit-repo-bound CUDA 12.9 runtime environment where all 195/195 available tests pass) as the controlled environment, while preserving `P2` (`cupy-cuda13x` + CUDA 13.5) as an immutable comparison epoch.

---

## 1. Measurement Design

`benchmarks/priority2/p2_profiling_harness.py` strictly separates:
1. **H2D transfer** (`cp.asarray` + stream synchronization)
2. **Pure device-resident GPU kernel execution** (`SplitStep3DGPU._step_gpu_internal` looped directly on device memory, measured by `cp.cuda.Event` elapsed time and wall-clock time)
3. **D2H transfer** (`cp.asnumpy` + stream synchronization)
4. **End-to-end `SplitStep3DGPU.step_sequence`** (matching `perf_comparison.py` / `g9l_measurement.py` boundaries)
5. **Workload-correlated GPU telemetry** via `nvidia-smi` (`pstate`, `clocks.current.sm`, `clocks.current.memory`, `power.draw`, `temperature.gpu`, `utilization.gpu`, `utilization.memory`)
6. **Clock-ramp hypothesis test** comparing:
   - **Condition A (Cold / Idle-Gap Burst):** `2.0 s` idle gap before each sample
   - **Condition B (Clock-Stabilized Sustained Burst):** `1.5 s` continuous device pre-conditioning before sampling

---

## 2. Execution Commands (When Authorized to Run Profiling)

Run from a neutral working directory (`C:\Users\krist`) or the workspace root with separate output directories:

```powershell
# Epoch A: Controlled Priority 3 CUDA 12.x isolated environment
$env:PYTHONNOUSERSITE = "1"
& "https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20\.venv_p3_cu12_runtime\Scripts\python.exe" `
  "https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20\benchmarks\priority2\p2_profiling_harness.py" `
  --epoch-label p3_cu12_controlled `
  --output-dir "https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20\benchmarks\priority2\results_cu12_controlled" `
  --sizes 32 64 96 --steps 10 --samples 10

# Epoch B: Preserved CUDA 13.x remediation comparison environment (read-only)
Remove-Item Env:PYTHONNOUSERSITE -ErrorAction SilentlyContinue
& "C:\Users\krist\AppData\Local\Microsoft\WindowsApps\PythonSoftwareFoundation.Python.3.11_qbz5n2kfra8p0\python.exe" `
  "https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20\benchmarks\priority2\p2_profiling_harness.py" `
  --epoch-label p2_cu13_remediated `
  --output-dir "https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20\benchmarks\priority2\results_cu13_remediated" `
  --sizes 32 64 96 --steps 10 --samples 10
```

## 3. Certification Gates for Priority 2

1. `backend == "cupy"` verified on every run (zero CPU fallback).
2. `||psi_cpu - psi_gpu|| / ||psi_cpu||` finite and $< 10^{-12}$ for every tested grid size.
3. Pure CUDA Event kernel time + H2D + D2H reconciled against `step_sequence` E2E wall time.
4. Correlated telemetry captures actual SM clock and `pstate` across Condition A vs Condition B to confirm or falsify the clock-ramp CV hypothesis (`G5`).
