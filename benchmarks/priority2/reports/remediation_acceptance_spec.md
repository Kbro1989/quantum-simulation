# Remediation Acceptance Specification — Pre-Experiment D (v1.1)

**Based on:** Pre-Experiment D Audit Report (NO-GO) and four independent reviews
**Date:** 2026-11-27
**Frozen Baseline:** Matrix v2.0, Pre-Experiment D Audit Report, Priority 2 Experiments A–C
**Repository:** quantum-simulation-cpd-audit-2026-11-20 (test/audit repo)

---

## Governance Boundaries (Non-Negotiable)

| State | Meaning | Current | Next Transition |
|-------|---------|---------|-----------------|
| **Audit** | Complete, NO-GO | ✅ | — |
| **Remediation** | Proposed; implementation/testing not yet established | 🔄 Spec v1.1 | Requires acceptance spec review |
| **Experiment D** | Proposed; not started | 🚫 NO-GO | Requires remediation completion |
| **Matrix v2.0** | Frozen; unchanged | ✅ Frozen | v2.1 candidate only with explicit version bump + change log |
| **Tests 1–13** | `NOT_RUN` | ✅ | Per remediation completion |

**Rule:** Remediation sprint ≠ Experiment D. Matrix v2.0 remains frozen. Status transitions require explicit evidence per field.

---

## Granular Gate Disposition

| Disposition | Interpretation |
|-------------|----------------|
| **HOLD** | Test is potentially executable, but prerequisite verification remains outstanding |
| **BLOCKED** | A specific missing capability prevents meaningful execution or acceptance |
| **NO-GO** | The overall Experiment D authorization remains withheld |

| Foundational Case | Gate | Blocking Dependencies |
|-------------------|------|----------------------|
| **Free-particle propagation** | **HOLD** | FFT convention verification, analytic plane-wave test |
| **Harmonic oscillator** | **HOLD** | Same FFT/infrastructure + eigenstate reference |
| **Unitary norm conservation** | **HOLD** | FFT conventions, periodic BC test |

| Advanced Case | Gate | Required Before |
|---------------|------|-----------------|
| Absorbing-boundary norm/flux | **BLOCKED** | Flux accounting implementation (Test 4) |
| Scattering (Test 3) | **BLOCKED** | Independent reference implementation |
| Momentum/force (Test 10) | **BLOCKED** | Force-match test + independent momentum verification |
| Time-dependent potentials (Test 6) | **BLOCKED** | Temporal resolution + operator ordering verification |

**Full Experiment D authorization: NO-GO**

---

## Three Mandatory Safeguards (Apply to All Remediation Items)

### A. Independent Reference Isolation

The reference implementation **must not** reuse the production solver's:
- FFT wrappers (`quantumlab/solvers/backends.py`)
- Momentum operators (`quantumlab/observables/expectation.py:76-132`)
- Kinetic-energy implementation (`quantumlab/observables/expectation.py:154-168`)
- Propagation routines (`quantumlab/solvers/split_step_3d.py`, `split_step_3d_gpu.py`)

**Rule:** Shared implementation errors can produce deceptively good agreement. Reference must be independently implemented or analytic.

### B. Numerical Error Budgets

Every quantitative threshold must have a documented origin:

| Error Source | Documentation Required |
|--------------|------------------------|
| Analytic truncation error | Order of series/method |
| Spatial discretization error | Grid convergence rate |
| Temporal integration error | Split-step order (2nd for Strang) |
| Floating-point error | Precision (complex128) + accumulation order |
| Reference-solver error | Independent code's own error budget |

**Rule:** A test passing a numerical threshold is not sufficient if the threshold itself is unjustified. Every tolerance must trace to a documented error budget.

### C. Failure Preservation

Every failed test must preserve:

| Artifact | Must Preserve |
|----------|---------------|
| Original inputs | Complete configuration + initial state |
| Raw outputs | Full solver output, not just summary metrics |
| Reference outputs | Independent reference's complete output |
| Error measurements | Per-observable error breakdown |
| Environment metadata | Backend, precision, grid, dt, commit, config |
| Failure classification | Numerical instability \| Reference disagreement \| Convergence failure \| Infrastructure failure \| Incomplete execution |

**Rule:** No silent retries, selective sample removal, or overwritten failures. All failures retained with full provenance.

---

## Governance State Taxonomy (Non-Promotable)

| State | Meaning |
|-------|---------|
| `PLANNED` | Acceptance criteria defined |
| `IMPLEMENTED` | Test code exists and compiles/runs |
| `EXECUTED` | Test actually ran, produced output |
| `PASSED` | Acceptance criteria satisfied (tolerances, convergence) |
| `INDEPENDENTLY_VERIFIED` | Independent evidence confirms the result |

**Rule:** 
- A test can be implemented and executed without passing.
- A passing CPU/GPU comparison does not automatically qualify as independent verification.
- Matrix v2.1 should not automatically inherit PASS status from remediation. It must preserve original acceptance criteria and record which evidence supports each case.

---

## Versioning Strategy

| Step | Action |
|------|--------|
| 1 | Matrix v2.0 remains **frozen immutable** |
| 2 | Remediation executed; evidence collected |
| 3 | Re-audit against **original** v2.0 criteria |
| 4 | Create **Matrix v2.1 candidate** with explicit change log |
| 5 | v2.1 records which evidence supports each case |
| 6 | Authorization for foundational Experiment D cases only |

**Rule:** Matrix v2.1 should not automatically inherit PASS status from remediation. It must preserve the original acceptance criteria and record which evidence supports each case.

---

## Granular Gate Disposition (Refined)

| Disposition | Interpretation |
|-------------|----------------|
| **HOLD** | Test is potentially executable, but prerequisite verification remains outstanding |
| **BLOCKED** | A specific missing capability prevents meaningful execution or acceptance |
| **NO-GO** | The overall Experiment D authorization remains withheld |

| Foundational Case | Gate | Blocking Dependencies |
|-------------------|------|----------------------|
| **Free-particle propagation** | **HOLD** | FFT convention verification, analytic plane-wave test |
| **Harmonic oscillator** | **HOLD** | Same FFT/infrastructure + eigenstate reference |
| **Unitary norm conservation** | **HOLD** | FFT conventions, periodic BC test |

| Advanced Case | Gate | Required Before |
|---------------|------|-----------------|
| Absorbing-boundary norm/flux | **BLOCKED** | Flux accounting implementation (Test 4) |
| Scattering (Test 3) | **BLOCKED** | Independent reference implementation |
| Momentum/force (Test 10) | **BLOCKED** | Force-match test + independent momentum verification |
| Time-dependent potentials (Test 6) | **BLOCKED** | Temporal resolution + operator ordering verification |

**Full Experiment D authorization: NO-GO**

---

## Remediation Execution Order (Refined — by Dependency)

| Order | Remediation | Target | Why It Comes Here |
|-------|-------------|--------|-------------------|
| 1 | **REMED-001** | FFT Convention Verification | Establishes transform correctness |
| 2 | **REMED-002** | Kinetic Energy Verification | Verifies spectral operator and Parseval |
| 3 | **REMED-006** | Free-Particle Analytic Test | Validates propagation against exact solution |
| 4 | **REMED-007** | Harmonic Oscillator Eigenstate | Tests bound-state evolution |
| 5 | **REMED-008** | Unitary Norm Conservation | Tests probability preservation |
| 6 | **REMED-003** | Momentum/Force Match | Tests operator and Ehrenfest consistency |
| 7 | **REMED-004** | Absorbing-Boundary Flux Accounting | Tests open-boundary probability accounting |
| 8 | **REMED-005** | Independent Scattering Reference | Tests transmission and reflection |

**Rule:** Some work can proceed in parallel after its dependencies are satisfied, but the **acceptance gates remain sequential**. REMED-001 is a hard prerequisite for all subsequent numerical acceptance claims.

---

## Remediation Acceptance Specification (8 Items)

Each item maps: **Defect → Source Location → Required Independent Reference → Acceptance Threshold → Evidence Artifact → Retest Procedure**

---

### REMED-001: FFT Convention Verification (Foundational Infrastructure)

| Field | Specification |
|-------|---------------|
| **Source** | `quantumlab/core/grid.py` (12, 35-37, 73-76), `quantumlab/solvers/backends.py` (31-57) |
| **Defect** | FFT conventions (normalization, frequency ordering, sign, 2π factor, Nyquist) assumed, not independently verified |
| **Required Reference** | Analytic transforms of known functions (Gaussian, plane wave, delta); independent verification of SciPy vs CuPy conventions |
| **Acceptance Threshold** | 1. Forward/inverse normalization factors documented and verified against analytic transform of Gaussian<br>2. Frequency-grid construction (fftfreq + 2π) matches analytic k-space<br>3. SciPy and CuPy conventions produce identical analytic results within 1e-12<br>4. Nyquist-frequency handling documented<br>5. FFT conventions document produced |
| **Evidence Artifact** | `benchmarks/remediation/fft_conventions_verification.md` + `benchmarks/remediation/fft_verification_raw.jsonl` |
| **Retest Procedure** | Run analytic transform test suite on CPU and GPU backends; compare to analytic reference; produce per-convention diff report |
| **Error Budget** | Analytic truncation + floating-point (complex128) + FFT library convention |

**Source Code:**
- Grid k-space: `quantumlab/core/grid.py:12, 35-37, 73-76`
- Backend FFT wrappers: `quantumlab/solvers/backends.py:31-57`
- CuPy vs SciPy: `quantumlab/solvers/split_step_3d_gpu.py:14-22`

---

### REMED-002: Kinetic Energy Verification — Test 9

| Field | Specification |
|-------|---------------|
| **Source** | `quantumlab/observables/expectation.py` (154-168), `quantumlab/solvers/split_step_3d.py` (41-43) |
| **Defect** | Kinetic energy computed via FFT momentum; no independent Parseval check; no analytic plane-wave test |
| **Required Reference** | 1. Analytic plane wave: ψ(x) = exp(ik₀x) → E_kin = ħ²k₀²/2m exactly<br>2. Parseval identity: ∫|∇ψ|²dx = ∫|k|²|ψ̃(k)|²dk (independent verification) |
| **Acceptance Threshold** | 1. Analytic plane-wave test: |E_num - E_exact|/E_exact < 1e-6<br>2. Parseval consistency: |E_kin_real - E_kin_Fourier|/E_kin < 1e-6<br>3. FFT conventions documented (normalization, fftfreq, Δx, L) |
| **Evidence Artifact** | `benchmarks/remediation/kinetic_energy_verification.md` + `benchmarks/remediation/kinetic_test_raw.jsonl` |
| **Retest Procedure** | Run plane-wave test on CPU/GPU at 3 grid resolutions; run Parseval check on 5 arbitrary states; produce convergence report |
| **Error Budget** | Analytic truncation + spatial discretization + temporal (if time-evolved) + floating-point |

**Source Code:**
- Kinetic energy: `quantumlab/observables/expectation.py:154-168`
- T_k operator: `quantumlab/solvers/split_step_3d.py:41-43`
- GPU T_k: `quantumlab/solvers/split_step_3d_gpu.py:61-66`

---

### REMED-003: Momentum Verification — Test 10

| Field | Specification |
|-------|---------------|
| **Source** | `quantumlab/observables/expectation.py` (76-132) |
| **Defect** | Momentum conservation only tested for free particle; no force-match test in external potential; no independent Fourier-space verification |
| **Required Reference** | 1. Free propagation: ⟨p⟩ = ħk₀ conserved exactly (Tol < 1e-3)<br>2. Force-match in potential: d⟨p⟩/dt = -⟨∂V/∂x⟩ numerically verified (Tol < 1e-3) |
| **Acceptance Threshold** | **Case A (Free):** |⟨p⟩_num - ħk₀|/ħk₀ < 1e-3 over 100 steps<br>**Case B (External):** |d⟨p⟩/dt + ⟨∂V/∂x⟩| < 1e-3 for harmonic/Gaussian potential |
| **Evidence Artifact** | `benchmarks/remediation/momentum_verification.md` + `benchmarks/remediation/momentum_test_raw.jsonl` |
| **Retest Procedure** | Run free-particle momentum conservation at 3 grid sizes; run force-match in harmonic/Gaussian potential at 3 timestep sizes; produce convergence report |
| **Error Budget** | Spatial discretization + temporal integration + floating-point + reference-solver |

**Source Code:**
- Momentum expectation: `quantumlab/observables/expectation.py:76-132`
- Fourier transform: `quantumlab/core/wavefunction.py`

---

### REMED-004: Absorbing-Boundary Flux Accounting — Test 4

| Field | Specification |
|-------|---------------|
| **Source** | `quantumlab/core/absorbing_boundary.py` (6-155), `quantumlab/runner.py` (166-167) |
| **Defect** | Absorbing mask decreases norm intentionally; no probability flux accounting. Matrix Test 4 requires separate unitary (norm <1e-10) vs absorbing (flux match <1e-4) criteria |
| **Required Reference** | Analytic probability current j = (ħ/m) Im(ψ*∇ψ); integrated flux ∫j_out dt |
| **Acceptance Threshold** | **Unitary (Periodic/Dirichlet):** |‖ψ(t)‖² - 1| < 1e-10<br>**Absorbing (PML/CAP):** |Δ‖ψ‖² + ∫j_out dt| < 1e-4 (flux match) |
| **Evidence Artifact** | `benchmarks/remediation/absorbing_boundary_flux.md` + `benchmarks/remediation/flux_accounting_raw.jsonl` |
| **Retest Procedure** | Run unitary norm conservation on periodic box (3 grid sizes); run absorbing boundary with flux integration (3 boundary widths); produce flux-match report |
| **Error Budget** | Spatial discretization + boundary layer width + polynomial order + floating-point |

**Source Code:**
- Mask construction: `quantumlab/core/absorbing_boundary.py:79-150`
- Application: `quantumlab/core/absorbing_boundary.py:152-155`
- Runner integration: `quantumlab/runner.py:166-167`

---

### REMED-005: Independent Scattering Reference — Test 3

| Field | Specification |
|-------|---------------|
| **Source** | No independent reference currently exists in repository |
| **Defect** | Matrix Test 3 requires independent reference (not sharing production solver assumptions) |
| **Required Reference** | Independent spectral code (QuTiP, custom spectral solver, or analytic solution for specific potentials) |
| **Acceptance Threshold** | 1. Independent reference implemented/identified<br>2. Detector regions defined before absorption (x < x_trans, x > x_refl)<br>3. T+R = 1 to <1e-3 pre-absorption<br>4. Energy drift (static) < 1e-4; time-dependent energy exchange measured |
| **Evidence Artifact** | `benchmarks/remediation/scattering_reference.md` + `benchmarks/remediation/scattering_comparison_raw.jsonl` |
| **Retest Procedure** | Run production solver and independent reference on identical scattering scenario; compare T, R, ⟨x⟩(t), energy; produce comparison report |
| **Error Budget** | Reference solver's own error budget + spatial/temporal discretization |

---

### REMED-006: Free-Particle Analytic Test (Foundational Case 1)

| Field | Specification |
|-------|---------------|
| **Source** | Matrix Test 1 |
| **Defect** | Free-particle propagation not validated against analytic Gaussian spreading |
| **Required Reference** | Analytic: σ(t) = σ₀√(1 + (ħt/2mσ₀²)²) where σ₀ = initial std dev of |ψ|² |
| **Acceptance Threshold** | 1. Position |Δx| < 1e-3<br>2. Width |σ_num/σ_analytic - 1| < 1%<br>3. Norm |Δ‖ψ‖| < 1e-12<br>4. Tested in 1D, 2D, 3D |
| **Evidence Artifact** | `benchmarks/remediation/free_particle_validation.md` |
| **Retest Procedure** | Run free-particle propagation at 3 grid sizes, 3 timestep sizes; compare to analytic; produce convergence report |

---

### REMED-007: Harmonic Oscillator Eigenstate Test (Foundational Case 2)

| Field | Specification |
|-------|---------------|
| **Source** | Matrix Test 2 |
| **Defect** | Ground and excited states not validated against analytic eigenstates |
| **Required Reference** | Analytic: ψ_n(x) = (mω/πħ)^(1/4) (2^n n!)^(-1/2) H_n(√(mω/ħ)x) exp(-mωx²/2ħ), E_n = (n+1/2)ħω |
| **Acceptance Threshold** | 1. Energy error |E_num - E_exact|/E_exact < 1e-4<br>2. Fidelity F(ψ_num, ψ_exact) > 0.999<br>3. Stationary state persistence: |⟨x⟩| < 1e-6 over 100 steps |
| **Evidence Artifact** | `benchmarks/remediation/harmonic_oscillator_validation.md` |
| **Retest Procedure** | Test ground + first 3 excited states at 3 grid sizes; measure energy, fidelity, ⟨x⟩(t); produce report |

---

### REMED-008: Unitary Norm Conservation (Foundational Case 3)

| Field | Specification |
|-------|---------------|
| **Source** | Matrix Test 4 (unitary sub-case) |
| **Defect** | Norm conservation only tested with absorbing boundaries in existing tests |
| **Required Reference** | Mathematical: d/dt ‖ψ‖² = 0 for unitary BCs |
| **Acceptance Threshold** | |‖ψ(t)‖² - 1| < 1e-10 (machine precision for double) over full propagation; max drift, relative drift, time of max drift recorded |
| **Evidence Artifact** | `benchmarks/remediation/unitary_norm_conservation.md` |
| **Retest Procedure** | Run norm conservation on periodic box (3 grid sizes, 3 timestep sizes); record max drift over 1000 steps; produce report |

---

## Remediation Execution Order (Sequential Acceptance Gates)

```
Phase 1 — Mathematical Infrastructure
  REMED-001 → FFT Convention Verification
  
Phase 2 — Spectral Operators & Foundational Cases
  REMED-002 → Kinetic Energy (Parseval + plane wave)
  REMED-006 → Free-Particle Analytic Test
  REMED-007 → Harmonic Oscillator Eigenstate Test
  REMED-008 → Unitary Norm Conservation
  
Phase 3 — Advanced Physical Verification
  REMED-003 → Momentum/Force Match
  REMED-004 → Absorbing-Boundary Flux Accounting
  REMED-005 → Independent Scattering Reference
```

**Rule:** Acceptance gates are sequential. Some implementation work can proceed in parallel after dependencies are satisfied, but the **acceptance gates remain sequential**. REMED-001 is a hard prerequisite for all subsequent numerical acceptance claims.

---

## Acceptance Artifact Naming Convention

| Artifact | Pattern |
|----------|---------|
| Verification report | `benchmarks/remediation/<name>_verification.md` |
| Raw data | `benchmarks/remediation/<name>_raw.jsonl` |
| Comparison data | `benchmarks/remediation/<name>_comparison.jsonl` |

**All artifacts must include:** timestamp, git commit, solver version, backend, precision, configuration, error budget.

---

## Remediation Completion Criteria

| Gate | Criteria |
|------|----------|
| **Phase 1 Complete** | REMED-001 evidence artifacts exist and pass acceptance thresholds |
| **Phase 2 Complete** | REMED-002, 006, 007, 008 evidence artifacts exist and pass thresholds |
| **Phase 3 Complete** | REMED-003, 004, 005 evidence artifacts exist and pass thresholds |
| **Remediation Sprint Complete** | All 8 remediation items have evidence artifacts with passing acceptance thresholds; retest procedures documented and executable |

---

## Post-Remediation Gate

After remediation sprint completes:

1. **Re-audit** implementation against **original** Matrix v2.0 criteria
2. **Update Matrix status fields** (implementation_status → IMPLEMENTED, execution_status → EXECUTED, etc.) **only with explicit evidence**
3. **Create Matrix v2.1 candidate** with explicit change log (do not silently modify v2.0)
4. **Then** authorize Experiment D for **foundational cases only** (Free particle, Harmonic oscillator, Unitary norm)

---

## Pre-Execution Acceptance Conditions (Must Verify Before REMED-001)

Before implementing REMED-001, verify:

- [ ] All eight remediation items have unique identifiers and explicit owners
- [ ] Every quantitative threshold has a defined measurement procedure
- [ ] Independent references do not reuse the production solver's implementation
- [ ] CPU/GPU configurations and numerical precision recorded
- [ ] Raw outputs, execution logs, configuration files, source revision identifiers required
- [ ] Failure and retest procedures defined
- [ ] Frozen v2.0 matrix confirmed unchanged

---

## Provenance Baseline

| Artifact | SHA-256 / Commit |
|----------|------------------|
| Pre-Experiment D Audit Report | `benchmarks/priority2/reports/pre_experiment_d_audit_report.md` |
| Matrix v2.0 | `benchmarks/priority2/reports/independent_physics_validation_matrix.md` |
| Audit Report Commit | (to be recorded) |
| Solver Revisions Inspected | `quantumlab/solvers/split_step_3d.py`, `split_step_3d_gpu.py`, `backends.py`, `core/grid.py`, `core/absorbing_boundary.py`, `observables/expectation.py`, `runner.py` |

---

*Remediation Acceptance Specification v1.1 created: 2026-11-27*
*Matrix v2.0 remains frozen; this spec is a separate artifact*
*No remediation work authorized until this spec is reviewed and accepted*