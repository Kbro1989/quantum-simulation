import numpy as np
import cupy as cp
from quantumlab.solvers.split_step_3d_gpu import SplitStep3DGPU
from quantumlab.core.grid import Grid3D
from quantumlab.potentials.time_dependent import DipoleDrive
from quantumlab.potentials import HarmonicOscillator
from quantumlab.core.wavefunction import WaveFunction3D

print('=== DEF-002 Sequence-Time Verification (GPU) ===')
print('CuPy version:', cp.__version__)
print('CUDA runtime:', cp.cuda.runtime.runtimeGetVersion())
print('CUDA driver:', cp.cuda.runtime.driverGetVersion())
print()

# Create grid
L = 10.0
N = 16
dt = 0.05
steps = 5
grid = Grid3D(N, -L, L, N, -L, L, N, -L, L)

# Create harmonic oscillator base potential
base_pot = HarmonicOscillator(omega=1.0, m=1.0, position=0.0)
print('Base potential:', type(base_pot).__name__)

# Create DipoleDrive with correct base potential
pot = DipoleDrive(base=base_pot, F0=1.0, omega=1.0, axis='x', phase=0.0)
print('DipoleDrive base:', type(pot.base).__name__)
print('DipoleDrive F0:', pot.F0, 'omega:', pot.omega, 'axis:', pot.axis)

# Show potential at t=0 for the grid
V0 = pot.evaluate(grid)
print('Potential at t=0, shape:', V0.shape, 'range:', V0.min(), 'to', V0.max())

# Create solver
solver = SplitStep3DGPU(grid, pot, dt)
print()
print('Solver created on GPU' if solver._gpu else 'Solver fell back to CPU')
print('Initial time t0 =', solver.t)
print('Step count before =', solver._step_count)

# Create a Gaussian wavefunction
sigma = L / 6.0
x0 = 0.0
ket = np.exp(-0.5 * ((grid.X - x0) / sigma)**2).astype(np.complex128)
wf = WaveFunction3D(grid, ket)
print('Wavefunction shape:', wf.psi.shape)
print('Wavefunction norm:', np.sqrt(np.sum(np.abs(wf.psi)**2) * grid.dx**3))

# Single step (CPU path) - skip for brevity, just show step() works
# Reset for sequence test
solver.t = 0.0
solver._step_count = 0
wf2 = WaveFunction3D(grid, ket.copy())
solver.step_sequence(wf2, steps)
t_after_5 = solver.t
print('After step_sequence (5 steps): t =', t_after_5)
print('Expected (correct): steps * dt/2 =', steps * dt/2)
print('Actual step count:', solver._step_count)
print()

# Verify: time should advance by steps * dt/2
print('=== DEF-002 VERDICT ===')
expected = steps * dt / 2
print(f'Expected time after {steps} steps: {expected}')
print(f'Actual time after {steps} steps: {t_after_5}')

if abs(t_after_5 - expected) < 1e-10:
    print('STATUS: GPU step_sequence advances time correctly')
else:
    print('STATUS: FAILED - time is frozen (GPU does not advance time)')
    print('Root cause: step_sequence() does not advance self.t or call _update_operators()')
