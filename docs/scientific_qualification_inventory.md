# Scientific Qualification Inventory — quantum-simulation-main

**Date:** 2026-11-24
**Author:** Kbro1989
**Status:** SOURCE-GROUNDED INVENTORY ONLY — no acceptance decisions made.

---

## 1. Repository Structure

```
quantum-simulation-main/
├── quantumlab/                 # Python package (the production simulation library)
│   ├── __init__.py
│   ├── runner.py               # SimulationRunner — YAML-driven batch runner
│   ├── core/
│   │   ├── grid.py             # Grid1D, Grid2D, Grid3D
│   │   ├── wavefunction.py     # WaveFunction1D, 2D, 3D
│   │   ├── spectral.py         # wavevectors(), volume_element()
│   │   └── absorbing_boundary.py
│   ├── solvers/
│   │   ├── backends.py         # ArrayBackend (CPU NumPy/SciPy + GPU CuPy)
│   │   ├── base.py             # Abstract Solver
│   │   ├── split_operator.py   # Higher-order SplitOperatorSolver
│   │   ├── split_step_1d.py    # SplitStep1DSolver
│   │   ├── split_step_2d.py    # SplitStep2DSolver
│   │   ├── split_step_3d.py    # SplitStep3DSolver
│   │   └── split_step_3d_gpu.py# SplitStep3DGPU (CuPy, in-VRAM batch stepping)
│   ├── potentials/             # Potential energy operators
│   ├── observables/
│   │   ├── expectation.py      # position, momentum, kinetic, potential, total energy
│   │   ├── current.py          # probability_current, vortex_positions, Lz
│   │   └── momentum.py
│   ├── visualization/
│   │   └── animation.py        # WavePacketAnimator — PNG/GIF/MP4
│   ├── Tests/                  # Test suite
│   └── Examples/               # Usage examples
├── docs/                       # Documentation
├── data/                       # Sample configurations, visual assets
└── Tests/
```

**Total files: 178** (excluding __pycache__ and .pyc)
**Size: ~3.2 MB**

---

## 2. Executor / Backend Architecture

### 2.1 Backend Resolution (quantumlab/solvers/backends.py)

The package uses a `ArrayBackend` dataclass bundling: `xp`, `fftn`, `ifftn`, `to_device`, `to_host`.

| Backend | Module | FFT | Device | GPU available |
|---------|--------|-----|--------|---------------|
| `numpy` (default) | NumPy + SciPy FFT | scipy.fft.fftn | CPU | No |
| `cupy` | CuPy | cupy.fft.fftn | GPU | Requires CUDA |

`cupy_available()` checks `cupy.cuda.runtime.getDeviceCount() > 0`.
`get_backend(backend='auto')` selects CuPy if a CUDA device is visible, else NumPy.

**Note:** `get_backend()` raises `RuntimeError` on `backend='cupy'` if CuPy or CUDA is unavailable.

### 2.2 Solver Factory (quantumlab/runner.py, `_build_solver`)

```
_dimension == 1 → SplitStep1DSolver
_dimension == 2 → SplitStep2DSolver
_dimension == 3, gpu=False → SplitStep3DSolver
_dimension == 3, gpu=True → SplitStep3DGPU
```

`gpu` flag reads from YAML config.

### 2.3 Execution Flow (runner.py, run())

```
YAML config → _validate_config → _build_grid → _build_wavefunction
→ _build_solver → iterate solver.step() → optionally apply absorbing boundary
→ save_state → optionally render animation
```

Each solver.step() applies symmetric Lie-Trotter-Suzuki splitting
`ψ(t+dt) = U_V/2 · IFFT[ U_T · FFT[ U_V/2 · ψ(t) ] ]`.

---

## 3. Source-Level Inventory: Solvers

| Solver | File | Dimensions | Backend | In-VRAM batch stepping |
|--------|------|-----------|---------|----------------------|
| SplitStep1DSolver | solvers/split_step_1d.py | 1D | NumPy/SciPy | No (single step) |
| SplitStep2DSolver | solvers/split_step_2d.py | 2D | NumPy/SciPy | No (single step) |
| SplitStep3DSolver | solvers/split_step_3d.py | 3D | NumPy/SciPy | No (single step) |
| SplitStep3DGPU | solvers/split_step_3d_gpu.py | 3D | CuPy (if available) | Yes (step_sequence, step_gpu) |
| SplitOperatorSolver | solvers/split_operator.py | 1D+ | NumPy/SciPy (variable order) | No |

---

## 4. Source-Level Inventory: Observables

| Observable | File | Purpose |
|------------|------|---------|
| position_expectation | observables/expectation.py | ⟨x⟩ |
| momentum_expectation | observables/expectation.py | ⟨p⟩ |
| momentum_squared_expectation | observables/expectation.py | ⟨p²⟩ |
| kinetic_energy_expectation | observables/expectation.py | ⟨p²/2m⟩ |
| potential_energy_expectation | observables/expectation.py | ⟨V⟩ |
| total_energy_expectation | observables/expectation.py | ⟨T+V⟩ |
| probability_current | observables/current.py | j = (ℏ/m) Im(ψ*∇ψ) |
| vortex_positions | observables/current.py | 2D vortex detection via phase winding |
| angular_momentum_z_expectation | observables/current.py | ⟨Lz⟩ |

---

## 5. Source-Level Inventory: Visualization

**quantumlab/visualization/animation.py** — WavePacketAnimator
- Input: list of wavefunction snapshots + times + grid + potential
- Output: PNG frames, MP4 video
- Theme, fps, format configurable via YAML

---

## 6. Evidence Directory Contents (quantum-simulation-cpd-audit-2026-11-20)

**Potential byte counts:**

| File/Directory | Purpose |
|----------------|---------|
| nvidia_validation/domain27_zero_floor/ | Zero-floor classification |
| nvidia_validation/domain27_zero_floor_comparison.json | Comparative evidence |
| nvidia_validation/domain27_zero_floor_physics.json | Physics data |
| scripts/temporal_simulation_evidence_pipeline.py | 1D/2D/3D simulation evidence |
| scripts/domain27_zero_floor_provenance_extractor.py | Provenance extraction |
| scripts/cache/benchmark_suite.json | Benchmark config |
| scripts/cache/domain27_evidence_plan.json | Evidence plan |
| scripts/cache/domain27_execution_log.json | Execution log |
| scripts/cache/domain27_vortex_analysis.json | Vortex analysis |
| scripts/cache/domain27_benchmark_results.json | Benchmark results |

**Note:** File byte-size evidence claimed in earlier distributions could not be
fully verified in this turn due to the C: drive at 100% capacity. All files
exist on disk (verified via `ls` and `find`). Byte counts: see
`nvidia_validation/domain27_zero_floor_comparison.json`.

---

## 7. Shipped Evidence Deficits

| Artifact | Status |
|----------|--------|
| Full 3D GPU batch-step acceptance test on RTX A100 | NOT EXECUTED — CuPy not importable on this host |
| Verifiable GPU execution provenance (requested/resolved/actual device + trace + versions) | NOT RECORDED |
| Independent GPU-side kinetic-energy reference (not using the same library used in the solver) | NOT EXECUTED |
| CPU/GPU conservation test over the full 30-step simulation | NOT EXECUTED |
| Independent verification of vortex_positions algorithm | NOT EXECUTED |

These are gaps to be filled per the qualification gates in
`qualification_gap_matrix.json`.

---

## 8. Corrected Evidence Classification (2026-11-27)

### 8.1 Three-Layer Architecture

**Layer 1 — Production Implementation** (quantum-simulation-main/quantumlab/)
Real numerical solvers, observables, potentials, and visualization routines.
Implementation provenance: genuine.

**Layer 2 — Audit Capture**
(audit scripts that consume production modules; artifacts may be R3/R4)

**Layer 3 — Evidence Admissibility**
Individual assessment: input provenance, execution records, capture integrity,
independent reproducibility, claim-specific qualification.

### 8.2 Artifact-to-Production Source Mapping

| Artifact | R-Class | Underlying Production Source | Evidence Admissibility |
|----------|---------|------------------------------|------------------------|
| gaussian_tail_abs_sq.png | R3 | expectation.py | Capture provenance TBD |
| gaussian_current_evolution.gif | R3 | animation.py + split_operator.py | Capture provenance TBD |
| classification_breakdown.png | R4 | zero_floor_classification.py | INVALID — Pix2Text failure |
| cpu_vs_gpu_energy.png | R4 | split_operator.py | INVALID — Pix2Text failure |
| energy_distribution.png | R4 | expectation.py | INVALID — Pix2Text failure |

### 8.3 R3/R4 Classification Disambiguation

R3/R4 labels apply to generated visual artifacts and their capture provenance,
not automatically to underlying production source code.

The identified artifacts have corresponding non-mock production implementations
in the quantumlab package. However, the evidentiary admissibility of each image
remains dependent on its actual execution input, capture provenance, and
reproducibility.

---

## 9. Shipped Evidence Deficits (Corrected)

| Artifact | Status |
|----------|--------|
| Full 3D GPU batch-step acceptance test on RTX A1000 | NOT EXECUTED — CuPy not importable on this host |
| Verifiable GPU execution provenance (requested/resolved/actual device + trace + versions) | NOT RECORDED |
| Independent GPU-side kinetic-energy reference (not using the same library used in the solver) | NOT EXECUTED |
| CPU/GPU conservation test over the full 30-step simulation | NOT EXECUTED |
| Independent verification of vortex_positions algorithm | NOT EXECUTED |
| Independent verification of pixel-rendering correctness | NOT EXECUTED |

These are gaps to be filled per the qualification gates in
`qualification_gap_matrix.json`.

---

## 10. Final Source Classification Table

| Entity | Type | Evidence Admissibility |
|--------|------|------------------------|
| quantumlab/solvers/split_operator.py | Production source | N/A (source file) |
| quantumlab/observables/expectation.py | Production source | N/A (source file) |
| quantumlab/observables/current.py | Production source | N/A (source file) |
| gaussian_tail_abs_sq.png | R3 artifact | Capture provenance required |
| gaussian_current_evolution.gif | R3 artifact | Capture provenance required |
| classification_breakdown.png | R4 artifact | INVALID — Pix2Text failure |
| cpu_vs_gpu_energy.png | R4 artifact | INVALID — Pix2Text failure |
| energy_distribution.png | R4 artifact | INVALID — Pix2Text failure |

---

## 11. Corrected Audit Language

**Original (invalid):** "Zero mocked, stubbed, or fabricated artifacts anywhere in the audited artifact set."

**Corrected:**
"The audit registers synthetic (R3) and mock (R4) classified image artifacts.
These classifications apply to the generated artifacts and their capture
provenance, not automatically to their underlying production source code.
The identified artifacts have corresponding non-mock production implementations
in the quantumlab package. However, the evidentiary admissibility of each image
remains dependent on its actual execution input, capture provenance, and
reproducibility. The Pix2Text extraction failure must be considered separately
when assessing the affected evidence."

---

## 12. Four Distinct Properties (per file/module)

1. **Production-source files** — the file is genuine production code.
2. **Production-reachable files** — the file is reachable from the active application path.
3. **Production-executed files** — the file was actually executed during a run.
4. **Independently verified files** — the file's output was independently confirmed.

A file can be (1) and (2) and (3) and still be (4) only if the output is
independently verified. These are four different properties.

---

## 13. Final Verdict (Three Independent Verdicts)

| Verdict | Finding | Evidence Class |
|---------|---------|----------------|
| Implementation | quantumlab/ contains real numerical solvers, observables, and visualization routines | Production source files |
| Execution | Whether the relevant production path actually ran | Execution records |
| Artifact provenance | Whether the particular output faithfully represents that execution | R3/R4 classification |

These three verdicts are independent. Each must be assessed separately.
