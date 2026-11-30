# D27.3 Initial-State Reconciliation — Energy Discrepancy Resolved

Generated: 2026-11-27 | D27.3 | |

## Summary

The apparent 0.75 vs 0.625 discrepancy is **resolved by parameter assignment**.
The D27.3 test uses `WaveFunction1D.gaussian(grid, 0.0, 0.5, 1.0)`, which
passes **x0=0.0, k0=0.5, sigma=1.0** (not sigma=0.5).

## The Discrepancy

| Source | Value | Reason |
|--------|-------|--------|
| User analytical formula (k0=0, σ=1.0) | 0.625 | Assumed zero initial momentum |
| D27.3 reported energy | 0.75 | Has initial momentum k0=0.5 |
| Quantumlab computation | 0.75 | Computer agreement at 0.00e+00 |

## Root Cause

The D27.3 test constructs the initial state as:

```python
psi0 = WaveFunction1D.gaussian(grid, 0.0, 0.5, 1.0)
```

The `gaussian` method signature is:

```python
gaussian(cls, grid, x0, k0, sigma)
```

So the call resolves to: **x0=0.0, k0=0.5, sigma=1.0**.

The Gaussian wavefunction:
ψ(x) = exp(-(x-x0)²/(4σ²)) * exp(ik₀x)

| Parameter | Value | Meaning |
|-----------|-------|---------|
| x0 | 0.0 | Wavepacket center |
| k0 | 0.5 | **Initial momentum** (wavevector) |
| sigma | 1.0 | Standard deviation of |ψ|² |

The user's analytical formula assumed **k0=0** (zero initial momentum),
which gives <E> = 0.625. The D27.3 benchmark includes initial momentum
(k0=0.5), which adds kinetic energy.

## Energy Decomposition (k0=0.5, σ=1.0)

| Component | Formula | Value |
|-----------|---------|-------|
| KE from momentum | ħ²k₀²/(2m) | 0.125 |
| KE from width | ħ²/(8mσ²) | 0.125 |
| PE | ½mω²σ² | 0.500 |
| **Total <E>** | | **0.750** |

## Correction Applied to Previous Assessment

The statement "the reported value (~0.75) differs from the ground state
energy (0.5) because the benchmark measures a non-stationary state" was
**correct in direction but incomplete in detail**. The correct explanation:

- The D27.3 benchmark **does** measure a non-stationary state (Gaussian σ=1.0
  is wider than the ground state σ=1/√(2) for n=1 oscillator)
- Additionally, the benchmark includes **initial momentum k0=0.5**
- Both effects contribute to the 0.75 value

## Verification

The quantumlab recomputation matches to 0.00e+00:

| Observable | Reported | Recomputed | Agreement |
|------------|----------|------------|-----------|
| cpu_energy | 0.7499948325323975 | 0.7499948325323975 | 0.00e+00 |
| drift (200 steps) | 5.17e-06 | 5.17e-06 | 0.00e+00 |

## Governing Actions

### Resolve (not discard)

- The D27.3 energy value is reconciled with the analytical decomposition
- The initial state is: σ=1.0, k0=0.5, not σ=0.5, k0=0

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
- Energy conservation evaluated against timestep refinement (not a single
  tolerance value), per recommendation
- Independent physical validation (outside quantumlab)

## Evidence Products

1. `cpd_d273_energy_reconciliation.md` — this file
2. `cpd_independent_recomputation.py` — rerunnable recomputation script
3. `cpd_independent_recomputation.json` — all 8 observables at 0.00e+00
4. `cpd_domain_certification_matrix.md` — updated with Phase 2 results
