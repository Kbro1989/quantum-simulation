#!/usr/bin/env python3
"""Stage 1 — consumer contract for SplitOperatorSolver.__init__ / potential_at.

A producer returning a correct 3-D potential is insufficient if its consumer
silently accepts incompatible shapes. Contract under test:

  C1  a static potential whose array shape != grid.shape must raise ValueError
  C2  a correct-shape static potential must be accepted
  C3  potential=None must be accepted (zero potential)
  C4  a correct-shape time-dependent potential must be accepted, and
  C5  a time-dependent potential of the wrong shape must raise on evaluation

Run:  python cpd_stage1_test_consumer_contract.py
"""
import sys
from pathlib import Path

import numpy as np

QS = Path(r"C:\Users\krist\Desktop\quantum-simulation-main\quantum-simulation-main")
sys.path.insert(0, str(QS))

from quantumlab.core.grid import Grid1D, Grid3D              # noqa: E402
from quantumlab.potentials.base import Potential             # noqa: E402
from quantumlab.solvers.split_operator import SplitOperatorSolver  # noqa: E402


class FlatPotential(Potential):
    """Deliberately wrong: returns a 1-D array regardless of grid dimensionality."""

    def __init__(self, shape=(6,)):
        self._shape = shape

    def evaluate(self, grid):
        return np.zeros(self._shape)


class FlatTimeDependent(Potential):
    time_dependent = True

    def __init__(self, shape=(6,)):
        self._shape = shape

    def evaluate(self, grid):
        return np.zeros(self._shape)

    def evaluate_at(self, grid, t):
        return np.zeros(self._shape)


def main():
    g3 = Grid3D(6, -3.0, 3.0, 6, -3.0, 3.0, 6, -3.0, 3.0)
    g1 = Grid1D(6, -3.0, 3.0)
    results = []

    def check(name, fn, expect_raise):
        try:
            fn()
        except ValueError as e:
            got = "raised"
            detail = str(e)[:90]
        except Exception as e:                       # noqa: BLE001
            got = f"other:{type(e).__name__}"
            detail = str(e)[:90]
        else:
            got, detail = "accepted", ""
        ok = (got == "raised") if expect_raise else (got == "accepted")
        results.append(ok)
        print(f"{name:<52s} expected={'raise' if expect_raise else 'accept':<7s} "
              f"got={got:<10s} {'OK' if ok else '** VIOLATION **'}  {detail}")

    print(f"grid3.shape={g3.shape}  grid1.shape={g1.shape}\n")

    check("C1 static potential shape (6,) on 3-D grid",
          lambda: SplitOperatorSolver(g3, FlatPotential((6,)), dt=0.01), True)
    check("C2 static potential shape (6,6,6) on 3-D grid",
          lambda: SplitOperatorSolver(g3, FlatPotential((6, 6, 6)), dt=0.01), False)
    check("C3 potential=None on 3-D grid",
          lambda: SplitOperatorSolver(g3, None, dt=0.01), False)
    check("C4 correct 1-D potential on 1-D grid",
          lambda: SplitOperatorSolver(g1, FlatPotential((6,)), dt=0.01), False)

    def c5():
        s = SplitOperatorSolver(g3, FlatTimeDependent((6,)), dt=0.01)
        s.potential_at(0.0)

    check("C5 time-dependent wrong shape evaluated at t=0", c5, True)

    print("\n" + "=" * 70)
    if all(results):
        print("RESULT: PASS — consumer enforces the shape contract")
        return 0
    print(f"RESULT: FAIL — {results.count(False)} contract violation(s)")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
