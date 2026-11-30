import sys
sys.path.insert(0, r"C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20")
from cpd_v1_evaluator_contract import state_from_cores, vortex_positions
wf = state_from_cores(N=64, L=5.0, cores=[(1.0,0.0,+1),(-1.0,0.0,-1)])
pos, charges = vortex_positions(wf)
print("pos shape:", pos.shape, "charges:", charges)
print("positions:", pos.tolist())
print("psi at (±1,0):", abs(wf.psi[32,32]), wf.psi[32,32].real, wf.psi[32,32].imag)
g = wf.grid
for cx in (1.0, -1.0):
    i = int(round((cx - g.x_min)/g.dx))
    j = int(round((0.0 - g.y_min)/g.dy))
    print(f"near ({cx},0): i={i} j={j} |psi|={abs(wf.psi[i,j]):.3e}")
print("g.x[32] =", g.x[32], " y[32] =", g.y[32])
print("dxy =", g.dx)
