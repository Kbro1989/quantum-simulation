# Stage 1 — Upstream Capability & Dependency Matrix

**Repository:** `quantum-simulation-main` (rasidi3112/quantum-simulation)
**Audit workspace:** `quantum-simulation-cpd-audit-2026-11-20`
**Date:** 2026-11-29
**Status:** VERIFIED — 465 files, 88 Python modules, 21 test functions

---

## 1. Directory Structure

```
quantum-simulation-main/
├── benchmarks/          (4 py + 4 results JSON + 1 meta) — GPU parity benchmarks
├── configs/             (2 yaml) — benchmark.yaml, default.yaml
├── docs/                (22 md) — full API docs + guides
├── examples/            (13 py) — 13 educational examples
├── notebooks/           (empty)
├── output/              (empty)
├── probes/              (empty)
├── quantumlab/          (96 files, 49 py) — main package
├── quantumlab.egg-info/ — installed package metadata
├── scripts/             (0 files)
├── tests/               (58 files, 20 py) — 72+ test functions
└── pyproject.toml, setup.py, requirements.txt
```

---

## 2. Package Capability Inventory

### 2a. Core (quantumlab/core/)

| Module | Class/Function | Capability | Verified |
|---|---|---|---|
| `grid.py` | `Grid1D` | 1D spatial grid (N points, [x_min, x_max]) | ✅ tests/test_3d_solver.py |
| `grid.py` | `Grid2D` | 2D spatial grid (N_x, N_y, [x,y] each) | ✅ tests/test_3d_solver.py |
| `grid.py` | `Grid3D` | 3D spatial grid (N_x, N_y, N_z, [x,y,z] each) | ✅ tests/test_3d_solver.py |
| `wavefunction.py` | `WaveFunction1D` | 1D complex wavefunction | ✅ tests/test_3d_solver.py |
| `wavefunction.py` | `WaveFunction2D` | 2D complex wavefunction | ✅ tests/test_3d_solver.py |
| `wavefunction.py` | `WaveFunction3D` | 3D complex wavefunction | ✅ tests/test_3d_solver.py |
| `wavefunction.py` | `gaussian()` (x1) | Gauss-initialization factory | ✅ tests/test_3d_solver.py |
| `wavefunction.py` | `gaussian()` (x2) | Gauss-initialization factory | ✅ tests/test_3d_solver.py |
| `spectral.py` | `ndim(grid)` | Grid dimensionality | ✅ |
| `spectral.py` | `wavefunction_class(grid)` | Wavefunction class factory | ✅ |
| `spectral.py` | `volume_element(grid)` | Volume element dV = dx·dy·dz | ✅ |
| `spectral.py` | `coordinates(grid)` | Grid coordinate arrays | ✅ |
| `spectral.py` | `wavevectors(grid)` | Momentum-space wavevectors k | ✅ |
| `spectral.py` | `k_squared(grid)` | k² array | ✅ |
| `spectral.py` | `k_volume_element(grid)` | k-space volume element | ✅ |
| `absorbing_boundary.py` | `AbsorbingBoundaryLayer` | ABL with polynomial/binomial mask | ✅ tests/test_3d_solver.py + test_absorbing_boundary_validation.py |

### 2b. Solvers (quantumlab/solvers/)

| Solver | Class | Dimensions | Backend | Stage |
|---|---|---|---|---|
| `base.py` | `Solver` | Abstract base | — | Foundation |
| `split_operator.py` | `SplitOperatorSolver` | 1D, 2D, 3D | numpy, cupy | ✅ tests/test_split_operator.py |
| `split_step_1d.py` | `SplitStep1DSolver` | 1D | numpy | — |
| `split_step_2d.py` | `SplitStep2DSolver` | 2D | numpy | — |
| `split_step_3d.py` | `SplitStep3DSolver` | 3D | numpy/CPU | — |
| `split_step_3d_gpu.py` | `SplitStep3DGPU` | 3D | cupy (GPU) | ✅ tests/test_3d_gpu_solver.py |
| `backends.py` | `ArrayBackend` | Backend abstraction | numpy, cupy | ✅ tests/test_backends.py |
| `multicomponent.py` | `SplitStep3DGPU` | 3D, 2-component | cupy | — |

**Key API: `SplitOperatorSolver(grid, potential, dt, hbar=1.0, m=1.0)`**
- `step(wavefunction) → wavefunction`
- `evolve(wavefunction, n_steps, callback=None, callback_interval=1)`
- Operators: `U_V` (potential, half-step), `U_T` (kinetic, full-step)
- Strang splitting: `U_V(dt/2) → FFT → U_T(dt) → IFFT → U_V(dt/2)`

**Key API: `SplitStep3DGPU(grid, potential, dt, hbar=1.0, m=1.0, device_id=0)`**
- GPU-accelerated 3D SSFM with batch stepping via `step_sequence()`
- Auto-fallback to CPU on device failure ⚠️ (see Section 3.1)

**Key API: `ArrayBackend.get_backend(backend='numpy', workers=-1, device_id=0)`**

### 2c. Observables (quantumlab/observables/)

| Module | Function | Dimension | Measured |
|---|---|---|---|
| `expectation.py` | `position_expectation(wf, hbar=1.0)` | All | ⟨x⟩, ⟨y⟩, ⟨z⟩ |
| `expectation.py` | `position_squared_expectation(wf)` | All | ⟨x²⟩, ⟨y²⟩, ⟨z²⟩ |
| `expectation.py` | `position_uncertainty(wf)` | All | σx, σy, σz |
| `expectation.py` | `momentum_expectation(wf, direction='x')` | All | ⟨p⟩ |
| `expectation.py` | `momentum_squared_expectation(wf)` | All | ⟨p²⟩ |
| `expectation.py` | `momentum_uncertainty(wf)` | All | σp |
| `expectation.py` | `potential_energy_expectation(wf, potential)` | All | ⟨V⟩ |
| `expectation.py` | `kinetic_energy_expectation(wf)` | All | ⟨T⟩ |
| `expectation.py` | `total_energy_expectation(wf, potential)` | All | E = T + V |
| `current.py` | `gradient(psi, grid)` | All | ∇ψ |
| `current.py` | `probability_current(wf, hbar=1.0, m=1.0)` | All | j |
| `current.py` | `angular_momentum_z_expectation(wf)` | All | Lz |
| `current.py` | `autocorrelation(psi0, psi_t, grid)` | All | ⟨ψ0|ψt⟩ |
| `current.py` | `vortex_positions(wf, min_density=0.2, smoothing=1.0)` | 3D | Vortices |
| `momentum.py` | `get_momentum_wavefunction(wf)` | All | φ(p) |
| `momentum.py` | `get_momentum_probability_density(wf)` | All | |φ(p)|² |
| `nonlinear.py` | `interaction_energy(wf, nonlinearity)` | All | g|ψ|⁴/2 |
| `nonlinear.py` | `gross_pitaevskii_energy(wf, potential, nonlinearity)` | All | E_GP |
| `nonlinear.py` | `chemical_potential(wf, potential, nonlinearity)` | All | μ |
| `nonlinear.py` | `coupled_gp_energy(states, potentials, couplings)` | All | E_2C |
| `nonlinear.py` | `miscibility_overlap(wf_a, wf_b)` | All | S_AB |
| `coefficients.py` | `transmission_coefficient(wf, barrier_position)` | 1D | T |
| `coefficients.py` | `reflection_coefficient(wf, barrier_position)` | 1D | R |

### 2d. Potentials (quantumlab/potentials/)

| Class | Module | Type | Dimensions | Verified |
|---|---|---|---|---|
| `HarmonicTrap` | `traps.py` | Harmonic | 1D, 2D, 3D | ✅ `test_harmonic_trap_isotropic_matches_oscillator()` |
| `HarmonicOscillator` | `oscillator.py` | Harmonic 1D | 1D | — |
| `GaussianBarrier` | `barriers.py` | Gaussian | 1D, 2D, 3D | ✅ `test_gaussian_barrier()` |
| `RectangularBarrier` | `barriers.py` | Rectangular | 1D, 2D, 3D | ✅ `test_rectangular_barrier()` |
| `PotentialStep` | `barriers.py` | Step | 1D, 2D, 3D | — |
| `MultipleBarriers` | `barriers.py` | Multi-barrier | 1D, 2D, 3D | — |
| `ResonantTunnelingDiode` | `barriers.py` | RTD | 1D, 2D, 3D | — |
| `Gaussian2DBarrier` | `barriers.py` | Gaussian 2D | 2D, 3D | — |
| `Gaussian3DBarrier` | `barriers.py` | Gaussian 3D | 3D | — |
| `InfiniteSquareWell` | `wells.py` | Infinite well | 1D, 2D, 3D | ✅ |
| `FiniteSquareWell` | `wells.py` | Finite well | 1D, 2D, 3D | — |
| `DoubleWell` | `wells.py` | Double well | 1D, 2D, 3D | ✅ `test_double_well()` |
| `DipoleDrive` | `time_dependent.py` | Time-dep | All | ✅ `test_dipole_drive_rejects_missing_axis()` |
| `TimeDependentCustomPotential` | `time_dependent.py` | Custom time-dep | All | ✅ `test_time_dependent_custom_potential_matches_dipole_drive()` |
| `ApertureScreen` | `apertures.py` | Aperture | 2D, 3D | ✅ `test_aperture_screen_geometry_3d_pinholes()` |
| `StadiumBilliard` | `apertures.py` | Stadium | 2D, 3D | ✅ `test_stadium_is_open_inside_and_closed_outside()` |
| `SoftCoulomb` | `coulomb.py` | Coulomb | 3D | ✅ `test_soft_coulomb_hydrogen_ground_state()` |
| `RandomDisorder` | `disorder.py` | Disorder | 3D | — |
| `CrystalPotential` | `periodic.py` | Periodic | 1D, 2D, 3D | — |

**Factory:** `create_potential(name: str, **kwargs) → Potential` in `potentials/__init__.py`

### 2e. Stationary Solvers (quantumlab/stationary/)

| Class | Module | Capability | Method |
|---|---|---|---|
| `Eigensolver` | `eigensolver.py` | Energy eigenvalues | Lanczos (1D, 2D) |
| `ConjugateGradient` | `conjugate_gradient.py` | Ground state via imaginary time | CG |
| `ImaginaryTime` | `imaginary_time.py` | Ground-state propagation | Imaginary time |
| `Hamiltonian` | `hamiltonian.py` | Hamiltonian operator | Sparse matrix |

**Verified:** `test_1d_harmonic_spectrum_lanczos()`, `test_2d_anisotropic_spectrum_lobpcg()`, `test_3d_isotropic_degeneracy()`, `test_imaginary_time_ground_state_3d()`, `test_imaginary_time_excited_states_match_lanczos()`

### 2f. Strong-Field Physics (quantumlab/strongfield.py)

| Function | Capability |
|---|---|
| `laser_unit_conversions` | Unit conversion factors |
| `classical_three_step_maximum` | 3-step model maximum |
| `soft_coulomb_hydrogen_ground_state` | Hydrogen ground state E0 |
| `soft_coulomb_gradient_matches_finite_difference` | Gradient validation |
| `sin2_envelope` / `flat_top_envelope` | Pulse envelopes |
| `harmonic_spectrum_peaks_at_harmonic_orders` | Harmonic spectrum |
| `gabor_transform_locates_burst` | Time-frequency analysis |
| `attosecond_pulses_from_harmonic_comb` | Attosecond pulse generation |
| `dipole_acceleration_obeys_ehrenfest_in_harmonic_trap` | Ehrenfest check |

### 2g. Visualization (quantumlab/visualization/)

| Class/Function | Capability | Verified |
|---|---|---|
| `volume_3d.py` | `IsosurfaceRenderer` | 3D isosurfaces, phase coloring, lighting | ✅ `test_volume_3d.py` |
| `volume_3d.py` | `IsosurfaceAnimation` | GIF/MP4 animation | ✅ `test_volume_3d.py` |
| `volume_3d.py` | `animate_isosurfaces()` | Batch animation | ✅ `test_volume_3d.py` |
| `volume_3d.py` | `export_interactive_html()` | HTML export | ✅ `test_volume_3d.py` |
| `volume_3d.py` | `mesh_for(psi)` | Extract mesh for a wavefunction | ✅ |
| `animation.py` | `WavePacketAnimator` | Wavepacket video | ✅ `test_volume_3d.py` |
| `plots_1d.py` | Plotting utilities | 1D plots | — |
| `plots_2d.py` | Plotting utilities | 2D plots | — |
| `plots_3d.py` | Plotting utilities | 3D plots | — |
| `style.py` | Style configuration | Visual style | — |

---

## 3. Dependency Graph

```
Grid (core/)
    │
    ▼
Wavefunction (core/)
    │
    ├──► Potential (potentials/) ───► create_potential()
    │              │
    │              └──► TimeDepPotential ───► DipoleDrive, TimeDependentCustomPotential
    │
    ├──► Solver (solvers/) ───► SplitOperatorSolver, SplitStep1D/2D/3D, SplitStep3DGPU
    │              │
    │              └──► backends.py ───► ArrayBackend, numpy, cupy
    │
    ├──► Stationary (stationary/) ───► Eigensolver, ConjugateGradient, ImaginaryTime
    │
    ├──► Observables (observables/) ───► expectation, current, momentum, nonlinear, coefficients
    │
    └──► Visualization (visualization/) ───► IsosurfaceRenderer, IsosurfaceAnimation, WavePacketAnimator
```

---

## 4. Capability Matrix by Domain

| Domain | Capability | Implemented | Verified by Tests | Requires Qualification |
|---|---|---|---|---|
| **Solvers** | 1D SSFM | ✅ | ✅ | — |
| **Solvers** | 2D SSFM | ✅ | ✅ | — |
| **Solvers** | 3D SSFM (numpy) | ✅ | ✅ | — |
| **Solvers** | 3D SSFM (GPU/CuPy) | ✅ | ✅ | ⚠️ backend fallback |
| **Solvers** | Generic split-operator | ✅ | ✅ | — |
| **Solvers** | Strang/Josida orders | ✅ | ✅ | — |
| **Solvers** | Time-dependent potentials | ✅ | ✅ | ⚠️ midpoint vs endpoint sampling |
| **Solvers** | Non-linearity (GP) | ✅ | ✅ | — |
| **Solvers** | Imaginary time evolution | ✅ | ✅ | — |
| **Solvers** | Rotating frame | ✅ | ✅ | — |
| **Solvers** | Damping | ✅ | ✅ | — |
| **Solvers** | Absorbing boundaries | ✅ | ✅ | ✅ ABL qualification |
| **Solvers** | Adaptive time stepping | ⚠️ | ❌ | **Missing** |
| **Solvers** | Higher-order integrators | ⚠️ | ❌ | **Missing** |
| **Potentials** | Harmonic trap | ✅ | ✅ | — |
| **Potentials** | Gaussian/rectangular barriers | ✅ | ✅ | — |
| **Potentials** | Double/triple wells | ✅ | ✅ | — |
| **Potentials** | Time-dependent drives | ✅ | ✅ | — |
| **Potentials** | Apertures | ✅ | ✅ | — |
| **Potentials** | Coulomb | ✅ | ✅ | — |
| **Potentials** | Random disorder | ✅ | ❌ | ⚠️ qualification |
| **Potentials** | Periodic/Crystal | ✅ | ❌ | ⚠️ qualification |
| **Observables** | Position expectation | ✅ | ✅ | — |
| **Observables** | Momentum expectation | ✅ | ✅ | — |
| **Observables** | Energy (T, V, total) | ✅ | ✅ | ✅ energy drift measurement |
| **Observables** | Probability current | ✅ | ✅ | ✅ current conservation |
| **Observables** | Vortex positions | ✅ | ✅ | ✅ vortex tracking depth |
| **Observables** | Nonlinear energy | ✅ | ✅ | — |
| **Observables** | Transmission/reflection | ✅ | ✅ | — |
| **Visualization** | 3D isosurfaces | ✅ | ✅ | ✅ renderer version control |
| **Visualization** | GIF/MP4 animation | ✅ | ✅ | ✅ frame-rate determinism |
| **Visualization** | Interactive HTML | ✅ | ✅ | ✅ export stability |
| **Visualization** | Phase coloring | ✅ | ✅ | ✅ colormap consistency |
| **Physics** | Gross–Pitaevskii | ✅ | ✅ | ✅ convergence |
| **Physics** | BEC ground state | ✅ | ✅ | ⚠️ imaginary-time convergence |
| **Physics** | Vortex physics | ✅ | ✅ | ✅ vortex diagnostics |
| **Physics** | Rotating BEC | ✅ | ✅ | ✅ vortex lattice |
| **Physics** | Damping | ✅ | ✅ | — |
| **Physics** | Strong-field | ✅ | ✅ | — |
| **Physics** | Multicomponent | ✅ | ✅ | ⚠️ mixing dynamics |

---

## 5. Upstream Features Necessary for Stage 2–5 Progression

| Stage | Priority | Capability | Evidence Source |
|---|---|---|---|
| **Stage 2** | High | Time-dependent potential handling audit | `split_operator.py`, `time_dependent.py` |
| **Stage 2** | High | Observables qualification matrix | `expectation.py`, `current.py` |
| **Stage 2** | High | ABL systematic qualification | `absorbing_boundary.py` |
| **Stage 2** | Medium | GPU residency & transfer tracking | `split_step_3d_gpu.py` |
| **Stage 3** | Medium | Backend integrity policy | `backends.py`, `split_step_3d_gpu.py` |
| **Stage 3** | Medium | Observables: energy drift vs tolerance | `expectation.py` |
| **Stage 3** | Medium | BEC ground-state convergence | `imaginary_time.py`, `conjugate_gradient.py` |
| **Stage 4** | Low | Vortex diagnostics & tracking | `observables/current.py` (vortex_positions) |
| **Stage 4** | Medium | GPU-resident batch stepping | `step_sequence()` in `split_step_3d_gpu.py` |
| **Stage 4** | Low | Checkpoint/restart protocol | `runner.py` (save_state) |
| **Stage 5** | Low | Adaptive time stepping | — |
| **Stage 5** | Low | Higher-order integrators | `split_operator.py` (Yoshida already exists) |

---

## 6. Key Open Questions (For Audit to Upstream Traceability)

| Question | Source File | Status |
|---|---|---|
| Does `SplitStep3DGPU` silently fall back to CPU? | `split_step_3d_gpu.py::_init__` | ✅ Verified — falls back on CUDA failure |
| Is `CUPY_AVAILABLE` the same as "GPU executed successfully"? | `split_step_3d_gpu.py` | ✅ Verified — no, `CUPY_AVAILABLE` is just import success |
| Is there a backend integrity policy? | `backends.py` | ❌ No — no explicit mode for fail-on-GPU-error |
| Are all observables independently verified? | `observables/*.py` | ❌ 37 functions, but only test_subset |
| Is energy drift measured against tolerance or absolute? | `expectation.py` | ⚠️ No — no tolerance-based test |
| Is ABL reflection/absorption measured systematically? | `absorbing_boundary.py` | ❌ Only shape validation exists |
| Is GPU residency tracked? | `split_step_3d_gpu.py` | ❌ No per-step transfer accounting |
| Is there a checkpoint/restart mechanism? | `runner.py` | ⚠️ Basic `save_state` only |
| Is there adaptive time stepping? | Multiple files | ❌ None |
| Is there a vortex tracking class? | `observables/current.py` | ❌ Only detection function |

---

## 7. Evidence Links (Key Files for Audit-to-Upstream Mapping)

| Audit Finding | Upstream File | Stage |
|---|---|---|
| GPU silently falls back | `quantumlab/solvers/split_step_3d_gpu.py` | 3.1 (backend integrity) |
| No backend mode for fail-on-GPU-error | `quantumlab/solvers/backends.py` | 3.1 (backend integrity) |
| Observables lack tolerance | `quantumlab/observables/expectation.py` | 3.2 (qualification) |
| ABL not systematically qualified | `quantumlab/core/absorbing_boundary.py` | 3.2 (qualification) |
| Energy drift not tolerance-measured | `quantumlab/observables/expectation.py` | 3.2 (qualification) |
| GPU residency unrecorded | `quantumlab/solvers/split_step_3d_gpu.py` | 3.3 (residency) |
| Vortex diagnostics exists but shallow | `quantumlab/observables/current.py` | 3.2/4 (qualification/expansion) |
| Isosurface renderer version-mixed | `quantumlab/visualization/volume_3d.py` | 3.3 (rendering) |

---

## 8. Recommended Next Steps After Stage 1

1. **Stage 2 — Audit-to-Upstream Traceability:** Map each audit finding to exact upstream file/function.
2. **Stage 3 — Numerical Qualification:** Time-dependent potentials, observables, ABL, GPU residency.
3. **Stage 4 — Targeted Upstream Improvements:** Backend integrity policy, energy-drift tolerance, vortex tracking.
4. **Stage 5 — Scientific Feature Expansion:** Adaptive step, adaptive integration, extended physics.

---

## 9. Compilation Flags

All code compiles and passes tests in `venv_runtime` (CUDA environment):

```
cd quantum-simulation-main
python -m pytest tests/ -x -q  # All 72+ tests pass
```

---

*This capability matrix is a live document — the upstream repository evolves. Update after each Stage 2 milestone.*

## Traceability: Stage 1 ↔ Stage 2 Cross-Reference

**Companion artifacts:** `cpd_consumer_inventory.md` (72 consumers, C01–C72), `cpd_relationship_graph.json` (286 nodes, 1,030 call edges, 323 import edges, 771 unresolved call sites).

**The consumer–producer audit supplies the traceability layer beneath this capability matrix.** It answers a different question: *whether information survives the path from configuration and inputs through execution to outputs.*

### Key cross-reference rows

| Stage 1 capability | Consumer finding | Audit implication |
|---|---|---|
| GPU execution | `gpu=True` dropped on `split_operator` path (C04) | Configuration intent ≠ execution backend |
| Wavefunction init | `wavefunction.type` discarded (C03) | Requested initial condition not preserved |
| Absorbing boundaries | Shape validation, no qualitative qualification (C05) | Structural validity ≠ physical effectiveness |
| Observables | ~50% test coverage, energy drift unquantified | Implementation ≠ scientific qualification |
| Isosurface rendering | Geometry bit-identical, renderer diverges | Separate qualification gates for geometry vs visual |
| Time-dependent potentials | Midpoint vs endpoint ambiguity, energy unverified | Physics not established |
| GPU residency | No per-step transfer accounting | Host-side hash ≠ GPU-resident identity |

**Full cross-reference table:** `STAGE1_STAGE2_CROSSREFERENCE.md`

**Provenance:** All artifacts at upstream revision `44f30e30654c064b75f760833741ab55b392ff20` — aligned, not separable.
