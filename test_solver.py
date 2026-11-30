import sys
sys.path.insert(0, '.')

# Read and exec the split_operator module content up to the class definition
with open('quantumlab/solvers/split_operator.py', 'r') as f:
    content = f.read()

# Extract everything before 'class SplitOperatorSolver'
module_code = content.split('class SplitOperatorSolver')[0]
exec(module_code)

# Now define the class with explicit step implementation
exec('''
from quantumlab.solvers.backends import get_backend
from quantumlab.solvers.base import Solver

class SplitOperatorSolver(Solver):
    def __init__(self, grid, potential, dt: float, hbar: float=1.0, m: float=1.0):
        super().__init__(grid, potential, dt, hbar, m)
        self._be = get_backend("numpy")
        self.grid = grid
        self.potential = potential
        self.dt = dt
        self.hbar = hbar
        self.m = m
        print("Constructor done. Backend:", self._be.name)
    
    def step(self, wavefunction):
        pass
''')

# Now test
from quantumlab.core.grid import Grid1D
from quantumlab.potentials import oscillator as osc

grid = Grid1D(64, -4, 4)
V = osc.HarmonicOscillator(1.0)
solver = SplitOperatorSolver(grid, V, 0.01, hbar=1.0, m=1.0)
print("Success:", solver._be.name)
