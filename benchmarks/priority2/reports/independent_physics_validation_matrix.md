# Independent Physics Validation Matrix — Planning Document (v2.0)

## Purpose

Define the scientific acceptance criteria for QuantumLab solver validation **before** executing numerical stress tests (Experiment D). This matrix establishes what "correct" means for each physical problem, using independent references rather than CPU/GPU agreement.

**All cases: Status = NOT_RUN**

**Status Fields (separate, non-promotable):**

| Field | Values | Meaning |
|-------|--------|---------|
| `implementation_status` | `PLANNED` \| `IMPLEMENTED` | Test code exists and compiles/runs |
| `execution_status` | `NOT_EXECUTED` \| `EXECUTED` | Test actually ran, produced output |
| `acceptance_status` | `NOT_EVALUATED` \| `PASSED` \| `FAILED` | Acceptance criteria satisfied |
| `reference_independence_status` | `NOT_ASSESSED` \| `INDEPENDENT` \| `SHARED_ASSUMPTIONS` | Reference independently derived |
| `evidence_class` | `R1`–`R6` | Per CPD audit taxonomy (provisional) |

**Rule**: Do not allow a planning document to imply any test has been validated. Each status field requires explicit evidence. A single `PASSED` applies only to the specific `(test × solver/version × backend × precision × configuration × evidence)` tuple.

---

## Validation Taxonomy (R1–R6) — Provisional Imported Classification

*Source: CPD audit (quantum-simulation-cpd-audit-2026-11-20). Not yet formally adopted by Quantum Simulation repository.*

| Class | Meaning | Can satisfy physics gate? |
|-------|---------|---------------------------|
| R1 | Actual solver execution | No — proves execution, not correctness |
| R2 | Independent reference / recomputation | **Yes** — primary evidence |
| R3 | Synthetic fixture | No — manufactured data |
| R4 | Derived visualization | No — image ≠ numerical evidence |
| R5 | Mocked / hardcoded / fabricated | **Never** |
| R6 | Historical, unverified | No |

**Rule**: Every physics test must produce R2 evidence (independent reference) or explicitly document why R2 is unavailable.

---

## Validation Matrix (13 Tests)

### 1. Free-Particle Propagation

| Field | Specification |
|-------|---------------|
| **Physical problem** | Free Schrödinger evolution in 1D, 2D, and 3D: $i\hbar\partial_t\psi = -\frac{\hbar^2}{2m}\nabla^2\psi$ |
| **Independent reference** | Analytic solution: Gaussian wavepacket spreading $\sigma(t) = \sigma_0\sqrt{1 + (\hbar t/2m\sigma_0^2)^2}$ where $\sigma_0$ is the **initial standard deviation** of $|\psi|^2$. Verify in 1D, 2D, 3D. |
| **Observable** | $\langle x\rangle(t)$, $\sigma_x(t)$, norm conservation |
| **Initial conditions** | Gaussian at $x_0=-5$, $\sigma_0=1$, $k_0=2$, zero potential. Domain size $L \gg \sigma(t_{max})$ with absorbing boundaries or $L > 10\sigma(t_{max})$ for periodic. |
| **Boundary** | Absorbing (PML or CAP) or large periodic box ($L \gg \sigma$) |
| **Convergence tests** | $N\to2N$ spatial, $\Delta t\to\Delta t/2$ temporal (3 spatial, 3 temporal refinements) |
| **Tolerance** | Position: $|\Delta x| < 10^{-3}$; Norm: $|\Delta\|\psi\|| < 10^{-12}$; Width: $<1\%$ |
| **Boundary-effect controls** | Verify $\sigma(t_{max}) < L/10$; compare absorbing vs periodic |
| **Grid/time-step refinement** | Required |
| **Status** | NOT_RUN |

---

### 2. Harmonic Oscillator

| Field | Specification |
|-------|---------------|
| **Physical problem** | 3D isotropic harmonic oscillator: $V(r)=\frac{1}{2}m\omega^2 r^2$ |
| **Independent reference** | Known eigenstates $\psi_{n_x,n_y,n_z}$ with $E=(n_x+n_y+n_z+3/2)\hbar\omega$ |
| **Observable** | Energy eigenvalues (ground and excited states), stationary state persistence, $\langle x\rangle=0$ |
| **Initial conditions** | Ground state and first excited states (analytic form) |
| **Boundary** | Large box with $V\to\infty$ at edges (or absorbing with $V_{abs} \gg E$) |
| **Convergence tests** | Energy error vs $N$, $\Delta t$; fidelity $F(\psi_{num},\psi_{exact})$ |
| **Tolerance** | Ground state energy: $|E_{num}-E_{exact}|/E_{exact} < 10^{-4}$; Fidelity $>0.999$ |
| **Grid/time-step refinement** | Required |
| **Status** | NOT_RUN |

---

### 3. Gaussian Wavepacket in Potential (Scattering)

| Field | Specification |
|-------|---------------|
| **Physical problem** | Wavepacket propagation in Gaussian barrier/well |
| **Independent reference** | Semi-analytic: split-operator with high-resolution reference, or independent code (e.g., QuTiP, custom spectral) |
| **Observable** | Transmission/reflection coefficients, $\langle x\rangle(t)$, energy conservation |
| **Initial conditions** | Gaussian incident on barrier with $E\sim V_0$ |
| **Boundary** | Absorbing boundaries (PML or CAP) with defined detector regions |
| **Transmission/reflection measurement** | Define detector regions $x < x_{trans}$ and $x > x_{refl}$ before absorption. $T = \int_{x>x_{trans}} |\psi|^2 dx$, $R = \int_{x<x_{refl}} |\psi|^2 dx$ measured before absorption dominates. |
| **Energy accounting** | Static potential: total energy conserved. Time-dependent: measure energy exchange with driving field. |
| **Convergence tests** | $T+R=1$ to $<10^{-3}$ (pre-absorption); energy drift (static $<10^{-4}$); domain/grid refinement |
| **Tolerance** | $T+R-1 < 10^{-3}$ (pre-absorption); Energy drift $<10^{-4}$ (static) |
| **Grid/time-step refinement** | Required |
| **Status** | NOT_RUN |

---

### 4. Probability Conservation (Norm) — Corrected

| Field | Specification |
|-------|---------------|
| **Physical problem** | Unitary evolution: $\frac{d}{dt}\|\psi\|^2 = 0$ **only for unitary boundary conditions** |
| **Independent reference** | Mathematical property of Schrödinger equation with unitary BCs |
| **Observable** | $\|\psi(t)\|^2$ vs $\|\psi(0)\|^2$ measured over entire propagation; max absolute drift, relative drift, time of max drift |
| **Initial conditions** | Arbitrary normalized state |
| **Boundary conditions** | **Two separate cases:**<br>• **Unitary**: Periodic or Dirichlet (infinite wall). Expect $|\|\psi(t)\|^2 - 1| < 10^{-10}$ (machine precision for double).<br>• **Absorbing (PML/CAP)**: Norm intentionally decreases. Measure norm loss against integrated outgoing probability flux $\int j_{out} dt$. Expect $|\Delta\|\psi\|^2 + \int j_{out} dt| < 10^{-4}$. |
| **Convergence tests** | Norm error vs $N$, $\Delta t$ for unitary; flux matching error for absorbing |
| **Tolerance** | Unitary: $< 10^{-10}$; Absorbing flux match: $< 10^{-4}$ |
| **Grid/time-step refinement** | Required (expect $\Delta t^2$ or $\Delta t^4$ depending on scheme) |
| **Status** | NOT_RUN |

---

### 5. Stationary States / Eigenvalue Residual — Corrected

| Field | Specification |
|-------|---------------|
| **Physical problem** | $H\psi = E\psi$ for time-independent potentials |
| **Independent reference** | Independent eigensolver (ARPACK, SciPy sparse.linalg) on **same discrete Hamiltonian matrix** |
| **Observable** | (1) Eigenvalue residual $\|H\psi - E\psi\|/\|H\psi\|$; (2) Orthogonality $\langle\psi_i|\psi_j\rangle - \delta_{ij}$ |
| **Initial conditions** | Random state evolved with imaginary time, or ARPACK result |
| **Boundary** | Same as production solver |
| **Two distinct validations:** | **A. Discrete agreement**: Does production solver reproduce independent solution of **same discrete Hamiltonian**? (Residual $< 10^{-8}$, orthogonality $< 10^{-10}$)<br>**B. Continuum validation**: Does discretized Hamiltonian converge toward expected continuum eigenvalues? (Energy error vs $N$ refinement) |
| **Convergence tests** | Residual vs $N$, $\Delta t$ (imaginary time step) for A; Energy error vs $N$ for B |
| **Tolerance** | A: Residual $< 10^{-8}$, orthogonality $< 10^{-10}$; B: Energy error vs $N$ refinement |
| **Grid/time-step refinement** | Required for both |
| **Status** | NOT_RUN |

---

### 6. Time-Dependent Potentials

| Field | Specification |
|-------|---------------|
| **Physical problem** | $V(x,t) = V_0(x) + V_1(x)f(t)$ (e.g., driven oscillator, pulsed barrier) |
| **Independent reference** | Analytic solution where available (sudden approximation, adiabatic limit), or high-resolution independent integration |
| **Observable** | Transition probabilities, energy exchange, final state populations |
| **Initial conditions** | Ground state of $V_0$ |
| **Boundary** | Absorbing |
| **Convergence tests** | $\Delta t$ refinement critical (time-dependent splitting error); temporal resolution test; verify operator ordering |
| **Tolerance** | Population error $< 10^{-3}$ vs reference |
| **Grid/time-step refinement** | Required: temporal refinement dominant |
| **Status** | NOT_RUN |

---

### 7. Tunneling

| Field | Specification |
|-------|---------------|
| **Physical problem** | Rectangular barrier: $V(x) = V_0$ for $a<x<b$, else 0 |
| **Independent reference** | Exact transmission coefficient $T = [1 + \frac{V_0^2\sinh^2(\kappa L)}{4E(V_0-E)}]^{-1}$, $\kappa=\sqrt{2m(V_0-E)}/\hbar$ |
| **Observable** | Transmission/reflection probability vs energy |
| **Initial conditions** | Plane wave or wavepacket with well-defined $k$ |
| **Boundary** | Absorbing |
| **Convergence tests** | $T+R=1$, $T_{num}$ vs $T_{exact}$ vs $N$, $\Delta t$; domain and grid refinement |
| **Tolerance** | $|T_{num}-T_{exact}|/T_{exact} < 1\%$ for $T>0.01$ |
| **Grid/time-step refinement** | Required |
| **Status** | NOT_RUN |

---

### 8. Vortex Topology / Phase Winding

| Field | Specification |
|-------|---------------|
| **Physical problem** | 2D/3D Gross-Pitaevskii or multi-component with vortex initial conditions |
| **Independent reference** | Analytic vortex phase: $\phi = n\theta$, circulation $\oint\nabla\phi\cdot dl = 2\pi n$ |
| **Observable** | Phase winding number, vortex core position, circulation integral; orientation and phase singularities |
| **Initial conditions** | Imprinted vortex phase on ground state |
| **Boundary** | Periodic or large box |
| **Convergence tests** | Winding integer invariant; core position stability |
| **Tolerance** | Winding number exactly integer; core drift $< \Delta x$ per period |
| **Grid/time-step refinement** | Required |
| **Status** | NOT_RUN |

---

### 9. Kinetic Energy (Fourier-Space) — Corrected

| Field | Specification |
|-------|---------------|
| **Physical problem** | $E_{kin} = \langle\psi|-\frac{\hbar^2}{2m}\nabla^2|\psi\rangle$ |
| **Independent reference** | (1) Parseval: $\int|\nabla\psi|^2 dx = \int|k|^2|\tilde{\psi}(k)|^2 dk$ (FFT-based); independently verify FFT normalization.<br>(2) **Analytic plane-wave test**: $\psi(x) = e^{ik_0 x}$ on periodic domain $\to E_{kin} = \hbar^2 k_0^2/2m$ exactly. |
| **Observable** | Kinetic energy from real-space vs Fourier-space (must agree); Parseval consistency; analytic plane-wave test |
| **Initial conditions** | Arbitrary state (for Parseval); plane wave with known $k_0$ (for analytic) |
| **Boundary** | Periodic (required for FFT validity) |
| **FFT conventions to document** | Normalization, frequency ordering (fftfreq), grid spacing $\Delta x$, domain size $L$ |
| **Convergence tests** | Real vs Fourier difference vs $N$; analytic plane-wave error vs $N$ |
| **Tolerance** | Parseval: $|E_{kin}^{real} - E_{kin}^{Fourier}|/E_{kin} < 10^{-6}$; Analytic: $|E_{num} - \hbar^2 k_0^2/2m|/E_{exact} < 10^{-6}$ |
| **Grid/time-step refinement** | Required |
| **Status** | NOT_RUN |

---

### 10. Momentum Expectation — Corrected

| Field | Specification |
|-------|---------------|
| **Physical problem** | $\langle p\rangle = \langle\psi|-i\hbar\nabla|\psi\rangle$ |
| **Independent reference** | Fourier-space: $\langle p\rangle = \hbar\int k|\tilde{\psi}(k)|^2 dk$ |
| **Observable** | $\langle p_x\rangle, \langle p_y\rangle, \langle p_z\rangle$ |
| **Two separate test cases:** | **Case A (free/translation-invariant)**: Moving Gaussian with known $k_0$. Expect $\langle p\rangle = \hbar k_0$ conserved. Tolerance: $|\langle p\rangle_{num} - \hbar k_0|/\hbar k_0 < 10^{-3}$.<br>**Case B (external potential)**: Test force relation $\frac{d\langle p\rangle}{dt} = -\langle \frac{\partial V}{\partial x}\rangle$. Compare numerical derivative with force expectation. Tolerance: force match $<10^{-3}$. |
| **Boundary** | Periodic (Case A); large box (Case B) |
| **Convergence tests** | Momentum conservation in free propagation; force expectation match in potential; vs $N$ |
| **Tolerance** | Case A: $<10^{-3}$; Case B: force match $<10^{-3}$ |
| **Grid/time-step refinement** | Required |
| **Note** | Momentum is NOT universally conserved: $\frac{d\langle p\rangle}{dt} = -\langle \frac{\partial V}{\partial x}\rangle$. Test must explicitly define which physical scenario. |
| **Status** | NOT_RUN |

---

### 11. Galilean Invariance (Additional)

| Field | Specification |
|-------|---------------|
| **Physical problem** | Free particle: boosted frame equivalence |
| **Independent reference** | Exact: $\psi'(x,t) = e^{i(mvx - \frac{1}{2}mv^2t)/\hbar}\psi(x-vt, t)$ |
| **Observable** | Boosted wavepacket evolution matches translated rest-frame evolution |
| **Initial conditions** | Gaussian at rest, then apply Galilean boost |
| **Boundary** | Periodic or large box (define wraparound handling for periodic) |
| **Convergence tests** | Boost velocity scaling; fidelity vs $v$; periodic wraparound effects |
| **Tolerance** | Fidelity $>0.999$ for $|v| < 10$ |
| **Grid/time-step refinement** | Required |
| **Applicability** | Only for free particle on unbounded/periodic domain |
| **Status** | NOT_RUN |

---

### 12. Time Reversibility (Additional)

| Field | Specification |
|-------|---------------|
| **Physical problem** | Time-independent Hamiltonian: $U(t)U(-t) = I$ |
| **Independent reference** | Mathematical property of unitary evolution |
| **Observable** | Fidelity $F(\psi(0), U(-t)U(t)\psi(0))$ after forward/backward propagation |
| **Initial conditions** | Arbitrary normalized state |
| **Boundary** | Periodic (required for exact reversibility); Dirichlet with absorbing layers fails reversibility |
| **Convergence tests** | Fidelity vs $t$, $N$, $\Delta t$; reversibility error |
| **Tolerance** | $1-F < 10^{-10}$ for exact time-reversible schemes |
| **Grid/time-step refinement** | Required |
| **Applicability** | Only for time-independent Hamiltonians with reversible BCs |
| **Note** | Distinguish expected integrator error from genuine reversibility failure |
| **Status** | NOT_RUN |

---

### 13. Ehrenfest Theorem (Additional)

| Field | Specification |
|-------|---------------|
| **Physical problem** | Ehrenfest relations: $\frac{d\langle x\rangle}{dt} = \frac{\langle p\rangle}{m}$, $\frac{d\langle p\rangle}{dt} = -\langle \frac{\partial V}{\partial x}\rangle$ |
| **Independent reference** | Mathematical consequence of Schrödinger equation |
| **Observable** | Numerical derivatives of $\langle x\rangle$, $\langle p\rangle$ vs force expectation |
| **Initial conditions** | Gaussian in harmonic/anharmonic potential |
| **Boundary** | Large box |
| **Convergence tests** | Ehrenfest error vs $\Delta t$, $N$; position and momentum evolution both |
| **Tolerance** | Ehrenfest error $< 10^{-3}$ per step |
| **Grid/time-step refinement** | Required |
| **Applicability** | Smooth potentials where $\partial V/\partial x$ is well-defined |
| **Status** | NOT_RUN |

---

## Common Requirements for All Tests

| Requirement | Detail |
|-------------|--------|
| **Backend independence** | Run on CPU and GPU; results must agree within tolerance for same configuration |
| **Precision** | Double precision (complex128) for all physics tests |
| **Reproducibility** | Fixed seed, documented environment, raw samples preserved |
| **Evidence class** | Primary evidence must be R2 (independent reference) |
| **Convergence** | Minimum 3 spatial + 3 temporal refinements |
| **Documentation** | Mathematical definition, expected behavior, error budget, FFT conventions |
| **Artifact naming** | `physics_<problem>_<backend>_<timestamp>.json` |
| **Failure classification** | Numerical instability \| Reference disagreement \| Convergence failure \| Infrastructure failure \| Incomplete execution |

---

## Execution Roadmap (Sequenced)

| Phase | Action |
|-------|--------|
| 1 | **Freeze acceptance criteria** for all 13 tests (this document = PLANNED) |
| 2 | **Implement reference solutions** (analytic or independent code) |
| 3 | **Build test harness** with convergence loops |
| 4 | **Execute first three foundational cases**: Free particle, Harmonic oscillator, Norm conservation (unitary BCs) |
| 5 | Execute remaining 10 tests (GPU + CPU) |
| 6 | Cross-backend comparison |
| 7 | Document all results with R2 evidence and status transitions |

---

## Status Summary

| # | Physics Test | Reference Type | Convergence | Evidence Class | Status Fields |
|---|--------------|----------------|-------------|----------------|---------------|
| 1 | Free particle (1D/2D/3D, width convention) | Analytic | Required | R2 | ALL NOT_RUN |
| 2 | Harmonic oscillator (ground + excited) | Analytic | Required | R2 | ALL NOT_RUN |
| 3 | Gaussian scattering (T/R, flux, energy) | Independent code | Required | R2 | ALL NOT_RUN |
| 4 | Norm conservation (unitary + absorbing flux) | Mathematical | Required | R2 | ALL NOT_RUN |
| 5 | Stationary states (discrete + continuum) | Independent eigensolver | Required | R2 | ALL NOT_RUN |
| 6 | Time-dependent potentials (operator ordering) | Analytic / high-res | Required | R2 | ALL NOT_RUN |
| 7 | Tunneling (rectangular, exact) | Analytic exact | Required | R2 | ALL NOT_RUN |
| 8 | Vortex topology (winding + orientation) | Analytic circulation | Required | R2 | ALL NOT_RUN |
| 9 | Kinetic energy (Parseval + analytic plane wave) | Parseval + analytic | Required | R2 | ALL NOT_RUN |
| 10 | Momentum (free + force match) | Fourier-space | Required | R2 | ALL NOT_RUN |
| 11 | Galilean invariance | Analytic boost | Required | R2 | ALL NOT_RUN |
| 12 | Time reversibility | Mathematical | Required | R2 | ALL NOT_RUN |
| 13 | Ehrenfest theorem | Mathematical | Required | R2 | ALL NOT_RUN |

---

## Revision History

| Version | Date | Changes |
|---------|------|---------|
| v1.0 | 2026-11-27 | Initial 10-test matrix |
| v1.1 | 2026-11-27 | Added 3 tests, status taxonomy |
| **v2.0** | **2026-11-27** | **All review corrections applied** |

---

## Change Summary (v1.1 → v2.0)

| Test | Correction |
|------|------------|
| 1. Free particle | Width convention ($\sigma_0$ = std dev), domain size, boundary controls |
| 3. Gaussian scattering | Detector regions, flux before absorption, static vs time-dependent energy |
| 4. Norm conservation | **Split: unitary (periodic/Dirichlet) vs absorbing (flux matching)** |
| 5. Stationary states | **Split: discrete agreement vs continuum validation** |
| 9. Kinetic energy | **Added analytic plane-wave test; document FFT conventions** |
| 10. Momentum | **Split: free conservation vs force match in potential** |
| 11-13 | Explicit applicability conditions, periodic BC requirements |
| Status | Separate fields (implementation/execution/acceptance/reference/evidence) |
| Taxonomy | R1-R6 marked provisional imported from CPD audit |

---

## Unresolved Assumptions

1. **Solver time-stepping scheme**: Split-operator order (2nd vs 4th) affects expected convergence rates
2. **Absorbing boundary implementation**: PML vs CAP parameters affect flux measurement
3. **FFT library**: NumPy vs CuPy vs custom FFT normalization conventions
4. **Discrete Hamiltonian construction**: Finite-difference vs spectral differentiation
5. **Units**: $\hbar=1, m=1$ assumed throughout; verify solver uses same
6. **Time-dependent potential operator ordering**: Strang vs Lie-Trotter splitting

---

## Internal Consistency Check

- [x] Every test has independent reference (R2)
- [x] Every test has convergence requirements
- [x] Boundary conditions explicitly specified per test
- [x] Absorbing vs unitary boundaries distinguished
- [x] Discrete vs continuum validation separated
- [x] FFT conventions documented where relevant
- [x] Status fields are non-promotable
- [x] All cases NOT_RUN

---

*Planning document v2.0 created: 2026-11-27*
*All cases: NOT_RUN — this is a planning artifact only*
*Execution of Experiment D must reference this matrix for acceptance criteria*
*Status transitions require explicit evidence at each field*
*R1-R6 taxonomy is provisional imported classification from CPD audit*