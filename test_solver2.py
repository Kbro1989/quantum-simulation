import sys
sys.path.insert(0, '.')
for m in list(sys.modules.keys()):
    if 'quantumlab' in m:
        del sys.modules[m]

import numpy as np
from quantumlab.solvers.split_operator import SplitOperatorSolver
from quantumlab.solvers.backends import get_backend, cupy_available
from quantumlab.core.grid import Grid1D
from quantumlab.potentials import oscillator as osc

print('Test 1: Creating grid...')
grid = Grid1D(64, -4, 4)
print('Test 2: Creating potential...')
V = osc.HarmonicOscillator(1.0)
print('Test 3: Creating solver...')
solver = SplitOperatorSolver(grid, V, 0.01, hbar=1.0, m=1.0)
print('Test 4: Success!', solver.backend)
