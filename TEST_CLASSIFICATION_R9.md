# R9 — Test Classification Report

**Repository:** `quantum-simulation-cpd-audit-2026-11-20`
**Date:** 2026-11-25
**Purpose:** Defensible scientific test inventory for sovereign test→production governance.
**Status:** READ-ONLY analysis artifact. No production modification, no promotion, no commit performed.

---

## 1. Master Classification Matrix

| # | File | Type | Provenance | Hardware | Numerical validity | Reproducibility | Regression | Outcome | Promotion |
|---|------|------|-----------|----------|-------------------|-----------------|------------|---------|-----------|
| 1 | `test_solver.py` | Test | Synthetic (rewritten from quantumlab) | CPU-only numpy | Incomplete (step() passes) | Low (no assertions) | N/A | NOT RUN | Rejected |
| 2 | `test_solver2.py` | Test | Synthetic (rewritten from quantumlab) | CPU-only numpy | CPU validation only | Low (no assertions) | N/A | NOT RUN | Rejected |
| 3 | `test_runner_fix.py` | Test | Synthetic (rewritten from quantumlab) | CPU-only numpy | CPU validation only | Low (no assertions) | N/A | NOT RUN | Rejected |
| 4 | `cross_dimension_comparison.py` | Analysis | Inherited from audit repo | CPU-only numpy | Read manifest data | Medium (paths fixed) | N/A | NOT RUN | N/A (analysis) |
| 5 | `domain27_ieee754_reference.py` | Test | Original (Domain 27) | CPU-only numpy | IEEE 754 correct | High (pure function) | N/A | NOT RUN | N/A (reference) |
| 6 | `temporal_simulation_evidence_pipeline.py` | Pipeline | Original (G9-L evidence) | CPU-only numpy | Physics measured | High (config-driven) | N/A | NOT RUN | N/A (evidence) |
| 7 | `benchmarks/results_g9i_32_64_96.json` | Benchmark | Provenanced (G9-I) | GPU (RTX A1000) | Numerical verified | High | N/A | PASS (with caveats) | Blocked (hardware) |
| 8 | `benchmarks/results_g9k_reconciliation.md` | Audit | Provenanced (G9-K) | N/A | Manual reconciliation | Medium | N/A | PASS | N/A |
| 9 | `benchmarks/g9l_measurement.py` | Test | Original (G9-L) | GPU read-only | Methodological | Medium | N/A | NOT RUN (inline) | Blocked (inline) |
| 10 | `benchmarks/g9l/g9l_raw_timing.jsonl` | Data | Provenanced (G9-L) | GPU read-only | Raw data | High (20 samples) | N/A | PASS | N/A |
| 11 | `benchmarks/g9l/g9l_results.json` | Data | Provenanced (G9-L) | GPU read-only | Summary verified | High | N/A | PASS | N/A |
| 12 | `benchmarks/results_g9l_report.md` | Report | Provenanced (G9-L) | N/A | Statistical | Medium | N/A | PASS | N/A |
| 13 | `benchmarks/results_g9m_audit_report.md` | Audit | Provenanced (G9-M) | CPU reconciliation | Verified | High | N/A | PASS | N/A |
| 14 | `benchmarks/results_g9n_audit_report.md` | Audit | Provenanced (G9-N) | nvidia-smi | Telemetry partial | Medium | N/A | PASS (PARTIAL N1/N2) | N/A |
| 15 | `benchmarks/results_g9o_audit_report.md` | Audit | Provenanced (G9-O) | nvidia-smi | Tooling feasibility | Medium | N/A | PASS | N/A |

---

## 2. Individual Test Assessments

### 2.1 `test_solver.py`

| Dimension | Finding |
|-----------|---------|
| **Provenance** | Synthetic test. Reads `quantumlab/solvers/split_operator.py` and pastes class definition into exec(). Not in git history as a standalone file. |
| **Hardware execution** | CPU-only numpy (`get_backend("numpy")`). No GPU, no mock. |
| **Numerical validity** | **INSUFFICIENT.** `SplitOperatorSolver.step()` contains only `pass`. No quantum propagation is executed. Grid 64-point oscillator step cannot produce meaningful physics. |
| **Reproducibility** | Reproducible (single-threaded numpy), but no assertions are made. Output: `print("Success:", solver._be.name)`. |
| **Regression** | N/A (test does not test the solver's behavior). |
| **Test outcome** | **NOT RUN** — cannot pass because `step()` is a no-op. |
| **Promotion** | **REJECTED** — defines an incomplete solver, not a usable test. No production integration despite CPU-only. |

**Unresolved provenance gap:** The file is a patchwork of exec() and string literals. The `module_code` extracted from the source file is unused (executed but never used). The class defined in the string literal is assigned but not validated.

---

### 2.2 `test_solver2.py`

| Dimension | Finding |
|-----------|---------|
| **Provenance** | Synthetic test. Duplicates code from G9-L measurement script. No git history. |
| **Hardware execution** | CPU-only numpy (`get_backend("numpy")`). Calls `cupy_available()` but only for conditional branch — no GPU execution. |
| **Numerical validity** | **MINIMAL.** Creates Grid1D(64), HarmonicOscillator, SplitOperatorSolver. Prints backend names but makes no assertion about solver behavior, wavefunction evolution, or energy conservation. |
| **Reproducibility** | Reproducible (CPU numpy, deterministic inputs), but no assertions. |
| **Regression** | N/A (no regression assertions). |
| **Test outcome** | **NOT RUN** — no pass/fail determination possible. |
| **Promotion** | **REJECTED** — prints backend names, makes no validation claims. |

**Unresolved provenance gap:** The file is identical in structure to `test_runner_fix.py`. No distinction in test purpose.

---

### 2.3 `test_runner_fix.py`

| Dimension | Finding |
|-----------|---------|
| **Provenance** | Synthetic test. Duplicate of test_solver2.py. |
| **Hardware execution** | CPU-only numpy. `cupy_available()` conditional; no GPU execution path actually taken. |
| **Numerical validity** | **MINIMAL.** Same as test_solver2.py. Prints `Default backend:` and `Cupy backend:` names. Prints `Fix verified: gpu=True -> backend=cupy works!` — but this is printed on the CPU branch, not the GPU branch. The assertion is cosmetic. |
| **Reproducibility** | Reproducible, but no assertions. |
| **Regression** | N/A. |
| **Test outcome** | **NOT RUN.** |
| **Promotion** | **REJECTED** — "Fix verified" message printed on CPU-only path is misleading. |

**Unresolved provenance gap:** The message "Fix verified: gpu=True -> backend=cupy works!" is factually incorrect in the current execution. The `if cupy_available():` branch exists, but the file never executes the GPU path. The fix was not verified.

---

### 2.4 `cross_dimension_comparison.py`

| Dimension | Finding |
|-----------|---------|
| **Provenance** | Analysis script inherited from audit repo. Cites `scripts/evidence/simulation_visualization/{1d,2d,3d}/manifest.json`. Not in git history. |
| **Hardware execution** | CPU-only numpy. Reads precomputed manifest JSONs. |
| **Numerical validity** | **MINIMAL.** Reads `frame_metrics[0]` from manifest; does not compute or validate energy. Prints raw values from previous runs. |
| **Reproducibility** | Requires the precomputed manifest files to exist. No assertions. |
| **Regression** | N/A (analysis, not test). |
| **Test outcome** | **NOT RUN.** |
| **Promotion** | N/A — analysis/report artifact, not a test. |

**Unresolved provenance gap:** Requires precomputed `manifest.json` files from the simulation evidence pipeline. The file does not produce any of its own evidence.

---

### 2.5 `domain27_ieee754_reference.py`

| Dimension | Finding |
|-----------|---------|
| **Provenance** | Original Domain 27 reference implementation. Defines IEEE-754 classification taxonomy. |
| **Hardware execution** | CPU-only numpy (`np.isnan`, `np.isinf`, `np.finfo`). No GPU execution. |
| **Numerical validity** | **CORRECT.** Defines classification of: EXACT_ZERO, SUBNORMAL, NORMAL, UNDERFLOW_ZERO, GPU_FTZ_ZERO, NAN, POS_INF, NEG_INF, NULL. The `classify_value()` function is deterministic and correct for all standard IEEE-754 values. |
| **Reproducibility** | High. Pure functions, no I/O dependency. `main()` writes JSON files. |
| **Regression** | No regression assertions. It is a reference/classification utility, not a test. |
| **Test outcome** | **NOT RUN.** Not a test — a reference classifier. |
| **Promotion** | N/A — reference implementation, not a test. |

**Unresolved provenance gap:** Defines `GPU_FTZ_ZERO` as a category but has no GPU code path to produce that classification. The classifier is CPU-only; GPU FTZ behavior must be tested with an actual GPU run.

---

### 2.6 `temporal_simulation_evidence_pipeline.py`

| Dimension | Finding |
|-----------|---------|
| **Provenance** | Original G9-L evidence pipeline. 1D/2D/3D simulation evidence generator. |
| **Hardware execution** | CPU-only numpy (uses `np.fft` for kinetic energy computation). Produces PNG frames, GIFs, and NPZ archives. |
| **Numerical validity** | **HIGH.** Implements proper Fourier-transform-based kinetic energy (T = ℏ²k²/2m). Computes norms, densities, and frame metrics. Saves raw `psi_real`/`psi_imag`. |
| **Reproducibility** | High. Config-driven (`N`, `dt`, `T`, potentials). Expected output: 10 PNGs per dimension, 1 GIF per dimension, 1 NPZ per dimension. |
| **Regression** | No assertions, but outputs verifiable against manifest expectations (10 PNGs, 1 GIF, NPZ arrays). |
| **Test outcome** | **NOT RUN** (requires GPU-backed solver imports in `quantumlab.solvers.split_step_1d/2d/3d.py`). |
| **Promotion** | N/A — evidence generation pipeline, not a test. |

**Unresolved provenance gap:** The pipeline imports `SplitStep1DSolver`, `SplitStep2DSolver`, `SplitStep3DSolver` from `quantumlab.solvers`. These are CPU solvers. GPU paths would use `SplitStep3DGPU`. The evidence pipeline is CPU-only; GPU evidence requires GPU solver variants.

---

## 3. G9-I through G9-O Benchmark and Audit Artifact Assessments

### 3.1 `benchmarks/results_g9i_32_64_96.json`

| Dimension | Finding |
|-----------|---------|
| **Provenance** | G9-I (benchmark run). SHA-256: `24cd51411d6440af...`. Executed 2026-11-25. |
| **Hardware execution** | Real GPU (NVIDIA RTX A1000 6GB Laptop GPU). CuPy 14.2.0. |
| **Numerical validity** | Relative error 2.53e-15 (float64 roundoff level). CPU/GPU numerical agreement verified. |
| **Reproducibility** | N=32 reproducibly GPU-faster (speedup 2.15×). N=64 and N=96 were bimodal in G9-I (2 samples) but stable in G9-L (20 samples). |
| **Regression** | N/A. Benchmark, not test. |
| **Test outcome** | **PASSED** (G9-I N=32) / **FAILURE (outlier)** (G9-I N=64, N=96). |
| **Promotion** | **BLOCKED** — GPU-dependent. Requires GPU execution path in production for validation. |

**Key finding:** G9-I N=64/96 showed bimodal GPU timing (mean 5.665 s, std 5.579 s). G9-L with 20 samples showed CV of 7.28%. The G9-I values are not reproducible as the primary benchmark.

---

### 3.2 `benchmarks/results_g9k_reconciliation.md`

| Dimension | Finding |
|-----------|---------|
| **Provenance** | G9-K reconciliation report. SHA-256: `8f5e22566c47593e...`. |
| **Hardware execution** | N/A (read-only audit). |
| **Numerical validity** | Corrected G9-J's mislabeling of N=64/96 as GPU advantages. CPU was 18.46× faster at N=64, 9.20× faster at N=96. |
| **Reproducibility** | Manual reconciliation. Corrected G9-J, not re-audited. |
| **Regression** | N/A. |
| **Test outcome** | **PASS** (reconciliation accurate). |
| **Promotion** | N/A. |

---

### 3.3 `benchmarks/g9l_measurement.py`

| Dimension | Finding |
|-----------|---------|
| **Provenance** | G9-L measurement script. Executed inline during G9-L session. A file copy exists on disk but was not git-committed. |
| **Hardware execution** | Real GPU (RTX A1000). Uses CuPy. |
| **Numerical validity** | Correct GPU path: `SplitStep3DGPU` with `cp.cuda.Stream.null.synchronize()` before timer stop. |
| **Reproducibility** | 20 samples per N, warm-up before timing. CV < 8% for all sizes. |
| **Regression** | N/A. |
| **Test outcome** | **NOT RUN** (script not saved as git artifact). |
| **Promotion** | **BLOCKED** — GPU execution script. |

**Unresolved provenance gap:** Script was executed inline, not saved to git. The file exists on disk but its git provenance is incomplete.

---

### 3.4 G9-L Raw Timing Data (`benchmarks/g9l/g9l_raw_timing.jsonl`)

| Dimension | Finding |
|-----------|---------|
| **Provenance** | G9-L raw data. SHA-256: `85dc9dcffd7ac78c...`. |
| **Hardware execution** | Real GPU (RTX A1000). |
| **Numerical validity** | 20 samples per N. CV 1.45–7.28%. Reproducible steady-state timing. |
| **Reproducibility** | High. 20 samples per N, warm-up included. |
| **Test outcome** | **PASS** (raw data valid). |
| **Promotion** | N/A. |

---

### 3.5 G9-L Results (`benchmarks/g9l/g9l_results.json`)

| Dimension | Finding |
|-----------|---------|
| **Provenance** | G9-L results. SHA-256: `d8fd6528e15576af...`. |
| **Hardware execution** | Real GPU (RTX A1000). |
| **Numerical validity** | Summary statistics verified against raw JSONL (G9-M). |
| **Reproducibility** | High (20 samples per N). |
| **Test outcome** | **PASS** (summary stats match raw data). |
| **Promotion** | N/A. |

---

### 3.6 G9-L Report (`benchmarks/results_g9l_report.md`)

| Dimension | Finding |
|-----------|---------|
| **Provenance** | G9-L report. SHA-256: `d6469c320a019eb2...`. |
| **Hardware execution** | N/A. |
| **Numerical validity** | Linear speedup values at N=32 (5.58×), N=64 (9.16×), N=96 (7.50×) — these differ from G9-I raw values (2.15×, 0.05×, 0.11×) because G9-I used `num_runs=2` (bimodal). |
| **Reproducibility** | Medium. Report is static; requires raw data for re-derivation. |
| **Test outcome** | **PASS** (report internally consistent). |
| **Promotion** | N/A. |

---

### 3.7 G9-M Audit (`benchmarks/results_g9m_audit_report.md`)

| Dimension | Finding |
|-----------|---------|
| **Provenance** | G9-M audit. SHA-256: `cad67e656bc953fb...`. |
| **Hardware execution** | CPU-only reconciliation. Re-computes statistics from raw JSONL. |
| **Numerical validity** | Summary statistics match raw data within 0.1%. |
| **Reproducibility** | High. Recomputation from raw data. |
| **Test outcome** | **PASS** (all summary statistics match). |
| **Promotion** | N/A. |

---

### 3.8 G9-N Audit (`benchmarks/results_g9n_audit_report.md`)

| Dimension | Finding |
|-----------|---------|
| **Provenance** | G9-N audit. SHA-256: `781a604d96d1ab76...`. |
| **Hardware execution** | `nvidia-smi` real-time telemetry at idle (54°C, 210 MHz SM). No workload telemetry. |
| **Numerical validity** | Telemetry partial: N1 PARTIAL (idle baseline only). N2 NOT AVAILABLE (no Nsight). N3 PARTIALLY ESTABLISHED (from G9-L). N4 PARTIALLY ESTABLISHED (no kernel-level profiler). |
| **Reproducibility** | Medium. nvidia-smi commands reproduced; profiler output unavailable. |
| **Test outcome** | **PASS PARTIAL** (N1 idle telemetry captured; N2 kernel profiling unavailable). |
| **Promotion** | N/A. |

**Unresolved provenance gap:** N1 telemetry is idle-state only. Workload-specific telemetry (during GPU execution) not captured. N2 requires NVIDIA Nsight Compute.

---

### 3.9 G9-O Audit (`benchmarks/results_g9o_audit_report.md`)

| Dimension | Finding |
|-----------|---------|
| **Provenance** | G9-O audit. SHA-256: `781a604d96d1ab76...`. |
| **Hardware execution** | N/A (read-only). |
| **Numerical validity** | All O gates passed. O1 artifact integrity verified. O2 timing-scope reconciliation passed. O3 profiling-tool feasibility confirmed (no CUDA toolkit). O4/O5 protocol specifications. |
| **Reproducibility** | Medium. Tool-availability assessment reproduced; profiler execution not possible. |
| **Test outcome** | **PASS** (100% of gates). |
| **Promotion** | N/A. |

---

## 4. Unresolved Provenance Gaps

| # | Gap | Impact | Resolution path |
|---|-----|--------|-----------------|
| 1 | `test_solver.py`, `test_solver2.py`, `test_runner_fix.py` — no git history, synthetic files | Cannot verify origin | Source from quantumlab test suite when available |
| 2 | `benchmarks/g9l_measurement.py` — executed inline, file not git-committed | Script provenance incomplete | Commit file to test repo |
| 3 | G9-I N=64/96 bimodal timing | Primary benchmark unreliable | Use G9-L (20-sample) as canonical |
| 4 | G9-N N1 idle-only telemetry | No workload telemetry | Configure nvidia-smi -l 1 during benchmark for future runs |
| 5 | G9-N N2 kernel profiling unavailable | No per-kernel attribution | Install Nsight Compute (not authorized this session) |

---

## 5. Prioritized Validation Sequence

| Order | Action | Justification |
|-------|--------|---------------|
| 1 | Commit `benchmarks/g9l_measurement.py` as a file artifact | Resolve provenance gap (item 2) |
| 2 | Classify test_solver.py/test_solver2.py/test_runner_fix.py as NOT RUN in future test suite | They define incomplete solvers |
| 3 | Use G9-L (20 samples) as canonical steady-state benchmark for GPU speedup | G9-I bimodal N=64/96 unreliable |
| 4 | Configure nvidia-smi -l 1 workload telemetry for G9-N N1 | Resolve idle-only telemetry gap (item 3) |
| 5 | Add assertions to test_solver2.py/test_runner_fix.py | They have no pass/fail logic |
| 6 | Re-run G9-I with 20 samples to replace bimodal data | Resolve N=64/96 reproducibility |

---

## 6. Production Promotion Eligibility

| Test file | Eligible? | Reasoning |
|-----------|-----------|-----------|
| `test_solver.py` | ❌ | `step()` is a no-op |
| `test_solver2.py` | ❌ | No assertions, prints backend names |
| `test_runner_fix.py` | ❌ | No assertions, misleading "Fix verified" message |
| `cross_dimension_comparison.py` | ⚠️ | Analysis script, not a test |
| `domain27_ieee754_reference.py` | ⚠️ | Reference classifier, not a test |
| `temporal_simulation_evidence_pipeline.py` | ⚠️ | Evidence pipeline, not a test |
| G9-I through G9-O artifacts | ❌ | GPU-dependent; production promotion requires GPU path validation |

**No production promotion this session.** All test files require either fault correction (tests with no assertions, no-op step methods) or GPU execution verification (benchmark artifacts) before they can be promoted.

---

*Report generated 2026-11-25 by OpenJarvis (King Wen cognitive layer). No production modifications performed.*
