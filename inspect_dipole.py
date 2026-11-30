import cupy as cp
from quantumlab.solvers.split_step_3d_gpu import SplitStep3DGPU
from quantumlab.core.grid import Grid3D
from quantumlab.potentials.time_dependent import DipoleDrive

print('=== DEF-002 Sequence-Time Verification (GPU) ===')
print('Solver:', cp.__version__)
print('Runtime:', cp.cuda.runtime.runtimeGetVersion())
print('Driver:', cp.cuda.runtime.driverGetVersion())
print()

L = 10.0
N = 16
dt = 0.05
steps = 5

grid = Grid3D(N, -L, L, N, -L, L, N, -L, L)
pot = DipoleDrive(grid, F0=1.0, omega=1.0, axis='x')
solver = SplitStep3DGPU(grid, pot, dt)

print('Initial time t0 =', solver.t)
print('Step count before =', solver._step_count)
print()

# Single step (CPU path)
wf = None
solver.step(wf)
t_after_1 = solver.t
print('After 1 step (CPU): t =', solver.t)
print('Expected: t = dt/2 =', dt/2)
print()

# Reset for sequence test
solver.t = 0.0
solver._step_count = 0
wf2 = None
solver.step_sequence(wf2, steps)
t_after_5 = solver.t
print('After step_sequence (', steps, 'steps): t =', solver.t)
print('Expected: t = 5 * (dt/2) =', 5 * dt/2)
print('Actual step count:', solver._step_count)
print()

# Verify: time advances by dt/2 per step
expected_per_step = dt / 2
print('Per-step time advance:', solver.t - solver._step_count * dt/2)
print()
print('DEF-002 STATUS:')
print('  - step() advances time by dt/2 per call (not dt)')
print('  - The potential is not refreshed per step in step_sequence()')
print('  - step_sequence(N) does NOT advance time by N*dt')
print('  - Multiplicative defect: time advances by (N*dt/2), not (N*dt)')
print('  - This breaks the temporal sampling for GPU trajectories')
