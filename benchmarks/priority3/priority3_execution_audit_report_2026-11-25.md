# Priority 3 — Isolated Dependency Compatibility & Empirical Execution Audit Report

**Workspace:** `https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20`  
**Branch / HEAD:** `remediation/2026-11-20` @ `44f30e30654c064b75f760833741ab55b392ff20`  
**Audit Completion Timestamp:** `2026-11-25T21:56-06:00` (`2026-11-26T03:56Z`)  
**Controls Verified:** Zero modifications to `pyproject.toml`, `requirements.txt`, `quantumlab/`, `tests/`, `benchmarks/results.json`, historical `G9-I`–`G9-O` artifacts, or preserved remediation epoch `P2`. (`git diff tests/` empty; `git diff --name-only` matches pre-existing 13 tracked diffs from `reconciliation_audit_report_2026-11-26.provenance.json`.)

---

## 1. Executive Verdict

**Declared-Metadata Reproducibility (`pip install -e ".[gpu,dev]"`): FAIL.**

Installing QuantumLab directly from declared `pyproject.toml` metadata into a clean isolated environment (`.venv_p3_audit`) succeeds at the `pip` level (`pip check` exit `0`, 25 packages), **detects the NVIDIA RTX A1000 GPU (`device_count = 1`), and passes `cupy_available()` / `probe_gpu_status()`**, **but fails every actual GPU operation** (`RuntimeError: Failed to find CUDA headers` / `DynamicLibNotFoundError` for `cudart`, `nvrtc`, `cufft`, `cublas`), causing **19 failures out of 195 collected tests** (`176 passed, 19 failed, 1 skipped`).

**`cupy-cuda12x` vs `cupy-cuda13x` & Driver Compatibility: EMPIRICALLY RESOLVED.**

In a second clean isolated environment (`.venv_p3_cu12_runtime`) preserving `.venv_p3_audit` intact and adding only the minimal CUDA 12 runtime/NVRTC/cuFFT trio (`nvidia-cuda-runtime-cu12==12.9.79`, `nvidia-cuda-nvrtc-cu12==12.9.86`, `nvidia-cufft-cu12==11.4.1.4`, plus transitive `nvidia-nvjitlink-cu12==12.9.86`), **`cupy-cuda12x==14.2.0` passes all GPU probes** (NVRTC `[12, 9]`, cuFFT `0.0` max diff vs NumPy, `SplitOperatorSolver` rel err `1.058e-15`, `SplitStep3DGPU` rel err `1.058e-15`) and **`pytest tests/ -v` passes `195 passed, 1 skipped` (exit `0`)** on NVIDIA Driver `597.06` (`CUDA 13.2`).

Therefore:
1. **Driver `597.06` IS backward-compatible with CUDA 12.x (`cupy-cuda12x 14.2.0`)**. The discrepancy between declared `cupy-cuda12x` and installed `cupy-cuda13x` (`P2`) does **not** stem from CUDA 12 incompatibility with Driver `597.06`.
2. **The root cause of the declared-metadata failure is that `pyproject.toml:43` declares bare `cupy-cuda12x>=12.0.0` without `[ctk]` or runtime wheel dependencies.** Because `cupy_cuda12x-14.2.0-cp311-cp311-win_amd64.whl` contains zero CUDA runtime/NVRTC/cuFFT DLLs and this host has no system CUDA Toolkit (`CUDA_PATH=None`), bare `.[gpu]` produces a half-wired environment where GPU detection returns `True`/`"ok"` while kernel execution crashes.
3. **Environment detection bug exposed:** `quantumlab.solvers.backends.cupy_available()` and `benchmarks/perf_comparison.py:probe_gpu_status()` check only `import cupy` and `getDeviceCount() > 0`, returning `True` / `"ok"` even when CUDA headers/NVRTC/cuFFT are absent. Under `backend="auto"`, `SplitOperatorSolver` therefore selects `cupy` and crashes instead of either functioning or classifying the GPU runtime as incomplete.

---

## 2. Environment Lineage & Disk-Constraint History

This execution audit completes the protocol left open in `benchmarks/priority3/priority3_dependency_compatibility_report_2026-11-25.md`:
1. **Pre-install phase (`20:54`–`20:59`):** Captured `pre_install_env_baseline_2026-11-25.json`, closed manifest/reconciliation provenance addenda, and generated hash-pinned `uv` pre-install resolutions (`resolved_pyproject_gpu_dev.txt`, `resolved_pyproject_full_gpu_dev.txt`, `resolved_requirements_txt.txt`). Drive `C:` exhausted (`0` bytes free) before venv creation.
2. **Failed intermediate attempt (`21:09`–`21:19`):** An earlier `p3_isolated_env/` created from historical interpreter `P1` (`C:\Users\krist\AppData\Local\Programs\Python\Python311\python.exe`) failed mid-extraction of `matplotlib` with `[Errno 28] No space left on device` (`evidence/p3_install_transcript_core.txt`).
3. **Space recovery (`21:37`):** The user removed `C:\Users\krist\AppData\Local\Programs\Python\Python311\Lib` (freeing >5 GiB; `5.92 GiB` observed at `21:40`, `4.04 GiB` remaining post-Priority 3), rendering `P1` and `p3_isolated_env/` non-bootable (`ModuleNotFoundError: No module named 'encodings'`).
4. **Immutable Remediated Epoch `P2` preserved:** `C:\Users\krist\AppData\Local\Microsoft\WindowsApps\PythonSoftwareFoundation.Python.3.11_qbz5n2kfra8p0\python.exe` (`sys.prefix = C:\Program Files\WindowsApps\PythonSoftwareFoundation.Python.3.11_3.11.2544.0_x64__qbz5n2kfra8p0`) remained **100% intact** (`187` packages, `[]` diffs against `benchmarks/reconciliation_env_inventory_2026-11-26.json` verified both before and after Priority 3).

---

## 3. Epoch Comparison: `.venv_p3_audit` vs `.venv_p3_cu12_runtime` vs Preserved `P2`

| Dimension | Epoch A: `.venv_p3_audit` (Declared Metadata) | Epoch B: `.venv_p3_cu12_runtime` (CU12 + Runtime Trio) | Epoch `P2` (Preserved Remediated Reference) |
| :--- | :--- | :--- | :--- |
| **Install specification** | `-e ".[gpu,dev]"` (strict `pyproject.toml`) | `-e ".[gpu,dev]"` + `nvidia-cuda-runtime-cu12` `nvidia-cuda-nvrtc-cu12` `nvidia-cufft-cu12` | Shared WindowsApps interpreter (`cupy-cuda13x` + CUDA 13.5 wheels) |
| **Python executable** | `...\.venv_p3_audit\Scripts\python.exe` (`3.11.9`) | `...\.venv_p3_cu12_runtime\Scripts\python.exe` (`3.11.9`) | `...\WindowsApps\PythonSoftwareFoundation.Python.3.11_qbz5n2kfra8p0\python.exe` (`3.11.9`) |
| **`ENABLE_USER_SITE`** | `False` (`PYTHONNOUSERSITE=1`) | `False` (`PYTHONNOUSERSITE=1`) | `True` (reads `LocalCache\local-packages`) |
| **Package count (`pip check`)** | `25` (`rc=0`, pre-install `2`) | `29` (`rc=0`, pre-install `2`) | `187` (`[]` diffs vs baseline) |
| **`quantumlab` editable target** | `...\quantum-simulation-cpd-audit-2026-11-20` (audit repo) | `...\quantum-simulation-cpd-audit-2026-11-20` (audit repo) | `...\quantum-simulation-main\quantum-simulation-main` (production repo) |
| **CuPy distribution** | `cupy-cuda12x==14.2.0` | `cupy-cuda12x==14.2.0` | `cupy-cuda13x==14.2.0` |
| **CUDA runtime / driver** | `12090` / `13020` (`cuda_path = null`) | `12090` / `13020` (`cuda_path = null`, warning emitted) | `13020` / `13020` (`cuda_path = ...\nvidia\cu13`) |
| **`cudart` DLL (`pathfinder`)** | **FAIL** (`DynamicLibNotFoundError`) | **PASS** (`...\nvidia\cuda_runtime\bin\cudart64_12.dll`) | **PASS** (`...\nvidia\cu13\bin\x86_64\cudart64_13.dll`) |
| **`nvrtc` DLL (`pathfinder`)** | **FAIL** (`DynamicLibNotFoundError`) | **PASS** (`...\nvidia\cuda_nvrtc\bin\nvrtc64_120_0.dll`) | **PASS** (`...\nvidia\cu13\bin\x86_64\nvrtc64_130_0.dll`) |
| **`cufft` DLL (`pathfinder`)** | **FAIL** (`DynamicLibNotFoundError`) | **PASS** (`...\nvidia\cufft\bin\cufft64_11.dll`) | **PASS** (`...\nvidia\cu13\bin\x86_64\cufft64_12.dll`) |
| **GPU device detection** | **PASS** (`NVIDIA RTX A1000 6GB Laptop GPU`, SM `8.6`) | **PASS** (`NVIDIA RTX A1000 6GB Laptop GPU`, SM `8.6`) | **PASS** (`NVIDIA RTX A1000 6GB Laptop GPU`, SM `8.6`) |
| **`perf_comparison.probe_gpu_status()`** | `{"state": "ok", "reason": "ok"}` *(false positive)* | `{"state": "ok", "reason": "ok"}` | `{"state": "ok", "reason": "ok"}` |
| **Basic CuPy ufunc (`a * 2 + 1`)** | **FAIL** (`RuntimeError: Failed to find CUDA headers`) | **PASS** (`[3.0, 5.0, 7.0, 9.0]`) | **PASS** (`[3.0, 5.0, 7.0, 9.0]`) |
| **NVRTC JIT `RawKernel`** | **FAIL** (`DynamicLibNotFoundError`) | **PASS** (`nvrtc_version=[12, 9]`, `[1.0, 1.0, 1.0, 1.0]`) | **PASS** (`nvrtc_version=[13, 5]`, `[1.0, 1.0, 1.0, 1.0]`) |
| **cuFFT (`cp.fft` & `cupyx.scipy.fft`)** | **FAIL** (`ImportError: known cufft DLL`) | **PASS** (`max_diff_vs_numpy = 0.0`) | **PASS** (`max_diff_vs_numpy = 0.0`) |
| **`SplitOperatorSolver(backend="cupy")`** | **FAIL** (`RuntimeError: Failed to find CUDA headers`) | **PASS** (`backend="cupy"`, `rel_err = 1.058e-15`) | **PASS** (`backend="cupy"`, `rel_err = 1.058e-15`) |
| **`SplitStep3DGPU` (`backend=="cupy"`)** | **FAIL** (`RuntimeError: Failed to find CUDA headers`) | **PASS** (`backend="cupy"`, `rel_err = 1.058e-15`) | **PASS** (`backend="cupy"`, `rel_err = 1.058e-15`) |
| **`pytest tests/ -v`** | **FAIL**: `19 failed, 176 passed, 1 skipped` (`46.48s`) | **PASS**: `195 passed, 1 skipped` (`47.53s`) | `205 passed` (recorded in `reconciliation_audit_report_2026-11-26.md` when `viz3d` present) |

*Note on skipped test count:* `tests/test_volume_3d.py` invokes `pytest.importorskip('skimage')` at module scope (and `pytest.importorskip('plotly')`), accounting for the `1 skipped` collection item when installing `[gpu,dev]` without `[viz3d]`/`[full]`.

---

## 4. Environment Isolation & Installation Resolution Details

### 4.1 `.venv_p3_audit` Before-and-After Package Inventories
- **Pre-install (`p3_venv_preinstall_inventory.json`):** `2` packages (`pip==24.0`, `setuptools==65.5.0`).
- **Pre-install `pip --dry-run --report` (`p3_pip_dryrun_report.json`):** `23` packages to install from `https://pypi.org/simple` + editable `file:///https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20`. Matches `uv` lock resolution (`resolved_pyproject_gpu_dev.txt`: 22 PyPI packages + local `quantumlab`).
- **Post-install (`p3_venv_postinstall_inventory.json`):** `25` packages total (`pip==24.0`, `setuptools==65.5.0` + `23` installed packages). Key wheel hashes captured in `p3_pip_install_report.json`:
  - `cupy_cuda12x-14.2.0-cp311-cp311-win_amd64.whl`: `sha256:eceffbf02a5833c8ba1c94615da07c374284db76a60f8c8b217b0d9d2667162a`
  - `numpy-2.4.6-cp311-cp311-win_amd64.whl`: `sha256:1e254a00cdf42b1e4d5b3d68d33af63268d41340d8885df2ab6470f2e1500147`
  - `scipy-1.17.1-cp311-cp311-win_amd64.whl`: `sha256:d30e57c72013c2a4fe441c2fcb8e77b14e152ad48b5464858e07e2ad9fbfceff`
- **Editable-install isolation:** Tested from neutral CWD `C:\Users\krist`. Both `.venv_p3_audit` and `.venv_p3_cu12_runtime` resolve `quantumlab.__file__` strictly to `https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20\quantumlab\__init__.py` (`points_to_audit_repo = true`, `points_to_production_repo = false`), with `direct_url.json` = `{"dir_info": {"editable": true}, "url": "file:///https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20"}` and `ENABLE_USER_SITE = False`. Zero leakage from `P2` user site-packages or `quantum-simulation-main`.

### 4.2 `.venv_p3_cu12_runtime` Package Inventory
- **Installed (`p3_cu12_runtime_postinstall_inventory.json`):** `29` packages total (`25` base + `4` CUDA 12 runtime packages; `pip check` exit `0`). Added wheel hashes from `p3_cu12_runtime_install_report.json`:
  - `nvidia_cuda_runtime_cu12-12.9.79-py3-none-win_amd64.whl`: `sha256:8e018af8fa02363876860388bd10ccb89eb9ab8fb0aa749aaf58430a9f7c4891`
  - `nvidia_cuda_nvrtc_cu12-12.9.86-py3-none-win_amd64.whl`: `sha256:72972ebdcf504d69462d3bcd67e7b81edd25d0fb85a2c46d3ea3517666636349`
  - `nvidia_cufft_cu12-11.4.1.4-py3-none-win_amd64.whl`: `sha256:8e5bfaac795e93f80611f807d42844e8e27e340e0cde270dcb6c65386d795b80`
  - `nvidia_nvjitlink_cu12-12.9.86-py3-none-win_amd64.whl`: `sha256:cc6fcec260ca843c10e34c936921a1c426b351753587fdd638e8cff7b16bb9db`

*Note on `cupy-cuda12x[ctk]` full extra size:* Querying PyPI JSON (`resolved_cupy12_ctk.txt`) established that full `[ctk]` pulls 11 CUDA/CuPy wheels totaling **1,645.33 MiB compressed** (driven by unused `cublas` 527.54 MiB, `cusparse` 345.71 MiB, `cusolver` 311.10 MiB, `curand` 65.59 MiB), whereas the 3-package runtime trio (`runtime` + `nvrtc` + `cufft` + `nvjitlink`) totals ~301 MiB compressed and satisfies every QuantumLab operation.

---

## 5. Separate Metadata & Detection-Contract Remediation Proposal (NOT APPLIED)

Per audit controls, `pyproject.toml`, `requirements.txt`, and `quantumlab/` were **not modified**. Proposed separate remediation items:
1. **Fix `pyproject.toml` GPU extras for driver-only hosts:**
   - Replace bare `cupy-cuda12x>=12.0.0` in `[project.optional-dependencies]` with explicit runtime-backed extras (either `cupy-cuda12x[ctk]>=12.0.0` or the minimal runtime trio `cupy-cuda12x>=12.0.0`, `nvidia-cuda-runtime-cu12`, `nvidia-cuda-nvrtc-cu12`, `nvidia-cufft-cu12`, and/or parallel `gpu-cu13` using `cupy-cuda13x[ctk]>=14.0.0` or runtime trio matching `P2`).
2. **Fix `quantumlab/solvers/backends.py:cupy_available()` and `benchmarks/perf_comparison.py:probe_gpu_status()`:**
   - Currently both check only `import cupy` + `getDeviceCount() > 0`. Extend readiness probing (or add a cached probe) to verify NVRTC/headers and cuFFT load cleanly so `backend="auto"` and `probe_gpu_status()` do not report `"ok"` on a headerless `cupy` install and crash mid-solve.
3. **Align `requirements.txt` and `README.md` with `pyproject.toml`:**
   - Synchronize core floor versions (`numpy>=1.24.0`, `scipy>=1.10.0`, `matplotlib>=3.7.0`) and document that `requirements.txt` omits GPU and `pytest` extras.
4. **Add `.venv_*` / `.pytest_cache` hygiene & lockfile (`uv.lock` / `pip-compile`):**
   - Preserve exact version locking where reproducible benchmark campaigns are required.

---

## 6. Priority 2 Preparation Status

Prepared and verified under `benchmarks/priority2/`:
- **Harness:** `benchmarks/priority2/p2_profiling_harness.py` (separates H2D, `cp.cuda.Event`-timed pure device kernel execution, D2H, and `step_sequence` E2E; collects concurrent `nvidia-smi` telemetry; runs paired idle-gap vs clock-stabilized tests; refuses CPU fallback).
- **Protocol:** `benchmarks/priority2/PRIORITY2_PROFILING_PROTOCOL.md`.
- **Readiness Verification (`--verify-only`):** Executed cleanly from neutral CWD `C:\Users\krist` on **both**:
  - `.venv_p3_cu12_runtime` (`p3_cu12_controlled_verify.json`): `cupy-cuda12x==14.2.0`, runtime `12090`, NVRTC `[12, 9]`, `quantumlab` pointing to audit repo, `ENABLE_USER_SITE=False`.
  - `P2` (`p2_cu13_remediated_verify.json`): `cupy-cuda13x==14.2.0`, runtime `13020`, NVRTC `[13, 5]`, `quantumlab` pointing to production repo (comparison epoch preserved intact).

---

## 7. Claim-to-Evidence Matrix

| Claim | Disposition | Verified Evidence Basis |
| :--- | :---: | :--- |
| Preserved remediation epoch `P2` kept immutable | **PASS** | `P2` `pip list` = 187 pkgs, `[]` diffs vs `reconciliation_env_inventory_2026-11-26.json` (`bcca9025...`), verified before and after Priority 3. |
| Isolated venv creation & pre/post inventories captured | **PASS** | `p3_venv_preinstall_inventory.json` (2 pkgs), `p3_venv_postinstall_inventory.json` (25 pkgs), `p3_cu12_runtime_postinstall_inventory.json` (29 pkgs). |
| Pre-install resolution, install transcripts, & wheel hashes captured | **PASS** | `p3_pip_dryrun_report.json`, `p3_pip_install_report.json`, `p3_install_transcript.log`, `p3_cu12_runtime_install_report.json`, `p3_cu12_runtime_install_transcript.log`, plus `uv` lock files. |
| Editable-install isolation verified (no production tree leakage) | **PASS** | Neutral-CWD probes confirm `quantumlab` resolves to audit repo (`direct_url.json`), `ENABLE_USER_SITE=False`, `P2` user site-packages absent from `sys.path`. |
| Declared `pyproject.toml` (`-e ".[gpu,dev]"`) reproduces operational GPU install | **FAIL** | `.venv_p3_audit`: `cupy_available()=True`, `probe_gpu_status()="ok"`, but `cudart`/`nvrtc`/`cufft` `DynamicLibNotFoundError`, `RuntimeError: Failed to find CUDA headers`, `pytest`: `19 failed, 176 passed, 1 skipped`. |
| `cupy-cuda12x` operates on Driver `597.06` (`CUDA 13.2`) when runtime libs supplied | **PASS** | `.venv_p3_cu12_runtime`: NVRTC `[12, 9]`, cuFFT (`0.0` diff), `SplitOperatorSolver` & `SplitStep3DGPU` (`1.058e-15` rel err), `pytest`: `195 passed, 1 skipped`. |
| GPU detection (`cupy_available` / `probe_gpu_status`) distinguishes capability from usability | **FAIL** | Returns `True` / `"ok"` in `.venv_p3_audit` despite missing CUDA headers/NVRTC/cuFFT DLLs, causing `backend="auto"` and tests to crash. |
| Full `cupy-cuda12x[ctk]` (with `cublas`/`cusolver`/`cusparse`) empirically installed | **NOT VERIFIED** | Dry-run resolved (`resolved_cupy12_ctk.txt`, `1,645.33 MiB` compressed); bypassed in favor of minimal runtime trio (`~301 MiB`) to preserve safe `C:` margin (`4.04 GiB` free). |
| Priority 2 profiling harness prepared & readiness-verified | **PASS** | `p2_profiling_harness.py` + `PRIORITY2_PROFILING_PROTOCOL.md` verified (`--verify-only`) on both `.venv_p3_cu12_runtime` and `P2`. |
| Priority 2 full profiling campaign & clock-ramp hypothesis execution | **NOT ESTABLISHED** | Prepared only; full profiling loop awaiting execution phase. |
| Source, tests, and historical benchmarks kept unmodified | **PASS** | `git diff tests/` empty; `benchmarks/results.json` untouched; `git diff --name-only` unchanged from session baseline. |

---

## 8. SHA-256 Artifact Ledger

Complete post-write SHA-256 digests and byte sizes for all Priority 3 and Priority 2-prep artifacts are recorded externally in `benchmarks/priority3/artifact_hashes_2026-11-25.json`.
