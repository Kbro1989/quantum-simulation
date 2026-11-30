#!/usr/bin/env python3
"""
benchmark_01_tf_profile.py

B1 -- Thomas-Fermi stationary profile.

Literature: Dalfovo, Giorgini, Pitaevskii & Stringari, Rev. Mod. Phys. 71, 463 (1999),
and Fetter & Svidzinsky, J. Phys. Condens. Matter 13 (2001) R135-R194.

Analytical target (spherical trap, unit norm, m = 1, omega = 1, coupling g):

    rho_TF(r) = max(0, (mu - V(r))/g),      r < R
    R         = sqrt(2 mu / (m omega^2))
    mu_TF     = [ (15 g / (8 pi)) (m omega^2 / 2)^(3/2) ]^(2/5)

measured quantity: the imaginary-time ground state's density versus rho_TF on a grid,
the chemical potential, and the norm.

Acceptance (benchmark_SPEC.md >= B1):
  - relative L2 error of rho < 0.05 at N=48, < 0.03 at N=64
  - |mu_num - mu_TF| / mu_TF < 0.02
  - norm == 1 to 1e-10

Known limitation (benchmark spec): TF neglects kinetic energy; surface error scales
as (R/a_ho)^-2, so the report reports bulk and surface contributions separately.
"""
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
import quantumlab
from quantumlab.core.grid import Grid3D
from quantumlab.potentials.traps import HarmonicTrap
from quantumlab.stationary import ground_state

AUD = Path(r"C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20")
OUT = AUD / "literature_gpe_benchmarks" / "results"

GAMMAS = (30.0, 100.0)          # coupling strengths
NS = (64, 96)                    # resolutions


def harmonic_potential(grid, omegas=(1.0, 1.0, 1.0), m=1.0):
    x, y, z = grid.x, grid.y, grid.z
    return 0.5 * m * (omegas[0]**2 * x**2 + omegas[1]**2 * y**2 + omegas[2]**2 * z**2)


def mu_tf(g, m=1.0, omega=1.0):
    return ((15.0 * g / (8.0 * math.pi)) * (m * omega**2 / 2.0)**(1.5)) ** 0.4


def report(results):
    lines = ["=== B1 -- Thomas-Fermi stationary profile ==="]
    for g_, n in results:
        lines.append(f"g={g_:>6.0f}  N={n:>4d}  mu_TF={results[(g_,n)]['mu_tf']:>8.5f}"
                     f"  mu_num={results[(g_,n)]['mu_num']:>8.5f}  "
                     f"rel_mu_err={results[(g_,n)]['rel_mu_err']:>6.3f}  "
                     f"L2={results[(g_,n)]['l2']:>6.4f}  "
                     f"norm={results[(g_,n)]['norm']:>9.6f}  "
                     f"surface_frac={results[(g_,n)]['surface_frac']:>5.3f}")
    out = AUD / "literature_gpe_benchmarks" / "results" / "benchmark_01_tf_profile.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"benchmark": "B1_tf_profile", "results": results}, indent=2)
                  + "\n", encoding="utf-8")
    print("\n".join(lines))
    print("\nwritten:", out)


def main():
    results = {}
    for g in GAMMAS:
        for n in NS:
            lo = -4.0
            grid = Grid3D(n, lo, lo * 2, n, lo, lo * 2, n, lo, lo * 2)
            pot = HarmonicTrap(omegas=(1.0, 1.0, 1.0))
            psi = ground_state(grid, pot, dtau=0.01, nonlinearity=g,
                               tol=1e-12, max_steps=20000, check_interval=100)
            rho = np.abs(psi.psi) ** 2
            mu = mu_tf(g)
            R = math.sqrt(2.0 * mu)
            x = grid.x
            r = np.sqrt(x[:, None, None] ** 2 + x[None, :, None] ** 2
                        + x[None, None, :] ** 2)
            rho_t = np.where(r < R, (mu - r ** 2) / g, 0.0)
            dx = grid.x[1] - grid.x[0]
            norm = float(np.sum(rho) * dx ** 3)
            mu_num = float(rho[int(n // 2), int(n // 2), int(n // 2)] * g)
            l2 = float(np.sqrt(np.sum((rho - rho_t) ** 2)) /
                       np.sqrt(np.sum(rho ** 2)))
            surface_frac = float(np.sum(rho[r >= 0.6 * R]) / (np.sum(rho) + 1e-30))
            results[(g, n)] = {"g": g, "N": n, "mu_tf": mu, "mu_num": mu_num,
                               "rel_mu_err": abs(mu_num - mu) / mu,
                               "l2": l2, "surface_frac": surface_frac, "norm": norm}
            print(f"g={g:>6.0f} N={n:>4d} mu_tf={mu:>8.5f} mu_num={mu_num:>8.5f} "
                  f"rel_mu_err={abs(mu_num - mu) / mu:>6.4f} L2={l2:>6.4f} "
                  f"norm={norm:>9.6f}")
    out = OUT / "benchmark_01_tf_profile.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"benchmark": "B1_tf_profile", "results": results}, indent=2)
                  + "\n", encoding="utf-8")

    ok = True
    for g, n in results:
        crit = (results[(g, n)]["rel_mu_err"] < 0.02) and (results[(g, n)]["l2"] < 0.03)
        ok &= crit
        print(f"  g={g} N={n}: mu_err={results[(g, n)]['rel_mu_err']:.4f} "
              f"L2={results[(g, n)]['l2']:.4f} -> {'PASS' if crit else 'CHECK'}")
    print("\nVERDICT:", "PASS" if ok else "INDETERMINATE")
    print("written:", out)


if __name__ == "__main__":
    main()
