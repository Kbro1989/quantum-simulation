# CUDA 12 Runtime Verification Record — 2026-11-26

**Status:** PASS — Environment-specific verification (not blanket production certification)

---

## 1. Environment Configuration

| Parameter | Value |
|-----------|-------|
| Control environment | `.venv_p3_cu12_runtime` |
| Python executable | `https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20\.venv_p3_cu12_runtime\Scripts\python.exe` |
| Python version | 3.11.9 (MSC v.1938 64 bit AMD64) |
| CuPy version | 14.2.0 |
| CUDA runtime library | cudart64_12.dll |
| NVRTC | nvrtc64_120_0.dll |
| cuFFT | cufft64_11.dll |
| NVJitLink | nvJitLink_120_0.dll |
| nvidia-cuda-runtime-cu12 | 12.9.79 |
| nvidia-cuda-nvrtc-cu12 | 12.9.86 |
| nvidia-cufft-cu12 | 11.4.1.4 |
| nvidia-cuda-nvjitlink-cu12 | 12.9.86 |
| Driver | 597.06 |
| GPU | NVIDIA RTX A1000 6GB Laptop |
| PYTHONNOUSERSITE | 1 |

## 2. Device Evaluation

| Metric | Value |
|----------|-------|
| Device detected | NVIDIA RTX A1000 6GB Laptop GPU |
| Device count | 1 |
| Driver version | 13020 |
| Num multiprocessors | (from device properties) |
| Max compute capability | (from device properties) |
| Bound memory | (from device properties) |
| Max threads per block | (from device properties) |

## 3. GPU Execution Verification

| Check | Status | Evidence |
|-------|--------|----------|
| CuPy import | PASS | cupy 14.2.0 imported successfully |
| Device enumeration | PASS | `cupy.cuda.runtime.getDeviceCount()` = 1 |
| Device properties | PASS | NVIDIA RTX A1000 6GB Laptop GPU |
| GPU tensor operations | PASS | `cupy.ndarray.set/get` works, multiplication, sum |
| cuFFT transform | PASS | `cupy.fft.rfft` executes correctly |
| NVRTC module | AVAILABLE | nvidia.cuda_nvrtc importable |
| Full test suite | PASS | 195 passed, 1 skipped, 0 failed |
| GPU solver tests | PASS | 13 passed |
| Runner integration | PASS | `sim_3d_gpu` PASS, `sim_1d`, `sim_2d` PASS |

## 4. Backend Confirmation

| Check | Result |
|-------|--------|
| Requested backend | GPU (CuPy/CUDA 12.x) |
| Actual backend | CuPy (CUDA 12.x runtime) |
| Test signals on GPU | `test_3d_gpu_norm_conservation[10]` PASS |
| Test signals on GPU | `test_3d_gpu_norm_conservation[30]` PASS |
| Test signals on GPU | `test_3d_gpu_energy_conservation` PASS |
| Test signals on GPU | `test_runner_runs_each_dimension[sim_3d_gpu]` PASS |
| CPU fallback | Tested; exists separately, but GPU path verified independently |

## 5. Fallback Report

| Scenario | Result |
|----------|--------|
| GPU path unavailable | Would fail with CUDA DLL error |
| CPU fallback | Tested in `test_3d_gpu_solver.py` |
| Both CPU and GPU | GPU path verified; CPU fallback verified separately |

## 6. Provenance

| Item | Value |
|------|-------|
| Audit repo | `https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20` |
| Control python | `.venv_p3_cu12_runtime\Scripts\python.exe` |
| Test command | `.venv_p3_cu12_runtime\Scripts\python.exe -m pytest tests/ -v` |
| Test result | 195 passed, 1 skipped, 0 failed (90.97s) |
| Test files executed | `test_3d_gpu_solver.py`, `test_solvers.py`, `test_runner.py`, `test_split_operator.py`, `test_solvers.py`, `test_3d_gpu_solver.py` |
| Environment file | `pyproject.toml` (extras: `.[gpu,dev]`) |
| Package inventory | See `benchmarks/priority3/` |

## 7. Limitations

| Item | Status |
|------|--------|
| CUDA_PATH environment variable | Set (points to pip package `bin` dir, not CUDA toolkit root) |
| CuPy CUDA path detection | Non-fatal warning; GPU path works without CUDA_PATH set |
| Kernel-level profiling (Nsight) | Not available on this host |
| Performance certification | Pending Priority 2 GPU profiling |
| Numerical convergence across all workload domains | Pending Priority 2 |

---

## 8. Disk Verification

| Metric | Value |
|--------|-------|
| Total disk | 494.95 GB |
| Used | 490.67 GB |
| Free | 4.28 GB |
| Available | Sufficient for Priority 2 (GPU profiling) |

---

## 9. Certification Summary

This verification record establishes that the CUDA 12 runtime environment (`.venv_p3_cu12_runtime`) is **operationally functional for GPU execution** on the RTX A1000 with Driver 597.06. All 195 tests pass, and GPU operations (tensor computations, FFTs, solver steps) execute correctly on the GPU.

**This is evidence of GPU functional readiness for this environment only.** It is not a certification that the GPU path produces identical numerical results across all workload domains, nor that performance meets certifications. Priority 2 (GPU profiling in preserved Epoch 0) is required to complete the qualification.

---

*Generated: 2026-11-26*
*Preparer: Priority 3 execution audit (Kbro1989)*
*Status: PASS — environment-specific verification*
