# QuantumLab — Post-CUDA Remediation Evidence Reconciliation Report

**Audit Target:** `https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20`  
**Date:** 2026-11-25 / 2026-11-26  
**Auditor Mode:** Read-Only Evidence & Provenance Verification  
**Branch:** `remediation/2026-11-20` @ `44f30e3`  
**Baseline Reference Manifest:** `cpd_certification_manifest.json` (SHA256: `fdd2beaf274790dc6bb72ede69145027d5c73c20c5e179839734c52400f57ec5`)

---

## 1. Executive Summary & Gate Disposition Matrix

| Verification Dimension | Disposition | Qualification Basis |
| :--- | :---: | :--- |
| **G1: Environment Provenance** | **VERIFIED (Provenance) / NOT VERIFIED (Isolation)** | Complete environment inventory captured and SHA-256 verified. Isolation is **NOT VERIFIED**: interpreter shares editable `quantumlab` install directly with production repository. |
| **G2: Installation Reconciliation** | **PASS** | All installed/upgraded packages traced to exact commands and logs. Sympy dependency conflict with mpmath detected and resolved via pinning. |
| **G3: Test-Suite Reconciliation** | **PASS** | 205/205 pass verified with exact command, collection breakdown, and zero modifications to `tests/` files (`git diff tests/` is empty). |
| **G4: Actual GPU Execution** | **PASS** | CuPy JIT kernel compilation, device FFT execution, and double-precision numerical agreement ($1.09 \times 10^{-14}$) verified on RTX A1000. |
| **G5: Benchmark Reconciliation** | **PARTIAL** | Discrepancies between earlier and new G9-L runs reconciled as separate populations. Timing scope includes H2D/D2H transfers; clock-ramp variance remains a hypothesis pending telemetry. |
| **Production Dependency Compatibility** | **NOT VERIFIED** | Shared interpreter with production repo confirmed. `pyproject.toml:43` pins `cupy-cuda12x>=12.0.0`, while the remediated interpreter uses `cupy-cuda13x 14.2.0` + CUDA 13.5 wheels; whether `cupy-cuda12x` operates via Driver 597.06 backward compatibility remains empirically untested pending Priority 3 isolated installation. |

---

## 2. Gate G1 — Environment Provenance Audit

- **Environment Inventory Artifact:** `benchmarks/reconciliation_env_inventory_2026-11-26.json`
- **Artifact SHA-256:** `bcca902533676112604725d410337b62247d51ba9bd82876d06e4cf1e02f2e9f`

### Interpreter Topology & Shared Production State
```text
Python Executable : C:\Users\krist\AppData\Local\Microsoft\WindowsApps\PythonSoftwareFoundation.Python.3.11_qbz5n2kfra8p0\python.exe
Python Version    : 3.11.9 (tags/v3.11.9:de54cf5, Apr  2 2024, 10:12:12) [MSC v.1938 64 bit (AMD64)]
sys.prefix        : C:\Program Files\WindowsApps\PythonSoftwareFoundation.Python.3.11_3.11.2544.0_x64__qbz5n2kfra8p0
User Site-Packages: C:\Users\krist\AppData\Local\Packages\PythonSoftwareFoundation.Python.3.11_qbz5n2kfra8p0\LocalCache\local-packages\Python311\site-packages
```
- **Dual-Interpreter Finding:** A second Python 3.11 installation exists at `C:\Users\krist\AppData\Local\Programs\Python\Python311\python.exe`. Historical records (`cpd_stage1_cupy_conditional_failures_2026-11-23.md`) were run under that local interpreter. The user's explicit command target in this session targeted the Microsoft Store WindowsApps interpreter, which originally lacked CUDA runtime headers.
- **Shared Production Mapping:** `pip list` in this interpreter confirms:
  ```json
  "quantumlab": {
    "version": "1.3.0",
    "editable_project_location": "C:\\Users\\krist\\Desktop\\quantum-simulation-main\\quantum-simulation-main"
  }
  ```
  **Finding:** The interpreter is directly shared with the production repository. Therefore, **Production/Audit Environment Isolation is NOT VERIFIED — SHARED EDITABLE INSTALL**. The audit environment can affect production execution.

### GPU & CUDA Component Topology
```text
GPU Device Name      : NVIDIA RTX A1000 6GB Laptop GPU
Compute Capability   : 8.6 (20 Multiprocessors, 1024 Max Threads/Block)
Total Global Memory  : 6,441.9 MB (6.44 GB)
Host Driver Version  : 597.06 (Driver CUDA Version 13.2 / 13020)
CuPy Distribution    : cupy-cuda13x 14.2.0
CUDA Path Detected   : ...\site-packages\nvidia\cu13
NVRTC Library        : ...\site-packages\nvidia\cu13\bin\x86_64\nvrtc64_130_0.dll (Version 13.5.37)
cuFFT Library        : ...\site-packages\nvidia\cu13\bin\x86_64\cufft64_12.dll (Version 12.5.0.14)
CUDA Runtime Library : ...\site-packages\nvidia\cu13\bin\x86_64\cudart64_13.dll (Version 13.5.37)
System Environment   : CUDA_PATH=None, CUDA_HOME=None (Detection via cuda.pathfinder unified layout)
```

---

## 3. Gate G2 — Installation Reconciliation

| Package | Prior State | Installed / Upgraded | Exact Invocation Command | Transitive Dependencies Added | Conflict & Disposition |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`pip`** | 24.0 | 26.3 | `python -m pip install --upgrade pip` | None | None (PASS) |
| **`cupy-cuda13x[ctk]`** | 14.2.0 (no headers) | Failed on full CTK | `pip install "cupy-cuda13x[ctk]"` | Tried pulling ~4GB CTK wheels | Failed with `[Errno 28] No space left on device` (Drive C: had 1.15GB free). HTTP cache purged (+1037MB). |
| **`nvidia-cuda-runtime`** | None | 13.5.37 | `pip install --no-cache-dir nvidia-cuda-runtime nvidia-cuda-nvrtc` | None | Provides `cudart64_13.dll` & include paths. |
| **`nvidia-cuda-nvrtc`** | None | 13.5.37 | (same as above) | None | Provides `nvrtc64_130_0.dll` & builtins for JIT kernel compilation. |
| **`nvidia-cufft`** | None | 12.5.0.14 | `pip install --no-cache-dir nvidia-cufft` | `nvidia-nvjitlink` | Provides `cufft64_12.dll` required by `cupyx.scipy.fft`. |
| **`plotly`** | Missing | 7.2.0 | `pip install --no-cache-dir plotly h5py numba imageio-ffmpeg` | `narwhals 2.29.0` | Satisfies `pyproject.toml` `viz3d` (`>=5.10`). |
| **`h5py`** | Missing | 3.16.0 | (same as above) | None | Satisfies `requirements.txt` (`>=3.7`). |
| **`numba`** | Missing | 0.68.1 | (same as above) | `llvmlite 0.50.0` | Satisfies `requirements.txt` (`>=0.56`). |
| **`imageio-ffmpeg`**| Missing | 0.8.1 | (same as above) | None | Satisfies `requirements.txt` (`>=0.4`). |
| **`matplotlib`** | 3.11.1 | 3.11.2 | `pip install --no-cache-dir --upgrade matplotlib mpmath pytest setuptools` | None | Satisfies `pyproject.toml` (`>=3.7.0`). |
| **`pytest`** | 9.1.1 | 9.2.0 | (same as above) | None | Satisfies `pyproject.toml` (`>=7.0.0`). |
| **`setuptools`** | 84.0.0 | 84.2.1 | (same as above) | None | Satisfies `pyproject.toml` (`>=77.0`). |
| **`mpmath`** | 1.3.0 | 1.4.1 $\rightarrow$ **1.3.0** | `pip install --no-cache-dir "mpmath==1.3.0"` | None | **CONFLICT DETECTED:** `sympy 1.14.0 requires mpmath<1.4,>=1.1.0`. Reverted and pinned to 1.3.0. |

---

## 4. Gate G3 — Test-Suite Reconciliation

- **Test Execution Command:**
  `& "C:\Users\krist\AppData\Local\Microsoft\WindowsApps\PythonSoftwareFoundation.Python.3.11_qbz5n2kfra8p0\python.exe" -m pytest tests/ -v`
- **Collection Count:** 205 test cases across 18 test files.
- **Outcome:** **205 passed**, 0 failed, 0 skipped, 0 xfailed. Duration: 66.21s.
- **Warning Recorded:**
  `PytestRemovedIn10Warning: _pytest.python.CallSpec2 has been renamed to CallSpec (anyio/pytest_plugin.py:14)`.
- **Integrity Check:** Working-tree comparison `git diff tests/` against `HEAD` (`44f30e30654c064b75f760833741ab55b392ff20`) returned **EMPTY** (tracked files under `tests/` have no uncommitted edits relative to `HEAD`, which added `tests/test_absorbing_boundary_validation.py`; this verifies clean working-tree status against `HEAD`, not byte-identity against earlier pre-`44f30e3` baselines).

### Analysis of the Four Benchmark Failure-Handling Tests
The four tests noted in `cpd_stage1_cupy_conditional_failures_2026-11-23.md` are:
1. `tests/test_benchmark_failure_handling.py::test_partial_run_preserves_earlier_rows_and_records_failure`
2. `tests/test_benchmark_failure_handling.py::test_run_writes_metadata_sidecar`
3. `tests/test_benchmark_failure_handling.py::test_pre_warm_covers_the_timed_entry_point`
4. `tests/test_benchmark_failure_handling.py::test_timed_region_is_not_polluted_by_warm_up`

**Fixture & Assertion Inspection:**
- In an environment without CuPy/CUDA headers, `probe_gpu_status()` returned `state: "unavailable"`. When `mod.benchmark()` ran, it correctly branched to the unavailable path, recording nulls and never calling `SplitStep3DGPU.step_sequence()`. This caused `test_pre_warm_covers_the_timed_entry_point` to assert that `calls["step_sequence"] == 1 + runs`, which failed with `0 != 2`.
- With functional CuPy and CUDA runtime libraries, `probe_gpu_status()` returns `state: "ok"`, the GPU benchmark branch executes, and the wrapper intercepts the expected 1 warm-up + $N$ timed invocations.
- These tests are **environment-conditional unit tests** validating benchmark integrity; they pass naturally when the GPU runtime is functional without any mock alteration.

---

## 5. Gate G4 — Actual GPU Execution Evidence

- **Selected Backend:** `ArrayBackend(name='cupy')` and `SplitStep3DGPU`.
- **Kernel Compilation Evidence:** In `tests/test_backends.py::test_real_cupy_matches_cpu`, the Hamiltonian kinetic operator phase multiplier `psi_k *= U_T` and potential evolution `psi *= U_V` trigger runtime NVRTC kernel compilation. These operations previously threw `RuntimeError: Failed to find CUDA headers` and now compile and execute on device without error.
- **Numerical Agreement ($10^{-14}$ Precision):**
  - Live benchmark at $N=32$: $\| \psi_{\text{cpu}} - \psi_{\text{gpu}} \| / \| \psi_{\text{cpu}} \| = 1.09 \times 10^{-14}$.
  - Live benchmark at $N=64$: $\| \psi_{\text{cpu}} - \psi_{\text{gpu}} \| / \| \psi_{\text{cpu}} \| = 1.18 \times 10^{-14}$.
  - Machine roundoff tolerance for `complex128` (double precision) is $\sim 10^{-15} - 10^{-14}$. This confirms that both backends solve the exact same unitary evolution.
- **CPU Fallback Verification:** `test_cpu_fallback_is_not_reported_as_a_gpu_measurement` passed, proving that silent CPU fallback is detected and flagged as `UNAVAILABLE` rather than disguised as GPU execution.

---

## 6. Gate G5 — G9-L Measurement Reconciliation

The historical baseline artifacts (`results_g9i_32_64_96.json`, `results_g9k_reconciliation.md`, `results_g9l_report.md`, `results_g9m_audit_report.md`, `results_g9n_audit_report.md`, `results_g9o_audit_report.md`) remain **100% byte-untouched**.

### Reconciling Reported Discrepancies
1. **The $N=96$ GPU Timing Discrepancy ($0.730\text{ s}$ in L3 vs $0.696\text{ s}$ in L7):**
   - Source code analysis of `benchmarks/g9l_measurement.py`:
     - Line 176 (Gate L3): `t_gpu_e2e = time_e2e(grid, wf, potential, is_gpu=True)` $\rightarrow$ recorded as $0.729623\text{ s}$.
     - Line 241 (Gate L7): Loop over problem sizes executes a second single call: `t_gpu = time_e2e(grid, wf, potential, is_gpu=True)` $\rightarrow$ recorded as $0.696212\text{ s}$.
     - **Resolution:** These are two distinct single-run executions separated by ~30 seconds of workload execution, not contradictory views of the same measurement.
2. **Timing Scope & High Variance ($48.4\%$ CV at $N=32$, $19.4\%$ CV at $N=64$):**
   - **Timing Scope Qualification:** In `g9l_measurement.py`, `time_kernel_only()` calls `solver.step_sequence(wf_gpu, steps=10)`. Because `step_sequence()` begins with `cp.asarray(initial_wf.psi)` and ends with `cp.asnumpy(psi_gpu)`, the timed region **includes host-to-device and device-to-host transfers**. It is accurately classified as a **solver execution interval including transfers**, not an isolated pure-kernel interval.
   - **Clock-Ramp Hypothesis Status (UNVERIFIED HYPOTHESIS):** The hypothesis that laptop GPU power/clock transitions from idle (210 MHz SM / 405 MHz memory) account for the wide $48.4\%$ CV on short 3.5 ms bursts is mechanically plausible, but remains an **unverified hypothesis**. Workload-correlated telemetry during execution or stabilized-clock comparisons are required before this can be asserted as established fact.
   - **Measurement Isolation:** These measurements must NOT be merged with the historical kernel-only baseline population.
3. **Speedup Differences ($5.29\times$ in initial benchmark vs $2.24\times$ in G9-L at $N=32$):**
   - `perf_comparison.py` uses **50 steps** with 3 warmup steps: the kernel compute time dominates over memory transfers, yielding $5.29\times$ speedup.
   - `g9l_measurement.py` uses only **10 steps**: PCI-e transfer overhead represents a substantially larger fraction of the timed region, yielding $2.24\times$ speedup.

---

## 7. Gate G6 — Baseline Manifest Reference

Per the user's audit request, the primary baseline certification manifest in this workspace is:
- **File:** `cpd_certification_manifest.json`
- **Lines:** 336 lines
- **Manifest File Identity:** 10,381 bytes (SHA256: `fdd2beaf274790dc6bb72ede69145027d5c73c20c5e179839734c52400f57ec5`)
- **Declared Coverage:** 72 entries (34 matched v1, 32 declared absent, 6 evolved post-v1; 1,051,846 declared v1 baseline bytes)
- **Defect Register Reference:** `cpd_defect_register.json` (10,546 bytes, SHA256: `214721bf103b57f73486961b35c33b0e8d729e37bc1f3c670961f040071902e1` — previously misattributed to the manifest header and §7 coverage line)
- **Key Baseline Records:** Tracks `cpd_producer_inventory.md`, `cpd_defect_register.json`, `cpd_physics_validation_matrix.md`, and `cpd_remediation_plan.md`.

---

## 8. Summary Conclusion

1. **Tooling & Environment:** Functional and verified for both CPU and RTX A1000 GPU computation without requiring a system-level CUDA Toolkit installer.
2. **Audit Boundary:** The active environment is shared with the production repository. Dependency and environment changes must be treated as a distinct experimental epoch relative to the 2026-11-20 / 2026-11-23 baselines.
3. **Qualification:** Recommended next step is to preserve this reconciliation report as the definitive provenance bridge before proceeding with further physics defect remediation.

---

## 9. Revision & Provenance Chain-of-Custody Record

- **Previous Reported / Observed Hashes (same filename `benchmarks/reconciliation_audit_report_2026-11-26.md`):**
  1. `fd11f8e6...` — Earlier reported revision (prior session; full digest not preserved on disk).
  2. `acf6db81...` — Later reported revision (prior session; full digest not preserved on disk).
  3. `7fd4106c768649a94ac649b35a4c5119c2150e7ea68466afacc07b7d63ba73e2` (13,130 bytes) — Partial correction observed on disk at start of this session (header line 7 corrected to `fdd2beaf...`, while §7 line 143 still retained `214721bf...`).
- **Change Record (Current Revision):**
  1. Corrected residual §7 manifest-hash misattribution (`214721bf...` $\rightarrow$ `fdd2beaf274790dc6bb72ede69145027d5c73c20c5e179839734c52400f57ec5` for `cpd_certification_manifest.json`), while explicitly preserving `214721bf103b57f73486961b35c33b0e8d729e37bc1f3c670961f040071902e1` as `cpd_defect_register.json`.
  2. Tightened §4 (`G3`) test-integrity wording to specify that `git diff tests/` is empty relative to `HEAD` (`44f30e30654c064b75f760833741ab55b392ff20`), not relative to an earlier unpinned historical baseline.
  3. Tightened §1 (`Production Dependency Compatibility`) wording to distinguish Driver `597.06` CUDA `13.2` compatibility from declared `cupy-cuda12x>=12.0.0` packaging alignment.
  4. Appended this revision and chain-of-custody record.
- **Correction Timestamp & Repository State:** `2026-11-25T20:54-06:00` (`2026-11-26T02:54Z` UTC); branch `remediation/2026-11-20`, `HEAD` `44f30e30654c064b75f760833741ab55b392ff20` (dirty working tree with 13 tracked file diffs + untracked audit artifacts; zero tracked changes in `tests/`).
- **Final Post-Write SHA-256 & Byte Size:** Recorded externally immediately after file write in `benchmarks/reconciliation_audit_report_2026-11-26.provenance.json` and the Priority 3 artifact hash ledger (a non-self-referential SHA-256 cannot be embedded inside the byte stream it hashes).
