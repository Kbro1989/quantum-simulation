# DEF-002 Focused Regression Tests

**Date:** 2026-11-30
**Classification:** IMPLEMENTATION_CORRECTED_NUMERICAL_PENDING

A focused regression test module for DEF-002 (time-dependent potential midpoint evaluation).

Each test verifies a single aspect of the corrected implementation.

## Test Pattern

### 1. Midpoint Expression Test

Verify that both potential half-steps use the intended midpoint:

```python
# split_step_1d.py, split_step_2d.py, split_step_3d.py
t_mid = self.t + self.dt / 2.0
self._update_operators(t_mid)
psi *= self.U_V  # second half-step
```

### 2. Static Potential Test

```python
def test_static_potential_preserved():
    """Static potential results must not change from pre-fix behavior."""
    grid = Grid3D(...)
    potential = HarmonicTrap(...)  # time_independent = True
    solver = SplitStep3DSolver(grid, potential, dt=0.01)
    wf = solver.step(wf0)
    # verify wavefunction matches pre-fix reference
```

### 3. Time-Dependent Potential Test

```python
def test_time_dependent_potential():
    """Exercise the corrected time evaluation with a time-dependent potential."""
    grid = Grid3D(...)
    potential = time_dependent_potential_that_has_known_solution(grid, t)
    solver = SplitStep3DSolver(grid, potential, dt=0.01)
    wf = solver.step(wf0)
    # compare against analytical solution or independent reference
```

### 4. Time Advancement Test

```python
def test_time_advancement():
    """Time variable advances exactly once per complete step."""
    solver = SplitStep3DSolver(grid, potential, dt=0.01)
    wf = solver.step(wf0)
    assert solver.t == 0.01  # exactly one step
    wf2 = solver.step(wf)     # second step
    assert solver.t == 0.02
```

### 5. CPU/GPU Comparison Test

```python
def test_cpu_gpu_consistency():
    """Compare CPU and GPU implementations under matched conditions."""
    cpu_solver = SplitStep3DSolver(grid, potential, dt)
    gpu_solver = SplitStep3DGPU(grid, potential, dt, device_id=0)
    wf_cpu = cpu_solver.step(wf0)
    wf_gpu = gpu_solver.step(wf0)
    diff = np.abs(wf_cpu.psi - wf_gpu.psi).max()
    assert diff < 1e-10  # within numerical tolerance
```

## Test File

Create `tests/test_def002_regression.py` with the following structure:

```python
import numpy as np
import pytest

class TestDef002Midpoint:
    """Verify both potential half-steps use the intended midpoint."""

    def test_1d_midpoint(self):
        """1D: both half-steps use t + dt/2."""
        # verify source uses intended midpoint

    def test_2d_midpoint(self):
        """2D: both half-steps use t + dt/2."""
        # verify source uses intended midpoint

    def test_3d_midpoint(self):
        """3D: both half-steps use t + dt/2."""
        # verify source uses intended midpoint
```

## Integration Test Module

### queue_state.py (copy from quantumlab)

```python
import numpy as np
import pytest

class TestDef002Regression:
    """Focused DEF-002 regression test module."""

    def test_static_pot_retention(self):
        """Static potentials unchanged."""
        grid = Grid3D(...)
        potential = HarmonicTrap(...)
        solver = SplitStep3DSolver(grid, potential, dt=0.01)
        wf = solver.step(wf0)
        # verify against pre-fix reference

    def test_time_dependent_midpoint(self):
        """Time-dependent potential: midpoint evaluation works."""
        grid = Grid3D(...)
        potential = TimeDependentPotential(...)
        solver = SplitStep3DSolver(grid, potential, dt=0.01)
        wf = solver.step(wf0)
        # compare against analytical or reference solution
```

## Test Execution

```bash
cd https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20
python -m pytest tests/test_def002_regression.py -v
```

## Execution Order

1. **Baseline and source verification**
   - Establish exact paths, commit, dirty state, and source-level midpoint behavior.
2. **Focused regression tests**
   - Test static potential, time-dependent potential, and time advancement.
3. **CPU convergence**
   - Run 1D, 2D, and 3D independently at three time-step resolutions.
4. **GPU validation**
   - Compare the 3D GPU implementation against the validated CPU case.
5. **Full relevant suite and documentation**
   - Preserve artifacts and update the status report with evidence.
