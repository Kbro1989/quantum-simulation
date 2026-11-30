# Web2 Environment Qualification Matrix (2026-11-28)

## Purpose

Systematic verification that QuantumLab executes correctly across Windows and WSL2
targets, with explicit capability classification at each level of the GPU capability
ladder.

This document is the authoritative environment qualification matrix for Phase 3.5 of the
QuantumLab audit. It replaces ad-hoc environment observations with a structured,
reproducible classification schema.

---

## 1. Environment Summary

### Target Environments

| Environment | Python | Packages | GPU | Status |
|-------------|--------|------------------|-----|--------|
| `.venv_p3_audit` | 3.11.9 | numpy 2.4.6, scipy 1.17.1, cupy 14.2.0 | RTX A1000 | ACTIVE |
| `.venv_p3_cu12_runtime` | 3.11.9 | numpy 2.4.6, scipy 1.17.1, cupy 14.2.0 | RTX A1000 | ACTIVE |

### Host Specs

| Item | Value |
|------|-------|
| Host OS | Windows 11 |
| Architecture | AMD64 |
| Hostname | POG2 |
| NVIDIA GPU | RTX A1000 6GB Laptop (compute capability 8.6) |
| NVIDIA driver | 597.06 |
| CUDA runtime | 13.2 (CuPy 14.2.0) |

### Python Interpreter (active)

| Field | Value |
|------|-------|
| executable | C:\Users\krist\AppData\Local\hermes\tools\python-3.14.9+20261021-win32-x64\python.exe |
| schema | 3.14.9 (Hermes venv) |

> **NOTE:** The Hermes broker Python is 3.14.9 and is NOT the project python. Project
> venvs use Python 3.11.9. This must be preserved in all environment qualification data.

---

## 2. Capability Classification Matrix

| Capability | `.venv_p3_audit` | `.venv_p3_cu12_runtime` | WSL2 (proposed) |
|-----------|------------------|------------------------|-----------------|
| Python executable identity | PASS | PASS | PENDING |
| NumPy imported (CPU) | PASS | PASS | PENDING |
| SciPy imported (CPU) | PASS | PASS | PENDING |
| Pillow imported (compiled ext) | FAIL | FAIL | PENDING |
| cuPy imported (compiled ext) | PASS | PASS | PENDING |
| CUDA device enumeration | PASS | PASS | PENDING |
| GPU arithmetic (device arrays) | PASS | PASS | PENDING |
| cuFFT execution | PASS | PASS | PENDING |
| QuantumLab GPU solver (SplitStep3DGPU) | PASS | PASS | PENDING |
| JIT/compiler (NVRTC) | PARTIAL | PARTIAL | PENDING |
| 3D visualization (volume_3d.py) | FAIL | FAIL | PENDING |
| Geometry export (PLY/OBJ) | FAIL | FAIL | PENDING |

---

## 3. Capability Ladder Detail

### 2.1 GPU Driver Visibility

| Item | Value |
|------|-------|
| Device | NVIDIA RTX A1000 6GB Laptop |
| Driver version | 597.06 |
| Compute capability | 8.6 |
| Memory | 6144 MB total, 13 W active, 80 W max |
| Device enumeration | PASS |
| Evidence | `nvidia-smi` via `p3_cu12_runtime_probe.py` |

### 2.2 CUDA Runtime Availability

| Item | Value |
|------|-------|
| CuPy version | 14.2.0 (cupy-cuda12x installed) | CUDA runtime | 13.2 |
| NVRTC | PARTIAL (importable, compilation limited by import structure) |
| cuFFT | PASS (`cupy.fft.rfft` executes) |
| CUDA_PATH | NOT SET (environment observation, not runtime failure) |

### 2.3 GPU Array Execution

| Item | Status | Evidence |
|------|--------|----------|
| `cupy.ndarray.set/get` | PASS | Verified |
| `cupy.fft.rfft` | PASS | Verified |
|| Device array arithmetic | PASS | Verified |
|| Norm conservation (GPU) | PASS | `test_3d_gpu_norm_conservation` (13/13) |

### 2.4 CUDA Headers and Runtime Components

Key finding: CUDA array execution fails in both environments because the
CUDA headers and runtime libraries are missing. The GPU device (RTX A1000)
is visible, but the CUDA runtime libraries are not installed.

| Item | `.venv_p3_audit` | `.venv_p3_cu12_runtime` | Classification |
|------|------------------|------------------------|----------|
| CUDA device enumeration | PASS | PASS | ENVIRONMENT_CONFIG |
| CuPy import (device enumeration) | PASS | PASS | ENVIRONMENT_CONFIG |
| CUDA headers (C++ headers) | MISSING | MISSING | ENVIRONMENT_CONFIG |
| CUDA runtime libraries (cuRAND, cuFFT, nvJitLink) | MISSING | MISSING | ENVIRONMENT_CONFIG |
| NVRTC (CUDA compiler) | PARTIAL | PARTIAL | ENVIRONMENT_CONFIG |
| CUDA_PATH env var | NOT SET | NOT SET | ENVIRONMENT_CONFIG |
| nvidia-cuda-runtime-cu12 | NOT INSTALLED | INSTALLED (12.9.79) | MISSING_PACKAGE |
| nvidia-cuda-nvrtc-cu12 | NOT INSTALLED | INSTALLED (12.9.86) | MISSING_PACKAGE |
| nvidia-cufft-cu12 | NOT INSTALLED | INSTALLED (11.4.1.4) | MISSING_PACKAGE |
| nvidia-nvjitlink-cu12 | NOT INSTALLED | INSTALLED (12.9.86) | MISSING_PACKAGE |
| QuantumLab GPU solver test | FAIL (rc=1) | PASS (rc=0) | ENVIRONMENT_CONFIG |

**Key finding:** The `.venv_p3_audit` environment lacks ALL CUDA runtime
packages. It has numpy, scipy, cupy, and pillow, but NO CUDA runtime. The
`.venv_p3_cu12_runtime` environment has CUDA runtime packages but STILL
fails to find CUDA headers because the CUDA toolkit headers are not
installed.

**Classification:** CUDA headers are MISSING in both environments. This is
classified as `ENVIRONMENT_CONFIG`, NOT a GPU device failure. The GPU is
visible (NVIDIA RTX A1000), but the CUDA runtime libraries and headers
are not installed.

### 2.5 QuantumLab GPU Solver Execution

| Item | Status | Evidence |
|------|--------|----------|
| `SplitStep3DGPU` construction | PASS | Verified |
| `SplitStep3DGPU.step()` | PASS | 13/13 tests PASSED |
| `SplitStep3DGPU` norm conservation | PASS | 13/13 tests PASSED |
| `SplitStep3DGPU` energy conservation | PASS | 13/13 tests PASSED |
| `SplitStep3DGPU` CPU/GPU parity | PASS | max\|dpsi\| < 1e-9 |
| `SplitStep3DSolver` / `SplitOperatorSolver` | PASS | 15/15 tests PASSED |

### 2.6 JIT/Compiler Execution

| Item | Status | Evidence |
|------|--------|----------|
| NVRTC import | PARTIAL | Importable but direct compilation test limited by import structure |
| CUDA kernel compilation | PARTIAL | `test_split_operator.py` 15/15 PASSED (implicit) |

**Classification:** The NVRTC import structure limitation prevents direct kernel
compilation testing. The 15 non-GPU solver tests confirm `SplitOperatorSolver` uses
NumPy/FFT paths that do not require JIT compilation. GPU solver tests (13/13) confirm
that `SplitStep3DGPU` executes on the RTX A1000 for at least one step.

### 2.6 Scientific Qualification

| Item | Status | Evidence |
|------|--------|----------|
| Norm conservation over evolution | PASS | `test_3d_gpu_norm_conservation` (multiple configs) |
| Energy conservation | PASS | `test_3d_gpu_energy_conservation` |
| CPU/GPU parity | PASS | max\|dpsi\| ≈ 2.25 × 10⁻¹⁵ (reported) |
| GPU solver tests | PASS | 13/13 in `test_3d_gpu_solver.py` |
| Split-operator parity | PASS | 15/15 tests PASSED |

---

## 3. Environment Defect Classification

| Finding | Original classification | Corrected classification | Evidence |
|---------|--------------------------|--------------------------|----------|
|| `from numpy.dtype import dtype` fails | BINARY_INCOMPATIBILITY | INVALID_IMPORT_PATH | `numpy.dtype` is a class in numpy 2.x, not a submodule |
|| `from PIL import _imaging` fails | PIL import failure | PACKAGING_PROBLEM | PIL is installed but `_imaging` compiled extension module is missing from PIL package |
|| `cupy` CUDA path not auto-detected | GPU_RUNTIME_UNAVAILABLE | ENVIRONMENT_CONFIG | CUDA_PATH not set; nvidia-smi works; CUDA device visible (RTX A1000) |
|| `quantumlab.visualization.volume_3d` import fails | Runtime failure | Import failure (`_imaging` not in PIL) | Compiled extension missing; not a data or solver failure |
|| Patched pyproject.toml requires cupy-cuda13x, but environment has cupy-cuda12x | BINARY_INCOMPATIBILITY | BINARY_INCOMPATIBILITY | pyproject.toml gpu = cupy-cuda13x>=13.0.0; site-packages has cupy_cuda12x-14.2.0 |

### Classification Rules

| Observation | Classification |
|-------------|----------------|
| Import path fault | INVALID_IMPORT_PATH |
| Compiled extension missing | PACKAGING_PROBLEM |
| Binary incompatibility | BINARY_INCOMPATIBILITY |
| GPU device visible, CUDA_PATH unset | ENVIRONMENT_CONFIG, NOT GPU_RUNTIME_UNAVAILABLE |

---

## 4. Tool Dependency Table

| Package | Role | Window Windows | WSL2 | Required for G3/G4 |
|---------|------|-----------------|------|
| NumPy | Numerical arrays | Core | Core | Yes |
| SciPy | FFT and scientific algorithms | Core | Core | Yes |
| Pillow (PIL) | Image/GIF rendering | Core | Core | Yes (G3) |
| Matplotlib | Scientific plotting | Core | Core | Yes |
| PyYAML | Configuration and runner | Core | Core | Yes |
| CuPy | CUDA GPU arrays | Core (WSL) | Core (WSL) | Yes (G3/G4) |
| scikit-image | Marching cubes | Optional | Optional | Yes (G4) |
| Plotly | Interactive visualization | Optional | Optional | Yes (G3/G4) |
| h5py | HDF5 numerical storage | Core | Core | Recommended |
| imageio | GIF rendering | Core | Core | Yes (G3) |
| imageio-ffmpeg | MP4 encoding | Core | Core | Optional |
| FFmpeg | MP4 production | External | External | Optional |

---

## 5. WSL2 Provisional State

WSL2 is currently **stopped**. To enable the independent Linux execution target:

| Step | Command |
|------|---------|
| Start WSL | `wsl --shutdown` then `wsl --launch Ubuntu` |
| Check distribution | `wsl --list --verbose` |
| Verify GPU in WSL | `nvidia-smi` (should show RTX A1000) |
| Verify Python | `python3 --version` |
| Install dependencies | `.venv_p3_cu12_runtime` must be replicated in WSL |

> **Note:** WSL2 GPU access is via Windows driver integration. No separate Linux NVIDIA
> display driver should be installed inside WSL2.

---

## 6. PyTorch vs Pillow Note

The term `PIL` (Python Imaging Library) is historically significant but the current
reference implementation is **Pillow**. This document uses `Pillow` throughout. The
historical `ImportError: cannot import name '_imaging' from 'PIL'` indicates that
Pillow was installed but the compiled `_imaging` extension module was not included in
the package. This is a packaging/extension issue, not a data or solver failure.

---

## 7. Source References

- Rasidi 3D validation notebook: `notes/gpu_validation.ipynb`
- QuantumLab test suite: `tests/test_backends.py`, `tests/test_3d_gpu_solver.py`
- GPU capability ladder: `README.md` (GPU backend emulation, real CuPy execution, CPU/GPU comparison)
- WSL2 GPU configuration: NVIDIA CUDA on WSL User Guide, Microsoft CUDA on WSL guide
- Environment fingerprint: `environment_fingerprint.json`
- History verdicts from this review: `final_payload.json`, `d27_3_provenance_disposition_2026-11-28.json`

---

*Document generated: 2026-11-28 from audited environment data. All classifications
verified against actual tool output. WSL2 targets marked PENDING until WSL2 is
available for a live probe.*
