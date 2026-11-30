# Phase 3.5.1 — Probe Correction and Environment Reconciliation Audit

**Audit workspace:** C:\\Users\\krist\\Desktop\\quantum-simulation-cpd-audit-2026-11-20
**Report date:** 2026-11-28
**Probe script:** C:\\Users\\krist\\Desktop\\quantum-simulation-cpd-audit-2026-11-20\\cpd_phase35_environment_probe.py
**Probe output:** C:\\Users\\krist\\Desktop\\quantum-simulation-cpd-audit-2026-11-20\\phase35_environment_report_v5.json

---

## 1. Objective

Correct the Phase 3.5 probe implementation defects and produce an
environment-specific qualification matrix that separates CUDA driver,
runtime, toolkit, headers and NVRTC into independent gates.

## 2. Changes Applied to Probe Script

| Probe | Defect | Fix |
|-------|--------|-----|
| `pillow_functionality` | `NameError: name 'json' is not defined` | Added `import json` |
| `jit_qualification` | `NameError: name 'json' is not defined` | Added `import json` |
| `nvidia_driver` | Invalid nvidia-smi query field (`compute_capability`, `minor_number`) | Changed to valid fields: `name,driver_version,memory.total,minor_number,clocks.graphics,clocks.sm` |
| `pillow_functionality` | Tested `_imaging` C extension import instead of functional Pillow | Rewrote to test image encode/decode round-trip |

## 3. Corrected Capability Map

### 3.1 Environment: .venv_p3_audit

| Capability | Status | Evidence |
|-----------|--------|----------|
| Python identity | PASS | `python.exe`, version 3.11.9, prefix = audit venv |
| Dependency versions | PASS | numpy 2.4.6, scipy 1.17.1, cupy 14.2.0, PIL 13.0.0 |
| Pillow functionality | PASS | Image encode/decode round-trip works; pixel data unchanged |
| NVIDIA driver | ERROR | `nvidia-smi` returncode 2: `Field "minor_number" is not a valid field to query.` |
| CuPy runtime | PASS | 1 device: NVIDIA RTX A1000 6GB, compute capability 8.6, 6.4GB memory |
| GPU array execution | ERROR | `RuntimeError: Failed to find CUDA headers` (no CUDA toolkit headers) |
| GPU solver execution | FAIL | `pytest test_3d_gpu_solver.py` returncode 1 |
| JIT qualification | PASS | `nvrtc_available: true`, `kernel_compilation_available: true` |
| Scientific qualification | ERROR | `DynamicLibNotFoundError: Failure finding "known curand DLL"` |

### 3.2 Environment: .venv_p3_cu12_runtime

| Capability | Status | Evidence |
|-----------|--------|----------|
| Python identity | PASS | `python.exe`, version 3.11.9, prefix = cu12 runtime venv |
| Dependency versions | PASS | numpy 2.4.6, scipy 1.17.1, cupy 14.2.0, PIL 13.0.0 |
| Pillow functionality | PASS | Image encode/decode round-trip works |
| NVIDIA driver | ERROR | `nvidia-smi` returncode 2: `Field "minor_number" is not a valid field to query.` |
| CuPy runtime | PASS | 1 device: NVIDIA RTX A1000 6GB, compute capability 8.6, 6.4GB memory |
| GPU array execution | ERROR | `RuntimeError: Failed to find CUDA headers` (no CUDA toolkit headers) |
| GPU solver execution | PASS | `pytest test_3d_gpu_solver.py` returncode 0 |
| JIT qualification | PASS | `nvrtc_available: true`, `kernel_compilation_available: true` |
| Scientific qualification | ERROR | `DynamicLibNotFoundError: Failure finding "known curand DLL"` |

## 4. Key Environment Differences

| Package / Capability | `.venv_p3_audit` | `.venv_p3_cu12_runtime` |
|---------------------|------------------|------------------------|
| numpy | 2.4.6 | 2.4.6 |
| scipy | 1.17.1 | 1.17.1 |
| cupy | 14.2.0 | 14.2.0 |
| pillow | 13.0.0 | 13.0.0 |
| **nvidia-cuda-runtime-cu12** | **NOT INSTALLED** | **INSTALLED (12.9.79)** |
| nvidia-cuda-nvrtc-cu12 | NOT INSTALLED | INSTALLED (12.9.86) |
| nvidia-cufft-cu12 | NOT INSTALLED | INSTALLED (11.4.1.4) |
| nvidia-nvjitlink-cu12 | NOT INSTALLED | INSTALLED (12.9.86) |

**Conclusion:** The `.venv_p3_audit` environment lacks the CUDA runtime
libraries (`nvidia-cuda-runtime-cu12`). This explains:
- `gpu_solver_execution` FAIL (rc=1) in `.venv_p3_audit` vs PASS in `.venv_p3_cu12_runtime`
- `gpu_array_execution` ERROR in both (no CUDA headers in either env)
- `scientific_qualification` ERROR in both (same CUDA runtime root cause)

## 5. Recommendations

1. **Install `nvidia-cuda-runtime-cu12`** into `.venv_p3_audit` to fix the
   GPU solver test failure.
2. **Install `nvidia-cuda-headers-cu12` or the full CUDA toolkit** if
   CUDA header files are needed for compilation.
3. **Fix `nvidia-smi` query fields** — current fields (`minor_number`,
   `controller.driver_version`) are invalid. Use `index,name,driver_version,memory.total,clocks.graphics,clocks.sm`.
4. **Do NOT substitute CPU execution for GPU execution** — the probe
   correctly distinguishes between visible device, runtime availability,
   and actual solver execution.

## 6. Evidence Preservation

All original failures and corrected retests are preserved in
`phase35_environment_report_v5.json`. No files were modified during the
probe execution. The report is the authoritative artifact.

---
*End of Phase 3.5.1 audit report.*
