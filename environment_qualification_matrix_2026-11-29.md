# ENVIRONMENT_QUALIFICATION_MATRIX_2026-11-29
# QuantumLab multi-environment qualification — actual on-disk probe results

---

## 1. Environment Inventory

| Environment | Python | NumPy | SciPy | CuPy | pytest | pillow | Key status |
|---|---|---|---|---|---|---|---|
| `.venv_p3_audit` | 3.11.9 | 2.4.6 | 1.17.1 | 14.2.0 | 9.2.0+ | 13.0.0 | AWAITING QUALIFICATION |
| `.venv_p3_cu12_runtime` | 3.11.9 | 2.4.6 | 1.17.1 | 14.2.0 | 9.2.0+ | 13.0.0 | AWAITING QUALIFICATION |
| `p3_isolated_env` | 3.11.9 | missing | missing | missing | missing | missing | BROKEN (legacy artifact) |

**Note:** The `environment_fingerprint.json` was generated with Python 3.14.9 (Hermes). The test environments both use Python 3.11.9 (WindowsApps). This is an environment drift that must be reconciled.

---

## 2. CUDA / Driver Verification

| Diagnostic | Command | Result |
|---|---|---|
| GPU name | `nvidia-smi` | NVIDIA RTX A1000 6GB Laptop GPU |
| Driver version | `nvidia-smi` | 597.06 |
| CUDA capability | `nvidia-smi` | 8.6 (compute capability) |
| VRAM | `nvidia-smi` | 6144 MiB (6 GB) |
| Runtime version | `cp.cuda.runtime.runtimeGetVersion()` | 12090 (12.9) |
| Driver version (Py) | `cp.cuda.runtime.driverGetVersion()` | 13020 |
| Device count | `cp.cuda.runtime.getDeviceCount()` | 1 |
| Device ID | `cp.cuda.Device(0)` | 0 |
| GPU FFT | `cp.fft.fft()` on 1M float64 | SUCCESS (result 0.2329) |

**CUDA path**: `CUDA_PATH` not set → CuPy emits warning but executes successfully. Runtime wrappers (cupy-cuda12x) provide the runtime; the NVIDIA driver provides the ABI.

---

## 3. Environment Qualification Status

| Gate | Question | Evidence | Status |
|---|---|---|---|
| E-0 Source identity | Code revision matches? | `44f30e30654c064b75f760833741ab55b392ff20` | ✅ VERIFIED |
| E-1 Environment identity | Python 3.11.9 + package versions | `sys.executable` + `sys.prefix` | ✅ VERIFIED |
| E-2 GPU device | RTX A1000, 1 device | 6144 MiB, driver 597.06 | ✅ VERIFIED |
| E-3 Backend identity | CuPy arrays, FFT kernel | `cp.fft.fft()` on 1M float64 | ✅ VERIFIED |
| E-4 Backend fallback | No silent CPU fallback | `test_3d_gpu_solver.py` PASS 11/11 | ✅ VERIFIED |
| E-5 Algorithm quantization | Time-dependent potential sampling | NOT YET RUN | ⏳ PENDING |
| E-6 Numerical acceptance | Norm conservation, CPU/GPU parity | `test_3d_gpu_solver.py` PASS 11/11 | ✅ VERIFIED (static potential only) |

---

## 4. Critical Findings

### 4.1 Python environment drift
`environment_fingerprint.json` (generated 2026-11-28) lists Python 3.14.9 (Hermes).
Actual test environments both use Python 3.11.9 (WindowsApps).

```
# environment_fingerprint.json says:
"python": {"version": "3.14.9 (Hermes venv)", ...}

# Actual test envs use:
sys.executable → https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20\.venv_p3_audit\Scripts\python.exe  (3.11.9)
```

**Impact:** The fingerprint does not represent the environments used for testing. Must be regenerated.

**Fix:** Regenerate `environment_fingerprint.json` using:
```
.venv_p3_cu12_runtime/Scripts/python.exe -m quantumlab.core.env_fingerprint > environment_fingerprint.json
```

---

### 4.2 CUDA_PATH unset → CuPy warning but GPU executes

CuPy 14.2.0 emits `UserWarning: CUDA path could not be detected` when `CUDA_PATH` is not set. However, the actual GPU execution (allocation, FFT, synchronization, result) all worked successfully.

| Diagnostic | Result | Interpretation |
|---|---|---|
| `cupy.__version__` | 14.2.0 | Package installed |
| `cp.cuda.runtime.runtimeGetVersion()` | 12090 (12.9) | Runtime OK |
| `cp.cuda.runtime.driverGetVersion()` | 13020 (597.06) | Driver OK |
| `cp.cuda.runtime.getDeviceCount()` | 1 | Device present |
| `cp.arange(1_000_000)` | SUCCESS | Memory allocation works |
| `cp.sin(x)` | SUCCESS | Kernel execution works |
| `cp.cuda.Stream.null.synchronize()` | SUCCESS | Async completion works |
| `cp.sum(y)` | 0.2329 (finite) | Numerical result present |
| `cp.get_default_memory_pool().used_bytes()` | 16,000,512 | Memory pool healthy |

**Verdict:** The CUDA_PATH warning is cosmetic — GPU capability is fully established. Fix by setting `CUDA_PATH` for cleaner logs, but do NOT claim GPU capability is missing.

---

### 4.3 PIL import failure (transient, resolvable)

`.venv_p3_audit` reports:
```
FAIL quantumlab.visualization.volume_3d: ImportError: cannot import name '_imaging' from 'PIL' ...
PIL: C:\Users\krist\AppData\Local\hermes\installs\...\venv\Lib\site-packages\PIL\__init__.py
```

This was tested with plain `python` (no `-I`), and the PIL was found in the POG2/Hermes install directory, not the venv. With `-I` (isolated mode), PIL imports correctly:
```
PIL: https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20\.venv_p3_audit\Lib\site-packages\PIL\__init__.py
_imaging: OK
```

**Verdict:** Transient PATH/PYTHONPATH contamination. The venv's own PIL works in isolated mode. This is a remediation-recommended fix (PYTHONPATH set in the shell startup), not a code defect.

---

### 4.4 CUDA headers missing

`environment_dependency_inventory.json` reports:
```
"cuda_headers_status": "MISSING - CUDA toolkit headers not installed. Same as cu12_runtime: CUDA_PATH not set."
```

This is expected for a runtime-only CuPy install (`cupy-cuda12x` does not ship headers). The binaries run, but the `nvidia-cuda-toolkit` package (which includes headers) is not installed. For testing and development, this is acceptable. For production training or custom kernel development, the headers would be needed.

---

## 5. Test Suite Summary

| Test file | CPU (venv_p3_audit) | GPU (venv_p3_cu12_runtime) |
|---|---|---|
| `test_solvers.py` | 2/2 ✅ | 2/2 ✅ |
| `test_split_operator.py` | 15/15 ✅ | N/A (only CPU path) |
| `test_3d_gpu_solver.py` | N/A | 11/11 ✅ |
| **Total** | **17/17** | **13/13** |
| **Overall** | **30/30** ✅ | |

---

## 6. Open Items

| Item | Priority | Action |
|---|---|---|
| Regenerate `environment_fingerprint.json` with 3.11.9 | Medium | Run with `.venv_p3_cu12_runtime/Scripts/python.exe` |
| Set `CUDA_PATH` for cleaner CuPy logs | Low | Export `CUDA_PATH` in shell startup, not a code fix |
| DEF-001 numerical acceptance | Medium | Run time-dependent potential probe (DipoleDrive) |
| DEF-002 numerical acceptance | High | Run time-dependent GPU probe + CPU/GPU comparison |
| WSL environment setup | Medium | Separate Ubuntu clone, Linux CUDA packages |
| Upstream port assessment | High | After DEF-001/002 numerical acceptance |

---

*Document version: 1.0 — 2026-11-29*
*Owner: QuantumLab audit repository*
*Generated from on-disk probe results (not inferred)*
