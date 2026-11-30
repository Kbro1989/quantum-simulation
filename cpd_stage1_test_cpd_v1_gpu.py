#!/usr/bin/env python3
"""Stage 1 / CPD-V1 — CPU/GPU condition split for the winding defect.

`vortex_positions` is host-numpy; the GPU enters by producing psi. This probe
evolves a unit-winding state with the 3D CuPy solver, slices it to 2-D, and
re-runs the same independent circulation reference against the detector, so the
defect can be reported separately per backend under recorded device conditions.

Run:  python cpd_stage1_test_cpd_v1_gpu.py
"""
import sys
from pathlib import Path

import numpy as np

QS = Path(r"C:\Users\krist\Desktop\quantum-simulation-main\quantum-simulation-main")
sys.path.insert(0, str(QS))

from quantumlab.core.grid import Grid2D, Grid3D                # noqa: E402
from quantumlab.core.wavefunction import WaveFunction2D, WaveFunction3D  # noqa: E402
from quantumlab.observables.current import vortex_positions     # noqa: E402
from quantumlab.potentials.base import Potential                # noqa: E402
from quantumlab.solvers.split_step_3d_gpu import SplitStep3DGPU, CUPY_AVAILABLE  # noqa: E402


class ZeroPotential(Potential):
    """Free space: V = 0 everywhere. Exact, not an approximation."""

    def evaluate(self, grid):
        return np.zeros(grid.shape)


def contour_winding(psi, grid, cx, cy, radius, npts=720):
    th = np.linspace(0.0, 2.0 * np.pi, npts, endpoint=False)
    xs, ys = cx + radius * np.cos(th), cy + radius * np.sin(th)
    ix = (xs - grid.x_min) / grid.dx
    iy = (ys - grid.y_min) / grid.dy
    i0 = np.floor(ix).astype(int) % grid.N_x
    j0 = np.floor(iy).astype(int) % grid.N_y
    i1, j1 = (i0 + 1) % grid.N_x, (j0 + 1) % grid.N_y
    fx, fy = ix - np.floor(ix), iy - np.floor(iy)
    s = (psi[i0, j0] * (1 - fx) * (1 - fy) + psi[i1, j0] * fx * (1 - fy)
         + psi[i0, j1] * (1 - fx) * fy + psi[i1, j1] * fx * fy)
    phi = np.angle(s)
    d = np.diff(np.append(phi, phi[0]))
    d = (d + np.pi) % (2.0 * np.pi) - np.pi
    return float(np.sum(d) / (2.0 * np.pi))


def main():
    if not CUPY_AVAILABLE:
        print("RESULT: UNAVAILABLE — cupy not importable; no GPU condition to test")
        return 2

    import cupy as cp
    N, L, steps = 48, 5.0, 6
    g3 = Grid3D(N, -L, L, N, -L, L, N, -L, L)
    dx, dy = g3.X + 1j * g3.Y, None
    r2 = g3.X ** 2 + g3.Y ** 2 + g3.Z ** 2
    psi = dx * np.exp(-r2 / 2.0)
    psi /= np.sqrt(np.sum(np.abs(psi) ** 2) * g3.dx * g3.dy * g3.dz)
    wf3 = WaveFunction3D(g3, psi)

    solver = SplitStep3DGPU(g3, ZeroPotential(), dt=0.01, device_id=0)
    wf = wf3
    for _ in range(steps):
        wf = solver.step(wf)

    kz = int(np.argmin(np.abs(g3.z)))
    slice2d = np.asarray(wf.psi[:, :, kz])
    g2 = Grid2D(N, -L, L, N, -L, L)
    wf2 = WaveFunction2D(g2, slice2d)

    q_ref = contour_winding(slice2d, g2, 0.0, 0.0, 1.2)
    pos, charges = vortex_positions(wf2)
    q_det = int(charges[0]) if len(charges) else 0

    dev = cp.cuda.runtime.getDeviceProperties(0)['name'].decode()
    print(f"backend={solver.backend}  device={dev}  cupy={cp.__version__}")
    print(f"steps={steps}  slice z-index={kz}  z={g3.z[kz]:.4f}")
    print(f"contour q={q_ref:.4f}   detector q={q_det}   positions={len(pos)}")

    ok = abs(q_ref - q_det) <= 0.05
    print("\nRESULT:", "PASS — detector agrees on the GPU-evolved state" if ok
          else "FAIL — node-centred winding still lost on the GPU-evolved state")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
