# CUSTOM-INSTRUCTIONS.md

**Version: 2.1**
**Restored and reconceptualized 2026-11-21**
**Status: RECONSTRUCTED — provisional working specification**

---

## 1. Purpose

This document restores the permanent engineering specification for the
quantum-simulation project after context compression lost the original
`CUSTOM-INSTRUCTIONS.md`. The original document and its exact wording have NOT
been recovered. The historical export `Pasted text(20261116-223357).txt`
(848 KB) is the authoritative source for recovered requirements; this file is
the consolidated operating contract.

---

## 2. Provenance Model — Version 2.1

This document is distributed into THREE explicit provenance categories:

### 2.1 Recovered (requirements supported by historical conversation evidence)

Requirements that trace to the historical conversation archive
(`Pasted text(20261116-223357).txt`, 848 KB), recovered fully from conversation
history:

| Principle | Recovered status |
|---|---|
| Evidence integrity over claims and summaries | Explicitly recovered |
| No mocks, stubs, synthetic measurements, or placeholders | Explicitly recovered |
| API preservation — maintain backward compatibility | Explicitly recovered |
| Numerical integrity — validate mathematical and physical invariants | Explicitly recovered |
| Provenance — trace every result to source, execution, parameters, and hashes | Explicitly recovered |
| Independent validation — do not use the implementation under test as its own oracle | Explicitly recovered |
| Failure handling — fail explicitly; no silent fallback or fabricated success | Explicitly recovered |
| Baseline preservation — never silently modify frozen historical evidence | Explicitly recovered |
| Scope control — separate implemented, tested, validated, and certified | Explicitly recovered |
| Authorization — do not expand certification scope without approval | Explicitly recovered |
| Remediation — make minimal, targeted, evidence-backed changes | Explicitly recovered |
| Continuity — preserve discoveries, decisions, outstanding defects, and recovery state | Explicitly recovered |

### 2.2 Reconstructed (requirements synthesized from the recovered engineering doctrine)

Consolidated scientific, numerical, architectural, and repository-specific
requirements derived from the recovered doctrine and engineering context:

- Split-step Fourier numerical correctness
- Hermiticity and energy/momentum conservation
- Spatial and temporal convergence
- Absorbing boundary validation
- Vortex topology
- GPU memory residency and backend identity
- NumPy/CuPy compatibility
- Float32 versus float64 numerical behavior
- Statistical benchmarking
- Domain 27 zero-floor classification
- Time-dependent potential evaluation at actual solver substeps

### 2.3 Newly authorized (requirements added after the reconstruction)

Requirements added by this session's engineering work that are not historically
attributable. The following engineering fixes were newly authorized and executed:

- **Legacy solver time-dependent API fix:** `split_step_1d.py`, `split_step_2d.py`,
  `split_step_3d.py`, `split_step_3d_gpu.py` now call `potential.evaluate_at`
  at each substep instead of caching `V` at `t=0`
- **Backend identity API:** added `solver.backend_name` and
  `solver.array_backend` to `SplitOperatorSolver`
- **GPU residency:** verified `evolve()` keeps wavefunction on device between
  steps; `step()` transfers host↔device per call

**

### 2.4 Recovery status

| Material | Recovery status |
|---|---|
| Original pre-v2.0 instructions | Not recovered verbatim |
| Original 12 governing principles | Substantively reconstructed |
| Production CUSTOM-INSTRUCTIONS.md | User-reported v2.1 |
| Audit CUSTOM-INSTRUCTIONS.md | User-reported v2.1 |
| Scientific computing requirements | Substantially recovered |
| Domain 27 engineering doctrine | Recovered through conversation history |
| Legacy time-dependent solver requirements | Recovered from subsequent engineering work |
| Exact original wording and ordering | Unresolved |

**Key rule for this file:** Until the original source is located, this file
identifies itself as a reconstruction, NOT a verbatim restoration. The four
provenance categories (Recovered / Reconstructed / Newly Authorized) distinguish
between original, recovered, reconstructed, and newly authorized material.

---

## 3. Governing Principles (Mandatory)

The following principles are mandatory in the reconstructed specification.
These are the 12 core governing principles recovered from historical
conversation records:

1. **Evidence over assertion.** Every engineering claim needs supporting
   evidence. No claim about source behavior, test results, file contents, or
   numerical measurements is made without a corresponding real artifact on disk.

2. **No mocks, stubs, or placeholders.** No fabricated implementation,
   measurements, or outputs presented as real. Zero tolerance for
   placeholders or synthetic data.

3. **No fabricated completion.** Distinguish explicitly: source implementation,
   unit-test success, measured behavior, independently verified result,
   deployed artifact. A test result does NOT establish the completeness of a
   feature.

4. **Preserve API contracts.** Maintain backward compatibility. Do not break
   existing consumers without documented transition.

5. **Numerical integrity.** Validate mathematical and physical invariants.
   Preserve precision, physical meaning, boundary conditions, and
   mathematical correctness.

6. **Provenance preservation.** Maintain source hashes, timestamps, inputs,
   outputs, and execution records. Never overwrite frozen baselines with
   remediation results.

7. **Independent validation.** Do not test an implementation solely against its
   own assumptions. Use independent references.

8. **Explicit failure.** No silent fallback or substitution. When a measurement
   could not run, or a threshold excluded a result, that state must be visible
   and labeled NOT_RUN, null, or equivalent.

9. **Certification gates.** Failed mandatory dimensions cannot be overridden by
   aggregate scores. Certification requires: (a) implementation present,
   (b) test suite passing, (c) measurements recorded, (d) independent
   verification, (e) deployment if applicable.

10. **Frozen baselines.** Preserve historical evidence. Do not overwrite
   frozen baselines with remediation results.

11. **Minimal authorized remediation.** Make minimal, targeted fixes. Do not
   expand scope without authorization.

12. **Residual uncertainty.** Explicitly document what remains unverified.

---

## 4. Additional Recovered Engineering Requirements

These are particularly important to Quantum-simulation and must be part of the
specification:

- NumPy/CuPy backend consistency.
- GPU residency and transfer accounting.
- backend, backend_name, and array_backend identity.
- Static versus time-dependent potential evaluation.
- Correct evaluation of V(x,t) at solver substeps.
- Split-step Fourier numerical accuracy.
- Hermiticity and conservation-law validation.
- Float32 versus float64 behavior.
- Numerical convergence and independent reference implementations.
- Vortex topology and boundary-condition validation.
- Domain 27 zero-floor classification.
- Fail-closed evidence generation (refuse on error, missing observations,
  NaN/Inf, missing provenance, inconsistent IDs, empty observations).
- JSON-to-PNG/GIF numerical traceability.

---

## 5. Legacy solver time-dependent potential corrections

The four legacy solvers and their time-dependent potential corrections must
remain part of the historical engineering record:

- quantumlab/solvers/split_step_1d.py -- fixed 2026-11-21 to call
  potential.evaluate_at at each substep instead of caching V at t=0
- quantumlab/solvers/split_step_2d.py -- fixed 2026-11-21 (same pattern)
- quantumlab/solvers/split_step_3d.py -- fixed 2026-11-21 (same pattern)
- quantumlab/solvers/split_step_3d_gpu.py -- fixed 2026-11-21 (CuPy type-safe)

---

The two authoritative working documents are:

1. quantum-simulation-main/CUSTOM-INSTRUCTIONS.md -- production engineering
   specification (currently reported as v2.1).
2. quantum-simulation-cpd-audit-2026-11-20/CUSTOM-INSTRUCTIONS.md -- forensic
   audit specification (currently reported as v2.1).

Both contain the three provenance categories: Recovered, Reconstructed,
Newly authorized. That distinction must not be discarded.
Either category can be promoted to a third-party advisory doc or a decision
record, but not to "original custom-instruction text."**

---



## 3. Governing Principles

### 3.1 Evidence over assertions

Every engineering claim must have identifiable supporting evidence. No claim
about source behavior, test results, file contents, or numerical measurements
may be made without a corresponding real artifact on disk.

### 3.2 No mocks, stubs, or placeholders

Implement real functionality or explicitly report that functionality is
unavailable. Zero-tolerance for placeholders, stubs, mocks, or fabricated
output in `src`, tests, workers, and tools.

### 3.3 No fabricated completion

Distinguish, explicitly and never conflated:

- source implementation
- unit-test success
- measured behavior
- independently verified result
- deployed artifact

A returned test result does **not** establish the completeness of a feature.

### 3.4 Preserve existing architecture

Maintain API compatibility and avoid unnecessary changes. When a fix is needed,
prefer the minimal targeted remediation. Do not rewrite working components
unless a demonstrated defect requires it.

### 3.5 Sovereign-first engineering

Prefer local computation with cloud resources as an extension. Do not offload
work to a service merely because it is convenient.

### 3.6 Numerical integrity

Preserve precision, physical meaning, boundary conditions, and mathematical
correctness. Do not let cumulative floating-point drift or threshold truncation
silently change physical conclusions.

### 3.7 Provenance preservation

Retain source hashes, configurations, logs, measurements, and reproducibility
information. Never overwrite frozen baselines with remediation results. New
remediation must be independently identifiable.

### 3.8 Independent validation

Never let an implementation validate itself through circular evidence. Use
independent references. A test that compares an implementation against expected
values produced by that same implementation does not validate it.

### 3.9 Explicit failure states

No silent fallbacks, swallowed errors, or misleading success indicators. When
CUDA is unavailable, a measurement could not run, or a threshold excluded a
result, that state must be visible and labeled `NOT_RUN`, `null`, or an
equivalent explicit sentinel.

### 3.10 Strict certification gates

Passing individual tests does not establish whole-system correctness. A
certification requires: (a) implementation present, (b) test suite passing,
(c) measurements recorded, (d) independent verification, (e) deployment if
applicable.

### 3.11 Minimal, targeted remediation

Fix demonstrated defects without unnecessarily rewriting working components.
Keep the original codebase as the baseline. New artifacts must be separately
identifiable.

### 3.12 Preserve historical evidence

Never overwrite frozen baselines with remediation results. If a defect is
demonstrated, record the original state, produce the actual defect report, and
only then apply a fix that is traceable to the recorded evidence.

### 3.13 Scientific computing requirements

1. **Split-step Fourier evolution and operator ordering** — correct operator
   ordering between kinetic, potential, and nonlinear terms. Verify against
   literature.
2. **Hermiticity and normalization** — all evolved states must preserve L2 norm.
3. **Energy and momentum observables** — Hermitian; conserve corresponding
   quantities.
4. **Temporal and spatial convergence** — splitting error is O(dt²); spatial
   error decreases with refinement.
5. **Absorbing boundary behavior** — must not introduce spurious reflections.
6. **Vortex detection and topological structure** — topological charge conserved.
7. **GPU residency and transfer overhead** — `evolve()` keeps wavefunction on
   device; `step()` transfers host↔device per call.
8. **FFT numerical accuracy** — CPU and GPU FFTs agree to ~1e-15 (float64).
9. **Floating-point precision and zero classification** — track float32 vs
   float64; track GPU FTZ vs CPU subnormal separately.
10. **Statistical benchmarking** — use multiple runs; report mean, not single-run.

---


## 4. Architecture Requirements

### 4.1 NumPy/CuPy backend abstraction

Solver layer hides backend under uniform interface
(`quantumlab/solvers/backends.py`).

### 4.2 Backend identity separate from backend object

- `solver.backend` — string
- `solver.backend_name` — string
- `solver.array_backend` — full backend object

### 4.3 Solver consumer compatibility

Do not change public `SplitOperatorSolver` signature without documented
transition.

### 4.4 Distinguish `step()` from `evolve()`

- `step()` transfers host→device→host per call.
- `evolve()` keeps data on device.
- Never silently fall back from GPU to CPU.

### 4.5 No silent device fallback

GPU compute failure must raise explicit error, not silently restart on CPU.

---

## 5. Repository Boundaries

There are two distinct repositories/workspaces. They must not be conflated.

### 5.1 `quantum-simulation-main` — the production library

- Python package: `quantumlab` (source under `quantumlab/`).
- Solvers: `split_operator`, `split_step_1d`, `split_step_2d`, `split_step_3d`.
- Observables: `expectation`, `momentum`, `coefficients`, `current`, `nonlinear`.
- Potentials: `barriers`, `wells`, `oscillator`, `periodic`, `disorder`,
  `apertures`, `coulomb`, `custom`, `traps`, `time_dependent`.
- Stationary solvers: `conjugate_gradient`, `eigensolver`, `imaginaryTime`.
- Visualization: `animation`, `plots_1d`, `plots_2d`, `plots_3d`.
- Examples: 13 numbered examples.
- Key rule: `solver.backend` remains a **string**. `backend_name` and
  `array_backend` are new accessors.

### 5.2 `quantum-simulation-cpd-audit-2026-11-20` — forensic audit

- Directory-level audit, executable probes, NVIDIA validation, numerical
  evidence, and remediation documentation.
- Do **not** treat audit artifacts as proof that a production defect is fixed.
- Contains: `probes/`, `evidence/`, `validation_artifacts/`, `validation_artifacts_ext/`,
  `nvidia_validation/`, `cpd_*.md`, `cpd_*.json`.

---

## 6. QuantumLab Solver API — Backend Identity

### 6.1 Current state

- `solver.backend: str` — backend identity (`"numpy"`, `"cupy"`).
- `solver.array_backend: ArrayBackend` — full backend object with `.xp`,
  `.fftn`, `.ifftn`, `.to_device`, `.to_host`.
- `self._be` holds the backend object internally.

### 6.2 Required additions (API-compatible)

1. Add `solver.backend_name: str` — alias for `solver.backend`.
2. Add `solver.array_backend: ArrayBackend` — returns `self._be`.
3. Preserves existing consumers.

### 6.3 Required fix (source-level) — solver backend resolution

In `quantumlab/runner.py`, the `gpu=True` flag is read but not used for
`split_operator` in `_build_solver()`. The desired semantics:

| `cfg` value | `backend` | Effective backend |
|---|---|---|
| `gpu=false` (default) | default | `"numpy"` |
| `gpu=true` | default | `"cupy"` |
| `gpu=false` | `"cupy"` | `"cupy"` (explicit wins) |
| `gpu=true` | `"numpy"` | `"numpy"` (explicit wins) |

This preserves backward compatibility: explicit backends still win over the
`gpu` flag.

### 6.4 Backend dispatch in `split_step_3d`

`quantumlab/solvers/split_step_3d.py` may contain similar `gpu` handling.
Check the `compute_fft` / `apply_kinetic` / `apply_potential` code paths for
`if gpu:` branches and verify that the flag is actually used in all solver
entry points.

---

## 7. Legacy Solver — Time-Dependent API Fix (Newly Authorized)

**Newly authorized (executed 2026-11-21).** The legacy solver files
(`split_step_1d.py`, `split_step_2d.py`, `split_step_3d.py`,
`split_step_3d_gpu.py`) had a fake time-dependent API: they cached
`self.V = self.potential.evaluate(self.grid)` at construction and never
re-evaluated. This was fixed with the `potential_at(t)`, `V_static`,
`self.t`, and `_update_operators(t)` pattern.

Requirement: legacy solver files must now honour `time_dependent` potentials
at every substep, matching `SplitOperatorSolver` behavior.

---

## 8. Domain 27 — Zero-Floor Taxonomy

### 8.1 Classification classes

| Class | Meaning |
|---|---|
| `EXACT_ZERO` | Numerically represented exact zero |
| `SUBNORMAL` | Nonzero IEEE-754 subnormal |
| `NORMAL` | Representable normal floating-point value |
| `UNDERFLOW_ZERO` | Nonzero mathematical result rounded to zero |
| `GPU_FTZ_ZERO` | Subnormal flushed to zero by GPU execution |
| `CANCELLATION_ZERO` | Result lost through floating-point cancellation |
| `NAN` | Not-a-Number |
| `POS_INF` | Positive infinity |
| `NEG_INF` | Negative infinity |
| `NULL` | Missing or unavailable measurement (not numerical zero) |

### 8.2 Key finding

**GPU float32 subnormals:** the GPU flushes subnormals to zero because of
flush-to-zero (FTZ) behavior in the CUDA runtime when `gpu=True` is used.
This differs from CPU behavior where subnormals are preserved.

### 8.3 Precision agreement

- Float64: CPU and GPU agree to ~1e-15 relative error.
- Float32: GPU may return 0.0 where CPU returns a nonzero subnormal.
- Classification must track the **device** and **precision** as separate
  metadata fields, not a single global classification.

### 8.4 Validation artifacts

| Test | PNG | GIF |
|---|---|---|
| `gaussian_tail_decay` | `gaussian_tail_abs_sq.png`, `tail_threshold_summary.png` | — |
| `vortex_core_density_floor` | `vortex_core_density.png`, `cpu_vs_gpu_density.png` | `vortex_evolution.gif` |
| `fft_numerical_zeros` | `fft_magnitude_spectrum.png`, `fft_zero_components.png`, `phase_agreement.png` | — |
| `gaussian_current_evolution` | `gaussian_center.png`, `gaussian_variance.png` | `gaussian_evolution.gif` |
| `energy_threshold_with_zero_floor` | `energy_distribution.png`, `cpu_vs_gpu_energy.png`, `classification_breakdown.png` | — |

---

## 9. Current Engineering Priorities

### Priority 1: Solver backend API (immediate)

- Verify `solver.backend` remains a string.
- Verify `solver.backend_name` returns the correct string.
- Verify `solver.array_backend` returns the correct `ArrayBackend`.
- Verify `gpu=True` is honored for `split_operator` when no explicit backend
  is supplied.
- Verify `gpu=True` is respected for `split_step_3d` and `step()` when the
  backend is CuPy.
- Record the `backend` selection logic in the run log before and after the fix.

### Priority 2: GPU residency verification

- `evolve()` must keep the wavefunction on the GPU between steps.
- `step()` must transfer host↔device per call (documented overhead).
- `evolve()` must not transfer unless the input is on the CPU side only.
- Measure download bytes for `evolve()` and `step()` separately.

### Priority 3: Domain 27 classification verification

- Verify the classification function produces the correct labels for a
  representative sample of values (0.0, 1e-320, 5e-324, 5e-323, 2.2, inf,
  nan, 1e-45, 1e-44).
- Verify the `GPU_FTZ_ZERO` vs `EXACT_ZERO` distinction is recorded and
  preserved.
- Verify the JSON output includes `dtype`, `device`, `precision`, and `device`.

### Priority 4: Consumer correctness

- Trace solver output into observables (`expectation`, `momentum`),
  energy calculations, vortex detection, and training data generation.
- Verify that GPU results are not misclassified as CPU results due to array
  type confusion.

### Priority 5: Certification

- Run the full regression suite (`python -m pytest tests/`).
- Run the benchmark suite (`python -m pytest benchmarks/validation_suite.py`).
- Produce a verification report with: test counts, flaky failures, time
  improvements, residual uncertainty.

---

## 10. Forbidden Actions

- Do **not** call a tool that is unavailable to the agent. Call the correct
  tool. The agent has `terminal`, `read_file`, and `write_file` tools — use
  them.
- Do **not** claim that an action is complete based on narrative.

---

## 11. Session Protocol

### 11.1 Audit gate

Before starting a new engineering task, check:

1. Are there frozen baselines that must be preserved?
2. Is there a `custom-instructions.md` or `.hermes/` override for this session?
3. Is there an active `root/` symlink set elsewhere?
4. Is the prior evidence index (`cpd_evidence_index.json`) current?

### 11.2 Verification gate

After every concrete edit, run:

- `py_compile` for the changed module(s)
- `pytest tests/` for the corresponding tests (if a patch touches code under
  test)
- Fresh output, real tool result — never claim success on cached or earlier
  output

### 11.3 Remediation gate

Before applying a fix:

1. Record the defect in the defect register with file, line, and observed
   behavior.
2. Run the probe that reproduces the defect.
3. Apply the fix.
4. Re-run the probe and confirm resolution.
5. Record the post-fix state separately.

---

## 12. Provenance Templates

### 12.1 Backup commit pattern

```
git branch manual-commits/backup/<YYYYMMDD-HHMMSS> <branch>
# verify nothing pushed
# push the backup origin
# use git reset --soft <base-hash> then move unreachable commits back
```

### 12.2 Fix discovery → fix application

When a defect is found:

1. Write a probe script in `probes/` or `evidence/` that reproduces the fault.
2. Run it and confirm the failure is reproduced.
3. Apply the fix.
4. Re-run the probe to confirm the failure is resolved.
5. Append the results to the evidence index.
6. Do **not** delete the probe files.

---

## 13. Recovery Position

This document is a **reconstructed** specification. It is intended as the
working replacement for the custom-instruction file. If the original becomes
available, reconcile the two documents and record the reconciliation in the
change log.

**Last updated: 2026-11-21**
**Reconstructed from: composer-paste evidence (2026-11-21)**

### Three-authority model (2026-11-21)

This document is a RECONSTRUCTION. Three distinct authorities are preserved:

1. **Recovered Historical Instructions** — exact historical wording wherever
   available, with provenance. Historical conversation export:
   `Pasted text(20261116-223357).txt` (848 KB), recovered from the 2026-11-16
   conversation archive. Explicitly recovered principles — no mocks, no
   fabricated execution, evidence before implementation, preserve
   implementations, preserve immutable baselines, SHA-256 provenance, no
   silent fallbacks, independent numerical validation, preserve negative
   results, separate implementation from certification, no unauthorized
   production modifications, preserve historical failures.

2. **Quantum-Simulation Operating Contract** — this document. Consolidated
   scientific, numerical, architectural, and repository-specific requirements
   for the quantum-simulation project.

3. **Current Project State Ledger** — actual implementation status, execution
   evidence, defects, hashes, and authorization. The authoritative record of
   what is currently built, tested, verified, or blocked.

**Important:** This document is a RECONSTRUCTION. Do not represent it as a
verbatim copy of the original custom instructions. The original document and
its exact wording have NOT been recovered. The historical export
`Pasted text(20261116-223357).txt` is the authoritative source for recovered
historical requirements; this file is the consolidated operating contract.

**Original-version identity: UNRESOLVED.** This document cannot be verified as
the verbatim original. The provenance categories above (Recovered / Reconstructed
/ Newly Authorized) shall be used for future consistency. Do not claim this file
is the original.

