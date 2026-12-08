# Priority 3 — Pre-Install Dependency Compatibility & Provenance Closure Report

**Workspace:** `https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20`  
**Branch / HEAD:** `remediation/2026-11-20` @ `44f30e30654c064b75f760833741ab55b392ff20`  
**Timestamp:** `2026-11-25T20:58-06:00` (`2026-11-26T02:58Z`)  
**Execution Mode:** Read-only planning, provenance/addendum closures, and pre-install dependency resolution (full isolated `.venv` creation deferred by user selection due to Drive `C:` free-space exhaustion)

---

## 1. Executive Summary & Disk-Space Constraint

At session start, Drive `C:` reported `550,662,144` bytes (~525 MiB) free and steadily declined to `265.89 MiB` and then `0` bytes free due to ongoing external writes in `%TEMP%` (`*_voice_instructions_unitless.zip.*`). Resolving `pyproject.toml` extras `[gpu,dev]` for Python 3.11 (`win_amd64`) requires:
- **161.91 MiB** compressed wheels
- **343.99 MiB** unpacked `site-packages`
- **505.90 MiB** estimated concurrent `pip install` peak (excluding venv base and build isolation; `cupy-cuda12x[ctk]` requires additional CUDA 12.x toolkit wheels)

Because physical free space on `C:` was insufficient for an unblocked venv install, the user selected: *"Complete the provenance/addendum closures and pre-install dependency resolution only without creating the full venv yet."* All production source files, committed tests, historical benchmark artifacts (`G9-I` through `G9-O`), and existing Python environments (`P1` and `P2`) remain **untouched**.

---

## 2. Closure of Prior Audit Qualifications

### 2.1 Manifest Integrity Addendum (Section 1)
- **Artifact:** `benchmarks/manifest_integrity_v8_addendum_2026-11-25.json` (`9,213` B, SHA-256 `6be13661bca103bfc08254c87aadbebee622d9992f3301186d9c49007cb04482`)
- **Preserved Census:** `benchmarks/manifest_integrity_audit_2026-11-26.json` (`7bf70dc0082160a6dd9cd27859a85ead8a2c00cc9c47aea26efe157e676be71a`) unmodified.
- **Disjointness Proof:** Verified across all 72 entries of `cpd_certification_manifest.json` (`10,381` B, SHA-256 `fdd2beaf274790dc6bb72ede69145027d5c73c20c5e179839734c52400f57ec5`): `34` matched, `32` declared absent, `6` modified post-v1; pairwise intersections are empty (`matched ∩ modified = ∅`, `matched ∩ absent = ∅`, `absent ∩ modified = ∅`) and union cardinality is `72`.
- **v8 Manifest Comparison:** `cpd_certification_manifest_v8.json` (SHA-256 `3ac5b4121e3d1c20d36ee8648302c2c0790a96ba65298326365b9b8f9c15b4ae`, 406 entries, `52,833,922` B). Comparing the 6 modified-since-v1 entries against v8:
  - **5 exact byte matches to v8:** `cpd_final_audit.md` (`13950054...`), `cpd_producer_authenticity_audit.md` (`95f4fb6b...`), `cpd_independent_physics_validation.md` (`e8f0f9b3...`), `cpd_detached_inventory.md` (`86e31bbf...`), and `nvidia_validation/domain27_zero_floor/generate_validation_artifacts.py` (`220eaac1...`, stored in v8 with Windows backslashes).
  - **1 post-v8 divergence:** `CUSTOM-INSTRUCTIONS.md` on disk (`24,702` B, SHA-256 `07448a7c45af8e81cbf95ed8cf6ade49645530e1416d74b521d4bf85c5224c89`) differs from both v1 and v8 (both retain `22,091` B, SHA-256 `e4c3013adca37ebfdac520292e78f1a28191d1f391f72595a32268571fcd7fc5`).

### 2.2 Reconciliation Report Provenance Closure (Sections 2 & 3)
- **Corrected Report:** `benchmarks/reconciliation_audit_report_2026-11-26.md` (`15,956` B, final SHA-256 `3020905f00e137b0cf0c6c0c7de1dd5e7e527b58563325fb8c686fe30d74f287`).
- **Provenance Sidecar:** `benchmarks/reconciliation_audit_report_2026-11-26.provenance.json` (`2,455` B, SHA-256 `e14582f29b91874a0556a8f2044f5f692164fa72bdd3784f7a8c973dfca083d7`).
- **Closed Hash Chain:** `fd11f8e6...` (earlier reported) $\rightarrow$ `acf6db81...` (later reported) $\rightarrow$ `7fd4106c768649a94ac649b35a4c5119c2150e7ea68466afacc07b7d63ba73e2` (`13,130` B, partial fix found on disk where line 7 was updated to `fdd2beaf...` but §7 line 143 still held `214721bf...`) $\rightarrow$ `3020905f00e137b0cf0c6c0c7de1dd5e7e527b58563325fb8c686fe30d74f287` (`15,956` B, residual §7 line 143 corrected to `fdd2beaf...`, `cpd_defect_register.json` disambiguated as `214721bf...`, §1/§4 wording tightened on `git diff tests/` vs `HEAD` `44f30e3` and CUDA driver compatibility vs wheel policy, and §9 revision record appended).

---

## 3. Declared Dependency Metadata Audit

All five inspected metadata/GPU source files (`pyproject.toml`, `requirements.txt`, `setup.py`, `quantumlab/solvers/backends.py`, `quantumlab/solvers/split_step_3d_gpu.py`) are byte-identical between this audit repo and the production checkout (`C:\Users\krist\Desktop\quantum-simulation-main\quantum-simulation-main`).

| Metadata Source | Core / Runtime Pins | GPU / Test Extras | Discrepancies Observed |
| :--- | :--- | :--- | :--- |
| `pyproject.toml` | `numpy>=1.24.0`, `scipy>=1.10.0`, `matplotlib>=3.7.0`, `pyyaml>=6.0` (`requires-python >=3.9`) | `gpu`: `cupy-cuda12x>=12.0.0`<br>`dev`: `pytest>=7.0.0`, `pytest-cov>=4.0.0`<br>`viz3d`/`full`: `scikit-image>=0.20`, `plotly>=5.10` | Pins `cupy-cuda12x` **without `[ctk]`**; relies on host CUDA 12.x toolkit for headers/NVRTC/cuFFT/cudart. |
| `requirements.txt` | `numpy>=1.22`, `scipy>=1.8`, `matplotlib>=3.5`, `pyyaml>=6.0`, `h5py>=3.7`, `plotly>=5.10`, `numba>=0.56`, `Pillow>=9.0`, `imageio>=2.20`, `imageio-ffmpeg>=0.4`, `scikit-image>=0.20` | **None** (`cupy*`, `pytest`, `pytest-cov` omitted) | Lower bounds (`1.22`, `1.8`, `3.5`) drift below `pyproject.toml`; cannot reproduce GPU or test dependencies. |
| `README.md` | Lists `numpy>=1.22`, `scipy>=1.8`, `matplotlib>=3.5` | Documents `pip install -e ".[gpu]"` | Text floors lag behind `pyproject.toml` (`1.24.0`, `1.10.0`, `3.7.0`). |
| `.github/workflows/tests.yml` | Runs `pip install -e ".[dev,viz3d]"` on `ubuntu-latest` (Python 3.10–3.14) | CPU-only CI; real CuPy tests skipped without GPU | Does not test `[gpu]` wheel installation or CUDA runtime resolution. |

AST import scan of `quantumlab/` confirms third-party imports: `cupy`, `cupyx`, `matplotlib`, `mpl_toolkits`, `numpy`, `plotly`, `scipy`, `skimage`, `yaml` (plus `cuda` in `benchmarks/reconciliation_env_probe.py`).

---

## 4. Pre-Install Dependency Resolution & Wheel Analysis

Pre-install resolutions captured against `https://pypi.org/simple` for Python `3.11.9` (`cp311-win_amd64`):
1. **`pyproject.toml` (`--extra gpu --extra dev`):** `benchmarks/priority3/resolved_pyproject_gpu_dev.txt` — **22 packages** (`cupy-cuda12x==14.2.0`, `cuda-pathfinder==1.9.1`, `numpy==2.4.6`, `scipy==1.17.1`, `matplotlib==3.11.2`, `pyyaml==6.0.4`, `pytest==9.2.0`, `pytest-cov==7.1.0`, plus 14 transitive packages). Total compressed `161.91 MiB`, uncompressed `343.99 MiB`.
2. **`pyproject.toml` (`--extra full --extra gpu --extra dev`):** `benchmarks/priority3/resolved_pyproject_full_gpu_dev.txt` — **29 packages** (adds `scikit-image==0.26.0`, `plotly==7.2.0`, `imageio==2.38.2`, `lazy-loader==0.6`, `narwhals==2.29.0`, `networkx==3.6.1`, `tifffile==2026.3.3`).
3. **`requirements.txt`:** `benchmarks/priority3/resolved_requirements_txt.txt` — **24 packages** (adds `h5py==3.16.0`, `numba==0.68.1`, `llvmlite==0.50.0`, `imageio-ffmpeg==0.8.1`; excludes `cupy*` and `pytest*`).

### `cupy-cuda12x` vs `cupy-cuda13x` & Driver Compatibility Separation
PyPI JSON and ZIP central-directory inspection (`cp311-win_amd64`) establish:
- `cupy_cuda12x-14.2.0-cp311-cp311-win_amd64.whl` (`94.30 MiB` compressed / `146.61 MiB` uncompressed) and `cupy_cuda13x-14.2.0-cp311-cp311-win_amd64.whl` (`36.08 MB` / `63.00 MB`) **contain zero CUDA runtime/NVRTC/cuFFT DLLs** (only `.pyd` bindings such as `cufft.cp311-win_amd64.pyd` and `nvrtc.cp311-win_amd64.pyd`).
- Mandatory `requires_dist` for both wheels is only `numpy<2.6,>=2.0` and `cuda-pathfinder==1.*,>=1.3.4`. The CUDA libraries (`cuda-toolkit[cublas,cudart,cufft,curand,cusolver,cusparse,nvrtc]==12.*` or `==13.*`) are gated behind `extra == "ctk"`.
- **Host state:** `nvidia-smi` reports NVIDIA RTX A1000 6GB Laptop GPU, Driver `597.06` (`CUDA Version: 13.2`), with `nvcuda.dll` and `nvml.dll` in `C:\Windows\System32`. **No host CUDA Toolkit exists** (`C:\Program Files\NVIDIA GPU Computing Toolkit` absent, `CUDA_PATH=None`, `CUDA_HOME=None`, zero `cudart*`/`nvrtc*`/`cufft*` DLLs in `System32`).
- **Key distinction:** Driver `597.06` (max CUDA `13.2`) does not inherently prevent CUDA `12.x` user-space libraries from running via NVIDIA backward compatibility. Rather, `pyproject.toml`'s bare `cupy-cuda12x>=12.0.0` declaration lacks `[ctk]` and therefore cannot supply `cudart`/`nvrtc`/`cufft` DLLs or headers on a driver-only Windows host. Empirical verification of `cupy-cuda12x` and `cupy-cuda12x[ctk]` in an isolated venv remains **NOT VERIFIED** due to the Drive `C:` space block.

---

## 5. Preserved Environments & Isolation Findings

Full pre-install baseline captured in `benchmarks/priority3/pre_install_env_baseline_2026-11-25.json` (`50,714` B, SHA-256 `745abb2479a299e38b5e9035d6594f6e10a3ee554a6388742b08736fa8190eac`):
- **Remediated Epoch (`P2` — `WindowsApps\PythonSoftwareFoundation.Python.3.11_qbz5n2kfra8p0\python.exe`):** `187` packages, verified **100% unchanged** (`p2_unchanged: True`) vs `benchmarks/reconciliation_env_inventory_2026-11-26.json` (`bcca9025...`). Has `cupy-cuda13x 14.2.0` + `cuda-toolkit 13.5.0` + `nvidia-cuda-runtime 13.5.37` + `nvidia-cuda-nvrtc 13.5.37` + `nvidia-cufft 12.5.0.14` and editable `quantumlab 1.3.0` pointing to production `C:\Users\krist\Desktop\quantum-simulation-main\quantum-simulation-main`.
- **Historical Local Interpreter (`P1` — `Local\Programs\Python\Python311\python.exe`):** `296` packages in `pip list` (`quantumlab 1.0.0` editable at production, `cupy-cuda13x 14.2.0`, `cuda-toolkit 13.5.0`). Under `python -P`, `importlib.metadata` also picks up `quantumlab 1.3.0` from shared Windows user site-packages (`LocalCache\local-packages\Python311\site-packages`).
- **Path-Shadowing Hazard Verified:** Executing `import quantumlab` when `sys.path[0]` is `.../benchmarks` (the default when running `python benchmarks/perf_comparison.py`) resolves `quantumlab.__file__` to **`C:\Users\krist\Desktop\quantum-simulation-main\quantum-simulation-main\quantumlab\__init__.py`**, silently bypassing the audit repository's `quantumlab/` tree unless `PYTHONPATH` or an audit-bound venv is used.

---

## 6. Separate Metadata Remediation Proposal (Not Applied)

Do **not** alter `pyproject.toml` or `requirements.txt` until Priority 3 live venv verification completes. Proposed future changes after empirical testing:
1. **Explicit CUDA Toolkit Extra:** In `pyproject.toml`, avoid bare `cupy-cuda12x>=12.0.0` for driver-only hosts; split or parameterize explicit toolkit-backed GPU extras (e.g., `gpu-cu12 = ["cupy-cuda12x[ctk]>=12.0.0"]` and `gpu-cu13 = ["cupy-cuda13x[ctk]>=14.0.0"]`, or pin the minimal runtime trio `nvidia-cuda-runtime`, `nvidia-cuda-nvrtc`, `nvidia-cufft` if disk footprint must stay minimal).
2. **Align `requirements.txt` & `README.md`:** Synchronize floor constraints (`numpy>=1.24.0`, `scipy>=1.10.0`, `matplotlib>=3.7.0`) and clarify that `requirements.txt` covers CPU/visualization only (not GPU/pytest).
3. **Isolation Guardrail:** Always install the target workspace checkout via an isolated venv (`python -m venv`, `--no-user` / `PYTHONNOUSERSITE=1`) and `pip install --no-deps -e .` verified with `direct_url.json` pointing to the intended workspace rather than shared user site-packages.

---

## 7. Priority 2 Readiness Protocol (Pending Free Disk Space)

Once `>= 2 GiB` free space is available on Drive `C:`:
1. Create clean venv `.venv_p3_audit` (`python -m venv .venv_p3_audit`), confirm `PYTHONNOUSERSITE=1`, capture empty `pip list`, and run `pip install --no-cache-dir --no-user -e ".[gpu,dev]"` with full transcript capture.
2. Verify `direct_url.json` and `quantumlab.__file__` point exclusively to `https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20`.
3. Execute independent capability probes (no CPU fallback): GPU device count/properties, `cudart` DLL load, NVRTC kernel compilation, `cupyx.scipy.fft` cuFFT, `SplitStep3DGPU` (`backend == "cupy"`), `SplitOperatorSolver(backend="cupy")`, and `pytest tests/`.
4. If bare `cupy-cuda12x` fails with missing CUDA headers/DLLs as structurally predicted, preserve that failed venv as empirical evidence and test `cupy-cuda12x[ctk]` in a second clean venv to test Driver `597.06` CUDA 12 backward compatibility.
5. Run Priority 2 profiling in the controlled environment (separating H2D transfer, `cp.cuda.Event`-timed pure GPU kernel execution, and D2H transfer with correlated `nvidia-smi` clock/power/temp telemetry) while retaining `P2` as an untouched comparison epoch.

---

## 8. Claim-to-Evidence Matrix

| Claim / Requirement | Disposition | Observed Evidence Basis |
| :--- | :---: | :--- |
| Manifest 34/32/6 disjointness & v8 hash comparison | **PASS** | `manifest_integrity_v8_addendum_2026-11-25.json` (`6be13661...`): disjoint union = 72; v8 SHA-256 `3ac5b412...`; 5/6 match v8, `CUSTOM-INSTRUCTIONS.md` diverges post-v8. |
| Reconciliation report provenance & hash-chain closure | **PASS** | `reconciliation_audit_report_2026-11-26.md` (`3020905f...`, 15,956 B) + `.provenance.json` (`e14582f2...`, 2,455 B); §7 line 143 fixed, full hash chain recorded. |
| Pre-existing remediation epoch `P2` preserved unmodified | **PASS** | `pre_install_env_baseline_2026-11-25.json` (`745abb24...`): `p2_unchanged: True` against `bcca9025...`. |
| Pre-install dependency resolution captured with hashes | **PASS** | `resolved_pyproject_gpu_dev.txt` (22 pkgs), `resolved_pyproject_full_gpu_dev.txt` (29 pkgs), `resolved_requirements_txt.txt` (24 pkgs) via `https://pypi.org/simple`. |
| Declared metadata structural gap (`cupy-cuda12x` lacks `[ctk]`) | **PASS** | PyPI wheel metadata + ZIP CD inspection: zero `.dll` files in `cupy_cuda12x` / `cupy_cuda13x` wheels; `cuda-toolkit` gated under `[ctk]`; host has no CUDA Toolkit. |
| Shared editable install & `benchmarks/` shadowing hazard | **PASS** | `python -P` + simulated `sys.path[0]=.../benchmarks` both resolve `quantumlab` to `quantum-simulation-main\quantum-simulation-main`. |
| Isolated venv creation & post-install package inventory | **NOT VERIFIED** | Deferred per user selection; Drive `C:` free space reached `0` bytes vs `505.90 MiB` peak needed for `[gpu,dev]`. |
| Empirical `cupy-cuda12x` runtime/NVRTC/cuFFT/kernel probes on Driver 597.06 | **NOT VERIFIED** | Deferred pending isolated venv creation after freeing Drive `C:` space. |
| Isolated `pytest tests/` pass & Priority 2 GPU profiling | **NOT ESTABLISHED** | Cannot execute in controlled Priority 3 venv until space is freed and venv is built. |

---

## 9. Audit Artifact Inventory & SHA-256 Ledger

| Artifact | Bytes | SHA-256 |
| :--- | :---: | :--- |
| `benchmarks/manifest_integrity_v8_addendum_2026-11-25.json` | 9,213 | `6be13661bca103bfc08254c87aadbebee622d9992f3301186d9c49007cb04482` |
| `benchmarks/reconciliation_audit_report_2026-11-26.md` | 15,956 | `3020905f00e137b0cf0c6c0c7de1dd5e7e527b58563325fb8c686fe30d74f287` |
| `benchmarks/reconciliation_audit_report_2026-11-26.provenance.json` | 2,455 | `e14582f29b91874a0556a8f2044f5f692164fa72bdd3784f7a8c973dfca083d7` |
| `benchmarks/priority3/pre_install_env_baseline_2026-11-25.json` | 50,714 | `745abb2479a299e38b5e9035d6594f6e10a3ee554a6388742b08736fa8190eac` |
| `benchmarks/priority3/resolved_pyproject_gpu_dev.txt` | 68,735 | `bc10f3546834b9857b8aa09730ae7bb0b8753fdaa3ce8668c66c8d3bba34c0a1` |
| `benchmarks/priority3/resolved_pyproject_full_gpu_dev.txt` | 74,672 | `1b19641cf7c1316d7702471324b25ac684308ce6a3220858ab190785ff24bba0` |
| `benchmarks/priority3/resolved_requirements_txt.txt` | 71,988 | `9e833fab48f7abf25132108b6aa391c96f61ed9b9f1dbbafd8601d32c2e60c74` |
| `benchmarks/priority3/resolver_transcript.log` | 43,772 | `c008696472974fd71ccd69c9b4c1dc40a1508888b20ea98930526e1207b134d3` |
| `benchmarks/priority3/priority3_dependency_compatibility_report_2026-11-25.md` | *external* | Recorded post-write in `benchmarks/priority3/artifact_hashes_2026-11-25.json` |

