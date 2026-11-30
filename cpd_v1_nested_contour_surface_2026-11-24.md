# CPD-V1 nested-contour consistency surface (new verification, not recovered work)

**Date:** 2026-11-23 · **Status:** NEW verification surface · **Scope:** audit
repo only — observation layer, not a producer fix.

This file documents a check that belongs to the *audit evaluation layer*, not
to `quantumlab/observables/current.py`. It is introduced here because the audit
needs an independent way to ask "does the producer's detected charge field
accumulate zero net winding in a zero-free annulus?" — a question the single
plaquette estimator cannot answer.

## 1. Why it exists

The single plaquette estimator measures charge *locally*. It cannot tell the
difference between "no core enclosed by the annulus" and "one vortex of charge +
1 and one of charge -1 both enclosed". Nested contours disambiguate the two:

- If no zero of the field lies in the annulus between two nested, valid
  contours, their winding numbers must agree.
- If the winding changes, the annulus contains a net topological contribution
  and the change must be recorded — never rounded away.
- If a contour passes through an exact zero, the result is `INVALID`: no integer
  is forced from it.
- A vortex–antivortex pair can have zero net winding when both cores are
  enclosed. Equal outer-contour winding therefore does **not** prove that no
  cores exist; it proves the enclosed charges cancelled.

## 2. Convention

For a closed contour C and a waveform ψ:

\\[ W(C) = \\frac{1}{2\\pi}\\oint_C d\\arg\\psi = \\frac{1}{2\\pi i}\\oint_C \\frac{d\\psi}{\\psi} \\]

Implementation: `contour_winding_ref()` in `cpd_v1_evaluator_contract.py` samples
the complex field by bilinear interpolation on a circle of `npts=720` points,
wraps the phase increments, and returns `(winding, min_amp, zero_samples)` where
`zero_samples` counts samples with `|psi| == 0` exactly. `boundary_valid` is
`zero_samples == 0`.

## 3. Contract for the surface

Given `radii = [r1, r2, r3]` (nested, `r1 < r2 < r3`) and a centre `(cx, cy)`:

1. Compute `W(ri)` and `boundary_valid(ri)` for each radius.
2. A contour with `zero_samples > 0` is `INVALID`; its winding must not be
   compared with any other contour.
3. If `boundary_valid(r_a)` and `boundary_valid(r_b)` hold and `W(ra) != W(rb)`
   beyond `1e-6`, the annulus `[ra, rb]` contains a net topological
   contribution: report `INCONSISTENT` with the measured difference.
4. If all valid contours agree, report `consistent` with the signed winding.

## 4. Status of this surface

- Implemented in `cpd_v1_evaluator_contract.py` as
  `nested_contour_consistency(wf, radii, cx, cy)` and
  `contour_winding_ref(...)` (the singularity-aware reference).
- Exercised by `test_nested_contour_consistency()` in
  `cpd_v1_field_adversarial_tests.py`.
- Verified against the current upstream producer for a single-node-core state:
  720-point nested contours agree, `consistent`.
- It is a **separate verification surface** and does not replace core
  localization or multiplicity checks (per the directive).

## 5. Evidence

Frozen before-state: `evidence/cpd_v1_before_upstream_2026-11-24.json`.
Fresh output after any upstream producer change must be appended as a follow-up
artifact with the same provenance keys.
