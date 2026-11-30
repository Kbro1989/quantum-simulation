
import numpy as np
import cupy as cp
from quantumlab.solvers.split_step_3d_gpu import SplitStep3DGPU
from quantumlab.core.grid import Grid3D
from quantumlab.potentials.time_dependent import DipoleDrive
from quantumlab.potentials import HarmonicOscillator
from quantumlab.core.wavefunction import WaveFunction3D

print("=== DEF-002 Post-Fix Verification: Time Contract ===")
print()

L = 10.0
N = 16
dt = 0.05
steps = 5

# The correct expected: 5 steps at dt=0.05 => physical time = 5 * dt = 0.25
# Each step advances self.t by dt (NOT dt/2)
expected_physical_time = steps * dt
print(f"dt = {dt}")
print(f"steps = {steps}")
print(f"Expected physical time after {steps} steps: {expected_physical_time}")
print()

grid = Grid3D(N, -L, L, N, -L, L, N, -L, L)

base_pot = HarmonicOscillator(omega=1.0, m=1.0, position=0.0)
pot = DipoleDrive(base=base_pot, F0=1.0, omega=1.0, axis='x', phase=0.0)

solver = SplitStep3DGPU(grid, pot, dt)
kf = WaveFunction3D(grid, np.exp(-0.5*(grid.X/2)**2).astype(np.complex128))

solver.t = 0.0
solver._step_count = 0
wf = solver.step_sequence(kf, steps)

print(f"Time after {steps} steps: {solver.t}")
print(f"Step count: {solver._step_count}")

# Verify
if abs(solver.t - expected_physical_time) < 1e-10:
    print(f"PASS: Time contract correct - one step advances by dt, 5 steps = 0.25")
else:
    print(f"FAIL: expected {expected_physical_time}, got {solver.t}")
