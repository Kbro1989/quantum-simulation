# CPD-V1 — reproduction and CPU/GPU condition split

**Date:** 2026-11-23 · **Branch:** `remediation/2026-11-20` @ `44f30e3`
**Defect:** `CPD-V1` — winding reported as zero on a node-placed core
**Producer:** `quantumlab/observables/current.py:71-78` (`vortex_positions`)
**Consumer:** `domain25_vortices/domain25_vortices.py:121`
**Status:** REPRODUCED (test-first). No fix applied yet.

## Measurement definition (stated before use)

The winding number of a 2-D wavefunction about a closed curve C enclosing the core is

    q = (1 / 2π) ∮_C ∇φ · dl ,   φ = arg ψ

equal to the sum of wrapped phase increments around C. The reference computes exactly that by
sampling ψ (bilinear interpolation) on a circle of radius 1.2 and summing wrapped increments.
It does **not** reuse the production plaquette formula, so it cannot inherit the defect.

Test state: ψ = (x−cx + i(y−cy))·exp(−r²/2), normalised — an exact unit-winding vortex.

## CPU condition (numpy, host arrays)

| case | contour q | detector q | positions | verdict |
|---|---|---|---|---|
| node-centred core, N=64 | 1.0000 | 0 | 0 | **MISMATCH** |
| off-node core (0.13, 0.07), N=64 | 1.0000 | 1 | 1 | OK |
| node-centred core, N=96 | 1.0000 | 0 | 0 | **MISMATCH** |
| off-node core (0.13, 0.07), N=96 | 1.0000 | 1 | 1 | OK |

`RESULT: FAIL — 2 case(s)`

Refinement does not help: the failure persists at N=96, so it is a placement property, not a
resolution limit.

## GPU condition (CuPy, ψ produced by `SplitStep3DGPU`)

| | value |
|---|---|
| backend | `cupy` |
| device | NVIDIA RTX A1000 6GB Laptop GPU, driver 597.06 |
| cupy | 14.2.0 |
| evolution | 6 steps, dt=0.01, ZeroPotential (V=0), slice z-index 24 (z=0.0000) |
| contour q | 1.0000 |
| detector q | 1 |
| positions | 1 |

`RESULT: PASS`

## Reading — this is a measure-zero placement sensitivity, not a resolution bug

The two conditions differ in one respect only: the analytic CPU state puts the core **exactly**
on a grid node; the GPU-evolved state carries float64 round-off from the FFT propagation, so the
core sits microscopically off-node. That difference flips the result.

Mechanism: with the core exactly on a node, one leg of the plaquette straddles a branch cut and
the four wrapped phase increments no longer sum to a multiple of 2π, so `np.rint(∮/2π)` yields
0 instead of ±1. Any perturbation — physical noise, a coarser mask, a different backend — moves
the cut off the leg and hides the failure. A defect that disappears under perturbation must be
tested at the exact placement, which is what `cpd_stage1_test_cpd_v1.py` pins.

**Consequence for the fix:** robustness must be established at exact node placement, not merely
on generic states. A fix that passes only because evolved states are perturbed would be a false
pass.

## Not established

Zero winding does **not** by itself imply zero physical circulation — that would require a
circulation measurement independent of the phase-gradient definition. Only the winding number
as defined above is measured here.

## Hypothesis the fix must verify

> For a unitary wavefunction with a single unit vortex, the quadrature of the phase gradient
> around any closed curve enclosing the core equals 2πq, independent of plaquette geometry. Any
> detector reporting q = 0 under the phase-gradient method while the quadrature carries ≈1 is a
> discretisation branch-cut defect, not a physics defect.

## Files

- `cpd_stage1_test_cpd_v1.py` — independent-reference reproduction (CPU, exact placement)
- `cpd_stage1_test_cpd_v1_gpu.py` — GPU-produced-state variant (`UNAVAILABLE` exit 2 when CuPy absent)
