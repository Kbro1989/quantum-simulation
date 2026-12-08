# CPD Audit Workspace — Mission & Pipeline Blueprint

**Written:** 2026-11-23 · **Workspace:** `https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20`
**Upstream under audit:** `rasidi3112/quantum-simulation` (Ahmad-Rasidi)
**User's fork:** `Kbro1989/quantum-simulation`, branch `remediation/2026-11-20` @ `44f30e3`
(baseline `7cb98a7` untouched)

---

## 1. Origin of this workspace

1. Began by auditing Rasidi's implementation and how the user's own additions were carried
   forward by him.
2. Found **inconsistent, mocked, stubbed and minimum-viable usages**.
3. This repository was then created to test **proper usages that actually do what they claim**,
   following the **historical usages, measurements and observed values**, in order to correct
   the quantum-simulation main program.

Grounding facts already established:

| Fact | Evidence |
|---|---|
| Mock/fixture contamination: **none** in the D27.3 producer code | `cpd_mock_fixture_forensics.md` — producers execute real solvers; no hardcoded expected values |
| 3 PNG visualisations classified **INVALID** (Pix2Text extraction failed) | same file, R4/INVALID |
| 17 registered defects — **4 fixed, 13 open** | `cpd_defect_register.json`; `cpd_remediation_plan.md` |
| A GPU benchmark harness with **full provenance** already exists upstream | `benchmarks/perf_comparison.py` → `results_2026-11-20_cuda.meta.json` |

The upstream meta file records: OS build, Python 3.11.9, numpy 2.4.3, scipy 1.17.1,
cupy 14.2.0, cuda_driver 13020, **GPU "NVIDIA RTX A1000 6GB Laptop GPU"**, git SHA, branch,
dirty flag, argv, grid sizes `[32…192]`, steps 50, runs 3, warmup 3, rows 6,
`run_status_counts {PASSED: 6}`. That is the template for the measurement layer.

---

## 2. Goal

A pipeline that **steadily represents the 1-D / 2-D / 3-D quantum behaviour of this device**,
with a **live window onto the measured feeds**, comparing **actual vs expected quantum-mechanical
values in the classical sense** — because this is an **RTX A1000**, not a quantum lab.

Final stage: **real, importable 3-D assets instead of GIFs** — and that stage is reached **only
after every preceding stage passes without forcing any value**.

---

## 3. Staged pipeline

### Stage 0 — Evidence base *(substantially complete)*
Defect register, evidence freeze, relationship graph, mock forensics, execution-verified audit.
**Gate G0:** every claim carries a path, a hash or a fresh re-run. *(met — see
`cpd_progression_audit_execution_verified_2026-11-23.md`)*

### Stage 1 — Repair the physics chain in `quantum-simulation-main`
Address the 13 open defects, smallest-defensible-correction order (physics chain first):
`CPD-P0-1` (1-D potential on wrong axis), `CPD-V1` (winding zero on node-placed core),
`CPD-P1-1` (time-dependent potential frozen at t=0), `CPD-CONF-1`, `CPD-V2`,
`CPD-C5` (GPU notebook zero outputs), `CPD-C7/C8/C2/C3/C6`, `CPD-DETACHED-1`, `CPD-VERS-1`.
**Gates:**
- **G1a** every fix ships with a regression test whose expectation comes from an **independent
  analytic reference or a second implementation** — never a test that re-implements the
  production function.
- **G1b** historical evidence (`results.json`, `validation_report.md`) stays byte-untouched.
- **G1c** no working path is changed to fix another.

### Stage 2 — Measurement layer (1-D / 2-D / 3-D × CPU / GPU, actual vs expected)
Extend `benchmarks/perf_comparison.py` into a **time-resolved** harness that reports, per step
and per dimension: expected observable vs measured observable, absolute/relative error,
runtime, memory, device. Use the historical results as the reference spine — do not replace them.
**Gates:**
- **G2a** unavailable measurements are recorded as **null with a separately measured reason**
  (the C1 lesson: never null-as-zero).
- **G2b** no overstated determinism claims (the C4 lesson).
- **G2c** **cardinality mirror** published per stage: *n* inputs → *m* outputs, drop accounted.
- **G2d** **provenance in every output**: device, library versions, git SHA, seeds.
  *(This is exactly what the audit-side vortex outputs lack — §3.5 of the execution audit.)*

### Stage 3 — Live window onto the measured feeds
Stream Stage-2 feeds into a live view: actual, expected, error, device, drift over time.
**Gate G3:** the view renders only values that exist; a missing feed shows as absent, never
as zero or as an interpolated substitute.

### Stage 4 — Real 3-D assets *(last, conditional)*
Replace GIF/visualisation placeholders with importable geometry (PLY/OBJ/USD), generated from
the solver state rather than drawn from it.
**Gate G4:** entered only when Stages 1–3 pass with **no forced values**. Any forced value
sends the work back to the stage that produced it.

---

## 4. Standing rules (apply to every stage)

1. **Nothing passes by forcing.** A failing value is never edited to fit; the producing stage
   is fixed instead.
2. **Mirror in/out.** Every stage declares inputs and outputs; silent loss is a defect.
3. **Provenance is part of the artifact** — device, versions, seeds, git SHA.
4. **Independent verification.** Expectations come from analytics or a second implementation,
   not from the code under test.
5. **Preserve history.** Committed baselines are read-only reference, never overwritten.
6. **Separate the registers.** Paper claim ≠ repository evidence ≠ pipeline execution.

---

## 5. Immediate next actions (Stage 1 start)

1. Confirm authorisation to begin Stage 1 on `remediation/2026-11-20`.
2. Start with `CPD-P0-1` and `CPD-V1` — the two P0 producer defects on the physics chain.
3. For each: write the independent-reference test **first**, watch it fail, then fix minimally.
4. Record each fix against its defect id and keep the historical artifacts untouched.

## 6. Open items inherited from the execution audit

- The D3 independent gate's `centre_std` is numerically unstable → verdicts not reproducible
  (documented 8/10 vs faithful re-run 6/12). Either replace the statistic or stop quoting it.
- Duplicated nodes across revision scripts (`bilinear`, `winding`, `loop_valid`, `sanitize`)
  mean the "frozen estimator" is imported by hash while siblings carry independent copies.
