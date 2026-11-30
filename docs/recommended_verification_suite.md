# Recommended Verification Suite —quantum-simulation-main

**Date:** 2026-11-24
**Author:** Kbro1989
**Purpose:** A phased test suite to transition qsm from "computational
implementation" to "numerically verified" to "scientifically validated."

---

## Phase A — Numerical Correctness (G3)

### A.1 Analytical energy conservation (1D, V=0)

**Test:** Gaussian wavepacket on V=0, hbar=1, m=1 with small dt.

**Expected:** ⟨T⟩ = const = 1/4 (for Gaussian with sigma=1)
**Method:** Run 100 steps with dt=0.01, check energy drift < 1e-10.

**Input:**
- Grid1D(N=512, x_min=-8, x_max=8)
- WaveFunction1D.gaussian(sigma=1, k0=0)
- Solver: SplitStep1DSolver(dt=0.01)

**Verification:** |E(0) - E(100)| < 1e-10
**Failure criteria:** drift exceeds tolerance.

**Capture-on-failure protocol:**
- FAIL → Write `g3_a1_actual.json` with: measured E(0), E(100), drift,
  grid.N, x_min, x_max, dt, solver_class, timestamp.
- This evidence is NOT a blocker of this test suite — it is the *measured
  evidence* for computing the actual error and deciding whether the test
  population passes on its own merit.

---

### A.2 FFT Parseval identity (1D)

**Test:** ψ(x) = Gaussian, compare ∫|ψ|² dx with ∫|ψ̂|² dk / 2π.

**Expected:** Parseval holds to machine precision.

**Method:** Compute `np.sum(np.abs(psi)**2) * dx` and `np.sum(np.abs(psi_k)**2) * dk / (2*np.pi)`.

**Verification:** difference < 1e-14
**Failure criteria:** difference exceeds 1e-12 (discrepancy in FFT normalization).

**Capture-on-failure protocol:**
- FAIL → Write `g3_a2_actual.json` with: left side, right side, difference,
  dx, dk, N, grid object dtype.

---

### A.3 Kinetic energy (1D, analytic check)

**Test:** ψ(x) = exp(-x²/2), check ⟨T⟩ = 1/4.

**Input:** Grid1D(N=256, x_min=-8, x_max=8), Gaussian sigma=1.

**Verification:** |⟨T⟩ - 0.25| < 1e-10

**Capture-on-failure protocol:**
- FAIL → Write `g3_a3_actual.json` with measured ⟨T⟩, grid.N, dx, N,
  solver_class, timestamp.

---

### A.4 Kinetic energy (2D, independent implementation)

**Test:** 2D Gaussian; independently compute kinetic energy as:
⟨T⟩ = (1/2m) Σ |p̂ψ|² dx dy vs momentum-space method.

**Method:** Two independent code paths: (1) momentum_squared_expectation via
Fourier transform; (2) direct integration of |∇ψ|² over real space.

**Verification:** Both agree to 1e-10 (relative).

**Failure criteria:** Independent implementations disagree > tolerance.

**Capture-on-failure protocol:**
- FAIL → Write `g3_a4_actual.json` with both measurements, relative difference,
  grid.N_x, grid.N_y, dx, dy.

---

### A.5 Kinetic energy (3D, independent implementation)

Identical to A.4 but for 3D Gaussian on Grid3D.

---

## Phase B — Conservation (G5)

### B.1 Norm conservation over 30 steps (1D, 2D, 3D)

**Test:** Gaussian wavepacket, 30 steps, measure norm at checkpoint 0 and 30.

**Input:** Same as the temporal_simulation_evidence_pipeline.py test.

**Verification:**
- norm(30) ≈ norm(0) within relative 1e-12

**Failure criteria:** norm drift exceeds 1e-12.

**Capture-on-failure protocol:**
- FAIL → Write `g5_b1_actual.json` with norm(0), norm(30), relative drift,
  dimension, grid.N, dt, solver_class, checkpoint_indices.

---

### B.2 Energy conservation over 30 steps (1D, 2D, 3D)

**Test:** Same as B.1. Total energy at checkpoint 0 vs checkpoint 30.

**Verification:** |E(30) - E(0)| < 1e-12.

**Capture-on-failure protocol:**
- FAIL → Write `g5_b2_actual.json` with E(0), E(30), absolute difference,
  dimension, grid.N, dt, solver_class.

---

### B.3 Independent energy recomputation (GPU path)

**Test:** Run 30-step simulation on GPU (if available). Recompute kinetic
energy from the GPU wavefunction using a separate function not in the solver.

**Expected:** GPU kinetic energy = CPU kinetic energy within floating-point tolerance.

**Verification:** |E_gpu - E_cpu| < 1e-12 (relative).

---

## Phase C — Temporal Convergence (G4)

### C.1 Temporal refinement study (1D)

**Test:** Gaussian, run 30 steps.

**Config:** dt=0.01, dt/2=0.005, dt/4=0.0025.

**Cross-check:** Compare solutions at identical physical times.

**Verification:**
- E(dt) vs E(dt/2) difference shrinks by ~factor 4 (2nd order convergence)

**Required:** Compute observed order of convergence, report GCI.

**Capture-on-failure protocol:**
- FAIL → Write `g4_c1_actual.json` with E(dt), E(dt/2), E(dt/4),
  absolute differences, observed order, grid.N.

---

### C.2 Temporal refinement study (2D, 3D)

Identical to C.1 for 2D and 3D solvers.

---

## Phase D — Spatial Convergence (G4)

### D.1 Spatial refinement (1D, 2D, 3D)

**Test:** Gaussian, run full 30 steps.

**Config:** N=256, N=512, N=1024 (or equivalent).

**Verification:**
- Convergence rate from energy error vs grid resolution

**Capture-on-failure protocol:**
- FAIL → Write `g4_d1_actual.json` with energy at each N, grid.N,
  dt, solver_class, observed order.

---

## Phase E — Vortex Verification (G6)

### E.1 Analytical single vortex

**Test:** Construct 2D wavefunction with a vortex at the origin:
ψ(r,θ) = f(r) exp(iθ). Check winding number detected = 1.

**Input:** Grid2D, ψ = f(r) exp(iθ), f(r) = smooth radial profile.

**Verification:** vortex_positions() returns position at origin, charge = 1.

**Capture-on-failure protocol:**
- FAIL → Write `g6_e1_actual.json` with detected charges array, positions array,
  grid.N, grid.shape, smoothing, min_density.

---

### E.2 Same-sign vortex pair

**Test:** Two positive vortices. Verify both detected with charge = +1.

**Capture-on-failure protocol:**
- FAIL → Write `g6_e2_actual.json` with detected charges, positions,
  grid.N, grid.shape.

---

### E.3 Opposite-sign vortex pair

**Test:** One +1 and one -1 vortex. Verify both detected with correct charges.

**Capture-on-failure protocol:**
- FAIL → Write `g6_e3_actual.json` with detected charges, positions,
  grid.N, grid.shape.

---

### E.4 Grid-node vs grid-edge placement

**Test:** Place vortex exactly on a grid node and on a grid edge. Verify detector
locates it within one grid spacing.

**Capture-on-failure protocol:**
- FAIL → Write `g6_e4_actual.json` with detected positions, grid.N, grid.shape.

---

### E.5 Boundary handling

**Test:** Vortex near the domain boundary. Verify detector does not report
artifacts from boundary conditions.

**Capture-on-failure protocol:**
- FAIL → Write `g6_e5_actual.json` with detected charges, positions,
  grid.N, grid.shape, distance_from_boundary.

---

## Phase F — Execution Provenance (G2)

### F.1 GPU execution evidence (3D)

**Test:** Run 3D simulation on GPU (if available).

**Expected output:** Evidence file with:
- requested_device: 'cupy'
- resolved_device: GPU device id and name
- actual_device: same as resolved
- execution_trace: backend, cupy import path, FFT library
- input_dtype: complex128
- output_dtype: complex128
- hardware: GPU model, CUDA version, cupy version

**Failure criteria:** Any field missing or false.

**Capture-on-failure protocol:**
- FAIL → Write `g2_f1_actual.json` with the actual values of each field,
  resolved_device, actual_device, backend, library_versions, error_message.

---

### F.2 Host/device transfer evidence

**Test:** Measure host/device transfer time for 1D/2D/3D.

**Verification:** Record transfer times. Do not claim performance improvement
without measurement.

**Capture-on-failure protocol:**
- FAIL → Write `g2_f2_actual.json` with actual transfer times, dimension,
  grid.N, backend, error_message.

---

## Phase G — Reproducibility (G8)

### G.1 Determinism check (1D, 2D, 3D)

**Test:** Run same input twice. Compare wavefunction at checkpoint indices.

**Verification:** All identical to machine precision (deterministic: yes).

**Capture-on-failure protocol:**
- FAIL → Write `g8_g1_actual.json` with both wavefunction hashes, grid.N,
  dimension, solver_class, timestamp.

---

### G.2 Environment capture

**Test:** Record Python version, numpy/scipy/cupy versions, CUDA version, GPU model.

**Verification:** All recorded in evidence file.

**Capture-on-failure protocol:**
- FAIL → Write `g8_g2_actual.json` with the actual collected values,
  library names, versions, error_message.

---

## Phase H — Visualization Lineage (G7)

### H.1 Hash provenance

**Test:** Verify each PNG/MP4 output identifies:
- Numerical source file hash
- Generator version
- Output hash
- Source run ID

**Verification:** All fields present and consistent.

**Capture-on-failure protocol:**
- FAIL → Write `g7_h1_actual.json` with actual values for each field.

---

## Phase I — Performance (G9)

### I.1 Timing measurement (CPU)

**Test:** Time 1D/2D/3D 30-step simulations with explicit clock calls.

**Verification:** Record wall-clock time in evidence.

**Capture-on-failure protocol:**
- FAIL → Write `g9_i1_actual.json` with actual timing results, dimension,
  grid.N, dt, solver_class.

---

### I.2 GPU timing with CUDA events

**Test:** Time 3D simulation on GPU with CUDA events (synchronous).

**Verification:** Record CUDA event timestamps. Do not use CPU clock without
CUDA event synchronization.

**Capture-on-failure protocol:**
- FAIL → Write `g9_i2_actual.json` with actual timestamps, resolved_device,
  backend, error_message.

---

## Phase J — Uncertainty Quantification (G10)

### J.1 Discretization uncertainty (GCI)

**Test:** Run 1D/2D/3D at three resolutions. Compute GCI using Richardson
extrapolation.

**Verification:** Report GCI table.

**Capture-on-failure protocol:**
- FAIL → Write `g10_j1_actual.json` with E at each resolution, observed order,
  GCI calculation, error_message.

---

### J.2 Energy conservation uncertainty

**Test:** Measure energy drift over 30 steps. Report as ±value.

**Verification:** Report measured drift as uncertainty estimate.

**Capture-on-failure protocol:**
- FAIL → Write `g10_j2_actual.json` with E(0), E(30), measured drift,
  dimension, grid.N, solver_class.

---

## Summary: Test Population

| Phase | Gates | Test count | Status |
|-------|-------|-----------|--------|
| A | G3 | 5 | Proposed |
| B | G5 | 3 | Proposed |
| C | G4 | 2 | Proposed |
| D | G4 | 1 | Proposed |
| E | G6 | 5 | Proposed |
| F | G2 | 2 | Proposed |
| G | G8 | 2 | Proposed |
| H | G7 | 1 | Proposed |
| I | G9 | 2 | Proposed |
| J | G10 | 2 | Proposed |

**Total:** 25 tests across 10 gates.

---

## Recommended Execution Sequence

1. Run Phase A (correctness) — must pass before any further phases
2. Run Phase B (conservation) — verify unitary evolution
3. Run Phase C (temporal convergence) — establish convergence order
4. Run Phase D (spatial convergence) — establish spatial convergence
5. Run Phase E (vortices) — verify topology
6. Run Phase F (execution provenance) — capture GPU evidence
7. Run Phase G (reproducibility) — establish reproducibility
8. Run Phase H (lineage) — verify visualization metadata
9. Run Phase I (performance) — record performance
10. Run Phase J (uncertainty) — quantify all error

---

## Acceptance Criteria

Do NOT promote any test population to an acceptance gate until:

1. All G1 tests are PASS
2. All G2 tests are PASS (GPU execution evidence recorded)
3. All G4 tests are PASS (convergence)
4. All G6 tests are PASS (physical validation)
5. All G8 tests are PASS (reproducibility)
6. All G9 tests are PASS (performance validity)
7. All G10 tests are PASS (uncertainty quantification)

A partial population may be submitted only with explicit justification and a
traceable certificate of remaining items.
