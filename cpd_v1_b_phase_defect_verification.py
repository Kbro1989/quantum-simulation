#!/usr/bin/env python3
"""CPD-V1-B — phase-defect-aware winding verification (discriminating experiment).

Implements the research qualification without touching the production detector:

  A  existing plaquette winding          -> production baseline (called, not copied)
  B  complex link-variable circulation   -> U_ij = psi_j conj(psi_i)/|...|
  C  offset-contour integral             -> geometric cross-verification
  D  local zero localization             -> Re(psi)=0 AND Im(psi)=0 jointly
  E  pseudo-vorticity Jacobian           -> independent orientation sign

Acceptance follows the research matrix: an INVALID contour/plaquette is never
forced to an integer, and zero-amplitude samples are treated as undefined phase.

Run:  python cpd_v1_b_phase_defect_verification.py
"""
import sys
from pathlib import Path

import numpy as np

QS = Path(r"C:\Users\krist\Desktop\quantum-simulation-main\quantum-simulation-main")
sys.path.insert(0, str(QS))

from quantumlab.core.grid import Grid2D                       # noqa: E402
from quantumlab.core.wavefunction import WaveFunction2D       # noqa: E402
from quantumlab.observables.current import vortex_positions    # noqa: E402

TWO_PI = 2.0 * np.pi


# --------------------------------------------------------------------------
# state construction
# --------------------------------------------------------------------------
def vortex_state(N, L, cores):
    """Sum of unit/antivortex factors f_k = (dx + s*i*dy), normalised."""
    g = Grid2D(N, -L, L, N, -L, L)
    psi = np.zeros(g.shape, dtype=complex)
    for (cx, cy, s) in cores:
        dx, dy = g.X - cx, g.Y - cy
        r2 = dx ** 2 + dy ** 2
        psi += (dx + 1j * s * dy) * np.exp(-r2 / 2.0)
    psi /= np.sqrt(np.sum(np.abs(psi) ** 2) * g.dx * g.dy)
    return WaveFunction2D(g, psi)


# --------------------------------------------------------------------------
# A — production plaquette detector
# --------------------------------------------------------------------------
def method_A(wf):
    pos, charges = vortex_positions(wf)
    return pos, charges


# --------------------------------------------------------------------------
# B — complex link-variable circulation on a closed lattice loop
# --------------------------------------------------------------------------
def method_B(psi, grid, cx, cy, half_width=2):
    """q = (1/2pi) sum arg(U_ij) around a square lattice ring.

    Links whose endpoints include a zero-amplitude sample are INVALID, not zero.
    """
    i0 = int(np.argmin(np.abs(grid.x - cx)))
    j0 = int(np.argmin(np.abs(grid.y - cy)))
    Nx, Ny = grid.N_x, grid.N_y
    ring = []
    for d in range(-half_width, half_width):
        ring.append(((i0 + d) % Nx, (j0 - half_width) % Ny))
    for d in range(-half_width, half_width):
        ring.append(((i0 + half_width) % Nx, (j0 + d) % Ny))
    for d in range(half_width, -half_width, -1):
        ring.append(((i0 + d) % Nx, (j0 + half_width) % Ny))
    for d in range(half_width, -half_width, -1):
        ring.append(((i0 - half_width) % Nx, (j0 + d) % Ny))

    total, n_invalid = 0.0, 0
    n = len(ring)
    for k in range(n):
        a, b = ring[k], ring[(k + 1) % n]
        pa, pb = psi[a], psi[b]
        if abs(pa) == 0.0 or abs(pb) == 0.0:
            n_invalid += 1
            continue
        u = pb * np.conj(pa)
        u = u / abs(u)
        total += np.angle(u)
    q = total / TWO_PI
    return q, n_invalid


# --------------------------------------------------------------------------
# C — offset-contour integral
# --------------------------------------------------------------------------
def method_C(psi, grid, cx, cy, radius, npts=720):
    th = np.linspace(0.0, TWO_PI, npts, endpoint=False)
    xs, ys = cx + radius * np.cos(th), cy + radius * np.sin(th)
    ix = (xs - grid.x_min) / grid.dx
    iy = (ys - grid.y_min) / grid.dy
    i0 = np.floor(ix).astype(int) % grid.N_x
    j0 = np.floor(iy).astype(int) % grid.N_y
    i1, j1 = (i0 + 1) % grid.N_x, (j0 + 1) % grid.N_y
    fx, fy = ix - np.floor(ix), iy - np.floor(iy)
    s = (psi[i0, j0] * (1 - fx) * (1 - fy) + psi[i1, j0] * fx * (1 - fy)
         + psi[i0, j1] * (1 - fx) * fy + psi[i1, j1] * fx * fy)
    amp = np.abs(s)
    n_zero = int((amp == 0.0).sum())
    phi = np.angle(s)
    d = np.diff(np.append(phi, phi[0]))
    d = (d + np.pi) % TWO_PI - np.pi
    return float(np.sum(d) / TWO_PI), float(amp.min()), n_zero


# --------------------------------------------------------------------------
# D — local zero localization (joint Re/Im least-squares crossing)
# --------------------------------------------------------------------------
def method_D(psi, grid, cx, cy, half=3):
    i0 = int(np.argmin(np.abs(grid.x - cx)))
    j0 = int(np.argmin(np.abs(grid.y - cy)))
    xs = grid.x[i0 - half:i0 + half + 1]
    ys = grid.y[j0 - half:j0 + half + 1]
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    Z = psi[i0 - half:i0 + half + 1, j0 - half:j0 + half + 1]
    A = np.column_stack([X.ravel() - cx, Y.ravel() - cy, np.ones(X.size)])
    coef_r, *_ = np.linalg.lstsq(A, Z.real.ravel(), rcond=None)
    coef_i, *_ = np.linalg.lstsq(A, Z.imag.ravel(), rcond=None)
    M = np.array([[coef_r[0], coef_r[1]], [coef_i[0], coef_i[1]]])
    rhs = np.array([-coef_r[2], -coef_i[2]])
    try:
        delta = np.linalg.solve(M, rhs)
    except np.linalg.LinAlgError:
        return None
    return cx + delta[0], cy + delta[1]


# --------------------------------------------------------------------------
# E — pseudo-vorticity orientation at the localized zero
# --------------------------------------------------------------------------
def method_E(psi, grid, zx, zy):
    i = int(np.argmin(np.abs(grid.x - zx)))
    j = int(np.argmin(np.abs(grid.y - zy)))
    re, im = psi.real, psi.imag
    dr_dx = (re[i + 1, j] - re[i - 1, j]) / (2 * grid.dx)
    dr_dy = (re[i, j + 1] - re[i, j - 1]) / (2 * grid.dy)
    di_dx = (im[i + 1, j] - im[i - 1, j]) / (2 * grid.dx)
    di_dy = (im[i, j + 1] - im[i, j - 1]) / (2 * grid.dy)
    jac = dr_dx * di_dy - dr_dy * di_dx
    return float(jac)


# --------------------------------------------------------------------------
# test matrix
# --------------------------------------------------------------------------
def run():
    rows, failures = [], []

    def record(tag, expected, got, ok, detail=""):
        rows.append((tag, expected, got, ok, detail))
        if not ok:
            failures.append(tag)

    cases = [
        ("T1 node-centred      N=64",  64, 5.0, [(0.0, 0.0, +1)]),
        ("T2 half-grid offset  N=64",  64, 5.0, [(0.5 * 10 / 64, 0.5 * 10 / 64, +1)]),
        ("T3 node-centred      N=96",  96, 5.0, [(0.0, 0.0, +1)]),
        ("T4 half-grid offset  N=96",  96, 5.0, [(0.5 * 10 / 96, 0.5 * 10 / 96, +1)]),
        ("T5 arbitrary sub-grid N=128", 128, 5.0, [(0.137, -0.211, +1)]),
        ("T6 two opposite       N=128", 128, 5.0,
         [(-1.3, 0.4, +1), (1.3, -0.4, -1)]),
        ("T7 antivortex         N=64",  64, 5.0, [(0.0, 0.0, -1)]),
    ]

    print(f"{'case':<26s} {'A(q,n)':>12s} {'B(q,bad)':>11s} {'C(q)':>8s} "
          f"{'D dist':>8s} {'E jac':>9s}")
    print("-" * 88)
    for tag, N, L, cores in cases:
        wf = vortex_state(N, L, cores)
        pos, chg = method_A(wf)
        a_txt = f"{int(chg[0]) if len(chg) else 0:+d},{len(pos)}"

        cx, cy, s = cores[0]
        qb, bad = method_B(wf.psi, wf.grid, cx, cy)
        qc, amin, nzero = method_C(wf.psi, wf.grid, cx, cy, 1.2)

        z = method_D(wf.psi, wf.grid, cx, cy)
        ddist = float(np.hypot(z[0] - cx, z[1] - cy)) if z else float("nan")
        jac = method_E(wf.psi, wf.grid, z[0], z[1]) if z else float("nan")

        print(f"{tag:<26s} {a_txt:>12s} {qb:>8.3f}/{bad:<2d} {qc:>8.3f} "
              f"{ddist:>8.4f} {jac:>9.3e}")

        # acceptance: expected net charge from C on a safe contour
        record(tag + " |C| charge", f"{s:+d}", f"{qc:+.3f}", abs(qc - s) <= 0.05)
        record(tag + " |D| converged", "<0.30", f"{ddist:.4f}", ddist < 0.30)
        record(tag + " |E| sign", "sign match",
               "ok" if (jac != 0 and np.sign(jac) == np.sign(s)) else "MISMATCH",
               jac != 0 and np.sign(jac) == np.sign(s))

    # explicit invalidity checks -------------------------------------------------
    print("-" * 88)
    wf_node = vortex_state(64, 5.0, [(0.0, 0.0, +1)])
    q_r0, amin0, nz0 = method_C(wf_node.psi, wf_node.grid, 0.0, 0.0, 0.0)
    print(f"contour radius 0.0 (through exact zero): q={q_r0:+.3f} min|psi|={amin0:.3e} "
          f"zeros={nz0}  -> must be INVALID, not a winding")
    record("contour through exact zero flagged INVALID", "invalid",
           "invalid" if nz0 > 0 else "valid", nz0 > 0)

    print("\n" + "=" * 88)
    print("ACCEPTANCE")
    print("=" * 88)
    for tag, exp, got, ok, det in rows:
        print(f"  {'PASS' if ok else 'FAIL'}  {tag:<34s} expected={exp:<12s} got={got}")
    print("\n" + ("RESULT: PASS — all acceptance rows satisfied" if not failures
                  else f"RESULT: FAIL — {len(failures)} row(s): {failures}"))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(run())
