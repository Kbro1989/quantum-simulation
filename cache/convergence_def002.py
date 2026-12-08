
import json
import os
import sys
import numpy as np

# Add repo to path
REPO_ROOT = "/c/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20"
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from quantumlab.solvers.split_step_1d import SplitStep1DSolver
from quantumlab.solvers.split_step_2d import SplitStep2DSolver
from quantumlab.solvers.split_step_3d import SplitStep3DSolver
from quantumlab.core.grid import Grid1D, Grid2D, Grid3D
from quantumlab.core.wavefunction import WaveFunction1D, WaveFunction2D, WaveFunction3D
from quantumlab.potentials.traps import HarmonicTrap

def run_convergence_1d():
    """Run 1D solver at dt, dt/2, dt/4 and measure convergence."""
    results = {}
    times = [0.1, 0.05, 0.025]
    
    for i, dt in enumerate(times):
        grid = Grid1D(128, -5.0, 5.0)
        potential = HarmonicTrap([1.0], m=1.0, center=(0,))
        solver = SplitStep1DSolver(grid, potential, dt=dt)
        
        # Initial wavefunction
        psi0 = np.exp(-0.5 * (grid.x / 0.5) ** 2)
        wf = solver.step(WaveFunction1D(grid, psi0))
        
        results[dt] = {
            "dt": dt,
            "final_time": solver.t,
            "grid_size": grid.N,
            "psi_norm": float(np.sqrt(np.sum(np.abs(wf.psi)**2) * grid.dx)),
        }
    
    return results

def run_convergence_2d():
    """Run 2D solver at dt, dt/2, dt/4 and measure convergence."""
    results = {}
    times = [0.1, 0.05, 0.025]
    
    for i, dt in enumerate(times):
        grid = Grid2D(64, -5.0, 5.0, 64, -5.0, 5.0)
        potential = HarmonicTrap([1.0], m=1.0, center=(0, 0))
        solver = SplitStep2DSolver(grid, potential, dt=dt)
        
        psi0 = np.ones((grid.N_x, grid.N_y))
        wf = solver.step(WaveFunction2D(grid, psi0))
        
        results[dt] = {
            "dt": dt,
            "final_time": solver.t,
            "grid_size": f"{grid.N_x}x{grid.N_y}",
            "psi_norm": float(np.sqrt(np.sum(np.abs(wf.psi)**2) * grid.dx * grid.dy)),
        }
    
    return results

def run_convergence_3d():
    """Run 3D solver at dt, dt/2, dt/4 and measure convergence."""
    results = {}
    times = [0.1, 0.05, 0.025]
    
    for i, dt in enumerate(times):
        grid = Grid3D(32, -5, 5, 32, -5, 5, 32, -5, 5)
        potential = HarmonicTrap([1.0], m=1.0, center=(0, 0, 0))
        solver = SplitStep3DSolver(grid, potential, dt=dt)
        
        psi0 = np.exp(-0.5 * (grid.x / 0.5) ** 2)
        psi0_3d = np.tile(psi0[:, None, None], (1, 32, 32))
        wf = solver.step(WaveFunction3D(grid, psi0_3d))
        
        results[dt] = {
            "dt": dt,
            "final_time": solver.t,
            "grid_size": f"{grid.N_x}x{grid.N_y}x{grid.N_z}",
            "psi_norm": float(np.sqrt(np.sum(np.abs(wf.psi)**2) * grid.dx * grid.dy * grid.dz)),
        }
    
    return results

if __name__ == "__main__":
    print("Running DEF-002 CPU convergence experiments...")
    
    output = {
        "1d": run_convergence_1d(),
        "2d": run_convergence_2d(),
        "3d": run_convergence_3d(),
    }
    
    print(json.dumps(output, indent=2))
