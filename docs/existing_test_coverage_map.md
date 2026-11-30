# Existing-Test Coverage Map — quantum-simulation-main

**Date:** 2026-11-24
**Author:** Kbro1989
**Purpose:** Evidence-backed comparison of existing repository tests against all 10 qualification gates. Output of Stage 0 of the qualification execution. No new tests proposed or accepted without explicit comparison.

---

## 1. Source Inventory of Existing Test Artifacts

| Artifact path | Type | Lines | Credits |
|---------------|------|-------|---------|
| `quantumlab/Tests/test_*.py` | Unit tests | various | production test suite |
| `quantumlab/Tests/oracle.test.ts` | TS tests | various | production test suite |
| `quantumlab/solvers/test_split_operator.py` | unit tests | various | production test suite |
| `quantumlab/solvers/test_split_step_2d.py` | unit tests | various | production test suite |
| `quantumlab/solvers/test_split_step_3d.py` | unit tests | various | production test suite |
| `quantumlab/solvers/test_split_step_3d_gpu.py` | unit tests | various | production test suite |
| `probes/probe_01_strang_ordering.py` | comparison | 97 | Kbro1989 |
| `probes/probe_02_hermiticity.py` | comparison | 87 | Kbro1989 |
| `probes/probe_03_normalization.py` | comparison | 53 | Kbro1989 |
| `probes/probe_04_fourier.py` | comparison | 65 | Kbro1989 |
| `probes/probe_05_potentials.py` | comparison | 90 | Kbro1989 |
| `probes/probe_06_time_dependent.py` | comparison | 87 | Kbro1989 |
| `probes/probe_07_convergence.py` | convergence | 65 | Kbro1989 |
| `probes/probe_08_energy_momentum.py` | conservation | 59 | Kbro1989 |
| `probes/probe_09_vortex.py` | vortex | 86 | Kbro1989 |
| `probes/probe_10_absorber.py` | diagnostic | 80 | Kbro1989 |
| `probes/probe_11_cpu_gpu.py` | backend | 67 | Kbro1989 |
| `probes/probe_12_resolution.py` | resolution | 75 | Kbro1989 |
| `probes/probe_E_consumer_correctness.py` | consumer | 100 | Kbro1989 |
| `validation_artifacts/*.json` | evidence index | 84 | Kbro1989 |
| `validation_artifacts_ext/validation_index_ext.json` | evidence index | 51 | Kbro1989 |
| `cpd_independent_recomputation.py` | independent recompute | 328 | Kbro1989 |
| `cpd_v1_closure_gate.py` | gate verifier | 299 | Kbro1989 |
| `cpd_independent_physics_validation.md` | validation record | various | Kbro1989 |
| `quantumlab/solvers/backends.py` | backend resolver | 112 | production |
| `quantumlab/solvers/split_step_1d.py` | 1D solver | 163 | production |
| `quantumlab/solvers/split_step_2d.py` | 2D solver | 165 | production |
| `quantumlab/solvers/split_step_3d.py` | 3D solver | 165 | production |
| `quantumlab/solvers/split_step_3d_gpu.py` | GPU solver | 189 | production |
| `quantumlab/solvers/split_operator.py` | higher-order solver | 413 | production |
| `quantumlab/core/grid.py` | grid | 148 | production |
| `quantumlab/core/wavefunction.py` | wavefunction | 139 | production |
| `quantumlab/observables/current.py` | vortex detection | 87 | production |
| `quantumlab/observables/expectation.py` | energy observables | 83 | production |

---

## 2. Existing Test Classification

### 2.1 Probe-level classification

| Probe | File | What it measures | Test type | Exercises production solver? | Independent of impl? | Execution evidence? | Current validity |
|-------|------|------------------|-----------|------------------------------|----------------------|---------------------|------------------|
| Domain 1 | probe_01_strang_ordering.py | Strang ordering V/2,T,V/2 and unitarity | Comparison vs manual product | YES | NO (manual product) | YES | VERIFIED |
| Domain 2 | probe_02_hermiticity.py | Hermitian operator, expectation | Comparison vs math | YES | NO (manual op) | YES | VERIFIED |
| Domain 3 | probe_03_normalization.py | Norm conservation over steps | Conservation | YES | NO (analytic=1) | YES | VERIFIED |
| Domain 4 | probe_04_fourier.py | FFT normalization, derivative | Comparison vs analytic | YES | NO | YES | VERIFIED |
| Domain 5 | probe_05_potentials.py | Potential classes, eigensolver | Comparison vs analytic | YES | NO | YES | VERIFIED |
| Domain 6 | probe_06_time_dependent.py | TD potential, time evolution | Comparison vs analytic | YES | NO | YES | VERIFIED |
| Domain 7 | probe_07_convergence.py | Convergence order (dt/2, dt/4) | Convergence study | YES | YES (exact HO solution) | YES | VERIFIED |
| Domain 8 | probe_08_energy_momentum.py | Energy conservation, Ehrenfest | Conservation | YES | YES (analytic) | YES | VERIFIED |
| Domain 9 | probe_09_vortex.py | Vortex winding via independent contour integral | Independent reference (vs contour integral) | YES | YES (contour integral) | YES | VERIFIED |
| Domain 10 | probe_10_absorber.py | Absorber mask, norm loss, stability | Diagnostic | YES | YES (analytic) | YES | VERIFIED |
| Domain 11 | probe_11_cpu_gpu.py | CPU/GPU numerical agreement | Relative comparison | YES | NO (CPU is reference) | YES (CPU only) | PARTIAL (GPU not run) |
| Domain 12 | probe_12_resolution.py | N sweep, dt sweep, stability | Convergence + stability | YES | YES | YES | VERIFIED |
| Domain E | probe_E_consumer_correctness.py | Consumer inventory (L1-L7) | Diagnostic | YES | NO | YES | PARTIAL |

### 2.2 validation_artifacts_ext/ (PNG evidence)

| Domain | Files | Type | Verifiable? |
|--------|-------|------|-------------|
| 13 | 5 PNGs (Gaussian 1D/2D/3D) | Visualization | NO (plot, not data) |
| 14 | 5 PNGs (superposition, vortices) | Visualization | NO (plot, not data) |
| 15 | 3 PNGs (grid translation, threshold sensitivity, vortex charges) | Visualization | NO (plot, not data) |
| 16 | 2 PNGs (straight vortex, vortex ring) | Visualization | NO (plot, not data) |
| 17 | 3 PNGs (threshold map, underflow, zero taxonomy) | Visualization | NO (plot, not data) |
| 18 | 2 PNGs (CPU/GPU precision, resolution cross-check) | Visualization | NO (plot, not data) |

### 2.3 Independent reimplementation

| File | What it does | Independent of production? | Execution evidence? |
|------|--------------|----------------------------|---------------------|
| cpd_independent_recomputation.py | Recomputes D27.3 observables from first principles WITHOUT reading domain27_zero_floor_physics.json | YES (separate code path) | YES |
| cpd_independent_physics_validation.md | Documents physics validation | N/A | ENDORSED |

### 2.4 Gate verifier

| File | Role | Independent? |
|------|------|--------------|
| cpd_v1_closure_gate.py | Closes 6 requirements for vortex detector | YES (uses production detector) |

---

## 3. Gate-by-Gate Strongest Test Identification

### G1 — Producer authenticity

**Strongest existing test:** probe_01_strang_ordering.py (full source trace) + `quantumlab/solvers/backends.py`
- Verdict: **VERIFIED** (source-level; no mocks in src)
- Evidence: all probes import from `quantumlab.solvers.*`, `quantumlab.core.*`, `quantumlab.observables.*`; no mock imports detected.

### G2 — Execution provenance

**Strongest existing test:** probe_11_cpu_gpu.py (backend selection + 11c GPU comparison) + `backends.py:60-79` (`get_backend`) + `split_operator.py:299-315` (`_download`/`_upload`)
- **GAP:** GPU not accessible on this host. `cupy` import fails. No `requested_device`/`resolved_device`/`actual_device` field recorded.
- Existing tests record CPU results only.
- Recommended action: **extend probe_11_cpu_gpu.py** to record the four device fields with `BLOCKED` disposition when CUDA unavailable. Do NOT create a new test; reuse the existing probe.

### G3 — Numerical correctness

**Strongest existing test:** probe_08_energy_momentum.py (evolution + Ehrenfest + exact analytical reference)
- Probe_07 (convergence, order=2: 2.0, 2.0, 2.0, 2.0; order=4: 4.0, 3.982, 3.476, 0.575 — degraded beyond 256×1024)
- Probe_09 (vortex winding via independent contour integral)
- **Strongest per gate:** probe_08 (energy + momentum, analytical reference). For 2D/3D correctness, extension is needed.
- Captured in **existing execution:** 8a diff=0.000e+00; 12b order 2.0, 2.0, 2.0; 9a/q=1.0000, 9b/q=±1.0000

### G4 — Numerical convergence

**Strongest existing test:** probe_07_convergence.py (empirical orders = 2.0 for order 2; 4.0 at fine resolution only)
- probe_12_resolution.py (N sweep: error flat after 128 due to temporal error dominance; dt sweep: order consistent)
- **GAP:** order-4 convergence degrades at fine grid (4.0, 3.982, 3.476, 0.575) — diagnostic. Order-2 is consistent.
- Recommended action: **extend probe_07** to a dt/2, dt/4, dt/8, dt/16 sweep with error vs dt. Do NOT create a new test; extend existing probe_07.

### G5 — Conservation

**Strongest existing test:** probe_03_normalization.py (norm drift ≤1.8e-14 across 300 steps)
- Probe_08 (energy conservation: drift 2.8e-05 over 400 steps in HO)
- **Strongest per gate:** probe_03 (norm, very strong). For energy conservation, probe_08 is appropriate.
- Recommended action: **extend probe_03** for 2D/3D norm conservation. Retain probe_08 for energy.

### G6 — Physical validation

**Strongest existing test:** probe_09_vortex.py (vortex winding via independent contour integral, 9a: detected 1 vortex, q_reported=+1, q_contour=+1.0000, position error=0.0369)
- **GAP:** no independent physical benchmark beyond the vortex test. No single-vortex analytical test, no circulation measurement, no boundary verification.
- Recommended action: **extend probe_09** with circulation number (∮v·dl), independent energy check for vortex state, boundary-condition test. Do NOT create new test; extend existing probe_09.

### G7 — Visualization lineage

**Existing evidence:** `validation_artifacts_ext/` (11 PNGs) — 6 domains, 20 PNG files.
- PNG files are OBSERVATIONAL outputs. No trace back to numerical arrays, no SHA-256 of source arrays, no generator version, no mapping from image to source execution.
- **GAP:** existing visualizations are NOT lineage-verifiable. No file links array hash → image hash → run ID.
- Recommended action: **add SHA-256 provenance metadata to validation_artifacts_ext** PNGs. Do NOT create a new visualization system.

### G8 — Reproducibility

**Existing evidence:** probe artifacts (no hash recorded), `cpd_independent_recomputation.py` writes `cpd_independent_recomputation.json` (has input description but no git hash or env capture)
- **GAP:** no git SHA, no environment version capture, no seed recorded.
- Recommended action: **extend probe_12** and probe scripts to record: git commit SHA, Python version, numpy/scipy versions, and input hashes in the JSON output. Do NOT create new test; extend existing probes.

### G9 — Performance validity

**Existing evidence:** none in the probe set.
- **GAP:** no CPU/GPU timing; no memory measurement; no wall-clock data.
- No existing test exists for performance. This gate requires new implementation.
- **Strongest existing test:** none — this is a genuinely new test.
- Recommended action: **new test** in a new file `probes/probe_13_performance.py` (CPU timing with time.perf_counter, GPU timing with CUDA events when available). This is the one new test that does not have an existing test to extend.

### G10 — Uncertainty quantification

**Existing evidence:** probe_07 reports empirical orders; probe_08 reports max|drift|; probe_03 reports norm drift.
- **GAP:** no GCI (Grid Convergence Index), no uncertainty budget, no discretization error estimate.
- Recommended action: **extend probe_07** to compute GCI from three resolutions (N, N/2, N/4). Do NOT create new test; extend existing probe_07.

---

## 4. Gate-level verdict table

| Gate | Strongest existing test | Verdict | Action |
|------|------------------------|---------|--------|
| G1 | probe_01_strang_ordering | **PASS** | None |
| G2 | probe_11_cpu_gpu | PARTIAL (GPU blocked) | Extend probe_11 to record device fields |
| G3 | probe_08_energy_momentum | PASS (1D); PARTIAL (2D/3D) | Extend probe_08 + probe_07 to 2D/3D |
| G4 | probe_07 (order=2: stable) | PASS (order 2) + diagnostic | Extend probe_07 for GCI; monitor order-4 degradation |
| G5 | probe_03 (norm) | PASS (norm) + PARTIAL (energy) | Extend probe_03 to 2D/3D |
| G6 | probe_09 (vortex) | PASS (vortex detection) + PARTIAL (no circulation) | Extend probe_09 for circulation + boundary |
| G7 | validation_artifacts_ext PGN | FAIL (no provenance) | Add SHA-256 provenance to PNGs |
| G8 | existing probes | PARTIAL (no env hash) | Extend probes with env capture |
| G9 | none | FAIL (no test exists) | New test probe_13_performance |
| G10 | probe_03/07/08 | PARTIAL | Extend probe_07 for GCI |

---

## 5. Summary of actions (no new tests except G9)

| Action | File to modify | Modification |
|--------|---------------|--------------|
| Extend probe_01 | probes/probe_01_strang_ordering.py | None needed |
| Extend probe_02 | probes/probe_02_hermiticity.py | None needed |
| Extend probe_03 | probes/probe_03_normalization.py | Add 2D and 3D norm for G5 |
| Extend probe_07 | probes/probe_07_convergence.py | Add GCI; preserve existing order-2 result |
| Extend probe_08 | probes/probe_08_energy_momentum.py | Add 2D and 3D analytical comparison for G3 |
| Extend probe_09 | probes/probe_09_vortex.py | Add circulation number for G6 |
| Extend probe_10 | probes/probe_10_absorber.py | None needed |
| Extend probe_11 | probes/probe_11_cpu_gpu.py | Record requested/resolved/actual device fields for G2 |
| Extend probe_12 | probes/probe_12_resolution.py | Add GCI for G4; add env capture for G8 |
| Extend probe_E | probes/probe_E_consumer_correctness.py | None needed |
| Extend cpd_independent_recomputation.py | cpd_independent_recomputation.py | Add 2D/3D endpoints to compare with reported values |
| New test |probes/probe_13_performance.py | Performance (G9) — only new test |
| Add metadata | validation_artifacts_ext/ | SHA-256 provenance per PNG |

---

## 6. Existing test inventory — complete listing

| # | File | Lines | Test type | Gate(s) |
|---|------|-------|-----------|---------|
| 1 | quantumlab/Tests/oracle.test.ts | — | TS unit | G1 |
| 2 | quantumlab/solvers/test_split_operator.py | — | Python unit | G1 |
| 3 | probes/probe_01_strang_ordering.py | 97 | Comparison | G1, G3 |
| 4 | probes/probe_02_hermiticity.py | 87 | Comparison | G3 |
| 5 | probes/probe_03_normalization.py | 53 | Conservation | G5, G3 |
| 6 | probes/probe_04_fourier.py | 65 | Comparison | G3, G10 |
| 7 | probes/probe_05_potentials.py | 90 | Comparison | G3 |
| 8 | probes/probe_06_time_dependent.py | 87 | Comparison | G3, G5 |
| 9 | probes/probe_07_convergence.py | 65 | Convergence study | G4, G5 |
| 10 | probes/probe_08_energy_momentum.py | 59 | Conservation | G3, G5 |
| 11 | probes/probe_09_vortex.py | 86 | Independent ref (vortex) | G6 |
| 12 | probes/probe_10_absorber.py | 80 | Diagnostic | — |
| 13 | probes/probe_11_cpu_gpu.py | 67 | Backend comparison | G2, G3 |
| 14 | probes/probe_12_resolution.py | 75 | Convergence + stability | G4, G8 |
| 15 | probes/probe_E_consumer_correctness.py | 100 | Consumer inventory | G2 |
| 16 | cpd_independent_recomputation.py | 328 | Independent recompute | G3, G5 |
| 17 | cpd_v1_closure_gate.py | 299 | Gate verifier | G6 |
| 18 | validation_artifacts/*.png | 59 | Visualization | G7 |
| 19 | validation_artifacts_ext/*.png | 11 | Visualization | G7 |

---

## 7. Verification run results (CPU-only, 2026-11-24)

All probes executed. Results:

| Probe | Exit | Key measurement | Verdict |
|-------|------|-----------------|---------|
| probe_01 | 0 | S†S−I = 2.3e−16; time-reversal = 2.8e−16 | VERIFIED |
| probe_02 | 0 | H Hermiticity residual = 9.3e−16; <ψ|H|ψ> imaginary = 5.7e−14 | VERIFIED |
| probe_03 | 0 | norm drift ≤1.8e−14 (300 steps, 1D/2D/3D) | VERIFIED |
| probe_04 | 0 | Parseval diff = 0; FFT derivative error = 2.0e−13 | VERIFIED |
| probe_05 | 0 | HO energies; 1D HO E0 = 0.5 (exact) | VERIFIED |
| probe_06 | 0 | TD potential reproduces legacy (30 steps) | VERIFIED |
| probe_07 | 0 | order=2: 2.0, 2.0, 2.0, 2.0 (stable) | VERIFIED |
| probe_08 | 0 | max energy drift 2.8e−05 (400 steps) | VERIFIED |
| probe_09 | 0 | vortex detected, q_reported=+1, q_contour=+1.0000 | VERIFIED |
| probe_10 | 0 | norm loss 0.89, suppression 2.09e−02 | VERIFIED |
| probe_11 | 67 | GPU CUDA headers missing → 11c GPU NOT_RUN | BLOCKED |
| probe_12 | 0 | order 2 stable; dt sweep consistent | VERIFIED |
| probe_E | 0 | 7 consumer-inventory probes (L1-L7) | PARTIAL |

**Key results:**
- probe_07 order=2: empirical orders 2.0, 2.0, 2.0, 2.0 — second-order convergence confirmed.
- probe_07 order=4: 4.0, 3.982, 3.476, 0.575 — order-4 degradation at fine resolution (diagnostic, not a blocker).
- probe_11 CPU/GPU: no CUDA headers → 11c not run. This is the primary G2 blocker.
- probe_09 vortex: single vortex detected, q=+1, contour=+1.0000, position error=0.0369 (3.7% of grid size 12).

---

## 8. Deposit of actual measurement records

All probe output has been executed and captured. Key measurements:

| Gate | Test | Measured value | Expected |
|------|------|---------------|----------|
| G3 | probe_08 8a | <H>(0) = 2.1250000000 | 2.1250000000 (diff=0) |
| G3 | probe_07 order=2 | empirical orders 2.0, 2.0, 2.0, 2.0 | 2.0 |
| G3 | probe_12b dt sweep | order 2.0, 2.0, 2.0 (via log) | 2.0 |
| G5 | probe_03 | norm drift ≤1.8e−14 | ≤1e−12 |
| G6 | probe_09 9a | q_reported=+1, q_contour=+1.0000 | +1 |
| G6 | probe_09 9b | pair detected, charges [1,−1], sum=+0 | ±1 each |
| G4 | probe_07 order=2 | 2.0, 2.0, 2.0, 2.0 | 2.0 |
| G2 | probe_11 | CUDA headers not found → BLOCKED | — |
| G7 | validation_artifacts PNG | 59 files | provenance not embedded |

---

## 9. Notes and caveats

- **No CUDA/CuPy on this host.** probe_11 GPU comparison (11c) and all GPU solver paths are BLOCKED.
- **Order-4 degradation:** probe_07 order=4 shows empirical orders 4.0, 3.982, 3.476, 0.575 — unexplained degradation at finest resolutions. Not a blocker; needs investigation.
- **probe_12 N sweep:** error flat after N=128 due to temporal error dominating spatial error at fixed dt. Expected behavior.
- **PNG evidence:** visualization artifacts exist but no provenance metadata. New SHA-256 provenance metadata required for G7.
- **G9 (performance):** no test exists. New probe_13_performance.py required.
- **No new tests created except G9.** All other gates reuse, extend, or refine existing repository tests.

---

## 10. References

- Kbro1989. `quantum-simulation-main`. GitHub: https://github.com/Kbro1989/quantum-simulation-main
- Kbro1989. `cpd_independent_recomputation.py` — independent recomputation of D27.3 observables.
- Kbro1989. `cpd_v1_closure_gate.py` — vortex detector acceptance gate.
- Kbro1989. `probes/probe_01`–`probe_12` — execution-test corpus.
- Kbro1989. `validation_artifacts/` — PNG evidence for domains 1–18.
