#!/usr/bin/env python3
"""Stage 1 / CPD-V1 — winding detector vs an independent circulation reference.

Defect: `vortex_positions` reports zero winding for a state with unit winding
when the core sits exactly on a grid node (plaquette branch-cut placement).

Measurement definition (stated before use): the winding number of a 2-D
wavefunction about a closed curve C enclosing the core is

    q = (1 / 2π) ∮_C ∇φ · dl ,   φ = arg ψ

which equals the sum of wrapped phase increments around C. The reference below
computes exactly that, by sampling ψ (bilinear) on a circle and summing wrapped
increments. It does NOT reuse the production plaquette formula, so it cannot
inherit the defect.

Run:  python cpd_stage1_test_cpd_v1.py
"""
import sys
from pathlib import Path

import numpy as np

QS = Path(r"C:\Users\krist\Desktop\quantum-simulation-main\quantum-simulation-main")
sys.path.insert(0, str(QS))

from quantumlab.core.grid import Grid2D                     # noqa: E402
from quantumlab.core.wavefunction import WaveFunction2D     # noqa: E402
from quantumlab.observables.current import vortex_positions  # noqa: E402


def bilinear(psi, grid, xs, ys):
    """Bilinear sample of psi at physical coordinates (xs, ys)."""
    ix = (xs - grid.x_min) / grid.dx
    iy = (ys - grid.y_min) / grid.dy
    i0 = np.floor(ix).astype(int) % grid.N_x
    j0 = np.floor(iy).astype(int) % grid.N_y
    i1 = (i0 + 1) % grid.N_x
    j1 = (j0 + 1) % grid.N_y
    fx = ix - np.floor(ix)
    fy = iy - np.floor(iy)
    return (psi[i0, j0] * (1 - fx) * (1 - fy) + psi[i1, j0] * fx * (1 - fy)
            + psi[i0, j1] * (1 - fx) * fy + psi[i1, j1] * fx * fy)


def contour_winding(psi, grid, cx, cy, radius, npts=720):
    """q = (1/2π) ∮ ∇φ·dl via wrapped increments of arg ψ on a circle."""
    th = np.linspace(0.0, 2.0 * np.pi, npts, endpoint=False)
    xs = cx + radius * np.cos(th)
    ys = cy + radius * np.sin(th)
    s = bilinear(psi, grid, xs, ys)
    phi = np.angle(s)
    d = np.diff(np.append(phi, phi[0]))
    d = (d + np.pi) % (2.0 * np.pi) - np.pi
    return float(np.sum(d) / (2.0 * np.pi))


def make_state(N, L, cx, cy):
    g = Grid2D(N, -L, L, N, -L, L)
    dx = (g.X - cx) + 1j * (g.Y - cy)
    r2 = (g.X - cx) ** 2 + (g.Y - cy) ** 2
    psi = dx * np.exp(-r2 / 2.0)
    psi /= np.sqrt(np.sum(np.abs(psi) ** 2) * g.dx * g.dy)
    return WaveFunction2D(g, psi)


def main():
    L = 5.0
    cases = [
        ("node-centred core   N=64", 64, (0.0, 0.0)),
        ("off-node core       N=64", 64, (0.13, 0.07)),
        ("node-centred core   N=96", 96, (0.0, 0.0)),
        ("off-node core       N=96", 96, (0.13, 0.07)),
    ]
    failures = []
    print(f"{'case':<28s} {'contour q':>10s} {'detector q':>11s} {'positions':>10s}  verdict")
    print("-" * 78)
    for label, N, (cx, cy) in cases:
        wf = make_state(N, L, cx, cy)
        radius = 1.2
        q_ref = contour_winding(wf.psi, wf.grid, cx, cy, radius)
        pos, charges = vortex_positions(wf)
        q_det = int(charges[0]) if len(charges) else 0
        ok = abs(q_ref - q_det) <= 0.05
        print(f"{label:<28s} {q_ref:>10.4f} {q_det:>11d} {len(pos):>10d}  "
              f"{'OK' if ok else '** MISMATCH **'}")
        if not ok:
            failures.append((label, q_ref, q_det))

    print("\n" + "=" * 78)
    if failures:
        print(f"RESULT: FAIL — {len(failures)} case(s) where detector != circulation reference")
        for f in failures:
            print("   ", f)
        return 1
    print("RESULT: PASS — detector agrees with the independent circulation reference")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
