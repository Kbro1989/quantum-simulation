# Scientific Software Comparison — quantum-simulation-main vs PEER REFERENCE

**Date:** 2026-11-24
**Author:** Kbro1989
**Scope:** Source-code comparison and interface-pattern analysis, not performance benchmarks.

---

## 1. Summary

This document compares the quantum-simulation-main implementation against established
scientific software packages: QMCPACK, QuTiP, PETSc, and Dedalus. The comparison is
architectural: solver structure, verification discipline, test separation, and
provenance practices.

The quantum-simulation-main (qsm) package is a focused split-operator solver
library. It shares design patterns with QuTiP (solver tolerances, norm handling,
deterministic evolution) and PETSc (backend resolution, host/device transfers),
but differs in test architecture and verification discipline.

---

## 2. Comparison Dimensions

### 2.1 qsm: Domain Specificity

| Aspect | qsm | QMCPACK | QuTiP | PETSc |
|--------|-----|---------|-------|-------|
| Domain | 1D/2D/3D time-dependent Schrödinger (SSFM) | QMC electronic structure | Quantum dynamics (wavefunctions) | PDE solvers (multiphysics) |
| Granularity | 1 library, focused solver | Suite of QMC methods | Solver + operator framework | Parallel PDE framework |
| Target hardware | CPU (NumPy/SciPy) + GPU (CuPy) | CPU + MPI + GPU | CPU | CPU + GPU (CUDA/HIP/Kokkos/SYCL) |
| Abstraction | Wavefunction + grid + potential | Wavefunction + Hamiltonian + Monte Carlo | Hilbert space + operators + solvers | Vecs + Mats + solvers + TS |

### 2.2 qsm vs QuTiP (most directly comparable quantum library)

**Similarities:**
- Explicit solver tolerances (qsm uses explicit dt, hbar, m; QuTiP uses explicit
  solver tolerances and norm conservation checks)
- Norm-related conservation (qsm normalizes wavefunctions in step; QuTiP tracks
  norm-related tolerances and collapse detection)
- Deterministic evolution (qsm is deterministic; QuTiP separates deterministic
  evolution from stochastic trajectories)
- CPU parallelization (qsm uses scipy FFT `workers`; QuTiP uses configurable
  parallelization)

**Differences:**
- qsm has no operator algebra (no Hamiltonian eigensolver, no collapse operators)
- qsm has no stochastic solver (no Lindblad, no quantum trajectories)
- Test architecture: qsm has no test suite visible in this snapshot; QuTiP has
  extensive unit tests and deterministic/statistical test separation

### 2.3 qsm vs PETSc (most directly comparable HPC backend architecture)

**Similarities:**
- Backend resolution: qsm `ArrayBackend` bundles array module+FFT+transfers;
  PETSc `Vec`/`Mat` abstracts the backend (CPU/GPU/HIP/Kokkos/SYCL)
- Host/device transfers: `to_device` and `to_host` in qsm `ArrayBackend`;
  PETSc `Vec` has explicit host/device transfer functions
- GPU acceleration: both support GPU backends; qsm uses CuPy; PETSc uses CUDA
  explicitly but has a roadmap for HIP/Kokkos/SYCL
- Deterministic per backend: qsm docstring claims identical results for CPU/GPU
  to floating-point round-off; PETSc relies on the same property for GPU execution

**Critical similarity:** both have the `requested_device` vs `resolved_device`
problem. PETSc's docs warn: "selecting GPU vectors and matrices does not
automatically mean every application callback executes on the GPU." qsm has the
same gap: `get_backend('cupy')` selects a GPU backend, but any downstream callback
(observable, animation, vorticity detection) may still run on the CPU.

**Differences:**
- qsm has no runtime configuration system (unlike PETSc's CLI args)
- qsm has no log/profiling infrastructure (`-log_view` in PETSc)
- qsm does not expose low-level device attributes (CUDA compute mode, clock
  frequency, memory availability)
- qsm uses a simpler `ArrayBackend` than PETSc's `Vec`/`Mat` abstraction

### 2.4 qsm vs Dedalus (spectral PDE focus)

**Similarities:**
- Spectral-method underpinning (both use FFT as the core transform)
- Grid-based evolution (Dedalus uses spectral collocation grids; qsm uses
  FFT-based split-step grids)
- Vortex detection: qsm's `vortex_positions` (phase winding) is conceptually
  similar to Dedalus's vortex-finding and Lagrangian tracking capabilities
- Benchmark cases: Dedalus ships Kelvin–Helmholtz, Orszag–Tang, NLS test cases;
  qsm's domain27 work also uses vortices

**Differences:**
- Dedalus is a spectral collocation framework; qsm is a split-step
  pseudospectral framework (different numerical method from spectral)
- Dedalus has an explicit benchmarking suite; qsm has no test suite visible
- Dedalus has explicit documentation of verification vs validation; qsm's docs
  do not separate these consistently

---

## 3. Key Architectural Patterns Borrowed (Adapted)

### 3.1 Backend Resolution (from PETSc, adapted)

PETSc resolves device selection at Vec/Mat creation with explicit host/device
transfers. qsm does the same with `ArrayBackend` and `get_backend()`:

```
backend = get_backend('auto')        # resolves to cupy or numpy
```

Recommendation: expose `requested_device` / `resolved_device` to the user, and
record actual execution path in evidence files (see `scientific_qualification_inventory.md`).

### 3.2 Norm Conservation (from QuTiP, adapted)

QuTiP explicitly checks norm conservation and treats norm drift as a solver error.
qsm normalizes in `WaveFunction3D.normalize()` after each step:

```
norm = self.norm()
self.psi /= sqrt(norm)
```

This is acceptable for split-step (unitary scheme), but the normalization
should be documented as a post-hoc correction, not a property of the scheme.
The test suite should verify that the normalization error is within tolerance.

### 3.3 Deterministic Evolution vs Stochastic (from QuTiP, adapted)

qsm is explicitly deterministic (no stochastic trajectories). This is correct for
the domain. The test suite should verify determinism: same input → same output
across runs (hash of wavefunction at checkpoint indices).

### 3.4 Verification vs Validation (from NASA, adapted)

NASA distinguishes:
- Code verification: does the implementation correctly solve its intended equations?
- Solution verification: how much numerical error is present in this particular calculation?
- Validation: does the mathematical model agree with physical reality?

qsm's current test suite (visible in `Tests/`) covers unit tests for grid and
wavefunctions but does not include:
- Analytical reference solutions (e.g., Gaussian wavepacket spreading with known
  analytic T(t), V=0)
- Grid refinement (spatial convergence)
- Temporal convergence studies (dt, dt/2, dt/4)

These are required before scientific qualification.

---

## 4. What qsm Should Borrow (with Justification)

| From peer package | qsm should borrow | Why |
|-------------------|-------------------|-----|
| PETSc Vec/Mat host/device tracing | Runtime `requested_device` / `resolved_device` / `actual_backend` | Protocol for "what device actually executed" evidence |
| QuTiP explicit solver tolerances | Test suite with tolerance gates | Verified claims need quantitative gates |
| QuTiP norm conservation checks | Explicit normalization-error check | Normalization is a post-hoc correction; must be measured |
| Dedalus verification-vs-validation docs | Documentation separating `G1`–`G10` gates | Reviewer-facing clarity |
| QMCPACK deterministic/statistical test separation | Unit tests (deterministic) vs property tests vs convergence tests | Test architecture |
| NASA SP 8730 verification gates | `scientific_qualification_inventory.md` + `qualification_gap_matrix.json` | Reviewer-facing structure |

---

## 5. Architectural Downsides (Honest Assessment)

1. **No test suite.** qsm's `Tests/` directory exists but no test runner is
   wired to the production code. Verification claims are not reproducible.
2. **No spatial/temporal convergence.** No method to measure discretization error.
3. **No GPU execution evidence.** GPU backend exists but no end-to-end GPU
   test is recorded or reproducible.
4. **No performance measurement.** No wall-clock timing, no memory measurement.
5. **No uncertainty quantification.** No error bars or statistical bounds.

---

## 6. Reference Summary

| Package | Provenance | Status |
|---------|-----------|--------|
| QMCPACK | Source-available, MIT | Independent reference |
| QuTiP | BSD-3-Clause | Independent reference |
| PETSc | Portable, BSD-style | Independent reference |
| Dedalus | BSD-3-Clause | Independent reference |
| NASA NPARC V&V | NASA publication | Methodology reference |
| NIST CFD V&V | NIST publication | Methodology reference |
