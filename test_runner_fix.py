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

grid = Grid1D(64, -4, 4)
V = osc.HarmonicOscillator(1.0)

# Verify backend selection
print('Default backend:', SplitOperatorSolver(grid, V, 0.01, hbar=1.0, m=1.0).backend)
print('Cupy backend:', SplitOperatorSolver(grid, V, 0.01, hbar=1.0, m=1.0, backend='cupy').backend)

# Verify psi type
if cupy_available():
    solver_c = SplitOperatorSolver(grid, V, 0.01, hbar=1.0, m=1.0, backend='cupy')
    psi = solver_c._upload(grid.gaussian(0))
    print('Cupy psi type:', type(psi.psi))
    print('Has device:', hasattr(psi.psi, 'device'))
    print('Fix verified: gpu=True -> backend=cupy works!')
