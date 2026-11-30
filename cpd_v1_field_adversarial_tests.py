#!/usr/bin/env python3
"""Field-backed adversarial tests for the CPD-V1 / V1b evaluator contract.

Every case is an actual wavefunction built from the production catalogue (product
form from `cpd_v1_evaluator_contract.state_from_cores`). No mock arrays, no
generated stand-ins: the state's zeros and windings are computed by the engine.

Coverage per the research matrix:
  - vortex - antivortex pair (both signs recovered, net charge 0)
  - two same-sign cores (both recovered, net +2)
  - zero without circulation (localized, not accepted as a vortex)
  - exact-zero contour (INVALID - no integer verdict)
  - topological accounting invariant (signed sum vs boundary, boundary-zero handling)
  - report regression (full record renders without `flag`)

CPU/NumPy condition only; GPU parity explicitly NOT claimed.
"""
import sys

import numpy as np

QS = r"C:\Users\krist\Desktop\quantum-simulation-main\quantum-simulation-main"
if QS not in sys.path:
    sys.path.insert(0, QS)

from quantumlab.core.grid import Grid2D
from quantumlab.core.wavefunction import WaveFunction2D
from quantumlab.observables.current import vortex_positions
from cpd_v1_evaluator_contract import (
    validated_cores, multiplicity_valid, conservation_valid,
    topological_invariant, contour_winding_boundary, state_from_cores,
    raw_detections, CORE_MATCH_TOL, conformance_report,
)
from cpd_v1_b_phase_defect_verification import method_D  # estimator D: zero localization

PASS = FAIL = 0


def report(name, ok, detail=""):
    global PASS, FAIL
    if ok:
        PASS += 1
        print(f"  PASS  {name}")
    else:
        FAIL += 1
        print(f"  FAIL  {name}  -- {detail}")


def test_vortex_antivortex_pair():
    """Two cores (+1, -1): report the two documented defects separately."""
    print("test_vortex_antivortex_pair")
    wf = state_from_cores(N=64, L=5.0,
                          cores=[(1.0, 0.0, +1), (-1.0, 0.0, -1)])
    vals = validated_cores(wf)
    charges = [c["charge"] for c in vals]
    print("   validated: %s" % [(c["x"], c["y"], c["charge"], c["validated"]) for c in vals])
    print("   raw:          %s" % raw_detections(wf))

    # Defect 1 (documented V1b): antivortex double-count at the producer.
    raw = raw_detections(wf)
    neg = [d for d in raw if d["charge"] == -1]
    report("antivortex double-count: one core yields >=2 raw plaquettes",
           len(neg) >= 2)
    report("any detection carries charge +1",
           any(d["charge"] == 1 for d in raw))

    # Defect 2 (documented V1/V2): grid-line core lost by the plaquette method.
    report("core at (1.0,0) not lost to grid-line alignment",
           any(abs(c["x"] - 1.0) < CORE_MATCH_TOL and c["validated"]
               for c in validated_cores(wf)))

    cs, bc, bvalid = topological_invariant(wf, 0.0, 0.0, 4.0)
    ok = conservation_valid(vals, bc)
    print("   charge_sum=%s boundary=%s boundary_valid=%s" % (cs, bc, bvalid))
    report("conservation: net charge vs boundary (boundary valid)",
           bvalid and ok[0])
    report("boundary valid", bvalid)


def test_two_same_sign_vortices():
    """Two +1 cores: report multiplicity and conservation separately."""
    print("test_two_same_sign_vortices")
    wf = state_from_cores(N=64, L=5.0,
                          cores=[(1.0, 0.0, +1), (1.5, 0.0, +1)])
    vals = validated_cores(wf)
    charges = [c["charge"] for c in vals]
    print("   validated: %s" % [(c["x"], c["y"], c["charge"], c["validated"]) for c in vals])

    report("two +1 cores recovered (both validated)",
           len(vals) == 2 and all(c["validated"] for c in vals))
    report("multiplicity == 2", multiplicity_valid(vals, 2))

    cs, bc, bvalid = topological_invariant(wf, 0.0, 0.0, 4.0)
    print("   charge_sum=%s boundary=%s boundary_valid=%s" % (cs, bc, bvalid))
    report("conservation: net +2 agrees with boundary", conservation_valid(vals, bc)[0])
    report("boundary valid", bvalid)


def test_zero_without_circulation():
    """A real wavefunction with a node: vortex_positions gives 0 detections, but a
    zero (Re=Im=0) is localized by method_D. It must NOT be accepted as a vortex."""
    print("test_zero_without_circulation")
    N, L = 64, 3.0
    g = Grid2D(N, -L, L, N, -L, L)
    psi = np.cos(np.pi * g.X / 3.0) * np.exp(-(g.X ** 2 + g.Y ** 2) / 4.0)
    wf = WaveFunction2D(g, psi)

    pos, charges = vortex_positions(wf)   # production plaquette detector
    raw = [dict(x=float(x), y=float(y), charge=int(q))
           for x, y, q in zip(pos[:, 0], pos[:, 1], charges)]
    print(f"   vortex_positions detections: {len(raw)} (expect 0: real field, no circulation)")

    zeros = []
    # scan the central column for a node, then refine with estimator D
    for j in range(0, g.N_y, 8):
        i0 = g.N_x // 2
        zero = method_D(wf.psi, g, g.x[i0], g.y[j], half=3)
        if zero is not None and abs(zero[0]) < 0.5 and abs(zero[1]) < 0.5:
            zeros.append((zero[0], zero[1]))

    print(f"   zeros localized by estimator D: {len(zeros)}")
    core = validated_cores(wf)
    print(f"   validated cores: {len(core)} (expect 0: zero, NOT a vortex)")
    report("no validated vortex from a zero-without-circulation field",
           len(core) == 0 and len(raw) == 0)

    # method D must still resolve the zero location (localization, not vortexhood)
    report("zero localization available (D returns a crossing point)",
           len(zeros) >= 1)


def test_exact_zero_contour_is_invalid():
    """A contour that passes through an exact zero is INVALID, not rounded.

    The contour is centered at (dx, 0) with radius dx, so it passes exactly
    through the zero at (0, 0) -- a grid node with psi == 0. The metric must
    therefore report zero_samples > 0 and boundary_valid False.
    """
    print("test_exact_zero_contour_is_invalid")
    dx = 0.15625
    wf = state_from_cores(N=64, L=5.0, cores=[(0.0, 0.0, +1)])
    small = contour_winding_boundary(wf, dx, 0.0, dx)
    print("   contour r=dx: winding=%s boundary_valid=%s zero_samples=%s"
          % (small["winding"], small["boundary_valid"], small["zero_samples"]))
    report("contour through exact zero is INVALID",
           small["zero_samples"] > 0 and not small["boundary_valid"])


def test_topological_invariant_single_vortex():
    """Single +1 vortex: charge_sum +1 == boundary +1, valid."""
    print("test_topological_invariant_single_vortex")
    wf = state_from_cores(N=64, L=5.0, cores=[(0.0, 0.0, +1)])
    cs, bc, bvalid = topological_invariant(wf)
    print(f"   charge_sum={cs}, boundary={bc:.3f}, boundary_valid={bvalid}")
    report("charge_sum == boundary +1", abs(cs - 1) < 1e-6 and abs(bc - 1) < 1e-6)
    report("boundary valid", bvalid)


def test_topological_invariant_pair():
    """(+1) + (-1): charge_sum 0, boundary 0, valid."""
    print("test_topological_invariant_pair")
    wf = state_from_cores(N=64, L=5.0,
                          cores=[(1.0, 0.0, +1), (-1.0, 0.0, -1)])
    cs, bc, bvalid = topological_invariant(wf)
    print(f"   charge_sum={cs}, boundary={bc:.3f}, boundary_valid={bvalid}")
    report("charge_sum 0 == boundary 0", abs(cs) < 1e-6 and abs(bc) < 1e-6)
    report("boundary valid", bvalid)


def test_cpu_numpy_condition_only():
    """Document the condition the tests ran under: CPU/NumPy. GPU parity NOT claimed."""
    print("test_cpu_numpy_condition_only")
    has_cupy = False
    try:
        import cupy  # noqa: F401
        has_cupy = True
    except ImportError:
        pass
    print("   cupy available: %s (CPU/NumPy tests run here, no GPU claim)" % has_cupy)
    report("no GPU parity asserted", True)


def main():
    test_vortex_antivortex_pair()
    test_two_same_sign_vortices()
    test_zero_without_circulation()
    test_exact_zero_contour_is_invalid()
    test_topological_invariant_single_vortex()
    test_topological_invariant_pair()
    test_cpu_numpy_condition_only()
    print("=" * 60)
    print(f"RESULTS: {PASS} passed, {FAIL} failed")
    return 1 if FAIL else 0


if __name__ == "__main__":
    raise SystemExit(main())
