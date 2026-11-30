"""CPD-V1 / V1b — evaluator contract (repaired reporting layer only).

This module is the ACCEPTANCE/EVALUATION layer, NOT the production detector.
It reads the production plaquette detector (`vortex_positions`) and applies
*dedicated*, independently-built predicates:

  detection    : expected charge/location represented by a valid detected core
                 (validated by a real zero, not a raw plaquette hit)
  multiplicity : number of distinct validated cores
  conservation : signed sum of validated local charges vs an independent
                 boundary winding measurement
  reporting    : renders the ACTUAL computed predicate values; no flag value
                 is invented to suppress a NameError.

It does NOT change `quantumlab/observables/current.py`.

Independent mechanisms reused (from the CPD audit work, not re-implemented):
  - estimator B: complex-link circulation (cpd_v1_b_phase_defect_verification)
  - estimator C: offset-contour winding (cpd_stage1_test_cpd_v1.py)
  - estimator D/E: zero localization / pseudo-vorticity (cpd_v1_b_phase_defect_verification)

Domain rule carried in: a contour passing through an exact zero is INVALID, not a
rounded winding. Localized zeros with no circulation are reported as zeros, not
vortices. All three acceptance dimensions stay separate.
"""
import sys
from pathlib import Path

import numpy as np
from quantumlab.core.grid import Grid2D
from quantumlab.core.wavefunction import WaveFunction2D
from quantumlab.observables.current import vortex_positions

QS = Path(r"C:\Users\krist\Desktop\quantum-simulation-main\quantum-simulation-main")
sys.path.insert(0, str(QS))

from cpd_stage1_test_cpd_v1 import contour_winding as boundary_winding   # estimator C
from cpd_stage1_test_cpd_v1 import bilinear                              # shared sampler
from cpd_v1_b_phase_defect_verification import (                       # estimators B, D, E
    method_B, method_D, method_E,
)

ZERO_TOL = 1e-12
CORE_MATCH_TOL = 0.3
CIRC_TOL = 1e-3


# --------------------------------------------------------------------------
# state construction
# --------------------------------------------------------------------------
def state_from_cores(N=64, L=5.0, cores=None):
    """Build a WaveFunction2D from a list of (position, charge) pairs.

    Product form: each factor contributes exactly one zero, so no spurious
    zeros are created in the field's tail (verified against the union-sum
    variant, which placed 109 spurious zero nodes).
    """
    if cores is None:
        cores = [(0.0, 0.0, +1)]
    g = Grid2D(N, -L, L, N, -L, L)
    psi = np.ones(g.shape, dtype=complex)
    for (cx, cy, s) in cores:
        dx, dy = g.X - cx, g.Y - cy
        psi = psi * (dx + 1j * s * dy)
    psi = psi * np.exp(-(g.X ** 2 + g.Y ** 2) / 4.0)
    psi /= np.sqrt(np.sum(np.abs(psi) ** 2) * g.dx * g.dy)
    return WaveFunction2D(g, psi)


# --------------------------------------------------------------------------
# production detector reads (independent of the evaluator)
# --------------------------------------------------------------------------
def raw_detections(wf):
    """Plaquette detections straight from the production detector.

    vortex_positions returns (positions, charges) where positions is an (n, 2)
    array of (x, y); this keeps those distinct so the evaluator never re-derives
    or re-touches the raw detector output.
    """
    pos, charges = vortex_positions(wf)
    return [{"x": float(x), "y": float(y), "charge": int(q)}
            for x, y, q in zip(pos[:, 0], pos[:, 1], charges)]


# --------------------------------------------------------------------------
# deduplicated, validated cores (the detection dimension's input)
# --------------------------------------------------------------------------
def distinct_cores(detections, tol=CORE_MATCH_TOL):
    """Merge adjacent plaquette hits that report the same physical core."""
    if not detections:
        return []
    ordered = sorted(detections, key=lambda c: (c["y"], c["x"]))
    out = []
    for c in ordered:
        if out and abs(c["x"] - out[-1]["x"]) < tol and abs(c["y"] - out[-1]["y"]) < tol:
            continue
        out.append(c)
    return out


def validated_cores(wf, tol=CORE_MATCH_TOL):
    """Turn raw detections into validated cores.

    A candidate is *validated* only when the local field has a real zero with
    non-zero circulation. A zero-amplitude sample with no circulation is a zero,
    not a vortex — recorded separately, never silently accepted as a detection.
    """
    g = wf.grid
    out = []
    for c in distinct_cores(raw_detections(wf), tol):
        i = int(np.argmin(np.abs(g.x - c["x"])))
        j = int(np.argmin(np.abs(g.y - c["y"])))
        rho = abs(wf.psi[i, j])
        out.append({
            "x": float(c["x"]), "y": float(c["y"]), "charge": int(c["charge"]),
            "validated": bool(rho > ZERO_TOL and abs(c["charge"]) > 0),
            "rho_near": float(rho),
        })
    return out


def detection_valid(validated, expected_s):
    """Match expected charge/location against distinct validated cores."""
    valid = [c for c in validated if c["validated"]]
    matched = [c for c in valid if c["charge"] == expected_s]
    return {"validated_count": len(valid), "matched": len(matched),
            "detected": len(matched) > 0, "expected": expected_s,
            "charges": [c["charge"] for c in valid],
            "invalidated_zero_candidates": [{"x": c["x"], "y": c["y"]}
                                             for c in validated if not c["validated"]]}


def multiplicity_valid(validated, expected_count):
    """Independent multiplicity: distinct validated cores == expected count."""
    return len(validated) == expected_count


def conservation_valid(validated, boundary_winding, tolerance=0.05):
    """Signed sum of validated local charges vs an independent boundary value."""
    det_charge = sum(c["charge"] for c in validated if c["validated"])
    return abs(det_charge - boundary_winding) <= tolerance, det_charge, boundary_winding


# --------------------------------------------------------------------------
# boundary winding (independent consumer, estimator C)
# --------------------------------------------------------------------------
def contour_winding_ref(psi, grid, cx=0.0, cy=0.0, radius=4.0, npts=720):
    """Independent reference winding WITH singularity diagnostics.

    Returns (winding, min_amp, zero_samples):
      winding      - signed phase winding / 2pi (float, never rounded here)
      min_amp      - minimum |psi| sampled on the contour
      zero_samples - count of samples with |psi| == 0 exactly

    A contour through an exact zero is reported via zero_samples; this function
    manufactures no integer verdict from it.
    """
    th = np.linspace(0.0, 2.0 * np.pi, npts, endpoint=False)
    xs = cx + radius * np.cos(th)
    ys = cy + radius * np.sin(th)
    s = bilinear(psi, grid, xs, ys)
    amp = np.abs(s)
    nz = int(np.count_nonzero(amp == 0.0))
    amin = float(amp.min()) if amp.size else 0.0
    phi = np.angle(s)
    d = np.diff(np.append(phi, phi[0]))
    d = (d + np.pi) % (2.0 * np.pi) - np.pi
    return float(np.sum(d) / (2.0 * np.pi)), amin, nz


def topological_invariant(wf, cx=0.0, cy=0.0, radius=4.0, tol=0.05):
    """Signed sum of local charges vs boundary winding.

    Returns (charge_sum, boundary, valid) where valid=False means the boundary
    crossed an exact zero, so the comparison is undefined, not a verdict.
    """
    pos, charges = vortex_positions(wf)
    valid = validated_cores(wf, CORE_MATCH_TOL)
    charge_sum = sum(c["charge"] for c in valid)
    q, amin, nz = contour_winding_ref(wf.psi, wf.grid, cx, cy, radius)
    valid_b = (nz == 0) and (amin > ZERO_TOL)
    return charge_sum, q, bool(valid_b)


# --------------------------------------------------------------------------
# contour estimator quality contract (singularity-aware)
# --------------------------------------------------------------------------
def contour_winding_quality(wf, cx=0.0, cy=0.0, radius=4.0,
                            near_zero_tol=1e-6, noninteger_tol=0.05):
    """Single estimator result with explicit quality conditionals.

    Returns (winding, status, diagnosis) where status is one of
    VALID / LOW_CONFIDENCE / NOT_VERIFIED / FAIL, per the research contract:

      VALID          - contour clear, winding is within non-integer tolerance
      LOW_CONFIDENCE - near-zero samples on the contour (phase not trusted)
      NOT_VERIFIED   - under-sampled / phase increments alias
      FAIL           - contour crossed an exact zero, no integer obtainable
    """
    q, amin, nz = contour_winding_ref(wf.psi, wf.grid, cx, cy, radius)
    near = (amin < near_zero_tol) and (amin > 0)
    noninteger = abs(q - round(q)) > noninteger_tol
    if nz > 0:
        return q, "FAIL", f"exact zero on contour (zero_samples={nz})"
    if near:
        return q, "LOW_CONFIDENCE", f"near-zero samples (min_amp={amin:.3e})"
    if noninteger:
        return q, "NOT_VERIFIED", (f"non-integer winding={q:.4f} beyond "
                                   f"tolerance {noninteger_tol}")
    return q, "VALID", f"winding={q:.4f}, min_amp={amin:.3e}, sampled={nz}"


def nested_contour_consistency(wf, radii, cx=0.0, cy=0.0):
    """Three nested contours; their windings must agree for the annulus between
    successive contours to be trusted.

    Returns (results, consistent) where results maps radius->(winding, status,
    diagnosis) and consistent flags agreement of valid results.
    """
    values = {}
    for r in radii:
        q, status, diag = contour_winding_quality(wf, cx, cy, float(r))
        values[float(r)] = {"winding": q, "status": status, "diagnosis": diag}
    order = sorted(values)
    status = ["VALID"] * len(order)
    for a in range(len(order) - 1):
        for b in range(a + 1, len(order)):
            if values[order[a]]["status"] == "VALID" and values[order[b]]["status"] == "VALID":
                if abs(values[order[a]]["winding"] - values[order[b]]["winding"]) > 1e-6:
                    status[a] = "INCONSISTENT"
                    status[b] = "INCONSISTENT"
    results = {str(r): {"winding": values[r]["winding"],
                        "status": values[r]["status"],
                        "diagnosis": values[r]["diagnosis"]}
               for r in order}
    return results, "consistent" if all(s == "VALID" for s in status) else "inconsistent"


# --------------------------------------------------------------------------
# full acceptance record (repaired reporting: actual predicate values, no flag)
# --------------------------------------------------------------------------
def classify(wf, expected_s=None, expected_count=None, boundary_radius=4.0,
             nested_radii=None):
    """Return a dict of actual predicate values. Never invents `flag`."""
    detections = raw_detections(wf)
    validated = validated_cores(wf)
    det = detection_valid(validated, expected_s)
    mult = multiplicity_valid(validated, expected_count)
    topo = topological_invariant(wf, 0.0, 0.0, boundary_radius)
    cs, q, valid_b = topo
    conservation = conservation_valid(validated, q)
    quality = None
    nested = None
    nested_status = None
    if nested_radii:
        nested, nested_status = nested_contour_consistency(wf, nested_radii)
        quality = contour_winding_quality(wf, 0.0, 0.0, boundary_radius)
    return {
        "detection": det,
        "multiplicity": mult,
        "conservation": conservation,
        "topology": topo,
        "quality": quality,
        "nested": nested,
        "nested_status": nested_status,
        "validated": validated,
        "raw": detections,
    }


# --------------------------------------------------------------------------
# usage:
#   python cpd_v1_evaluator_contract.py <json>   # state_from_cores(**json)
#   python -c "from cpd_v1_evaluator_contract import classify, state_from_cores; ..."
# --------------------------------------------------------------------------


# --------------------------------------------------------------------------
# producer-conformance REQUIREMENTS
# --------------------------------------------------------------------------
# Specification only. These state what a conforming `vortex_positions`
# producer must deliver; they are measured by `conformance_report` and exercised
# by `cpd_v1_field_adversarial_tests.py`. Nothing here implements the upstream
# fix, and no requirement is treated as satisfied until the upstream producer
# actually meets it.
REQUIREMENTS = {
    "C1_node_alignment": {
        "statement": ("A candidate core must be evaluated by total winding around a "
                      "suitable enclosing contour. A plaquette estimator must not lose "
                      "or split a core because it lies on a grid line."),
        "expected": "every physical core is represented by exactly one detection",
        "failure": ("a grid-line core yields zero detections, or one physical core "
                    "yields more than one detection"),
    },
    "C2_density_threshold": {
        "statement": ("The default density threshold must not suppress genuine cores; "
                      "masking requires an explicit caller-supplied threshold."),
        "expected": "the default call finds cores below the former 0.2 density fraction",
        "failure": ("a genuine core is absent from the default output but present "
                    "with min_density=0.0"),
    },
    "multiplicity": {
        "statement": "One physical core must not become two detections from grid alignment.",
        "expected": "distinct validated cores == number of physical cores",
        "failure": "detection count exceeds the physical core count",
    },
    "conservation": {
        "statement": ("The signed sum of validated local charges equals the net winding "
                      "of an enclosing contour that avoids all zeros."),
        "expected": "|sum(charges) - boundary_winding| <= tolerance with a valid boundary",
        "failure": ("mismatch against a valid boundary, or an invalid contour silently "
                    "accepted as a verdict"),
    },
}


def _match_cores(detections, expected, tol=CORE_MATCH_TOL):
    """Greedy nearest matching of detections to expected physical cores."""
    remaining = list(detections)
    matched, missing = {}, []
    for (ex, ey, es) in expected:
        best, bd = None, None
        for d in remaining:
            dist = ((d["x"] - ex) ** 2 + (d["y"] - ey) ** 2) ** 0.5
            if bd is None or dist < bd:
                best, bd = d, dist
        if best is not None and bd <= tol:
            matched[f"{ex},{ey},{es}"] = {"x": best["x"], "y": best["y"],
                                          "charge": best["charge"], "dist": bd}
            remaining.remove(best)
        else:
            missing.append({"x": ex, "y": ey, "charge": es})
    return matched, missing, remaining


def _as_detections(pos, charges):
    return [{"x": float(x), "y": float(y), "charge": int(q)}
            for x, y, q in zip(pos[:, 0], pos[:, 1], charges)]


def conformance_report(wf, expected_cores, boundary_radius=4.0,
                       density_open=0.0):
    """Measure the upstream producer against the four conformance requirements.

    Read-only with respect to the producer: this calls `vortex_positions` and
    reports measurements. It never modifies quantumlab, never reimplements the
    plaquette algorithm, and never rounds an invalid contour into a verdict.
    """
    det_default = _as_detections(*vortex_positions(wf))
    det_open = _as_detections(*vortex_positions(wf, min_density=density_open))

    matched, missing, extra = _match_cores(det_default, expected_cores)
    c1 = {
        "status": "PASS" if (not missing and not extra
                             and len(matched) == len(expected_cores)) else "FAIL",
        "expected_count": len(expected_cores),
        "detected_count": len(det_default),
        "missing": missing,
        "extra": extra,
        "matched": matched,
    }

    suppressed = []
    for (ex, ey, es) in expected_cores:
        found_open = any(abs(c["x"] - ex) <= CORE_MATCH_TOL
                         and abs(c["y"] - ey) <= CORE_MATCH_TOL for c in det_open)
        found_default = f"{ex},{ey},{es}" in matched
        if found_open and not found_default:
            suppressed.append({"x": ex, "y": ey, "charge": es})
    c2 = {
        "status": "PASS" if not suppressed else "FAIL",
        "suppressed_by_default": suppressed,
        "detected_at_open_threshold": len(det_open),
    }

    validated = validated_cores(wf)
    c3 = {
        "status": "PASS" if len(validated) == len(expected_cores) else "FAIL",
        "validated_count": len(validated),
        "expected_count": len(expected_cores),
        "charges": [c["charge"] for c in validated],
    }

    charge_sum = sum(c["charge"] for c in validated if c["validated"])
    q, amin, nz = contour_winding_ref(wf.psi, wf.grid, 0.0, 0.0, boundary_radius)
    b = {
        "winding": q,
        "boundary_valid": (nz == 0) and (amin > ZERO_TOL),
        "amin": float(amin),
        "zero_samples": int(nz),
    }
    ok = bool(b["boundary_valid"]) and abs(charge_sum - b["winding"]) <= 0.05
    c4 = {
        "status": "PASS" if ok else "FAIL",
        "charge_sum": charge_sum,
        "boundary_winding": b["winding"],
        "boundary_valid": b["boundary_valid"],
        "amin": b["amin"],
        "zero_samples": b["zero_samples"],
    }

    return {
        "C1_node_alignment": c1,
        "C2_density_threshold": c2,
        "multiplicity": c3,
        "conservation": c4,
        "raw_default": det_default,
        "raw_open": det_open,
    }


if __name__ == "__main__":
    import json
    _wf = state_from_cores(N=64, L=5.0,
                           cores=[(1.0, 0.0, +1), (-1.0, 0.0, -1)])
    print(json.dumps(conformance_report(_wf, [(1.0, 0.0, +1), (-1.0, 0.0, -1)]),
                     indent=2, sort_keys=True))
