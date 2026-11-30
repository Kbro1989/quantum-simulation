# Stage-1 Authorization — Qualifications (standing standard)

**Date:** 2026-11-23 · **Applies to:** `quantum-simulation-main`, branch `remediation/2026-11-20`
**Authorized:** Stage 1 (repair of the 13 open defects) — **subject to every qualification below.**
Machine-readable form: `cpd_value_class_contract_2026-11-23.json`.

These qualifications hold as standard across the workspace's `.md` usages, applied **per gated
domain**, not as a one-off for this stage.

---

## Q1 — Use the historical standards, per gated domain

The governing legends are already fixed in the repository and must not be re-invented:

| Standard | File |
|---|---|
| R1–R6 evidence classes | `cpd_producer_authenticity_audit.md`, `cpd_mock_fixture_forensics.md` |
| R1–R5 domain-evidence matrix | `cpd_domain_variable_evidence_matrix.md` |
| Defect inventory & principle of execution | `cpd_remediation_plan.md`, `cpd_defect_register.json` |
| Post-audit addenda and status | `cpd_final_audit.md` §7 |

"Per gated domain" means each domain section carries its own evidence table — D27.3,
D19–D24, D1–D12 probe records, D13–D18 extended validation. **No global shortcut** such as
"all domains inherit D27.3's verdict". A claim is made inside the domain that produced it.

## Q2 — No bare "this uses `_main_`"

Attribution must reach the leaf. Every value names:

- producer function, file and module;
- execution context — grid, potential, initial state, steps, `dt`, **backend**;
- `value_type`, and the artifact that carries it.

Template already in use: `cpd_variable_provenance_register.json`
(`producer_function` / `producer_file` / `producer_module` / `execution_context` / `artifacts`).
Module-level attribution is necessary but never sufficient.

## Q3 — Five value classes, each seeded under an existing usage

Legacy descriptions stay; the new usages **add value types seeded beneath them**. Every entry
carries a class and a `seeded_under` pointer — no new top-level name is invented.

| Class | Meaning | Example |
|---|---|---|
| `defining` | fixes the identity of the usage | grid `{n, x_min, x_max}`, potential, initial state |
| `constant` | nominal/universal constant on that path | `ħ`, `m`, `ω`, convergence thresholds |
| `number` | measured or computed scalar | `cpu_energy`, `gpu_kinetic`, coverage |
| `sub` | derived from another value on the **same** path | `energy_disagreement = \|cpu − gpu\|` |
| `superseded` | replaced value | old estimate, pre-fix coverage; must carry `supersedes` + reason |

Rule: a `superseded` value is **never deleted**; it stays with its replacement linked.

## Q4 — All classes must agree on the same input

For each input key — the hash of that path's `defining` values — every value class must agree.

```
agreement: { input_hash, members: [...], disagreements: [...] }
```

Disagreement is recorded as a defect to be explained, **never averaged, clamped or skipped**.
This is the check that catches a fix which repairs one value while leaving its siblings stale.

## Q5 — CPU/GPU condition: now and immediately prior

Every measurement records a condition pair:

| Field | Content |
|---|---|
| `device_condition.now` | backend (`numpy`/`cupy`), device name, library versions, git SHA, measured at run time |
| `device_condition.prior` | the condition that was in force immediately before it |

Purpose: when a number moves, the delta in conditions is already captured — no retrospective
archaeology. Template: `benchmarks/results_2026-11-20_cuda.meta.json`
(OS, Python 3.11.9, numpy 2.4.3, scipy 1.17.1, cupy 14.2.0, cuda_driver 13020,
RTX A1000 6GB Laptop GPU, git SHA/branch/dirty, argv).

## Q6 — Nothing passes by forcing

A failing expectation is never edited to fit. The producing stage is fixed; the test stands.
If any qualification above cannot be met, the item is **blocked**, not waived.

---

## Consequence for Stage 1 ordering

`CPD-P0-1` (1-D potential on the wrong axis) and `CPD-V1` (winding zero on a node-placed core)
are first because they corrupt the **`defining`** values of their paths — every downstream class
inherits the error. Fixing them under Q3–Q5 is what makes later agreement checks meaningful.
