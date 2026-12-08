# Implementation Plan (Frozen): Environment Contract, CUDA Qualification, Cross-OS Build Alignment & Test Integrity

**Status:** Design review complete — **FROZEN**. Implementation is **not authorized or started**; no workspace files, virtual environments, or git state have been modified.

---

## Goal Description

Reconcile the single repository (`https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20`, branch `remediation/2026-11-20`, HEAD `4925148`) with `docs/repository_environment_and_artifact_contract.md` while strictly separating **historical evidence**, **candidate remediation**, and **verified runtime results**:

1. **Four-State Environment-Variable Observation**: Preserve `absent`, `empty`, `invalid`, and `valid` states, `raw_value` when present, and `parsed_value` across all explicitly defined variables. Never collapse unset variables to fabricated defaults or derive `DEVICE_ID` from `CUDA_VISIBLE_DEVICES`.
2. **Independent-Stage CUDA Qualification & Initialization-Only Fallback**: Replace import-only checks and silent CPU fallback with multi-stage independent CUDA qualification (`import_cupy`, `device_visibility`, `device_selection`, `cuda_headers`, `cuda_libraries`, `nvrtc_compile`, `cufft_exec`, `host_transfer`), environment-keyed caching with explicit invalidation, and three explicit backend behaviors (`gpu_required`, `cpu`, and `gpu_with_fallback`) plus distinct `auto` selection vs fallback metadata. Track `device_executed` only after actual device numerical execution and synchronization.
3. **Test Collection & Hardware-Proof Separation**: Use a session-scoped `cuda_qualification` fixture and `@pytest.mark.gpu_hardware` marker instead of expensive collection-time decorators; keep `DeviceArray` and mocked failure-path tests strictly as isolated software/contract tests; ensure `test_cpu_gpu_consistency()` proves real CUDA device execution or skips as unqualified.
4. **Canonical CUDA 12 `[gpu]` Extra, Metadata Honesty & Single-Repo Cross-OS (Windows ↔ WSL2/Linux) Alignment**: Align `pyproject.toml`, `quantumlab.egg-info/requires.txt`, `requirements.txt`, `.github/workflows/tests.yml`, environment contracts, and active repo scripts without hardcoding sibling repositories (`quantum-simulation-main`) or assuming untested Python 3.14 compatibility.

```mermaid
flowchart TD
    Env["observe_env_vars(): absent | empty | invalid | valid + raw_value + parsed_value"] --> Key["Qualification Cache Key: (device_id, verify_execution, CUDA_VISIBLE_DEVICES, CUDA_PATH/HOME/ROOT, CUPY_CUDA_LIB_PATH, sys.executable)"]
    Key --> Qual["qualify_cuda(): 8 Independent Stages (import -> visibility -> select -> headers -> libs -> NVRTC -> cuFFT -> D2H+sync)"]

    Req["Caller Backend / Execution Mode (init-time only)"] --> CaseCPU["cpu / numpy -> scipy-cpu (fallback_used=False, selection_reason='explicit_cpu')"]
    Req --> CaseReq["gpu_required / cupy / cuda-N -> requires Qual.qualified == True"]
    CaseReq -- "qualified=True" --> RunGPU["cupy (cuda_qualified=True, device_executed=False until step+sync)"]
    CaseReq -- "qualified=False" --> RaiseErr["Raise RuntimeError (no fallback)"]

    Req --> CaseAuto["auto -> check Qual.qualified"]
    CaseAuto -- "qualified=True" --> RunGPU
    CaseAuto -- "qualified=False" --> AutoCPU["scipy-cpu (fallback_used=False, selection_reason='auto_selected_cpu:...')"]

    Req --> CaseFB["gpu_with_fallback / allow_cpu_fallback=True"]
    CaseFB -- "qualified=True" --> RunGPU
    CaseFB -- "qualified=False" --> FBCPU["Log WARNING + scipy-cpu (fallback_used=True, fallback_reason='...', selection_reason='explicit_gpu_fallback_to_cpu')"]

    RunGPU --> PostInit["Post-Init Stepping (step / step_sequence / evolve)"]
    PostInit -- "success + Stream.null.synchronize()" --> Executed["device_executed = True"]
    PostInit -- "runtime/numerical error" --> PostFail["Raise immediately (no mid-run fallback)"]
```

---

## Preservation & Execution Boundary

> [!CAUTION]
> **Hard Governance Constraints (Enforced Throughout Execution)**
> 1. **Zero edits to frozen historical outputs & audit evidence**: Do not overwrite or regenerate `benchmarks/results.json`, `benchmarks/output/`, `evidence/`, `validation_artifacts/`, `validation_artifacts_ext/`, `probes/results/`, or `quantum_3d_asset_suite/` renders.
> 2. **Preserve `.venv_p3_audit` boundary**: Never install CUDA headers or `nvidia-*-cu12` runtime packages into `.venv_p3_audit` (it remains the intentionally headerless CPU-only/unqualified boundary environment per `environment_contract.md#L115-L132`).
> 3. **Staged baseline protection**: `git status -s` currently has 24 staged baseline entries (including `defect_register.json`, `evidence/remediation_ledger.json`, `quantum_3d_asset_suite/manifest.json`, `docs/*`, `benchmarks/def002_convergence/*`, plus code edits in `backends.py`, `split_step_2d.py`, `split_step_3d.py`, `test_backends.py`, `test_def002_regression.py`). Do not modify any staged baseline document without reviewing its existing diff first; keep historical/audit ledger documents untouched.
> 4. **Git safety**: No `git commit`, `git push`, `git reset`, `git checkout --`, or destructive clean operations.
> 5. **Full modification provenance**: Record **before and after SHA-256 hashes** and an explicit **change rationale** for every modified file in the post-execution walkthrough.
> 6. **No masked verification failures**: Failed, skipped, or incomplete verification steps remain explicitly reported with exact counts, exit codes, and failure causes — never converted into a pass.

---

## Resolved Design Decisions

1. **Canonical `[gpu]` Extra**: `gpu` targets CUDA 12 (`cupy-cuda12x[ctk]>=14.0.0`, `cuda-pathfinder>=1.3.4`), alongside explicit `gpu-cu12` and `gpu-cu13` (`cupy-cuda13x[ctk]>=14.0.0`, `cuda-pathfinder>=1.3.4`) extras. Python compatibility claims and CI matrices will match verified dependency metadata (observed in `.venv_p3_cu12_runtime`: `numpy 2.4.6`, `scipy 1.17.1`, `matplotlib 3.11.2`, `scikit-image 0.26.0`, `pillow 13.0.0`, and `cuda-pathfinder 1.9.1` declare `Requires-Python: >=3.11`; `cupy-cuda12x 14.2.0` declares `Requires-Python: >=3.10` with classifiers `3.10`–`3.14`).
2. **`cupy_available()` Semantics**: Returns `True` **only** when `qualify_cuda(device_id=0).qualified` is `True` (full independent-stage CUDA execution qualification). Lower-level probes (`cupy_importable()`, `detect_cuda_devices()`, `cuda_device_visible()`, and `qualify_cuda()`) remain independently callable.
3. **WSL2 Verification Boundary**: First inspect the existing WSL2 Ubuntu environment (`Python 3.14.4` and `/home/krist/.local/bin/uv` already observed; `wsl.exe` hit `Wsl/E_ACCESSDENIED` in subsequent sandboxed calls, so inspection runs with explicit user-approved unsandboxed access if needed). Only after inspecting existing WSL tools/venvs will a single ignored native Linux venv path inside the repo (never reusing Windows `.venv_p3_*`) be chosen and verified.

---

## Proposed Changes

### Component 1: Four-State Environment Observation & Independent CUDA Qualification

#### [NEW] `environment.py`
Create a dedicated, side-effect-free observation and qualification module separate from backend selection (`docs/repository_environment_and_artifact_contract.md#L134-L163`):

- **`EnvVarObservation` (frozen dataclass)**:
  - Attributes: `name`, `category`, `state` (`"absent" | "empty" | "invalid" | "valid"`), `raw_value: Optional[str]`, `parsed_value: Any`, `error: Optional[str]`, `usage: str`.
  - Semantics:
    - Key missing from env mapping → `state="absent", raw_value=None, parsed_value=None`.
    - Key present with `""` or whitespace-only string → `state="empty", raw_value=val, parsed_value=None`.
    - Key present and fails parser/validator → `state="invalid", raw_value=val, parsed_value=None, error=...`.
    - Key present and passes parser/validator → `state="valid", raw_value=val, parsed_value=<typed value>`.
  - `to_dict()` emits structured JSON matching the four-state contract.
- **Explicit Environment Variable Registry (`ENVIRONMENT_VAR_SPECS`)**:
  - `device_selection`:
    - `CUDA_VISIBLE_DEVICES`: preserved strictly as a visibility mask/token list (e.g., `"0"`, `"0,1"`, `"GPU-..."`, or masking values `"-1"` / `"NoDevFiles"`). **Never** mapped or rewritten into `DEVICE_ID`.
    - `DEVICE_ID`: logical non-negative integer ordinal (`int >= 0`) resolved independently from `CUDA_VISIBLE_DEVICES`.
  - `runtime_diagnostics`: `CUDA_LAUNCH_BLOCKING`, `NSIGHT_SYSTEMS_PERF_TOOL_DISABLE`, `CUPY_DEBUG_LIBRARY_LOAD`, `CUPY_COMPILE_WITH_PTX`, `CUPY_NVRTC_USE_PCH`.
  - `cpu_threading`: `OMP_NUM_THREADS`, `MKL_NUM_THREADS`, `OPENBLAS_NUM_THREADS` (`int >= 1`; `0`, negative, or non-integer recorded as `"invalid"`).
  - `python_isolation`: `PYTHONNOUSERSITE`, `PYTHONPATH`, `PYTHONUTF8`.
  - `platform_paths`: `CUDA_PATH`, `CUDA_HOME`, `CUDA_ROOT`, `CUPY_CUDA_LIB_PATH`, `CUPY_CACHE_DIR`, `NVCC`, `CONDA_PREFIX`, `USERPROFILE`, `HOME`, `TEMP`, `TMPDIR`.
  - `visualization`: `MPLBACKEND`.
  - `toolchain_hazards`: `INCLUDE`, `LIB`, `VS140COMNTOOLS`, `WSLENV` (observed on Windows to surface MinGW/UCRT64 or stale VS compiler header pollution without mutating `os.environ`).
- **Low-level Probes (distinct from full qualification)**:
  - `cupy_importable() -> bool`: package import only.
  - `detect_cuda_devices() -> List[int]` and `cuda_device_visible() -> bool`: driver device enumeration only.
  - `probe_site_cuda_assets() -> Dict[str, Any]`: cross-OS site-packages header/DLL lookup using `cuda.pathfinder` (`locate_nvidia_header_directory("nvrtc"|"cudart"|"cufft")`, `load_nvidia_dynamic_lib("nvrtc"|"cufft"|"cudart")`) plus `shutil.which` for `nvidia-smi`, `nvcc`, `uv`, `git`, `ffmpeg`, `ncu`, `nsys`.
  - `detect_wsl() -> bool`: context-managed `/proc/version` read with case-insensitive `"microsoft"` check (never unclosed file handles).
- **Independent Multi-Stage `qualify_cuda(device_id: int = 0, verify_execution: bool = True, environ: Optional[Mapping[str, str]] = None) -> CudaQualification`**:
  - Evaluates and preserves **individual** `StageResult(name, status, detail, error, metadata)` entries — never collapsing NVRTC success into cuFFT proof or D2H transfer into solver proof:
    1. `import_cupy`: `import cupy` + version.
    2. `device_visibility`: checks `CUDA_VISIBLE_DEVICES` observation + `getDeviceCount()`, driver/runtime versions.
    3. `device_selection`: checks `0 <= device_id < count` and `cp.cuda.Device(device_id).use()` + compute capability.
    4. `cuda_headers`: checks `cuda.pathfinder.locate_nvidia_header_directory("nvrtc")` and `"cudart"` (plus `CUDA_PATH` / `CUDA_HOME` if site wheels absent).
    5. `cuda_libraries`: checks `cuda.pathfinder.load_nvidia_dynamic_lib("nvrtc")`, `"cufft"`, `"cudart"`.
    6. `nvrtc_compile`: compiles and runs a minimal elementwise kernel (`cp.exp`) on `device_id`.
    7. `cufft_exec`: executes `cupyx.scipy.fft.fftn` + `ifftn` round-trip on `device_id`.
    8. `host_transfer`: transfers result via `cp.asnumpy`, calls `cp.cuda.Stream.null.synchronize()`, verifies finite numeric accuracy.
  - **Cache Key & Invalidation**:
    - Keyed strictly by `(device_id, verify_execution, CUDA_VISIBLE_DEVICES_raw, CUDA_PATH_raw, CUDA_HOME_raw, CUDA_ROOT_raw, CUPY_CUDA_LIB_PATH_raw, sys.executable)` (with `environ` argument bypassing global cache if non-`None`).
    - Exposes `clear_cuda_qualification_cache()` for tests and environment transitions.

---

### Component 2: Backend Selection, Execution Modes & `device_executed` Provenance

#### [MODIFY] `backends.py`
- **`ArrayBackend`**:
  - Add provenance fields: `requested_backend: str = ""`, `selection_reason: str = ""`, `fallback_used: bool = False`, `fallback_reason: Optional[str] = None`, `cuda_qualified: bool = False`.
- **`BackendProfile`**:
  - Replace `subprocess.run(["date", "-u", ...])` and hardcoded `"unknown"` in `detect_backends()` with `datetime.now(timezone.utc).isoformat()`.
  - Populate `environment` with structured four-state `observe_env_vars()` dictionaries instead of fabricated `"1"` / `"0"` / `""` strings.
  - Remove speculative `android-cpu` / hardcoded `wsl-cpu` entries per contract Section 4.3; report actual qualified CUDA profiles (Windows or WSL2) + local CPU profile.
- **`cupy_available(device_id: int = 0) -> bool`**:
  - Returns `qualify_cuda(device_id=device_id, verify_execution=True).qualified`.
- **`cupy_backend(device_id: int = 0) -> ArrayBackend`**:
  - Calls `qualify_cuda(device_id=device_id, verify_execution=True)`; raises `RuntimeError` naming `stage_failed` and `reason` if unqualified; sets `device_id=device_id` and `cuda_qualified=True` on returned `ArrayBackend`.
- **`get_backend(backend: Any = "numpy", workers: int = -1, device_id: int = 0, allow_cpu_fallback: bool = False, environment: Optional[Dict[str, Any]] = None) -> ArrayBackend`**:
  - Initialization-time backend selection matrix:
    - `"numpy"` / `"cpu"`: returns `numpy_backend(workers)` with `requested_backend=backend, selection_reason="explicit_cpu", fallback_used=False`.
    - `"cupy"` / `"cuda-<n>"`:
      - Calls `qualify_cuda(device_id=target_id)`.
      - If qualified: returns `cupy_backend(target_id)` with `requested_backend=backend, selection_reason="explicit_gpu_qualified", fallback_used=False`.
      - If unqualified and `allow_cpu_fallback=False` (default): raises `RuntimeError` (no fallback).
      - If unqualified and `allow_cpu_fallback=True`: logs `WARNING` and returns `numpy_backend(workers)` with `requested_backend=backend, selection_reason="explicit_gpu_fallback_to_cpu", fallback_used=True, fallback_reason=f"{qual.stage_failed}:{qual.reason}"`.
    - `"auto"`:
      - Calls `qualify_cuda(device_id=device_id)`.
      - If qualified: returns `cupy_backend(device_id)` with `requested_backend="auto", selection_reason="auto_selected_qualified_cuda", fallback_used=False`.
      - If unqualified: returns `numpy_backend(workers)` with `requested_backend="auto", selection_reason=f"auto_selected_cpu:{qual.stage_failed}:{qual.reason}", fallback_used=False, fallback_reason=None`.
    - `"android"` / `"wsl"` / `"mobile"`: raise `ValueError` / unsupported-platform error per contract Section 4.3 instead of silently masking as CPU.
- **`from_env()`**:
  - Consume `observe_env_vars()`:
    - Leave `workers = -1` unless `OMP_NUM_THREADS.state == "valid"`.
    - Resolve `device_id = 0` unless `DEVICE_ID.state == "valid"` (and raise `ValueError` on invalid `DEVICE_ID`, never infer `device_id` from `CUDA_VISIBLE_DEVICES`!).
    - Respect `CUDA_VISIBLE_DEVICES` only as CUDA's visibility mask (checked inside `qualify_cuda`).

#### [MODIFY] `split_step_3d_gpu.py`
- Add `execution_mode: Literal["gpu_required", "cpu", "gpu_with_fallback"] = "gpu_required"` and `allow_cpu_fallback: bool = False` (if `allow_cpu_fallback=True` and `execution_mode == "gpu_required"`, resolve to `"gpu_with_fallback"`).
- **Initialization-only fallback boundary**:
  - `"cpu"`: skip CUDA init, set `self._gpu = False`, record `requested_backend="cpu"`, `selection_reason="explicit_cpu"`, `fallback_used=False`, `cuda_qualified=False`.
  - `"gpu_required"`: call `qualify_cuda(device_id=device_id, verify_execution=True)` and initialize `V_static`, `T_k`, `_update_operators(0.0)` on device; any failure raises `RuntimeError` immediately (no `self._gpu = False` fallback).
  - `"gpu_with_fallback"`: attempt `qualify_cuda(device_id=device_id)` + device init; on failure, emit `logger.warning(...)`, initialize CPU operators, and record `requested_backend="cupy"`, `selection_reason="explicit_gpu_fallback_to_cpu"`, `fallback_used=True`, `fallback_reason=...`, `cuda_qualified=False`.
- **No post-init fallback**: Remove all try/except fallback in `step()`, `step_sequence()`, `_step_gpu_internal()`, and delete the dead duplicate `if self._gpu:` block at `split_step_3d_gpu.py:142-157`.
- **`device_executed` invariant**: Initialize `self._device_executed = False` in `__init__`. Set `self._device_executed = True` **only after** `step()` or `step_sequence()` finishes GPU execution, invokes `cp.cuda.Stream.null.synchronize()`, and transfers the host result without error.
- Expose `backend`, `backend_name`, `array_backend`, and `execution_metadata` properties.

#### [MODIFY] `split_operator.py` & `runner.py`
- **`SplitOperatorSolver`**:
  - Accept `allow_cpu_fallback: bool = False`, pass to `get_backend(...)`.
  - Track `self._device_executed = False`; set `self._device_executed = True` **only after** `_advance` completes on `"cupy"` and calls `self._xp.cuda.Stream.null.synchronize()` (in `step()` / `evolve()`, post-download). Never catch/fallback inside `_advance()`, `step()`, or `evolve()`.
  - Expose `execution_metadata` dict containing `requested_backend`, `actual_backend`, `selection_reason`, `device_id`, `cuda_qualified`, `device_executed`, `fallback_used`, `fallback_reason`.
- **`SimulationRunner`**:
  - Pass `allow_cpu_fallback = bool(cfg.get("allow_cpu_fallback", False))` to `SplitStep3DGPU` and `SplitOperatorSolver`.
  - Record `execution_metadata` (solver `execution_metadata` + `observe_env_vars()`) in `results[name]["execution_metadata"]`.

---

### Component 3: Build Definitions, Python Compatibility Matrix, CI & Cross-OS Alignment

#### [MODIFY] `pyproject.toml` & `requirements.txt` & `requires.txt`
- Reconcile `requires-python` and extras against verified dependency metadata (never asserting Python 3.14 or 3.10 compatibility for packages whose metadata/wheels haven't been verified):
  - Observed wheel metadata in `.venv_p3_cu12_runtime`: `numpy==2.4.6`, `scipy==1.17.1`, `matplotlib==3.11.2`, `scikit-image==0.26.0`, `pillow==13.0.0`, and `cuda-pathfinder==1.9.1` require `>=3.11`; `cupy-cuda12x==14.2.0` declares `>=3.10` (classifiers `3.10`–`3.14`).
  - Set `requires-python = ">=3.10"` only if `pip install --dry-run` / CI validates resolution on 3.10–3.14 (and add conditional marker or floor for `cuda-pathfinder`, e.g., `cuda-pathfinder>=1.3.4; python_version>="3.11"` or verified floor); keep `classifiers` aligned strictly with CI-tested versions.
  - Optional extras:
    - `gpu = ["cupy-cuda12x[ctk]>=14.0.0", "cuda-pathfinder>=1.3.4"]` (canonical CUDA 12)
    - `gpu-cu12 = ["cupy-cuda12x[ctk]>=14.0.0", "cuda-pathfinder>=1.3.4"]`
    - `gpu-cu13 = ["cupy-cuda13x[ctk]>=14.0.0", "cuda-pathfinder>=1.3.4"]`
    - Align `viz3d` / `full` (`scikit-image>=0.20`, `plotly>=5.10`, `Pillow>=9.0`, `imageio>=2.20`, `imageio-ffmpeg>=0.4`, `h5py>=3.7`) with `requirements.txt`.
  - Register custom pytest marker in `[tool.pytest.ini_options]`: `markers = ["gpu_hardware: requires qualified CUDA device and runtime (skipped if unqualified)"]`.
  - Add `[tool.quantumlab.environment]` schema declaring every recognized env variable, category, and absent-preserves-native-default policy.
  - Refresh `quantumlab.egg-info/` via `pip install -e . --no-deps --no-build-isolation` in `.venv_p3_cu12_runtime` after `pyproject.toml` updates.

#### [MODIFY] `tests.yml` & `.gitignore`
- In `.github/workflows/tests.yml`:
  - Run cross-OS CPU/software matrix on `os: [ubuntu-latest, windows-latest]` and `python-version: ["3.10", "3.11", "3.12", "3.13", "3.14"]` (allowing explicit validation of dependency resolution & test pass/fail per Python version; keep `MPLBACKEND: Agg` for headless CI).
  - Add an explicit dependency-resolution verification step (`pip check` + validating `pyproject.toml` extras on each Python version) and run `python -I -m pytest -m "not gpu_hardware"` so ordinary OS/Python CI stays strictly separated from GPU hardware qualification.
- Update `.gitignore` cleanly (preserving the existing unstaged pattern style, adding only the chosen native Linux venv directory name after WSL2 inspection).

#### [MODIFY] Active Contracts, Inventories & Cross-OS Scripts (preserving historical artifacts)
- Review diffs first; leave all frozen `evidence/`, `defect_register.json`, `docs/def002_*`, `docs/execution_reality_audit_2026-11-30.json`, and `quantum_3d_asset_suite/` renders untouched.
- Update `quantumlab_environment_contract.json`, `docs/environment_matrix_2026-11-30.json` (after reviewing its staged addition), and `environment_dependency_inventory.json` to reflect verified `cuda.pathfinder` headers, `cupy-cuda12x==14.2.0` + CUDA 12.9 runtime wheels vs host CUDA 13.5 SDK, four-state env-var records, and WSL2 Ubuntu verification results.
- Update active repository scripts to single-repo root resolution (`Path(__file__).resolve().parents[N]`) and cross-OS interpreter resolution (`Scripts/python.exe` vs `bin/python`), removing hardcoded `quantum-simulation-main` / Git-Bash paths:
  - `scripts/verify_environment_contract.py` (fix `all_ok` overwrite bug, populate metadata, run CPU checks too),
  - `scripts/g04_gpu_execution_verification.py`,
  - `scripts/run_lineage_instrumentation.py` (fix inverted `ENVIRONMENT_UNQUALIFIED` branch, use 4-state `observe_env_vars()`),
  - `usage_parser/checks.py` (fix `test_gpu_capability_separation()` line 109 to parse `OK=True` and call `solver.step(wf)`, rather than testing `r.returncode == 0`),
  - `usage_parser/reconciliation.py`, `usage_parser/qualification.py`, `run_verify_dipole.py`, and `run_priority2_controlled.sh`.

---

### Component 4: Test Collection, Hardware Qualification & Isolated Unit Tests

#### [NEW] `tests/conftest.py`
- Define session-scoped `cuda_qualification` fixture calling `qualify_cuda(device_id=0, verify_execution=True)` **once per pytest session** (never at import/collection time inside `@pytest.mark.skipif(...)`).
- Define `require_cuda(cuda_qualification)` helper fixture that calls `pytest.skip(f"GPU hardware unqualified ({cuda_qualification.stage_failed}): {cuda_qualification.reason}")` when `not cuda_qualification.qualified`.

#### [MODIFY] `test_backends.py` (and [DELETE] `test_backends.py.bak`)
- **Isolated Software / Contract / Mock Tests (no hardware qualification claims)**:
  - Restore `DeviceArray` and `_strict_backend()` isolation tests (`TypeError` on host/device array mixing).
  - Test `observe_env_vars()` across all four states (`absent`, `empty`, `invalid`, `valid`) and `from_env()` verifying `OMP_NUM_THREADS` absence preserves `workers=-1`, invalid values raise or record `"invalid"`, and `CUDA_VISIBLE_DEVICES` does **not** alter `DEVICE_ID`.
  - Test `qualify_cuda()` cache keying (`clear_cuda_qualification_cache()`, key invalidation when `CUDA_VISIBLE_DEVICES` or `CUDA_PATH` changes).
  - Test mocked qualification failure paths:
    - `get_backend("cupy")` raises when NVRTC or cuFFT fails (`fallback_used` never reached),
    - `get_backend("cupy", allow_cpu_fallback=True)` sets `fallback_used=True` and `selection_reason="explicit_gpu_fallback_to_cpu"`,
    - `get_backend("auto")` sets `fallback_used=False` and `selection_reason="auto_selected_cpu:..."` when CUDA is unqualified,
    - Post-init device/numerical errors during `step()` / `evolve()` never fall back mid-simulation.
- **Hardware Qualification Tests (`@pytest.mark.gpu_hardware`, consuming `require_cuda` fixture)**:
  - Fix missing `import cupy` and broken `SplitOperatorSolver(..., dtau=...)` call (use `ground_state(...)`).
  - Assert `solver.execution_metadata["cuda_qualified"] is True`, `solver.execution_metadata["device_executed"] is False` before stepping, `True` after stepping/synchronizing, `fallback_used is False`, and numerical agreement (`atol=1e-11`) against CPU rather than `hasattr(..., 'data')`.
- Update `docs/guide/gpu.md` to match this architecture.

#### [MODIFY] `test_def002_regression.py`
- Update `test_cpu_gpu_consistency(cuda_qualification)`:
  - Skip explicitly via `pytest.skip(...)` if `not cuda_qualification.qualified`.
  - Construct `SplitStep3DGPU(grid, potential, dt=0.01, device_id=0, execution_mode="gpu_required")`.
  - Verify `gpu_solver.execution_metadata["device_executed"] is False` pre-step, execute `.step(wf0)` (plus multi-step `DipoleDrive` check), and assert `gpu_solver.backend == "cupy"`, `gpu_solver.backend_name == "cupy"`, `gpu_solver.execution_metadata["cuda_qualified"] is True`, `gpu_solver.execution_metadata["device_executed"] is True`, `gpu_solver.execution_metadata["fallback_used"] is False`, and `max |diff| < 1e-8` vs CPU.

#### [MODIFY] `test_3d_gpu_solver.py`, `test_runner.py`, `test_benchmark_failure_handling.py`, and `test_usage_acceptance.py`
- `tests/test_3d_gpu_solver.py`: migrate from collection-time `@pytest.mark.skipif(not CUPY_AVAILABLE, ...)` to `@pytest.mark.gpu_hardware` + `require_cuda` fixture; add explicit tests for `gpu_required` failure on `device_id=999`, `execution_mode="cpu"` (`fallback_used=False`), `allow_cpu_fallback=True` (`fallback_used=True`), and post-init error non-fallback.
- `tests/test_runner.py`: require `require_cuda` for `sim_3d_gpu`, verify `execution_metadata`, and test `gpu: true` failure vs `allow_cpu_fallback: true` metadata using mocked qualification.
- `tests/test_benchmark_failure_handling.py`: update `forcing_fallback` to pass `allow_cpu_fallback=True` explicitly.
- `tests/test_usage_acceptance.py`: import `usage_parser.checks` as a module alias (preventing double collection) and assert `(passed, detail, _)` booleans instead of returning tuples.

---

## Verification Plan (Executed Only After Explicit Implementation Authorization)

1. **Pre-Edit Baseline Hash Capture**: Compute SHA-256 hashes of every file before editing so the post-execution walkthrough documents exact before/after hashes and rationales.
2. **Primary Windows Runtime Verification (`.venv_p3_cu12_runtime`, isolated env)**:
   - Refresh egg-info without altering pinned runtime packages (`pip install -e . --no-deps --no-build-isolation`) and run `pip check`.
   - Run full `pytest tests/ -v` and verify `gpu_hardware` tests pass with `device_executed=True, fallback_used=False`, `test_usage_acceptance.py` passes with zero `PytestReturnNotNoneWarning`, and all 8 `CudaQualification` stages are individually reported.
3. **Headerless Audit Boundary Verification (`.venv_p3_audit`, unmodified packages)**:
   - Confirm `.venv_p3_audit` remains CUDA-headerless (`pip list` unchanged).
   - Run `pytest tests/test_backends.py tests/test_def002_regression.py tests/test_3d_gpu_solver.py tests/test_runner.py -v` and verify real GPU hardware tests report `SKIPPED` with `cuda_headers` unqualified reason while isolated software/contract/failure-path tests pass.
4. **WSL2 Ubuntu Inspection & Native Linux Verification**:
   - Inspect existing WSL2 Ubuntu Python/venvs and `/usr/lib/wsl/lib` first (requesting unsandboxed execution if `Wsl/E_ACCESSDENIED` persists in sandbox).
   - Run pytest / `qualify_cuda()` in one chosen, `.gitignore`-excluded native Linux venv inside the repo (never touching Windows `.venv_p3_*`).
5. **Frozen Artifact & Git Boundary Audit**:
   - Verify `git status --porcelain` confirms no modifications to `benchmarks/results.json`, `evidence/remediation_ledger.json`, `defect_register.json`, `benchmarks/output/`, `validation_artifacts/`, or `quantum_3d_asset_suite/` renders, and zero commits/pushes were performed.