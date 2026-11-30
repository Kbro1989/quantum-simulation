# Stage 1 → Stage 2 Cross-Reference: Capability Matrix ↔ Consumer–Producer Audit

**Date:** 2026-11-29
**Upstream revision:** `44f30e30654c064b75f760833741ab55b392ff20` (remediation/2026-11-20, `quantum-simulation-main`)
**Audit revision:** `44f30e30654c064b75f760833741ab55b392ff20` (audit repo, same commit)
**Consumer inventory:** `cpd_consumer_inventory.md` (72 consumers, C01–C72)
**Relationship graph:** `cpd_relationship_graph.json` (286 nodes, 1,030 call edges, 323 import edges, 771 unresolved calls)

---

## Provenance Pinning

| Artifact | Source | Revision | Commit SHA |
|---|---|---|---|
| Capability matrix | `quantum-simulation-main` (upstream) | `main` branch | `44f30e30654c064b75f760833741ab55b392ff20` |
| Consumer inventory | Audit repo (read from upstream) | `remediation/2026-11-20` | `44f30e30654c064b75f760833741ab55b392ff20` |
| Relationship graph | Audit repo (generated from upstream AST) | `remediation/2026-11-20` | `44f30e30654c064b75f760833741ab55b392ff20` |

All three artifacts describe the same revision. No reconciliation needed — provenance is aligned.

---

## Cross-Reference Table

### Row 1: GPU Execution

| Field | Value |
|---|---|
| Stage 1 capability | GPU-accelerated 3D split-step solver (`SplitStep3DGPU`) via CuPy backend |
| Consumer finding | **C04** (runner `_build_solver`): `gpu=True` silently dropped when `solver='split_operator'` — the `gpu` local is unused in the 105-113 branch, `backend` defaults to `"numpy"` |
| Producer | `SimulationRunner._build_solver` (runner.py:98-122) |
| Input transformation | `cfg["gpu"]`, `cfg["solver"]`, `cfg["backend"]` → solver instance |
| Preservation verdict | **LOSSY** — GPU intent not preserved on split-operator path |
| Test evidence | `tests/test_backends.py` — `test_coupled_solver_device_path_matches_numpy()`; GPU skip condition (`CUPY_AVAILABLE`) is import-level only, not device-operational |
| Audit evidence | `[probe]` — config `gpu=True, solver='split_operator'` → `[scipy-cpu]` |

**Audit implication:** Configuration intent (`gpu=True`) may not match execution backend. Configuration intent is not evidence of running on GPU.

---

### Row 2: Wavefunction Initialization

| Field | Value |
|---|---|
| Stage 1 capability | `WaveFunction1D/2D/3D.gaussian()` factory for initial-state construction |
| Consumer finding | **C03** (runner `_build_wavefunction`): `wavefunction.type` discarded; every config treated as Gaussian — non-Gaussian initial conditions impossible |
| Producer | `SimulationRunner._build_wavefunction` (runner.py:63-95) |
| Input transformation | `cfg["wavefunction"]` (x0, sigma, k0 / y0, k0_x, k0_y, sigma_y / z0, k0_z, sigma_z) → `WaveFunction*` via `gaussian()` |
| Preservation verdict | **LOSSY** — `wavefunction.type` discarded; non-Gaussian configs impossible |
| Test evidence | `tests/test_runner.py:55-62` — 1D/2D/3D Gaussian branches only; no branch for non-Gaussian |
| Audit evidence | `[code]` — `wfc.get("type")` read but never used; every config is Gaussian |

**Audit implication:** A requested initial condition may not be preserved — the engine resolves to Gaussian regardless of what the configuration specified.

---

### Row 3: Absorbing Boundaries

| Field | Value |
|---|---|
| Stage 1 capability | `AbsorbingBoundaryLayer` with binomial/polynomial mask, applied to wavefunction |
| Consumer finding | **C05** (runner + solver ABI application): structural validation passes (interior unity, edge absorption, norm decay) but **no qualitative qualification** — reflection coefficient vs thickness, absorption strength, long-duration stability not measured |
| Producer | `AbsorbingBoundaryLayer.apply()` (absorbing_boundary.py:152) |
| Input transformation | `boundary_width`, `order` → mask → wavefunction with decayed edges |
| Preservation verdict | **PARTIAL** — shape validation verified; physical effectiveness not established |
| Test evidence | `tests/test_absorbing_boundary_validation.py` (10 tests: shape/argument validation) + `tests/test_3d_solver.py` (ABL in 3D runs, but no ablation measurement) |
| Audit evidence | `[code]` — boundary mask validated structurally; absorption effectiveness treated as self-evident |

**Audit implication:** Structural validity does not establish physical effectiveness. Reflection coefficient, absorption strength, long-duration stability all need independent measurement.

---

### Row 4: Observables

| Field | Value |
|---|---|
| Stage 1 capability | 37 observable functions across `expectation`, `current`, `momentum`, `nonlinear`, `coefficients` |
| Consumer finding | **C08** (observables consumers): limited direct test coverage — only ~18 of 37 functions have test references in `tests/`; energy drift not measured against tolerance |
| Producer | `Expectation`, `Current`, `Momentum`, `Nonlinear` modules |
| Input transformation | `WaveFunction*` + potential → scalar/vector observables (⟨x⟩, ⟨p⟩, E, ⟨Lz⟩, j, etc.) |
| Preservation verdict | **PARTIAL** (test coverage) — ~18/37 functions tested; energy drift unquantified |
| Test evidence | `tests/test_observables.py`, `tests/test_3d_observables.py` (18 test functions total) |
| Audit evidence | `[code]` — energy conservation treated as self-evident; no tolerance-based drift measurement |

**Audit implication:** Implementation does not establish scientific qualification. Energy drift, momentum conservation, and current continuity need independent measurement with tolerance thresholds.

---

### Row 5: Isosurface Rendering

| Field | Value |
|---|---|
| Stage 1 capability | `IsosurfaceRenderer` (volume_3d.py) with nested density isosurfaces, phase coloring, lighting, animation, interactive HTML |
| Consumer finding | **C12** (3D visualization consumers): renderer version not pinned — mesh geometry bitwise-identical between runs, but PNG/GIF output diverges due to matplotlib/skimage version differences |
| Producer | `IsosurfaceRenderer.save()` (volume_3d.py:233-240) |
| Input transformation | `psi` (wavefunction density |ψ|²) → marching-cubes isosurfaces → vertex-colored PLY/OBJ → PNG/GIF/HTML |
| Preservation verdict | **PARTIAL** — geometry proven bit-identical (`ISOSURFACE` graphene layer); renderer output diverges (matplotlib 3.11.2 vs historical) |
| Test evidence | `tests/test_volume_3d.py` (8 tests: isosurface shape, renderer writes PNG, animation, HTML export) |
| Audit evidence | `[probe]` — mesh SHA-256 reproduced bit-identically; PNG hashes differ across matplotlib versions |

**Audit implication:** Geometry reproducibility and visual reproducibility need separate qualification gates. Hash-matching does not imply identical rendering.

---

### Row 6: Time-Dependent Potentials

| Field | Value |
|---|---|
| Stage 1 capability | `TimeDependentPotential` (time_dependent.py) with `DipoleDrive`, `TimeDependentCustomPotential` |
| Consumer finding | **C06** (solver consumers): time-dependent potential evaluation midpoint vs endpoint sampling; Hamiltonian explicitly time-dependent → energy not conserved within tolerance; test `test_time_dependent_custom_potential_matches_dipole_drive()` passes but does not verify physics |
| Producer | `TimeDependentPotential.evaluate_at()` (time_dependent.py:20-23) |
| Input transformation | `t` (time) → `potential.evaluate_at(grid, t)` → time-dependent potential array |
| Preservation verdict | **NOT_VERIFIED** — physics correctness of time-dependent handling not established |
| Test evidence | `tests/test_split_operator.py` — `test_time_dependent_custom_potential_matches_dipole_drive()` (structural only) |
| Audit evidence | `[code]` — midpoint vs endpoint ambiguity unresolved; no energy-conservation test for time-dependent Hamiltonians |

**Audit implication:** Time-dependent handling is structurally implemented but physically unverified. Energy drift for time-dependent Hamiltonians is an open question.

---

### Row 7: GPU Memory/Residency

| Field | Value |
|---|---|
| Stage 1 capability | `SplitStep3DGPU.step_sequence()` — batch stepping with in-VRAM operator caching |
| Consumer finding | **C07** (GPU solver): no per-step transfer accounting; `step()` transfers state each step (not batched); `step_sequence()` bypasses `step()` for residency but no external tool verifies residency |
| Producer | `SplitStep3DGPU` (split_step_3d_gpu.py:25-140) |
| Input transformation | `psi_gpu` (VRAM-resident wavefunction) + operators (VRAM) → in-step evolution |
| Preservation verdict | **NOT_VERIFIED** — VRAM residency claims unverified externally; host-side serialization hash ≠ GPU-resident array |
| Test evidence | `tests/test_3d_gpu_solver.py` — `test_step_sequence_matches_individual_steps()` (structural; not residency) |
| Audit evidence | `[code]` — GPU cache paths exist but no provenance mechanism for on-GPU state |

**Audit implication:** GPU residency claims require identity-preserving instrumentation, not host-side serialization hashes.

---

## Summary

| Row | Preservation verdict | Audit implication |
|---|---|---|
| 1. GPU execution | LOSSY | Config intent ≠ execution backend |
| 2. Wavefunction init | LOSSY | Initial condition may be discarded |
| 3. Absorbing boundaries | PARTIAL | Structural validity ≠ physical effectiveness |
| 4. Observables | PARTIAL | Implementation ≠ scientific qualification |
| 5. Isosurface rendering | PARTIAL | Geometry ✓, renderer ✗ |
| 6. Time-dependent potentials | NOT_VERIFIED | Physics not established |
| 7. GPU residency | NOT_VERIFIED | Identity-preservation missing |

---

## Investigation Queue: Unresolved Call Sites from `cpd_relationship_graph.json`

The graph reports 771 unresolved call sites. These are **not confirmed defects** — they are `name` resolution failures from AST analysis that need triage. The first 20 are:

| # | Unresolved call | Suspected module | Action |
|---|---|---|---|
| 1 | `quantumlab.config.load_config` | config.py | Verify exists |
| 2 | `quantumlab.core.absorbing_boundary.AbsorbingBoundaryLayer` | absorbing_boundary.py | Verify exists |
| 3 | `quantumlab.core.grid.Grid1D` | grid.py | Verify exists |
| 4 | `quantumlab.core.grid.Grid2D` | grid.py | Verify exists |
| 5 | `quantumlab.core.grid.Grid3D` | grid.py | Verify exists |
| 6 | `quantumlab.core.spectral.coordinates` | spectral.py | Verify exists |
| 7 | `quantumlab.core.spectral.k_squared` | spectral.py | Verify exists |
| 8 | `quantumlab.core.spectral.k_volume_element` | spectral.py | Verify exists |
| 9 | `quantumlab.core.spectral.ndim` | spectral.py | Verify exists |
| 10 | `quantumlab.core.spectral.volume_element` | spectral.py | Verify exists |
| 11 | `quantumlab.core.spectral.wavefunction_class` | spectral.py | Verify exists |
| 12 | `quantumlab.core.spectral.wavevectors` | spectral.py | Verify exists |
| 13 | `quantumlab.core.wavefunction.WaveFunction1D` | wavefunction.py | Verify exists |
| 14 | `quantumlab.core.wavefunction.WaveFunction2D` | wavefunction.py | Verify exists |
| 15 | `quantumlab.core.wavefunction.WaveFunction3D` | wavefunction.py | Verify exists |
| 16 | `quantumlab.observables.current.probability_current` | current.py | Verify exists |
| 17 | `quantumlab.observables.current.angular_momentum_z_expectation` | current.py | Verify exists |
| 18 | `quantumlab.observables.expectation.kinetic_energy_expectation` | expectation.py | Verify exists |
| 19 | `quantumlab.observables.expectation.momentum_expectation` | expectation.py | Verify exists |
| 20 | `quantumlab.observables.expectation.total_energy_expectation` | expectation.py | Verify exists |

**Next step:** Resolve these through static import analysis, then close the open items only after independent verification.

---

## Stage 2 Recommendation

1. **Do not modify upstream yet.** The consumer-producer audit is a read-only traceability layer.
2. **Pin provenance** — DONE (same commit `44f30e30654c...` on both).
3. **Create cross-reference** — DONE (this document).
4. **Stage 2 begins with:** single-satisfaction audit of the traceable chain for one consumer, then scale.
5. **Priority audit targets:** GPU execution, observables, absorbing boundaries, time-dependent potentials.
6. **Do not conflate:** configuration intent (what the user asked for) with execution reality (what the engine did).

---

*This cross-reference was constructed by aligning the capability matrix with the consumer-producer audit at a single upstream revision. Both artifacts are preserved as-is and will be updated when provenance drifts.*
