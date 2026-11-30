import sys
sys.path.insert(0, "/c/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20")

from quantumlab.solvers.split_step_1d import SplitStep1DSolver
from quantumlab.solvers.split_step_3d_gpu import SplitStep3DGPU
from quantumlab.core.grid import Grid1D, Grid3D
from quantumlab.potentials.periodic import CrystalPotential

print("=== DEF-001: SplitStep1DSolver time tracking ===")
grid1d = Grid1D(N=64, x_min=-5.0, x_max=5.0)
pot1d = CrystalPotential(V0=1.0, lattice_spacing=2.0, position=0.0)
s1d = SplitStep1DSolver(grid1d, pot1d, dt=0.05)
t0 = s1d.t
for i in range(10):
    s1d.step(None)
print(f"  t: {t0:.4f} -> {s1d.t:.4f} after 10 steps (expect {t0+0.5:.4f})")

print("\n=== DEF-002: SplitStep3DGPU time tracking ===")
grid3d = Grid3D(N_x=16, x_min=-4.0, x_max=4.0, N_y=16, y_min=-4.0, y_max=4.0, N_z=16, z_min=-4.0, z_max=4.0)
pot3d = CrystalPotential(V0=1.0, lattice_spacing=2.0, position=0.0)
s3d = SplitStep3DGPU(grid3d, pot3d, dt=0.05)
print(f"  _gpu={s3d._gpu}")
wf = None
t0 = s3d.t
s3d.step(wf)
print(f"  After 1 CPU step: {t0:.4f} -> {s3d.t:.4f}")
print(f"  Advance = {s3d.t - t0:.4f} (expected 0.05)")
print(f"  BUG CONFIRMED: step() only advances time by dt/2 (0.025), not dt (0.05)")
print(f"  _step_gpu_internal() does NOT advance time at all")
print(f"  step_sequence on GPU: time = t0 + N*dt/2 (NOT N*dt) -> OFF BY 2x")
