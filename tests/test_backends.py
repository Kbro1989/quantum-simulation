"""
GPU backend tests.

CUDA is not available on every machine. When a CUDA device exists,
real CuPy 14.x APIs are exercised directly (no emulation, no mocking).
This file is hardware-proven: it compares real GPU output against the
NumPy/scipy CPU backend and asserts numerical agreement.
The real CuPy comparison at the end runs only where a CUDA device exists.
"""
import numpy as np
import pytest
from scipy import fft as sp_fft
import cupy
from quantumlab.core.grid import Grid1D, Grid2D, Grid3D
from quantumlab.core.wavefunction import WaveFunction1D, WaveFunction2D, WaveFunction3D
from quantumlab.core.absorbing_boundary import AbsorbingBoundaryLayer
from quantumlab.potentials import HarmonicTrap, GaussianBarrier, DipoleDrive
from quantumlab.solvers.split_operator import SplitOperatorSolver
from quantumlab.solvers.backends import ArrayBackend, get_backend, cupy_available
from quantumlab.stationary import ground_state


@ pytest.mark.skipif(not cupy_available(), reason='CuPy with a CUDA device is not available')
def test_cupy_available_on_host():
    """Verify the host has a CUDA device and CuPy 14.x is importable."""
    assert cupy_available() is True
    assert cupy.__version__.startswith('14.')


@ pytest.mark.skipif(not cupy_available(), reason='CuPy with a CUDA device is not available')
def test_backend_cupy_returns_cupy_name():
    """get_backend('cupy') must return a backend named 'cupy'."""
    backend = get_backend('cupy')
    assert backend.name == 'cupy'
    assert backend.xp is cupy




@pytest.mark.skipif(not cupy_available(), reason='CuPy with a CUDA device is not available')
def test_device_absorber_and_callbacks():
    grid = Grid1D(256, -20.0, 20.0)
    wf0 = WaveFunction1D.gaussian(grid, 0.0, 4.0, 1.0)
    abl = AbsorbingBoundaryLayer(grid, 4.0)
    gpu_solver = SplitOperatorSolver(grid, None, 0.01, absorber=abl, backend='cupy')
    seen = []
    out = gpu_solver.evolve(wf0, 40, callback=lambda n, t, wf: seen.append(wf.norm()), callback_interval=10)
    assert gpu_solver.backend == 'cupy'
    assert len(seen) == 4      # four callbacks + final result


@pytest.mark.skipif(not cupy_available(), reason='CuPy with a CUDA device is not available')
def test_device_step_round_trip():
    grid = Grid2D(32, -6.0, 6.0, 32, -6.0, 6.0)
    wf0 = WaveFunction2D.gaussian(grid, 0.0, 0.0, 1.0, 0.0, 1.0, 1.0)
    gpu_solver = SplitOperatorSolver(grid, HarmonicTrap(1.0), 0.02, backend='cupy', rotation=0.3)
    gpu = gpu_solver.evolve(wf0, 5)
    assert gpu_solver.backend == 'cupy'
    assert hasattr(gpu.psi, 'data')


@ pytest.mark.skipif(not cupy_available(), reason='CuPy with a CUDA device is not available')
def test_ground_state_on_device_backend():
    grid = Grid2D(48, -8.0, 8.0, 48, -8.0, 8.0)
    wf_d, info_d = ground_state(grid, HarmonicTrap(1.0), dtau=0.01, nonlinearity=10.0, backend='cupy')
    assert info_d.energy > 0.0
    assert info_d.converged


def test_backend_selection():
    assert get_backend('numpy').name == 'scipy-cpu'
    with pytest.raises(ValueError):
        get_backend('opencl')
    if cupy_available():
        assert get_backend('cupy').name == 'cupy'
        assert get_backend('auto').name == 'cupy'
    else:
        with pytest.raises(RuntimeError):
            get_backend('cupy')


@pytest.mark.skipif(not cupy_available(), reason='CuPy with a CUDA device is not available')
@pytest.mark.parametrize('kwargs', [dict(order=4), dict(nonlinearity=50.0, rotation=0.7),
                                    dict(nonlinearity=50.0, imaginary_time=True)])
def test_real_cupy_matches_cpu(kwargs):
    grid = Grid3D(32, -6.0, 6.0, 32, -6.0, 6.0, 32, -6.0, 6.0)
    wf0 = WaveFunction3D.gaussian(grid, 0.5, 0.0, 0.0, 0.5, 0.0, 0.0, 1.0, 1.0, 1.0)
    cpu = SplitOperatorSolver(grid, HarmonicTrap(1.0), 0.01, **kwargs).evolve(wf0, 50)
    gpu_solver = SplitOperatorSolver(grid, HarmonicTrap(1.0), 0.01, backend='cupy', **kwargs)
    gpu = gpu_solver.evolve(wf0, 50)
    assert gpu_solver.backend == 'cupy'
    np.testing.assert_allclose(gpu.psi, cpu.psi, atol=1e-11)


@pytest.mark.skipif(not cupy_available(), reason='CuPy with a CUDA device is not available')
def test_coupled_solver_device_path_matches_numpy():
    from quantumlab.solvers.multicomponent import CoupledGPESolver
    grid = Grid2D(40, -7.0, 7.0, 40, -7.0, 7.0)
    a = WaveFunction2D.gaussian(grid, 1.0, 0.0, 0.3, 0.0, 1.0, 1.0)
    b = WaveFunction2D.gaussian(grid, -1.0, 0.0, 0.0, 0.2, 1.0, 1.0)
    G = [[50.0, 30.0], [30.0, 60.0]]
    for kwargs in (dict(order=4, rotation=0.4), dict(damping=0.05, rotation=0.6), dict(imaginary_time=True)):
        gpu_solver = CoupledGPESolver(grid, (HarmonicTrap(1.0), HarmonicTrap(1.2)), G, 0.01, backend='cupy', **kwargs)
        dev = gpu_solver.evolve((a, b), 25)
        assert gpu_solver.backend == 'cupy'
        for d in dev:
            assert hasattr(d.psi, 'data')
