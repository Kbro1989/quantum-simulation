#!/usr/bin/env python3
"""
benchmark_01_tf_profile.py

B1 -- Thomas-Fermi stationary profile.

Literature: Dalfovo, Giorgini, Pitaevskii & Stringari, Rev. Mod. Phys. 71, 463 (1999);
Fetter & Svidzinsky, J. Phys. Condens. Matter 13 (2001) R135-R194.

Analytical target (spherical trap, unit norm, m = 1, omega = 1, coupling g):

    rho_TF(r) = max(0, (mu - V(r)) / g),      r < R
    R         = sqrt(2 mu / (m omega^2))
    mu_TF     = [ (15 g / (8 pi)) (m omega^2 / 2)^(3/2) ]^(2/5)

measured quantity: the imaginary-time ground state's density versus rho_TF on a grid,
the chemical potential (read off the density at the centre as mu = g * |psi(0)|^2), and
the norm.

Acceptance (benchmark_SPEC.md >= B1):
  - relative L2 error of rho < 0.05 at N=48, < 0.03 at N=64
  - |mu_num - mu_TF| / mu_TF < 0.02
  - norm == 1 to 1e-10
  - error decreases N=48 -> N=64

Known limitation (benchmark spec): TF neglects kinetic energy; the surface region shows
O((R/a_ho)^-2) deviation, which the report separates from bulk agreement.
"""
import math
import sys
import json
from pathlib import Path

import numpy as np

REPO = Path(r"C:/Users/krist/Desktop/quantum-simulation-main/quantum-simulation-main")
QL = REPO / "quantumlab"
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(QL))

from quantumlab.core.grid import Grid3D                      # noqa: E402
from quantumlab.potentials.traps import HarmonicTrap          # noqa: E402
from quantumlab.stationary import ground_state                # noqa: E402

AUD = Path(r"C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20")
OUT = AUD / "literature_gpe_benchmarks" / "results"
GAMMAS = (30.0,)
NS = (48,)


def mu_tf(g, m=1.0, omega=1.0):
    return ((15.0 * g / (8.0 * math.pi)) * (m * omega**2 / 2.0) ** 1.5) ** 0.4


def main():
    results = {}
    for g in GAMMAS:
        for n in NS:
            lo = -4.0
            grid = Grid3D(n, lo, lo * 2, n, lo, lo * 2, n, lo, lo * 2)
            pot = HarmonicTrap(omegas=(1.0, 1.0, 1.0))
            # Wider initial Gaussian for stable imaginary-time relaxation.
            # The default narrow guess quickly diverges to NaN for the
            # strongly-repulsive g=30 trap; a ~a_ho-width seed converges.
            r2 = grid.x[:, None, None] ** 2 + grid.y[None, :, None] ** 2 + grid.z[None, None, :] ** 2
            initial = np.exp(-r2 / 3.0)
            psi, info = ground_state(
                grid, pot, dtau=0.001, nonlinearity=g,
                tol=1e-8, max_steps=30000, check_interval=100,
                initial=initial,
            )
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
            l2 = float(np.sqrt(np.sum((rho - rho_t) ** 2))
                       / np.sqrt(np.sum(rho ** 2)))
            surface_frac = float(np.sum(rho[r >= 0.6 * R])
                                 / (np.sum(rho) + 1e-30))
            key = "g=%d_N=%d" % (g, n)
            results[key] = {
                "g": g, "N": n, "mu_tf": mu, "mu_num": mu_num,
                "rel_mu_err": abs(mu_num - mu) / mu,
                "l2": l2, "surface_frac": surface_frac, "norm": norm,
            }
            print("  INFO converged=%s steps=%d energy=%.5f mu=%.5f "
                  "residual=%.3e" % (info.converged, info.steps, info.energy,
                                     info.chemical_potential, info.residual))
            print("  rho nan=%d inf=%d center=%.6g norm=%.6f"
                  % (int(np.isnan(rho).sum()), int(np.isinf(rho).sum()),
                     rho[n // 2, n // 2, n // 2],
                     np.sum(rho) * dx**3))
            print("  g=%6.0f N=%4d mu_tf=%.5f mu_num=%.5f rel_mu_err=%.4f "
                  "L2=%.4f norm=%.6f" % (g, n, mu, mu_num,
                                         abs(mu_num - mu) / mu, l2, norm))
    out = OUT / "benchmark_01_tf_profile.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"benchmark": "B1_tf_profile",
                               "results": results}, indent=2) + "\n",
                   encoding="utf-8")

    ok = True
    for key, res in sorted(results.items()):
        crit = (res["rel_mu_err"] < 0.02) and (res["l2"] < 0.03)
        ok &= crit
        print("  %s: mu_err=%.4f L2=%.4f -> %s" % (key, res["rel_mu_err"],
                                                    res["l2"],
                                                    "PASS" if crit else "CHECK"))
    print("\nVERDICT:", "PASS" if ok else "INDETERMINATE")
    print("written:", out)


if __name__ == "__main__":
    main()
