import sys
sys.path.insert(0, r"C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20")
from cpd_v1_evaluator_contract import state_from_cores
from scipy.ndimage import gaussian_filter
import numpy as np

def circulation_map(wf, label):
    g = wf.grid
    phase = np.angle(wf.psi)
    def wrapped(a, b):
        return (b - a + np.pi) % (2.0 * np.pi) - np.pi
    circ = (wrapped(phase[:-1, :-1], phase[1:, :-1]) + wrapped(phase[1:, :-1], phase[1:, 1:])
            + wrapped(phase[1:, 1:], phase[:-1, 1:]) + wrapped(phase[:-1, 1:], phase[:-1, :-1]))
    charge = np.rint(circ / (2.0 * np.pi)).astype(int)
    rho = gaussian_filter(wf.probability_density, sigma=(1.0 / g.dx, 1.0 / g.dy), mode="constant")
    keep = (charge != 0) & (rho[:-1, :-1] > 0.2 * rho.max())
    print("--- " + label + " ---")
    print("rho.max =", rho.max(), " rho.min =", rho.min())
    for i in range(charge.shape[0]):
        row = []
        for j in range(charge.shape[1]):
            row.append(str(charge[i, j]) if keep[i, j] else ".")
        print("  y=%.3f %s" % (g.y[i], " ".join(row)))
    kept = [(round(g.x[i] + 0.5 * g.dx, 4), round(g.y[j] + 0.5 * g.dy, 4), int(charge[i, j]))
            for i, j in zip(*np.nonzero(keep))]
    print("kept (x,y,q):", kept[:14])

wf1 = state_from_cores(N=64, L=5.0, cores=[(0.0, 0.0, +1)])
circulation_map(wf1, "single +1 vortex")

wf2 = state_from_cores(N=64, L=5.0, cores=[(1.0, 0.0, +1), (-1.0, 0.0, -1)])
circulation_map(wf2, "pair +1,-1")
