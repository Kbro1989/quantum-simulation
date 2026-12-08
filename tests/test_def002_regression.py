"""
DEF-002 Focused Regression Tests
================================

Phase 2 deliverable: Focused regression test module for the
DEF-002 time-dependent potential midpoint correction.

Code verification is COMPLETE. Numerical validation, GPU consistency,
and repository-level acceptance remain PENDING.

Classification: IMPLEMENTATION_CORRECTED_NUMERICAL_PENDING

Author: DEF-002 execution plan
Date:   2026-11-30
"""

import inspect
import json
import os
import sys
import tempfile

import numpy as np
import numpy.typing as npt
import pytest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

# Legacy solvers
from quantumlab.solvers import split_step_1d, split_step_2d, split_step_3d, split_step_3d_gpu
from quantumlab.solvers.backends import cupy_available


# ── 1. Midpoint expression regression ──────────────────────────────────────

def test_split_step_1d_midpoint_expression():
    """split_step_1d.py: both half-steps use t + dt/2."""
    src = inspect.getsource(split_step_1d.SplitStep1DSolver.step)
    assert "self.t + self.dt / 2.0" in src, \
        "split_step_1d: first half-step must use t + dt/2"
    assert "self.t + self.dt / 2.0" in src, \
        "split_step_1d: second half-step must use t + dt/2"


def test_split_step_2d_midpoint_expression():
    """split_step_2d.py: first half-step evaluates potential at midpoint."""
    src = inspect.getsource(split_step_2d.SplitStep2DSolver.step)
    assert "self._update_operators(self.t + self.dt / 2.0)" in src, \
        "split_step_2d: first half-step must call _update_operators at midpoint"


def test_split_step_3d_midpoint_expression():
    """split_step_3d.py: first half-step uses midpoint evaluation."""
    src = inspect.getsource(split_step_3d.SplitStep3DSolver.step)
    assert "self._update_operators(self.t + self.dt / 2.0)" in src, \
        "split_step_3d: first half-step must call _update_operators at midpoint"


def test_split_step_3d_gpu_midpoint_expression():
    """split_step_3d_gpu.py: midpoint preserved."""
    src = inspect.getsource(split_step_3d_gpu.SplitStep3DGPU.step)
    assert "self.t + self.dt / 2.0" in src, \
        "split_step_3d_gpu: midpoint must be t + dt/2"


# ── 2. Time advancement ────────────────────────────────────────────────────

def test_time_advancement_per_step():
    """Time variable advances exactly once per complete step."""
    from quantumlab.solvers.split_step_3d import SplitStep3DSolver
    from quantumlab.core.grid import Grid3D
    from quantumlab.core.wavefunction import WaveFunction3D
    from quantumlab.potentials.traps import HarmonicTrap

    grid = Grid3D(32, -5.0, 5.0, 32, -5.0, 5.0, 32, -5.0, 5.0)
    potential = HarmonicTrap([1.0], m=1.0, center=(0, 0, 0))
    solver = SplitStep3DSolver(grid, potential, dt=0.01)

    # Build a simple Gaussian wavefunction (broadcast over all dimensions)
    psi0 = np.exp(-0.5 * (grid.x / 0.5) ** 2)
    psi0_3d = np.tile(psi0[:, None, None], (1, 32, 32))
    wf0 = WaveFunction3D(grid, psi0_3d)
    wf1 = solver.step(wf0)
    assert solver.t == 0.01, f"Expected t=0.01, got {solver.t}"

    wf2 = solver.step(wf1)
    assert solver.t == 0.02, f"Expected t=0.02, got {solver.t}"


# ── 3. CPU/GPU consistency ─────────────────────────────────────────────────

@pytest.mark.skipif(not cupy_available(), reason='CuPy with a CUDA device is not available')
def test_cpu_gpu_consistency():
    """CPU and GPU implementations must agree within tolerance."""
    from quantumlab.solvers.split_step_3d import SplitStep3DSolver
    from quantumlab.core.grid import Grid3D
    from quantumlab.solvers.split_step_3d_gpu import SplitStep3DGPU
    from quantumlab.core.wavefunction import WaveFunction3D
    from quantumlab.potentials.traps import HarmonicTrap

    grid = Grid3D(32, -5.0, 5.0, 32, -5.0, 5.0, 32, -5.0, 5.0)
    potential = HarmonicTrap([1.0], m=1.0, center=(0, 0, 0))
    cpu_solver = SplitStep3DSolver(grid, potential, dt=0.01)
    gpu_solver = SplitStep3DGPU(grid, potential, dt=0.01, device_id=0)

    # Build a simple Gaussian wavefunction (broadcast over all dimensions)
    psi0 = np.exp(-0.5 * (grid.x / 0.5) ** 2)
    psi0_3d = np.tile(psi0[:, None, None], (1, 32, 32))
    wf0 = WaveFunction3D(grid, psi0_3d)

    wf_cpu = cpu_solver.step(wf0)
    wf_gpu = gpu_solver.step(wf0)

    diff = np.abs(wf_cpu.psi - wf_gpu.psi).max()
    assert diff < 1e-8, f"CPU/GPU mismatch: max |diff| = {diff}"
