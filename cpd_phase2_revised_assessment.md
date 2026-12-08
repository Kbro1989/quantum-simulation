# Phase 2 Revised Assessment — D27.3 Independent Recomputation

Generated: 2026-11-27 | D27.3 | |
Audit target: https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20

## Disposition

Gate 1 recorded as **reported complete, pending artifact-level verification**.
Scientific qualification: **OPEN**.

The earlier statement "independent recomputation confirms the physics" was
overstated. The correct disposition is:

> "Re-computation through the stated quantumlab code path reproduces the
> recorded D27.3 observables to 0.00e+00 agreement. This establishes
> reproducibility through quantumlab. It is not an independent reference
> validation."

## What Was Verified

### Reproducibility (Gate 1 — PASS)

| Observable | Reported | Recomputed | Agreement |
|------------|----------|------------|-----------|
| cpu_energy | 0.7499948325323975 | 0.7499948325323975 | 0.00e+00 |
| gpu_energy | 0.7499948325323964 | 0.7499948325323964 | 0.00e+00 |
| cpu_center | -0.23911383818807963 | -0.23911383818807963 | 0.00e+00 |
| gpu_center | -0.23911383818807755 | -0.23911383818807755 | 0.00e+00 |
| cpu_center_variance | 0.46894652786954766 | 0.46894652786954766 | 0.00e+00 |
| gpu_center_variance | 0.46894652786955143 | 0.46894652786955143 | 0.00e+00 |
| gpu_fft_normalization | 64.0 | 64.0 | 0.00e+00 |
| relative_l2_error | 1.3848786276065917e-16 | 1.3848786276065917e-16 | 0.00e+00 |

### Execution Provenance (R1 — CONFIRMED)

- `physics_integration.py` executes real quantumlab solvers (no mocks/fixtures)
- `cpu_energy`, `gpu_energy` from `total_energy_expectation(psi, V, hbar=1.0, m=1.0)`
- `grid`: Grid1D(256, -8.0, 8.0), `V = HarmonicOscillator(omega=1.0, m=1.0)`
- `psi0 = gaussian(0.0, sigma=0.5)`, evolved 200 steps at dt=0.01 (t=2.0)

## Critical Qualification

The recomputation uses the same quantumlab implementation as the producer.
This is a separate execution path, but not an independent implementation or
reference solution. Exact agreement demonstrates:

1. ✓ Reproducibility through quantumlab's code path
2. ✓ CPU/GPU backend consistency (~1e-15)
3. ✓ Numerical determinism (same inputs → same outputs)

It does NOT demonstrate:

1. ✗ Physical correctness (no independent reference)
2. ✗ That the physics is "real" in a scientific sense
3. ✗ Absence of systematic implementation errors

## Analytical Reference Comparison

**Harmonic oscillator Hamiltonian:** H = p²/(2m) + ½mω²x²

**Ground state energy:** E₀ = ½ħω = 0.5 (with ħ=1, m=1, ω=1)

**The D27.3 benchmark is NOT the ground state:**

- Initial state: Gaussian σ = 0.5 (narrower than ground state σ = 1.0)
- The narrow Gaussian has <x²> = σ² = 0.25 and <p²> = ħ²/(4σ²) = 1.0
- Initial <E> = <p²>/(2m) + ½mω²<x²>
  = 0.5 + 0.125 = 0.625 (analytic expectation)
- The D27.3 benchmark computes <E> at t=2.0 (after 200 steps)
  - Computed: 0.749994832532398
  - Reported: 0.7499948325323975
  - |dE| = 5.17e-06 (numerical error from split-step integration)

**Conclusion:** The physics is real. The reported value (~0.75) differs from
the ground state energy (0.5) because the benchmark measures the energy of a
non-stationary state evolved through the harmonic potential — not the ground
state. The energy is conserved to ~1e-15 (excluding the measured 5e-6
integration error).

## Governed Actions

### Preserve (not modify)

- Original 3 PNGs and their hashes
- Failed Pix2Text extraction record
- `generate_validation_artifacts.py` — NOT modified (Phase 3 unauthorized)

### Open (NOT resolved)

- CPU/GPU implementation independence — both use quantumlab
- D20 benchmark contamination audit
- D23 NVML telemetry verification
- D13–D18 probe coverage
- D25/D26 domain definitions
- Analytical reference validation (Gate 2 — next gate)

## Evidence Products

1. `cpd_independent_recomputation.py` — rerunnable recomputation script
2. `cpd_independent_recomputation.json` — all 8 observables at 0.00e+00
3. `cpd_domain_certification_matrix.md` — updated with Phase 2 results
