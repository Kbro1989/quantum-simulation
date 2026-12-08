import numpy as np
from scipy.fft import fft2, ifft2
from quantumlab.solvers.base import Solver
from quantumlab.core.wavefunction import WaveFunction2D

class SplitStep2DSolver(Solver):
    """
    2D Split-Step Fourier Method (SSFM) solver for the time-dependent
    Schrödinger equation on a 2D spatial grid.

    The symmetric splitting operator is applied as:
        ψ(t+dt) = U_V · FFT2⁻¹[ U_T · FFT2[ U_V · ψ(t) ] ]

    where U_V = exp(-i·V·dt/(2ℏ)) and U_T = exp(-i·T_k·dt/ℏ).
    """

    def __init__(self, grid, potential, dt: float, hbar: float = 1.0, m: float = 1.0):
        super().__init__(grid, potential, dt, hbar, m)
        self.T_k = self.hbar**2 * (self.grid.K_x**2 + self.grid.K_y**2) / (2.0 * self.m)
        self.U_T = None
        # Static V cached at construction time, used when potential is not
        # time-dependent. initial value is a placeholder; _update_operators
        # computes the correct value at t=0.
        self.V_static = np.asarray(self.potential.evaluate(self.grid), dtype=float)
        self.t = 0.0
        self._update_operators(0.0)

    def potential_at(self, t: float) -> np.ndarray:
        """V(r, t) — authoritative evaluation.  If potential is time-dependent,
        dispatch to evaluate_at(grid, t), otherwise return the static V cached
        at construction time."""
        if getattr(self.potential, 'time_dependent', False):
            return np.asarray(self.potential.evaluate_at(self.grid, t), dtype=float)
        return self.V_static

    def update_operators(self):
        self.U_V = np.exp(-1j * self.V * self.dt / (2.0 * self.hbar))
        self.U_T = np.exp(-1j * self.T_k * self.dt / self.hbar)

    def _update_operators(self, t: float):
        """Recompute U_V using the current potential at time t."""
        self.V = np.asarray(self.potential_at(t), dtype=float)
        self.update_operators()

    def step(self, wavefunction: WaveFunction2D) -> WaveFunction2D:
        psi = wavefunction.psi.copy()
        # First half-step: U_V(t + dt/2) — potential evaluated at midpoint
        self._update_operators(self.t + self.dt / 2.0)
        psi *= self.U_V
        # Full step in momentum space
        psi_k = fft2(psi)
        psi_k *= self.U_T
        psi = ifft2(psi_k)
        # Second half-step: potential at t + dt/2
        psi *= self.U_V
        self.t += self.dt
        return WaveFunction2D(self.grid, psi)
