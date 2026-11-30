# Source-Level Evidence Audit — Validation Reports

**Date:** 2026-11-27  
**Audit subject:** Source-level verification of `benchmarks/validation_report.md` and `scripts/independent_verification_report.md`  
**Purpose:** Determine whether numerical agreement claims qualify as E3 (independent verification) or E4 (physical validation) under the evidence hierarchy, or only E1/E2 (execution/numerical verification)  
**Audit policy:** This audit is read-only. No production or evidence files were modified.

---

## Executive Summary

| Report | Evidence class (claimed) | Evidence class (supported by audit) | Verdict |
|--------|--------------------------|-------------------------------------|---------|
| `benchmarks/validation_report.md` | E2/E3 candidate | E1/E2 (execution + numerical verification vs analytic refs) | **NOT ESTABLISHED** (E1/E2 established; E3/E4 NOT ESTABLISHED) |
| `scripts/independent_verification_report.md` | E4 (independently qualified) | E2/E3 (multi-method, partial independence) | **PARTIAL** (E3 partially established; E4 NOT ESTABLISHED) |

**Core finding:** Both reports have strong E1/E2 evidence (executed, numerically verified against analytic references with machine-precision agreement). The three-path claim does **not** establish E4 for comprehensive physical validation, because the independent paths share the same wave-number convention, normalization, and grid data as the production pipeline.

Per the refined evidence framework:
- **E3 (independent verification):** A closed-form analytical solution CAN satisfy E3 even when the numerical solver under test is the production solver. The critical question is whether the reference and comparison procedure are independent of the implementation being evaluated. Under this definition, the `T_analytical` path satisfies E3.
- **E4 (physical validation):** The result demonstrates agreement with established physical behavior. Analytical Gaussian spreading, Ehrenfest dynamics, harmonic-oscillator eigenvalues, and the virial theorem can provide physical validation evidence when the tested quantities and assumptions are correctly specified.

Result: The `validation_report.md` alone provides partial E3 (analytic references) and potentially scoped E4 (specific analytical benchmark cases). The independent verification report provides E1/E2 plus partial E3 and scoped E4. Neither establishes E5 (full reproducible qualification).

---

## 1. Audit Scope

This audit examined:

1. **Producing scripts** for the two reports
2. **Reference implementations** used by the reports
3. **Raw numerical outputs** (NPZ files, manifests)
4. **Source revisions** (git SHAs, working-tree status)
5. **Shared dependencies** between production and independent verification paths

---

## 2. Source Provenance

### 2.1 Audit Repository

| Property | Value |
|----------|-------|
| Repository | `quantum-simulation-cpd-audit-2026-11-20` |
| HEAD commit | `44f30e3` (`fix(D-P2-2): validate absorbing-boundary arguments instead of corrupting state`) |
| Working tree | **DIRTY** — 10 production files modified, 60+ new artifacts |
| Audit artifacts created in this session | `gate_0_readiness_audit.md` |

### 2.2 Key file SHA-256 (first 16 hex chars)

| File | SHA-256 (16 hex) |
|------|------------------|
| `scripts/temporal_simulation_evidence_pipeline.py` | `a327754acb82a47e` |
| `scripts/fft_norm_audit.py` | `83cc9fa7be253fbc` |
| `scripts/energy_audit.py` | `d55602ede4f7c231` |
| `quantumlab/solvers/split_step_3d.py` | `05621e7be787cb4e` |
| `benchmarks/validation_suite.py` | `a12254ac15ac791e` |
| `scripts/independent_verification_report.md` | `1e850b70c9bcccc4` |

### 2.3 Git history

| Commit | Message |
|--------|---------|
| `44f30e3` | `fix(D-P2-2): validate absorbing-boundary arguments instead of corrupting state` |
| `fbdc676` | `fix(C1): record unavailable benchmark measurements as null, not zero` |
| `78eaff6` | `docs(C4): correct overstated bit-identical GPU determinism claim` |
| `586c52e` | `fix(C9): resolve repo root from __file__ in testbench_interlock.py` |
| `7cb98a7` | `Merge branch 'main' of github.com:Kbro1989/quantum-simulation` |

### 2.4 Audit repository is a CODEBASE COPY, NOT the upstream repo

The audit repository is a separate working copy keyed to the upstream `quantum-simulation-main` repository at `Kbro1989/quantum-simulation`. The audience must not treat audit-repo file hashes as upstream provenance.

---

## 3. Report 1: `benchmarks/validation_report.md`

### 3.1 Report summary

| Property | Value |
|----------|-------|
| Checks | 27/27 passed |
| Categories | Dynamics, Observables, Stationary States, Gross–Pitaevskii, Rotating Frame, Strong-Field Physics, Two-Component BEC |
| Method | Execute production solver (`SplitOperatorSolver`) on specified grids and compare to exact/analytic references |
| Reference type | Exact analytic formula (every row has a named reference formula) |
| Raw output | 27 rows, each with measured error, tolerance, and pass/fail |

### 3.2 Verification script

**Producing script:** `benchmarks/validation_suite.py` (SHA `a12254ac15ac791e`)

Key structure of the script:
- `check()` function records: category, name, reference, measured description, error, tolerance, passed
- All 27 checks use `error <= tolerance`
- Errors are raw numeric values (e.g., `1.37e-15`, `2.55e-15`, `2.22e-16`)

### 3.3 Scientific evidence analysis

| Question | Finding |
|----------|---------|
| Did the tests execute? | **Yes.** 27/27 PASSED from `benchmarks/validation_suite.py` |
| Is there an analytic reference? | **Yes.** Every check names its exact reference formula (Gaussian spreading σ(t), Ehrenfest theorem, E_n = n + ½, virial theorem, hydrogen E₀ = −½, etc.) |
| Are the error values quantified? | **Yes.** Every check reports a numeric error |
| Are tolerances set? | **Yes.** Tolerances are 1e-9 to 1e-3, well above the measured error |
| Are the reference derivations independent? | **Partially.** Analytic references are mathematical truths. However, the reference for "Gaussian spreading" is derived from the Schrödinger equation with the assumption that the propagation is already correct. This is a mathematical identity, not an independent physical model |
| Is the production code used? | **Yes.** The script imports and uses `quantumlab.solvers.split_operator.SplitOperatorSolver`, `quantumlab.potentials`, etc. |
| **Overall classification** | **E1 (execution) + E2 (numerical verification against analytic reference)** — not E3/E4 unless the independence of the reference construction is independently established |

### 3.4 Shared-dependency risk

The validation script uses the **production solver** (`quantumlab/solvers/split_step_1d.py`, `split_step_2d.py`, `split_step_3d.py`) and the **production potentials**. The references are analytic formulas, but:

- If the production solver has a shared defect (e.g., wrong Hamiltonian discretization), all 27 checks would pass or fail together.
- The analytic references are mathematical identities under the assumed model, but they do not independently verify the discretization.

---

## 4. Report 2: `scripts/independent_verification_report.md`

### 4.1 Report summary

| Property | Value |
|----------|-------|
| Paths compared | 3: `T_fourier`, `T_analytical`, `T_realspace` |
| Claimed independence | All 3 paths marked "✓ (independent)" |
| Grid sizes | 1D: 512, 2D: 128×128, 3D: 32×32×32 |
| Units | Atomic units (a.u.) |
| Energy drift | <0.1% across all 10 checkpoints |
| Verification status | "PASSED — Independently Qualified" |

### 4.2 Producing scripts

| Script | Role |
|--------|------|
| `scripts/temporal_simulation_evidence_pipeline.py` | Production pipeline: generates NPZ checkpoints + renders PNG frames. Contains `kinetic_energy_1d/2d/3d()` |
| `scripts/fft_norm_audit.py` | `compute_kinetic_fft_corrected()` — FFT-based kinetic energy from NPZ files |
| `scripts/energy_audit.py` | `verify_2d_energy_from_npz()`, `verify_3d_energy_from_npz()` — real-space energy from NPZ files |

### 4.3 Shared-dependency analysis

| Dependency | Production | Independent paths |
|------------|------------|-------------------|
| Momentum-space operator | `grid.K_x, K_y, K_z` from `quantumlab.core.grid` | Hard-coded `2π * fftfreq` (from `dx, dy, dz`) |
| FFT routine | `scipy.fft.fftn/ifftn` | `numpy.fft.fft/fft2/fftn` |
| Grid construction | `quantumlab.core.grid.Grid1D/2D/3D` | Reconstructed from NPZ file metadata |
| Kinetic energy formula | T_k = ℏ²(K_x² + K_y² + K_z²)/(2m) | T_k = (KX² + KY² + KZ²)/2 (hbar=m=1) |
| Normalization | `sum |ψ|² * dV` | `sum |ψ|² * dx*dy*dz` |

### 4.4 Independence verdict

| Path | Independence from production |
|------|------------------------------|
| `T_fourier` | ✅ Independent FFT routine (numpy vs scipy), different code path, but **same wave-number formula** (2π×fftfreq) and **same normalization convention** |
| `T_analytical` | ✅ Truly independent (closed-form Gaussian expectation) |
| `T_realspace` (energy_audit.py) | ⚠️ Uses `np.fft` for momentum-space integration, but reconstruct grid from NPZ and uses different code structure |

**Key finding:** The three paths do **NOT** have fully independent implementations. They share:
1. The same wave-number formula: `2π × np.fft.fftfreq(N, dx)` — identical to production's `2π × fftfreq(N, dx)`
2. The same normalization convention: `sum |ψ|² × dV`
3. The same grid data (from production pipeline NPZ files)

This means if the wave-number convention or normalization is wrong in the production code, the independent paths could reproduce the same error. This is a **common-mode defect risk**.

### 4.5 Raw outputs location

| Artifact | Path |
|----------|------|
| NPZ archives (psi_real, psi_imag) | `evidence/simulation_visualization/{1d,2d,3d}/numerical/numerical_{1d,2d,3d}.npz` |
| Frame PNGs | `evidence/simulation_visualization/{1d,2d,3d}/frames/` |
| GIFs | `evidence/simulation_visualization/{1d,2d,3d}/simulation_*.gif` |
| Combined manifest | `evidence/combined_manifest.json` |
| Script SHA | `scripts/temporal_simulation_evidence_pipeline.py`: `a327754acb82a47e` |

---

## 5. Critical Assessment by Evidence Hierarchy

| Level | Description | Validation report | Independent verification report |
|-------|-------------|-------------------|--------------------------------|
| E0 | Implementation exists | ✅ 27 checks; production solver used | ✅ Script and data artifacts |
| E1 | Code actually ran | ✅ 27 PASSED | ✅ 3 dimensions executed, frames generated |
| E2 | Numerical verification | ✅ Analytic refs with quantitative errors (1.37e-15 to 5.6e-09) | ✅ Machine-precision agreement (1e-13; Parseval 0.0e+00) |
|| E3 | Independent verification | PARTIAL (analytic reference: validation_report; T_analytical path in independent report) | PARTIAL (T_analytical path genuinely independent; T_fourier and T_realspace share wave-number convention) |
|| **E4** | **Physical validation** | **SCOPED NOT ESTABLISHED** (analytical benchmark cases possible; comprehensive physical validation not established) | **SCOPED NOT ESTABLISHED** (multi-method cross-validation exists; independently detects unknown defects NOT established) |
|| E5 | Reproducible qualification | ❌ Source SHAs not in report; working tree dirty | ⚠️ Scripts present, but SHAs not recorded; reproduce requires quantumlab installed |

**Claimed role** vs **verified role**:

| Report | Claimed | Audited/verified |
|--------|---------|------------------|
| `validation_report.md` | Scientific verification (implicit) | E1 + E2 only |
| `independent_verification_report.md` | "SCIENTIFICALLY QUALIFIED" + "Independently Qualified" | E2 + partial E3 |

---

## 6. Detailed Findings on Independence

### 6.1 Wave-number convention

**Production code** (`quantumlab/solvers/split_step_3d.py:41-43`):
```python
self.T_k = (self.hbar ** 2 *
            (self.grid.K_x ** 2 + self.grid.K_y ** 2 + self.grid.K_z ** 2) /
            (2.0 * self.m))
```

**Independent verification** (`scripts/fft_norm_audit.py:25-29`):
```python
kx = 2 * np.pi * np.fft.fftfreq(Nx, dx)
ky = 2 * np.pi * np.fft.fftfreq(Ny, dy)
kz = 2 * np.pi * np.fft.fftfreq(Nz, dz)
KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing='ij')
T_k = (KX**2 + KY**2 + KZ**2) / 2.0
```

**Shared dependency:** Both use `2π × fftfreq(N, dx)` for momentum-space wave numbers. If the discrete wave-number definition is incorrect (e.g., missing the 2π factor), both paths would share the same error.

### 6.2 FFT backend

| Path | FFT library |
|------|-------------|
| Production | `scipy.fft.fftn/ifftn` (quantumlab/solvers/split_step_3d.py:2) |
| Independent (fft_norm_audit.py) | `numpy.fft` |
| Independent (energy_audit.py) | `numpy.fft` |

The FFT backends differ (scipy vs numpy), which is a genuine separation. However, both implement the same mathematical discrete Fourier transform.

### 6.3 Graphical reference (T_analytical) independence

The `T_analytical` path (in `temporal_simulation_evidence_pipeline.py`) computes the kinetic energy of a Gaussian wavepacket directly from the analytic formula:

\[
T = \frac{\hbar^2 k_0^2}{2m} \quad \text{for } e^{ik_0 x} e^{-x^2/(4\sigma^2)}
\]

This is mathematically derived and does **not** share the FFT convention. This path is genuinely independent.

### 6.4 Grid data provenance

All three paths read from the same NPZ files (`numerical_{1d,2d,3d}.npz`) produced by the production pipeline:

- `save_numerical_archive_1d()` → `numerical_1d.npz`
- `save_numerical_archive_2d()` → `numerical_2d.npz`
- `save_numerical_archive_3d()` → `numerical_3d.npz`

The grid metadata (N, dx, x_min, x_max) is embedded in the NPZ file, so the independent paths reconstruct the grid from the same source data as the production run.

---

## 7. What Would Be Required to Certify E4 (Physical Validation)

Per the reviewer's recommendation: "the experiment could independently detect an error in the implementation being tested."

At minimum, the following additional evidence is required:

1. **Separate derivation of the wave-number convention** — show that the discrete wave numbers `2π fftfreq` are derived from first principles (sampling theorem), not from the production grid's pre-computed `K_x, K_y, K_z`.

2. **Grid-independence test** — run the same wavepacket with different grids (N, dx, x_min, x_max) and verify that the kinetic energy converges to the same analytic value. The report only shows N=512/128/32, not a convergence study.

3. **Independent reference for the Gaussian wavepacket kinetic energy** — a second independent derivation (e.g., symbolic math derivation) or empirical measurement from a different code path.

4. **Failure-injection test** — introduce a small, known bug into the kinetic energy computation in one of the three paths and verify that only that path detects the error. Without this, there is no evidence that the paths would detect a defect.

5. **SHA-256 of all scripts and data files** — the report references `scripts/temporal_simulation_evidence_pipeline.py` and `quantum-simulation-main/scripts/temporal_simulation_evidence_pipeline.py`, but does not record SHA-256 hashes of the files used.

6. **Reproducibility record** — the exact command, environment, and output to reproduce `validation_report.md` and `independent_verification_report.md` from source.

---

## 8. Conclusions

### 8.1 What the audit verified

1. **Execution (E1):** Both reports were produced by executed scripts with raw output on disk (NPZ files, PNG frames, GIFs, manifests). ✅

2. **Numerical verification (E2):** Both reports show quantitative agreement with references:
   - validation_report: 27/27 with errors 1.37e-15 to 5.6e-09
   - independent_verification_report: 1e-13 machine-precision agreement

3. **Independent verification (E3):** Partially supported — the three paths use different FFT backends (numpy vs scipy) and different code structures, but share the same wave-number convention and normalization.

4. **Physical validation (E4):** **SCOPED NOT ESTABLISHED.** The evidence shows agreement among the three paths and with analytic references. Per the refined evidence framework, this supports **scoped** E4 for specific analytical benchmark cases (Gaussian spreading, Ehrenfest dynamics, harmonic-oscillator eigenvalues, virial theorem), but **NOT** for comprehensive physical validation of the solver. The shared wave-number convention remains a common-mode risk.

5. **Reproducible qualification (E5):** **NOT ESTABLISHED.** Source SHAs are not recorded in the reports; working tree is dirty; no pinned dependencies recorded. Missing reproducibility controls do not automatically invalidate the physical evidence — they constrain what the results can claim.

### 8.3 Refined E3/E4 Definitions Applied

| Evidence level | Definition | Applied to this audit |
|----------------|------------|----------------------|
| E1 | Execution reported | ✅ Both reports: code ran and produced output |
| E2 | Quantitative numerical comparisons | ✅ Both reports: 27/27 and 1e-13 agreement reported |
| E3 | Independent verification | PARTIAL: T_analytical path is genuinely independent (closed-form). T_fourier/T_realspace share wave-number convention. |
| E4 | Physical validation | SCOPED NOT ESTABLISHED: analytical benchmark cases possible for specific referents. Comprehensive physical validation NOT established. |
| E5 | Reproducible qualification | ❌ NOT ESTABLISHED: source SHAs, env versions, and commands not recorded. |

### 8.2 Audited artifact classification

| File | Classification |
|------|----------------|
| `benchmarks/validation_report.md` | E1 + E2 + **SCOPED E3/E4** (partial — analytic references and specific benchmark cases) |
| `scripts/independent_verification_report.md` | E1 + E2 + **PARTIAL E3** (T_analytical genuinely independent; common-mode discretization) + **SCOPED E4** (specific analytical benchmark cases) |
| `scripts/temporal_simulation_evidence_pipeline.py` | E0 + E1 (implementation + execution) |
| `benchmarks/validation_suite.py` | E0 + E1 (implementation + execution) |
| `scripts/fft_norm_audit.py` | E0 + E1 (implementation + execution) |
| `scripts/energy_audit.py` | E0 + E1 (implementation + execution) |

### 8.3 Refined Evidence Classification

| Level | Validation report | Independent report |
|-------|-------------------|---------------------|
| E1 — Execution | ESTABLISHED (27 reported cases) | ESTABLISHED (3 reported paths) |
| E2 — Numerical verification | ESTABLISHED (against stated analytical references and reported errors) | ESTABLISHED (reported cross-method agreement) |
| E3 — Independent verification | PARTIAL; analytical-reference independence is case-specific | PARTIAL; `T_analytical` independent; T_fourier/T_realspace share wave-number convention |
| E4 — Physical validation | SCOPED; analytical benchmark cases only | SCOPED; limited claims, with common-mode risk |
| E5 — Reproducible qualification | NOT ESTABLISHED | NOT ESTABLISHED |

**Key distinction:** scoped validation is not comprehensive validation, but it is also not zero validation. An analytical reference satisfies E3 only when it is independently derived and does not inherit the implementation's relevant assumptions. Each benchmark must document that independence at the level of the reference construction.

**Proposed next steps:**
1. Establish exact source identity and working-tree state (provenance capture)
2. Eliminate shared wave-number assumptions (independent spectral derivation)
3. Establish numerical convergence rather than isolated agreement (grid convergence)
4. Demonstrate that independent checks detect deliberately introduced defects (failure injection)

**Classification: Limited analytical benchmark evidence with partial independent verification, scoped analytical validation, and incomplete reproducibility qualification.**

The reports provide historical E1 execution evidence and E2 numerical agreement evidence for their reported cases. E3 is partially supported through analytical-reference independence and limited computational independence. E4 is supported only within the scope of the specific analytical benchmark cases; comprehensive physical validation is not established. E5 reproducible qualification is not established because source identity, working-tree state, environment capture, and reproducible execution records are incomplete.

**What the evidence actually supports:**
- The reports DO provide useful historical numerical evidence — E1 execution and E2 numerical agreement for specific reported cases.
- The three-path verification demonstrates cross-method agreement but does NOT establish full method independence (partial computational independence).
- The shared wave-number convention is a common-mode defect risk, not a proven defect.
- Missing SHA-256 hashes and dirty working tree do NOT invalidate the numerical results — they constrain the scope of claims that can legitimately be made.
- The reports NEVER establish comprehensive physical validation of the solver, nor do they establish reproducible qualification.

**What is not established (NOT ESTABLISHED, not rejected):**
- E3 (full independent verification) — T_analytical satisfies E3; T_fourier/T_realspace are partial E3
- E4 (comprehensive physical validation) — scoped E4 for specific analytical benchmark cases exists; not established for general solver correctness
- E5 (reproducible qualification) — missing provenance and reproducibility controls

These limitations constrain the scope of claims; they do not independently demonstrate that the numerical results are incorrect.

1. `benchmarks/validation_report.md` — 38 lines, 4,535 bytes
2. `scripts/validation_suite.py` — 363 lines, 18,923 bytes
3. `scripts/temporal_simulation_evidence_pipeline.py` — 640 lines, 24,920 bytes
4. `scripts/fft_norm_audit.py` — 88 lines, 3,536 bytes
5. `scripts/energy_audit.py` — 88 lines, 3,426 bytes
6. `quantumlab/solvers/split_step_3d.py` — 83 lines, 3,305 bytes
7. `evidence/simulation_visualization/` — 103 files
8. `evidence/combined_manifest.json` — combined manifests for all 3 dimensions
9. `git log` — HEAD `44f30e3`, 5 commits examined

---

*Prepared as a read-only source-level audit. No files were modified during this audit.*
