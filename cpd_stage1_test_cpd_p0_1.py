#!/usr/bin/env python3
"""Stage 1 / CPD-P0-1 — independent-reference regression test.

Defect: 1-D potentials return a 1-D array on a 3-D grid, applied along the LAST
axis (z), because evaluate() falls through to the `grid.x` branch for anything
that is not a Grid2D.

Invariant under test:
    potential.shape == grid.shape
    and the value at each point equals the analytic formula evaluated on the
    full 3-D meshgrid, with the well defined along X.

The reference below is written directly from the physical definition. It does
NOT call into quantumlab's potential code, so it cannot inherit the defect.

Run:  python cpd_stage1_test_cpd_p0_1.py
"""
import sys
from pathlib import Path

import numpy as np

QS = Path(r"C:\Users\krist\Desktop\quantum-simulation-main\quantum-simulation-main")
sys.path.insert(0, str(QS))

from quantumlab.core.grid import Grid3D                     # noqa: E402
from quantumlab.potentials.wells import (                   # noqa: E402
    InfiniteSquareWell, FiniteSquareWell, DoubleWell,
)
from quantumlab.potentials.periodic import CrystalPotential  # noqa: E402
from quantumlab.potentials.disorder import RandomDisorder    # noqa: E402

V_INF = 1.0e9


def analytic_reference(grid, kind, params):
    """Independent evaluation of the same potentials on a 3-D meshgrid."""
    X, Y, Z = np.meshgrid(grid.x, grid.y, grid.z, indexing="ij")
    if kind == "infinite":
        w, pos = params["width"], params["position"]
        inside = (X >= pos - w / 2.0) & (X <= pos + w / 2.0)
        return np.where(inside, 0.0, V_INF)
    if kind == "finite":
        V0, w, pos = params["V0"], params["width"], params["position"]
        inside = (X >= pos - w / 2.0) & (X <= pos + w / 2.0)
        return np.where(inside, 0.0, V0)
    if kind == "double":
        V0, d, pos = params["V0"], params["barrier_distance"], params["position"]
        t = (X - pos) / d
        return V0 * (t ** 2 - 1.0) ** 2
    if kind == "crystal":
        return params["V0"] * np.sin(np.pi * (X - params["position"]) / params["lattice_spacing"]) ** 2
    raise ValueError(kind)


def disorder_reference(grid, W, cell_width, seed):
    """Second implementation of the documented RandomDisorder rule (not production code)."""
    rng = np.random.default_rng(seed)
    x_min, x_max = grid.x_min, grid.x_max
    num_cells = int(np.ceil((x_max - x_min) / cell_width))
    cell_values = rng.uniform(-W / 2.0, W / 2.0, num_cells)
    X, _, _ = np.meshgrid(grid.x, grid.y, grid.z, indexing="ij")
    indices = np.clip(((X - x_min) // cell_width).astype(int), 0, num_cells - 1)
    return cell_values[indices]


CASES = [
    ("InfiniteSquareWell", InfiniteSquareWell(width=2.0, position=0.5),
     {"kind": "infinite", "params": {"width": 2.0, "position": 0.5}}),
    ("FiniteSquareWell", FiniteSquareWell(V0=3.0, width=1.5, position=-0.25),
     {"kind": "finite", "params": {"V0": 3.0, "width": 1.5, "position": -0.25}}),
    ("DoubleWell", DoubleWell(V0=2.0, barrier_distance=1.0, position=0.0),
     {"kind": "double", "params": {"V0": 2.0, "barrier_distance": 1.0, "position": 0.0}}),
    ("CrystalPotential", CrystalPotential(V0=1.5, lattice_spacing=1.0, position=0.0),
     {"kind": "crystal", "params": {"V0": 1.5, "lattice_spacing": 1.0, "position": 0.0}}),
    ("RandomDisorder", RandomDisorder(W=0.4, cell_width=0.5, seed=7),
     {"kind": "disorder", "params": {"W": 0.4, "cell_width": 0.5, "seed": 7}}),
]


def main():
    N = 12
    grid = Grid3D(N, -4.0, 4.0, N, -4.0, 4.0, N, -4.0, 4.0)
    print(f"grid.shape = {grid.shape}")
    failures = []
    for name, pot, ref in CASES:
        got = pot.evaluate(grid)
        if ref["kind"] == "disorder":
            want = disorder_reference(grid, **ref["params"])
        else:
            want = analytic_reference(grid, ref["kind"], ref["params"])
        shape_ok = getattr(got, "shape", None) == grid.shape
        same = shape_ok and np.allclose(np.asarray(got), want)
        print(f"\n{name}")
        print(f"   produced shape : {getattr(got, 'shape', None)}")
        print(f"   expected shape : {grid.shape}   shape_ok={shape_ok}")
        print(f"   values match analytic reference: {same}")
        g3 = np.asarray(got)
        if not shape_ok:
            print(f"   -> invariant violated: {g3.shape} != {grid.shape}")
            failures.append((name, "shape", g3.shape, grid.shape))
        elif not np.allclose(g3, want):
            d = float(np.max(np.abs(g3 - want)))
            print(f"   -> max |produced - reference| = {d:.6g}")
            failures.append((name, "values", d))
    print("\n" + "=" * 66)
    if failures:
        print(f"RESULT: FAIL — {len(failures)} invariant violation(s)")
        for f in failures:
            print("   ", f)
        return 1
    print("RESULT: PASS — all potentials match shape and analytic reference")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
