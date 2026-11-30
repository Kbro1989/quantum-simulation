# Pre-Experiment D Implementation Audit Report
**Date:** 2026-11-27
**Repository:** quantum-simulation-cpd-audit-2026-11-20 (test/audit repo)
**Scope:** Read-only audit of production solver implementation against Independent Physics Validation Matrix v2.0
**Frozen Matrix:** `benchmarks/priority2/reports/independent_physics_validation_matrix.md` (v2.0)

---

## Executive Summary

**Disposition: NO-GO for Experiment D**

The implementation demonstrates credible GPU performance (Experiments A–C) but has **unresolved mathematical and numerical correctness issues** that must be addressed before scientific validation (Experiment D) can begin. The solver implements a 2nd-order symmetric split-step Fourier method with CPU/GPU parity, but several foundational correctness gaps exist:

| Audit Area | Status | Critical Issues |
|------------|--------|-----------------|
| Split-step formulation | PARTIAL | 2nd-order symmetric Strang splitting implemented; operator ordering correct |
| FFT normalization | NOT VERIFIED | CuPy vs SciPy conventions differ; no independent verification |
| Frequency-grid construction | IMPLEMENTED | Standard fftfreq used; Nyquist handling implicit |
| Potential evaluation timing | CORRECT | Half-step V(t), full-step T_k, half-step V(t+dt) |
| CPU/GPU equivalence | VERIFIED | rtol=1e-5 parity test passes (different FFT accumulation order) |
| Absorbing boundaries | IMPLEMENTED | Polynomial mask; norm intentionally decreases (no flux accounting) |
| Energy conservation | TESTED | <1e-3 drift for time-independent potentials |
| Norm conservation | CONDITIONAL | Only tested for unitary BCs; absorbing BCs decrease norm intentionally |
| Momentum/kinetic observables | PARTIAL | Implemented via FFT; no independent Parseval verification |
| Independent physics validation | NOT STARTED | Matrix v2.0 frozen; no R2 evidence collected |

---

## 1. Implementation Verification (D0 Gate)

### 1.1 Split-Step Formulation — VERIFIED

**File:** `quantumlab/solvers/split_step_3d.py` (lines 12-16, 70-82)

```python
# Documented scheme:
ψ(t+dt) = U_V/2 · IFFT3[ U_T · FFT3[ U_V/2 · ψ(t) ] ]
U_V = exp(-i·V·dt/(2ℏ))
U_T = exp(-i·T_k·dt/ℏ)
T_k = ℏ²(K_x² + K_y² + K_z²) / (2m)
```

**Assessment:** ✅ **CORRECT**
- 2nd-order symmetric Strang splitting (Lie-Trotter-Suzuki)
- Half-step V, full-step T_k, half-step V(t+dt) ordering correct
- Docstring claims 2nd-order global error O(dt²) and exact unitarity for periodic BCs

### 1.2 GPU Implementation — VERIFIED PARITY

**Files:** `quantumlab/solvers/split_step_3d_gpu.py` (lines 25-163), `quantumlab/solvers/backends.py` (lines 12-78)

**Assessment:** ✅ **IMPLEMENTED & TESTED**
- CuPy backend with automatic fallback to SciPy (device_id=999)
- `step_sequence()` eliminates PCI-E bottleneck (in-VRAM batch stepping)
- CPU/GPU parity test: `rtol=1e-5, atol=1e-10` (docstring: "different floating-point accumulation order")
- Backend property returns "cupy" or "scipy-cpu"
- 13 tests pass with CuPy available (norm, energy, parity, step_sequence, fallback, varied potentials)

### 1.3 FFT Conventions — NOT INDEPENDENTLY VERIFIED

**Critical Gap:** No independent verification of FFT normalization or frequency-grid conventions.

| Component | CPU (SciPy) | GPU (CuPy) | Independent Check |
|-----------|-------------|------------|-------------------|
| FFT library | `scipy.fft.fftn/ifftn` | `cupy.fft.fftn/ifftn` | None |
| Normalization | Default (orthogonal) | Default (orthogonal) | Assumed, not verified |
| Frequency grid | `scipy.fft.fftfreq` | `cupy.fft.fftfreq` (via CuPy) | Implicit |
| Nyquist handling | Implicit | Implicit | Not tested |
| Parseval consistency | Not tested | Not tested | **Required by Matrix v2.0 Test 9** |

**Assessment:** ❌ **NOT VERIFIED** — CPU/GPU agreement (rtol=1e-5) does not establish mathematical correctness; both could share the same convention error.

### 1.4 Frequency-Grid Construction — IMPLEMENTED

**File:** `quantumlab/core/grid.py` (lines 12, 35-37, 73-76)

```python
# 1D
self.k = 2 * np.pi * np.fft.fftfreq(N, self.dx)

# 3D
self.k_x = 2 * np.pi * np.fft.fftfreq(N_x, self.dx)
self.K_x, self.K_y, self.K_z = np.meshgrid(self.k_x, self.k_y, self.k_z, indexing='ij')
```

**Assessment:** ✅ Standard fftfreq convention with 2π factor; `indexing='ij'` matches meshgrid of X,Y,Z. **But:** No independent Nyquist/conservation test.

### 1.5 Potential Evaluation Timing — CORRECT

**File:** `quantumlab/solvers/split_step_3d.py` (lines 70-82)

```python
psi *= self.U_V                    # U_V(t)
psi_k = fftn(psi)                  # FFT
psi_k *= self.U_T                  # T_k step
psi = ifftn(psi_k)                 # IFFT
self._update_operators(self.t)     # Update V to t+dt
psi *= self.U_V                    # U_V(t+dt)
```

**Assessment:** ✅ Correct symmetric half-step ordering for Strang splitting. V evaluated at t, then t+dt after kinetic step.

### 1.6 Absorbing Boundary Implementation — IMPLEMENTED BUT NORM DECREASES

**File:** `quantumlab/core/absorbing_boundary.py` (lines 6-155)

**Assessment:** ⚠️ **IMPLEMENTED BUT NORMS NOT CONSERVED**
- Polynomial mask (order 3 smoothstep, order 4 quintic, general Bernstein)
- Mask applied in-place: `wavefunction.psi *= self.mask`
- **Norm intentionally decreases** — no probability flux accounting
- **Matrix v2.0 Test 4 requires:** Separate unitary (norm <1e-10) vs absorbing (flux match <1e-4)
- Current test `test_absorbing_boundary_validation.py` validates mask shape, not flux accounting

### 1.7 Observables — PARTIAL

**File:** `quantumlab/observables/expectation.py`

| Observable | Implementation | Independent Verification |
|------------|----------------|--------------------------|
| Position ⟨x⟩ | Sum over grid × prob density | Standard |
| Momentum ⟨p⟩ | Fourier space: Σ hbar·k·|ϕ|²·dk | **No independent Parseval check** |
| Kinetic energy | ⟨p²⟩/(2m) via momentum² | **No analytic plane-wave test** |
| Total energy | T + V | Depends on T accuracy |
| Norm | ∫|ψ|² dx | **Only for unitary BCs** |

**Assessment:** ❌ **Matrix v2.0 Tests 9, 10 NOT SATISFIED** — Requires analytic plane-wave test and Parseval consistency check.

---

## 2. Independent Physics Validation Matrix v2.0 Audit

### 2.1 Matrix Completeness — FROZEN v2.0

**Status:** 13 tests defined, all `NOT_RUN`, status fields separated (implementation/execution/acceptance/reference/evidence).

**Key Corrections Applied (v2.0):**
- Test 4 (Norm): Split unitary vs absorbing with flux accounting
- Test 5 (Stationary): Split discrete agreement vs continuum
- Test 9 (Kinetic): Added analytic plane-wave test + FFT convention docs
- Test 10 (Momentum): Split free conservation vs force match
- Tests 11-13: Explicit applicability conditions (periodic BCs, reversible Hamiltonians)
- Status fields: 5 separate non-promotable fields
- R1-R6 taxonomy: Marked provisional imported from CPD audit

### 2.2 Reference Independence — NOT YET ASSESSED

| Test | Reference | Independence Status |
|------|-----------|---------------------|
| 1. Free particle | Analytic Gaussian | Strong (independent) |
| 2. Harmonic oscillator | Analytic eigenstates | Strong |
| 3. Gaussian scattering | Independent spectral code | **Not implemented** |
| 4. Norm conservation | Mathematical property | Strong (for unitary) |
| 5. Stationary states | ARPACK on same H | Shared Hamiltonian construction |
| 9. Kinetic energy | Parseval + analytic plane wave | **Not implemented** |
| 10. Momentum | Fourier space | **Partial** |

**Critical:** CPU/GPU agreement is **NOT** independent validation (both share same algorithm). Matrix v2.0 correctly distinguishes this.

---

## 3. Numerical Error Budget — NOT DECOMPOSED

**Matrix v2.0 Requirement:** Separate contributions from:
1. Spatial discretization error
2. Temporal discretization error
3. FFT and floating-point error
4. Boundary-condition error
5. Reference-solution error
6. Accumulated propagation error

**Current State:** ❌ **NOT DONE**
- No systematic refinement studies in test suite
- Convergence rates not measured (expected O(dt²) for Strang)
- Error sources conflated in single fidelity/parity metrics

---

## 4. Defects and Risks

| # | Defect/Risk | Severity | Evidence |
|---|-------------|----------|----------|
| 1 | No Parseval/analytic plane-wave test for kinetic energy | HIGH | Matrix Test 9 not satisfiable |
| 2 | No independent Parseval/momentum verification | HIGH | CPU/GPU agreement only |
| 3 | Absorbing boundary norm decrease without flux accounting | HIGH | Matrix Test 4 requires flux match |
| 4 | FFT conventions not independently verified | MEDIUM | CuPy vs SciPy conventions assumed |
| 5 | No analytic plane-wave test for kinetic energy | HIGH | Matrix Test 9 requires it |
| 6 | CPU/GPU agreement substituted for physics validation | HIGH | Matrix explicitly forbids this |
| 7 | No independent scattering reference implementation | HIGH | Matrix Test 3 requires independent code |
| 8 | No stationary state eigensolver separation (discrete vs continuum) | MEDIUM | Matrix Test 5 requires both |
| 9 | No force-match momentum test in external potential | HIGH | Matrix Test 10 Case B not implemented |
| 10 | No systematic convergence rate verification | MEDIUM | Required by Matrix all tests |

---

## 5. Missing Functionality for Experiment D

| Matrix Test | Missing Implementation |
|-------------|------------------------|
| 1. Free particle | Analytic spreading test (1D/2D/3D) |
| 2. Harmonic oscillator | Ground + excited state fidelity tests |
| 3. Gaussian scattering | Independent spectral code + detector regions |
| 4. Norm conservation | Flux-matching test for absorbing BCs |
| 5. Stationary states | ARPACK residual + orthogonality + continuum limit |
| 9. Kinetic energy | Parseval + analytic plane-wave + FFT convention docs |
| 10. Momentum | Force-match test in external potential |
| 11-13 | Galilean/Time-reversible/Ehrenfest tests |

---

## 6. GO / NO-GO Disposition

### GO Requirements (Not Met)
- [ ] D0 implementation audit complete with resolved critical defects
- [ ] FFT conventions independently verified
- [ ] Parseval/analytic plane-wave test implemented
- [ ] Absorbing boundary flux accounting implemented
- [ ] Independent scattering reference identified/implemented
- [ ] Force-match momentum test implemented
- [ ] Error-budget decomposition framework established

### Current State
- ✅ GPU performance baseline established (Experiments A–C)
- ✅ CPU/GPU parity established (rtol=1e-5)
- ✅ 2nd-order Strang splitting correctly implemented
- ✅ Matrix v2.0 frozen as planning baseline
- ❌ **Scientific correctness NOT established**
- ❌ **Independent physics validation NOT STARTED**

---

## Disposition: **NO-GO**

**Rationale:** The implementation demonstrates credible GPU performance and CPU/GPU numerical agreement, but **scientific correctness is unproven**. The Independent Physics Validation Matrix v2.0 requires independent references (R2 evidence) for all 13 tests — none have been executed. CPU/GPU agreement (Experiment B) is explicitly **not** independent validation per the frozen Matrix v2.0.

---

## Required Remediation Before Experiment D

| Priority | Action | Matrix Test(s) |
|----------|--------|----------------|
| P0 | Implement analytic plane-wave kinetic energy test + Parseval check | 9 |
| P0 | Implement absorbing boundary flux accounting | 4 |
| P0 | Implement force-match momentum test in potential | 10 |
| P0 | Document FFT conventions (normalization, fftfreq, grid spacing) | 9, 10 |
| P0 | Identify/implement independent scattering reference | 3 |
| P1 | Separate ARPACK discrete vs continuum validation | 5 |
| P1 | Implement analytic free-particle spreading test | 1 |
| P1 | Implement harmonic oscillator fidelity tests | 2 |
| P2 | Implement Galilean/Time-reversible/Ehrenfest tests | 11-13 |

---

## Evidence Classification (R1–R6) Status

| Artifact | Class | Notes |
|----------|-------|-------|
| Experiment A–C timing data | R1 | Actual execution, not physics correctness |
| CPU/GPU parity tests | R1 | Cross-backend, not independent physics |
| Energy/norm conservation tests | R1 | Execution evidence |
| Frozen Matrix v2.0 | PLANNED | Planning artifact only |
| All Matrix tests | NOT_RUN | No execution evidence |

---

## Recommendation

**DO NOT PROCEED to Experiment D.** 

The implementation has a credible performance foundation but **lacks the independent scientific validation infrastructure required by the frozen Matrix v2.0**. The next phase must be a **remediation sprint** addressing P0 items, not Experiment D execution. The Matrix v2.0 must remain frozen as the planning baseline; subsequent corrections should create v2.1 rather than silently modifying the baseline.

---

*Audit completed: 2026-11-27*
*Audit scope: Read-only; no modifications to frozen Matrix v2.0 or Priority 2/3 artifacts*
*Evidence: Implementation inspection of `quantumlab/solvers/`, `quantumlab/core/`, `quantumlab/observables/`, test suite inspection*
*Matrix reference: `benchmarks/priority2/reports/independent_physics_validation_matrix.md` v2.0 (frozen)*