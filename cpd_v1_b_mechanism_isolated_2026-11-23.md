# CPD-V1-B — mechanism isolated, diagnosis corrected

**Date:** 2026-11-23 · **Branch:** `remediation/2026-11-20` @ `44f30e3`
**Scope:** discriminating experiment only. **The production detector was not modified.**

---

## 1. The earlier diagnosis was wrong

The prior note attributed the failure to *branch-cut placement on a plaquette leg*. That is
**refuted**. The actual condition is an **exact zero-amplitude vertex**, where the phase is
undefined and `numpy.angle(0)` silently returns `0.0`.

Evidence — vertex amplitudes in the 3×3 block around the core:

| placement | min abs(psi) in block | exact zeros |
|---|---|---|
| node-centred (0.0, 0.0) | **0.0000e+00** | **1** |
| off-node (0.13, 0.07) | 4.2061e-02 | 0 |

At the node the core lands exactly on a grid site, so ψ = 0 there by construction. Off-node,
the nearest sample is 4.2e-02 away from zero. This single difference explains the entire
on/off behaviour, and refinement does not remove it (N=96 fails identically).

## 2. Both symptoms come from that one cause

Raw plaquette circulation summed over the whole grid, versus the true winding from a safe
contour:

| placement | Σ raw circulation / 2π | true winding | symptom |
|---|---|---|---|
| node, s=+1 | **−0.0000** | +1 | charge **lost** |
| node, s=−1 | **−2.0000** | −1 | charge **doubled** |
| off-node, s=+1 | +1.0000 | +1 | correct |
| off-node, s=−1 | −1.0000 | −1 | correct |

The spurious phase injected at the undefined vertex either cancels (s=+1 → 0 detected) or adds
(s=−1 → two plaquettes each q=−1). The antivortex case is worse than a miss: it is a
**non-conserved, double-counted charge**.

Detail of the s=−1 node case — two adjacent plaquettes, both `q=−1`:

```
(31,31) q=-1   (31,32) q=-1     Σ = -2
```

## 3. Five methods compared (CPD-V1-B matrix)

A = production plaquette (called, not copied) · B = complex link-variable circulation ·
C = offset-contour integral · D = joint Re/Im zero localization · E = pseudo-vorticity Jacobian

| case | A (q,n) | B (q, invalid links) | C (q) | D dist | E jac |
|---|---|---|---|---|---|
| T1 node N=64 | **+0, 0** | 1.000, 0 | 1.000 | 0.0000 | +3.11e-01 |
| T2 half-grid N=64 | +1, 1 | 1.000, 0 | 1.000 | 0.0054 | +3.03e-01 |
| T3 node N=96 | **+0, 0** | 1.000, 0 | 1.000 | 0.0000 | +3.15e-01 |
| T4 half-grid N=96 | +1, 1 | 1.000, 0 | 1.000 | 0.0016 | +3.12e-01 |
| T5 arbitrary sub-grid N=128 | +1, 1 | 1.000, 0 | 1.000 | 0.0004 | +3.16e-01 |
| T6 two opposite N=128 | +1, 2 | 1.000, 0 | 1.000 | 0.0826 | +1.74e-01 |
| T7 antivortex N=64 | **−1, 2** | −1.000, 0 | −1.000 | 0.0000 | −3.11e-01 |

**B and C agree everywhere, including the node-centred cases where A fails.** That is the
independent cross-verification the qualification asked for. B avoids the undefined vertex by
geometry (ring at ±2 sites); C samples a circle of radius 1.2 that never touches the zero.

Invalidity handling verified: a contour of radius 0.0 through the exact zero reports
`min|ψ| = 0.000e+00`, 720 zero samples, and is flagged **INVALID** rather than assigned `q = 0`.
No integer is forced from an invalid contour.

## 4. Acceptance

All rows of the research matrix pass for methods B, C, D, E: node-centred +1, off-node +1,
antivortex −1, sub-grid arbitrary offset, two opposite vortices, sign agreement between
contour winding and pseudo-vorticity Jacobian, and explicit INVALID on a zero-crossing contour.

Method A passes only off-node. It is retained unchanged as the **production baseline**.

## 5. Defect register impact

| id | description | status |
|---|---|---|
| `CPD-V1` | node-centred unit vortex reported as charge 0 | **MECHANISM CONFIRMED** (undefined phase at exact zero), symptom reproduced |
| `CPD-V1b` *(new candidate)* | node-centred antivortex yields Σq = −2 for a unit vortex — charge non-conservation / double count | **REPRODUCED**, needs its own register entry |
| — | branch-cut-placement explanation | **REFUTED** |

Both V1 and V1b share one root cause. A fix must therefore satisfy two independent acceptance
conditions, not one: restore charge +1 at the node **and** conserve Σq = −1 for the antivortex.

## 6. Constraints honoured

- No production code changed — `quantumlab/observables/current.py` untouched.
- Baseline detector preserved and still called.
- Alternatives implemented as separate estimators (`cpd_v1_b_phase_defect_verification.py`)
  with explicit provenance; nothing promoted.
- Nothing staged or committed.

## 7. Not established

Winding alone does not prove physical circulation, energy conservation, or correct vortex
dynamics. Only the phase-gradient winding number, measured independently three ways, is
established here. D3 and Gate 2 dispositions are unaffected.

## Files

- `cpd_v1_b_phase_defect_verification.py` — five-method matrix + acceptance (this document's data)
- `cpd_stage1_cpd_v1_reproduction_2026-11-23.md` — superseded on the diagnosis; retained as history
