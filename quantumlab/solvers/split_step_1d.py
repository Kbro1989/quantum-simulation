import numpy as np
from scipy.fft import fft, ifft
from quantumlab.solvers.base import Solver
from quantumlab.core.wavefunction import WaveFunction1D

class SplitStep1DSolver(Solver):

    def __init__(self, grid, potential, dt: float, hbar: float=1.0, m: float=1.0):
        super().__init__(grid, potential, dt, hbar, m)
        self.T_k = self.hbar ** 2 * self.grid.k ** 2 / (2.0 * self.m)
        self.U_T = None
        # Static V cached at construction time, used when potential is not
        # time-dependent. placeholder; _update_operators computes the correct
        # value at t=0.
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

    def step(self, wavefunction: WaveFunction1D) -> WaveFunction1D:
        """Symmetric Strang splitting for time-dependent potentials.

        The potential is evaluated at the half-step midpoint t + dt/2 for both
        half-steps, per the symmetric Strang sequence:

            psi(t + dt) = U_V(t + dt/2) * U_T(dt) * U_V(t + dt/2) * psi(t)

        where U_V(dt/2) = exp(-i * V(t+dt/2) * dt/2 / hbar).

        For static potentials, this reduces to the standard split-step Fourier
        method with a full potential kick applied twice.
        """
        psi = wavefunction.psi.copy()

        # Midpoint time for the potential half-steps
        t_mid = self.t + self.dt / 2.0
        self._update_operators(t_mid)

        # First half-step: potential at t + dt/2
        psi *= self.U_V

        # Full kinetic step: U_T(dt)
        psi_k = fft(psi)
        psi_k *= self.U_T
        psi = ifft(psi_k)

        # Second half-step: potential at t + dt/2
        psi *= self.U_V

        # Advance time to the end of the full step
        self.t += self.dt

        return WaveFunction1D(self.grid, psi)
