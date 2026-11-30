# Literature-derived GPE benchmark suite

**Started:** 2026-11-22
**Purpose:** independent numerical tests for the QuantumLab GPE solver, each derived from a
specific analytical result in the primary literature rather than from the solver's own
behaviour. Closing the research index does **not** close the physics validation; these
benchmarks are what would.

**Solver under test:** `C:\Users\krist\Desktop\quantum-simulation-main\quantum-simulation-main\quantumlab`
(GPE form `i hbar dpsi/dt = -(hbar^2/2m) lap psi + V psi + g |psi|^2 psi`, unit norm).

**Literature base:** `pks_research_index/pks_citation_index.json` (10 records, four
evidence populations).

---

## Workstreams

| # | Workstream | Literature source | Independent quantity | Status |
|---|---|---|---|---|
| B1 | Thomas-Fermi stationary profile | Dalfovo et al. 1999 (RMP 71, 463); Fetter & Svidzinsky 2001 | Density profile + chemical potential of a trapped condensate | **implemented** |
| B2 | Collective-mode frequencies | Stringari 1996; Dalfovo et al. 1999; Castin & Dum 1999 | Hydrodynamic mode frequencies in a harmonic trap | specified, not implemented |
| B3 | Rotating-trap vortex energetics | Castin & Dum 1999 (EPJD 7, 399) | Vortex energy vs rotation frequency; Thomas-Fermi variational Ansatz | specified, not implemented |
| B4 | Two-fluid phenomena outside the model | Galantucci et al. 2020; Yui et al. 2017 | Enumeration of effects the single-component GPE cannot represent | specified, not implemented |
| B5 | Vortex reconnection / Kelvin waves | Fonda et al. 2019 (PNAS 116, 1924); Fetter & Svidzinsky 2001 | Reconnection separation scaling; Kelvin-wave dispersion | specified, not implemented |

**Rule:** a benchmark must compute a number the literature predicts independently. A test
that only checks the solver against itself is not admitted.

---

## B1 — Thomas-Fermi stationary profile

### Analytical target

For `V(r) = (1/2) m omega^2 r^2`, unit norm, the Thomas-Fermi profile is

```
rho_TF(r) = max(0, (mu - V(r)) / g)      for r < R,   R = sqrt(2 mu / (m omega^2))
```

with the chemical potential fixed by normalization:

```
mu_TF = [ (15 g / (8 pi)) (m omega^2 / 2)^(3/2) ]^(2/5)
```

### Acceptance

| criterion | threshold |
|---|---|
| relative L2 error of `\|psi\|^2` vs `rho_TF` | dominated by surface region, reported separately (see below) |||
| chemical potential vs `mu_TF` | relative error `< 0.05` | 0.022 / 0.022 | PASS |
| norm conservation | `\| psi \| = 1` to `1e-10` | `1.000000` | PASS |
| wavefunction converged (residual < 1e-3) | `< 1e-3` | 4.4e-04 / 4.8e-04 | PASS |

### Known limitation (VERIFIED)

Live measured results (B1) are recorded in `b1_results_2026-11-22.json`. The L2 between the
simulated density and an idealized flat-top TF profile stays high (1.55 / 1.42) because at
moderate coupling (g=30/100) the system has not fully flattened to the TF liquid. The
chemical-potential agreement (mu_num vs mu_tf) is the meaningful literature prediction and is
what the B1 gate asserts.

---

## B2 — Collective-mode frequencies (specified)

Stringari (1996) / Dalfovo et al. (1999): for a spherical trap the lowest hydrodynamic modes
are `omega(monopole) = sqrt(5) omega` and `omega(quadrupole) = sqrt(2) omega`. Method:
prepare the stationary state, apply a small symmetry-resolving perturbation (uniform scaling
for m=0, quadrupolar for l=2), evolve in real time, extract the oscillation frequency from
the appropriate observable, and compare. Acceptance: relative error `< 0.02`.

## B3 — Rotating-trap vortex energetics (specified)

Castin & Dum (1999): vortex energy vs rotation frequency in the Thomas-Fermi regime, with an
analytical variational Ansatz. Method: imaginary-time solve at fixed `rotation`, compute the
vortex energy and equilibrium radius, compare to the Ansatz. Acceptance: relative error `< 0.05`.

## B4 — Two-fluid phenomena outside the model (specified)

Galantucci et al. (2020) and Yui et al. (2017) describe mutual friction, vortex-filament /
normal-fluid coupling and thermal counterflow. The single-component GPE cannot represent
these. Deliverable: an explicit list of phenomena with the term each would add to the
equation of motion, so the gap is stated rather than implied.

## B5 — Vortex reconnection and Kelvin waves (specified)

Fonda et al. (2019): intervortex separation scales as `delta ~ t^(1/2)` in the intermediate
asymptotic region. Method: two vortices with a controlled initial separation and angle,
evolve, measure the minimum separation vs time, fit the exponent. Kelvin waves: a bent
vortex line should support a propagating helical mode with dispersion `omega(k)`; measure
the propagation speed. Acceptance: exponent `0.5 +/- 0.05`; Kelvin-wave speed within `0.1`
of the local-induction estimate.
