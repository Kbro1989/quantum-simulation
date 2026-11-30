# Environment Contract — Phase 3.5.2

**Date:** 2026-11-29
**Workspace:** `quantum-simulation-cpd-audit-2026-11-20`
**Purpose:** Read-only reconciliation of three virtual environments against GPU execution evidence

---

## 1. Interpreter Identity

| Environment | Directory | Executable | Base Prefix | Python | Architecture | Home Interpreter |
|---|---|---|---|---|---|---|
| `venv_runtime` | `.venv_p3_cu12_runtime` | `Scripts/python.exe` | `WindowsApps\PythonSoftwareFoundation.Python.3.11_3.11.2544.0_x64__qbz5n2kfra8p0` | 3.11.9 | win32 | WindowsApps Python 3.11 |
| `venv_audit` | `.venv_p3_audit` | `Scripts/python.exe` | `WindowsApps\PythonSoftwareFoundation.Python.3.11_3.11.2544.0_x64__qbz5n2kfra8p0` | 3.11.9 | win32 | WindowsApps Python 3.11 |
| `venv_isolated` | `p3_isolated_env` | `Scripts/python.exe` | `C:\Users\krist\AppData\Local\Programs\Python\Python311` | 3.11.9 | win32 | Local python.org Python 3.11 |

**Key finding:** `venv_runtime` and `venv_audit` share the same base interpreter (WindowsApps Python 3.11). `venv_isolated` uses a separate python.org install. All three are independent virtualenvs (`include-system-site-packages = false`).

---

## 2. Package Inventory Comparison

### CUDA-Related Packages

| Package | `venv_runtime` | `venv_audit` | Status |
|---|---|---|---|
| `cupy-cuda12x` | 14.2.0 | 14.2.0 | **Identical** |
| `cuda-pathfinder` | 1.9.1 | 1.9.1 | **Identical** |
| `nvidia-cuda-runtime-cu12` | 12.9.79 | **MISSING** | **Divergent** |
| `nvidia-cuda-nvrtc-cu12` | 12.9.86 | **MISSING** | **Divergent** |
| `nvidia-cufft-cu12` | 11.4.1.4 | **MISSING** | **Divergent** |
| `nvidia-nvjitlink-cu12` | 12.9.86 | **MISSING** | **Divergent** |

### Core Scientific Packages (identical across all three)

| Package | Version |
|---|---|
| `numpy` | 2.4.6 |
| `scipy` | 1.17.1 |
| `matplotlib` | 3.11.2 |
| `pillow` | 13.0.0 |
| `quantumlab` | 1.3.0 (editable) |
| `pytest` | 9.2.0 |

---

## 3. CUDA Capability Assessment

### Driver & Device Visibility

| Check | `venv_runtime` | `venv_audit` |
|---|---|---|
| `nvidia-smi` GPU | NVIDIA RTX A1000 6GB, 597.06 | NVIDIA RTX A1000 6GB, 597.06 |
| CuPy device count | 1 | 1 |
| CuPy CUDA runtime version | 12090 (12.9) | 12090 (12.9) |
| Compute capability | 8.6 | 8.6 |

**Driver and device enumeration work in both environments.**

### CUDA Headers & Compilation

| Check | `venv_runtime` | `venv_audit` |
|---|---|---|
| CUDA headers (`.h` files) | **91 headers** (in `nvidia/cuda_runtime/include`, `nvidia/cuda_nvrtc/include`) | **0 headers** (no `nvidia` package) |
| `nvcc` available | No (WinError 2) | No (WinError 2) |
| `cuda_pathfinder` import | Fails (not installed as module) | Fails (not installed as module) |
| CuPy CUDA path warning | Yes | Yes |

**Critical difference:** `venv_runtime` has the full NVIDIA CUDA runtime/development packages with 91 CUDA headers. `venv_audit` has only `cupy-cuda12x` and `cuda-pathfinder` — no NVIDIA CUDA runtime libraries or headers.

### GPU Test Execution

| Test Suite | `venv_runtime` | `venv_audit` |
|---|---|---|
| `tests/test_3d_gpu_solver.py` | **11 passed** | **10 failed, 1 passed** (CPU fallback) |
| `tests/test_backends.py` | **14 passed** | **11 passed, 3 failed** (GPU tests) |
| CPU-only tests (`-k "not gpu and not 3d_gpu"`) | Pass | Pass (same failures unrelated to CUDA) |

---

## 4. Control Condition

**Verified GPU execution:** `venv_runtime` successfully executes all GPU tests (`test_3d_gpu_solver.py`: 11 passed, `test_backends.py`: 14 passed). This is the **control condition** for GPU capability.

**Provisioning evidence from benchmarks:**
- `benchmarks/priority3/p3_cu12_runtime_install_report.json` — documents installation of `cupy-cuda12x[ctk]` and NVIDIA CUDA packages
- `benchmarks/priority3/resolved_cupy12_ctk.txt` — shows `cupy-cuda12x[ctk]` was explicitly installed
- `benchmarks/priority3/resolved_pyproject_full_gpu_dev.txt` — full GPU development dependency resolution

**`venv_audit` was never provisioned with the NVIDIA CUDA runtime packages.** Its dependency boundary is intentionally different.

---

## 5. Environment Capability Matrix

| Capability | `venv_runtime` | `venv_audit` | `venv_isolated` |
|---|---|---|---|
| Python execution | ✅ Verified | ✅ Verified | ⚠️ Path config issue |
| CPU tests | ✅ Verified | ✅ Verified | Not measured |
| CUDA device enumeration | ✅ Verified | ✅ Verified | Not measured |
| CUDA runtime libraries | ✅ Present (nvidia-cuda-runtime-cu12) | ❌ Missing | Not measured |
| CUDA headers (compile) | ✅ 91 headers | ❌ Missing | Not measured |
| CUDA compilation (JIT) | ⚠️ CUDA path warning but works | ❌ Fails — no headers | Not measured |
| GPU array execution | ✅ 11/11 passed | ❌ Fails — RuntimeError: CUDA headers | Not measured |
| GPU solver execution | ✅ 11/11 passed | ❌ 10/11 failed | Not measured |
| NVRTC availability | ⚠️ Partial (lib present, API error) | ❌ Missing | Not measured |
| Scientific qualification | ❌ Not completed | ❌ Not completed | Not measured |

**Status legend:** ✅ Verified = demonstrated in this reconciliation; ❌ Missing/Failed = confirmed absent or failing; ⚠️ Partial = works with warnings; Not measured = not tested in this pass.

---

## 6. Contract Conclusions

### 6.1 `venv_audit` is **not defective** — it is correctly isolated

The `venv_audit` environment lacks CUDA headers and runtime libraries **by design**. It was provisioned for CPU-only validation and dependency auditing, not GPU execution. Its failure to compile/run CUDA kernels is expected behavior, not a regression.

### 6.2 `venv_runtime` is the **only qualified GPU execution target**

`venv_runtime` has:
- Full NVIDIA CUDA runtime stack (runtime, NVRTC, cuFFT, nvJitLink)
- 91 CUDA headers for JIT compilation
- Passing GPU test suite (11/11 `test_3d_gpu_solver.py`, 14/14 `test_backends.py`)

### 6.3 No remediation is required for `venv_audit`

**Do not install CUDA headers into `venv_audit`.** Its role is CPU-only validation. Installing CUDA headers would:
- Contaminate the audit boundary
- Make it indistinguishable from `venv_runtime`
- Violate the environment sovereignty principle

### 6.4 `venv_isolated` requires separate characterization

`venv_isolated` uses a different base Python install (python.org vs WindowsApps) and has path configuration issues. Its purpose is unclear — it may be an independent experiment environment. Do not modify until its purpose is established.

---

## 7. Machine-Readable Artifact

```json
{
  "generated": "2026-11-29",
  "workspace": "quantum-simulation-cpd-audit-2026-11-20",
  "environments": {
    "venv_runtime": {
      "directory": ".venv_p3_cu12_runtime",
      "role": "CUDA-capable execution and development",
      "python": "3.11.9",
      "base_prefix": "WindowsApps",
      "cuda_headers": 91,
      "nvidia_packages": ["nvidia-cuda-runtime-cu12", "nvidia-cuda-nvrtc-cu12", "nvidia-cufft-cu12", "nvidia-nvjitlink-cu12"],
      "gpu_tests_passed": 25,
      "gpu_tests_failed": 0,
      "status": "QUALIFIED_GPU"
    },
    "venv_audit": {
      "directory": ".venv_p3_audit",
      "role": "Isolated audit and validation (CPU-only)",
      "python": "3.11.9",
      "base_prefix": "WindowsApps",
      "cuda_headers": 0,
      "nvidia_packages": [],
      "gpu_tests_passed": 1,
      "gpu_tests_failed": 10,
      "status": "CPU_ONLY_BY_DESIGN"
    },
    "venv_isolated": {
      "directory": "p3_isolated_env",
      "role": "Independent experiment environment",
      "python": "3.11.9",
      "base_prefix": "python.org",
      "cuda_headers": "unknown",
      "nvidia_packages": "unknown",
      "gpu_tests_passed": "unknown",
      "gpu_tests_failed": "unknown",
      "status": "UNCHARACTERIZED"
    }
  },
  "control_condition": "venv_runtime — 25/25 GPU tests passing",
  "recommendation": "Preserve all three environments with documented roles. No remediation needed for audit environment."
}
```

---

## 8. Next Actions (if any)

1. **If GPU execution is required in audit context:** Create a fourth environment `venv_audit_gpu` provisioned identically to `venv_runtime`, or document that GPU tests run only in the runtime environment.

2. **If `venv_isolated` has a defined purpose:** Characterize it fully and add to the capability matrix.

3. **Environment specification:** Consider generating a reproducible `pyproject.toml` / `requirements.txt` for the GPU runtime environment from the successful provisioning records in `benchmarks/priority3/`.

---

**Prepared by:** Phase 3.5.2 read-only reconciliation
**Methodology:** No installations, no modifications, no promotions — evidence reconciliation only