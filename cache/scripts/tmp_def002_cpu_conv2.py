# DEF-002 numerical acceptance - convergence tests (CPU)
import numpy as np
import sys
sys.path.insert(0, ".")

from quantumlab.core.grid import Grid1D, Grid2D, Grid3D
from quantumlab.core.wavefunction import WaveFunction1D, WaveFunction2D, WaveFunction3D
from quantumlab.solvers import split_step_1d, split_step_2d, split_step_3d
from quantumlab.potentials.traps import HarmonicTrap


def _gaussian_2d(grid, sigma):
    return (np.exp(-0.5 * (grid.x / sigma) ** 2)[:, None]
            * np.exp(-0.5 * (grid.y / sigma) ** 2)[None, :])


def _gaussian_3d(grid, sigma):
    return (np.exp(-0.5 * (grid.x / sigma) ** 2)[:, None, None]
            * np.exp(-0.5 * (grid.y / sigma) ** 2)[None, :, None]
            * np.exp(-0.5 * (grid.z / sigma) ** 2)[None, None, :])


def test_1d_cpu_convergence():
    grid = Grid1D(256, -4.0, 4.0)
    sigma = 0.5
    psi0 = np.exp(-0.5 * (grid.x / sigma) ** 2)
    wf0 = WaveFunction1D(grid, psi0)
    potential = HarmonicTrap([1.0], m=1.0, center=(0.0,))
    total_time = 0.1

    solver_ref = split_step_1d.SplitStep1DSolver(grid, potential, dt=0.0015625)
    wf_ref = wf0.copy()
    for _ in range(int(total_time / 0.0015625)):
        wf_ref = solver_ref.step(wf_ref)

    results = {}
    for d in [0.1, 0.05, 0.025]:
        solver = split_step_1d.SplitStep1DSolver(grid, potential, dt=d)
        wf = wf0.copy()
        for _ in range(int(total_time / d)):
            wf = solver.step(wf)
        results[d] = np.abs(wf.psi).max()

    err_01 = abs(results[0.1] - results[0.05])
    err_005 = abs(results[0.05] - results[0.025])
    ratio = err_01 / err_005 if err_005 > 0 else float("inf")
    print(f"  1D convergence: err(0.1->0.05)={err_01:.6e}, err(0.05->0.025)={err_005:.6e}, ratio={ratio:.2f}")
    print(f"  Reference psi max at t=0.1: {np.abs(wf_ref.psi).max():.6f}")
    assert 3.0 < ratio < 6.0, f"1D second-order convergence ratio {ratio} outside [3,6]"


def test_2d_cpu_convergence():
    grid = Grid2D(64, -4.0, 4.0, 64, -4.0, 4.0)
    sigma = 0.5
    wf0 = WaveFunction2D(grid, _gaussian_2d(grid, sigma))
    potential = HarmonicTrap([1.0, 1.0], m=1.0, center=(0.0, 0.0))
    total_time = 0.1

    solver_ref = split_step_2d.SplitStep2DSolver(grid, potential, dt=0.0015625)
    wf_ref = wf0.copy()
    for _ in range(int(total_time / 0.0015625)):
        wf_ref = solver_ref.step(wf_ref)

    results = {}
    for d in [0.1, 0.05, 0.025]:
        solver = split_step_2d.SplitStep2DSolver(grid, potential, dt=d)
        wf = wf0.copy()
        for _ in range(int(total_time / d)):
            wf = solver.step(wf)
        results[d] = np.abs(wf.psi).max()

    err_01 = abs(results[0.1] - results[0.05])
    err_005 = abs(results[0.05] - results[0.025])
    ratio = err_01 / err_005 if err_005 > 0 else float("inf")
    print(f"  2D convergence: err(0.1->0.05)={err_01:.6e}, err(0.05->0.025)={err_005:.6e}, ratio={ratio:.2f}")
    print(f"  Reference psi max at t=0.1: {np.abs(wf_ref.psi).max():.6f}")
    assert 3.0 < ratio < 6.0, f"2D second-order convergence ratio {ratio} outside [3,6]"


def test_3d_cpu_convergence():
    grid = Grid3D(32, -4.0, 4.0, 32, -4.0, 4.0, 32, -4.0, 4.0)
    sigma = 0.5
    wf0 = WaveFunction3D(grid, _gaussian_3d(grid, sigma))
    potential = HarmonicTrap([1.0, 1.0, 1.0], m=1.0, center=(0.0, 0.0, 0.0))
    total_time = 0.1

    solver_ref = split_step_3d.SplitStep3DSolver(grid, potential, dt=0.0015625)
    wf_ref = wf0.copy()
    for _ in range(int(total_time / 0.0015625)):
        wf_ref = solver_ref.step(wf_ref)

    results = {}
    for d in [0.1, 0.05, 0.025]:
        solver = split_step_3d.SplitStep3DSolver(grid, potential, dt=d)
        wf = wf0.copy()
        for _ in range(int(total_time / d)):
            wf = solver.step(wf)
        results[d] = np.abs(wf.psi).max()

    err_01 = abs(results[0.1] - results[0.05])
    err_005 = abs(results[0.05] - results[0.025])
    ratio = err_01 / err_005 if err_005 > 0 else float("inf")
    print(f"  3D convergence: err(0.1->0.05)={err_01:.6e}, err(0.05->0.025)={err_005:.6e}, ratio={ratio:.2f}")
    print(f"  Reference psi max at t=0.1: {np.abs(wf_ref.psi).max():.6f}")
    assert 3.0 < ratio < 6.0, f"3D second-order convergence ratio {ratio} outside [3,6]"


if __name__ == "__main__":
    print("=== DEF-002 CPU convergence tests (temporal, second-order) ===")
    test_1d_cpu_convergence()
    test_2d_cpu_convergence()
    test_3d_cpu_convergence()
    print("ALL PASS")
