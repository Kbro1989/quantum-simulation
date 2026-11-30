# Fluid-dynamics vortex vs quantum vortex — a hypothesis test

**Status: HYPOTHESIS / PROPOSED.** Not a verified result. Written 2026-11-23 from artifacts
already on disk in this repository; no new physics was computed here beyond re-running the
existing scripts (see `cpd_progression_audit_execution_verified_2026-11-23.md`).

**Question.** Are the Schauberger / Pythagoras-Kepler-System (PKS) egg-curve constructions and
the quantum-vortex localisation work in this repository *interoperable representations* of the
same structure — or do they only share vocabulary?

---

## 1. Evidence base (on disk)

| Side | Artifact |
|---|---|
| Fluid / PKS | `pks_research_index/pks_equation_audit.json` (8,371 B, `document_sha256 ec6fc4d3…`) |
| Fluid / PKS | `pks_research_index/pks_printed_math_recovery_2026-11-22.md` |
| Quantum | `pks_research_index/quantum_vortex_domain_experiment.json` (fresh re-run) |
| Quantum | `cpd_vortex_d3_remediation_v4_2026-11-22.py` (frozen estimator `0b108d82…`) |

### 1.1 Measured PKS constants (from `pks_equation_audit.json`)

| id | content | status |
|---|---|---|
| PKS-EQ-03 | `x·y = 1` (samples (0.5,2), (1,1), (2,0.5), (4,0.25)) | `ALGEBRAICALLY_VERIFIED` — *an identity, not a physical law* |
| PKS-EQ-07 | Oktav-Ei `z1=1, z2=2` ⇒ `z0 = 6/7 = 0.857142857` | `ALGEBRAICALLY_VERIFIED_UNDER_STATED_INPUTS` |
| PKS-EQ-08 | `tan α = 1/7` ⇒ `α = 8.130102354°` | `ALGEBRAICALLY_VERIFIED_UNDER_STATED_INPUTS` |
| PKS-EQ-09 | `tan α = −4/7` ⇒ `α = −29.744881297°` | **`SIGN_CONVENTION_UNRESOLVED`** (source says α "wird negativ eingesetzt") |
| EQ-05 | endpoint coincidence, removable singularities at `cos φ = 0`, `r → 1/z₀ = 7/6` | `CLOSURE_PROVEN` |
| EQ-10 | three values 5.986907 / 7.736654 / 0.4045 | `DISCREPANCY_PRESERVED` |

### 1.2 Measured quantum-vortex behaviour (fresh re-run)

| half-width L | angular coverage | centre error | domain exits |
|---|---|---|---|
| 6 | 0.75 – 1.00 | up to **0.5473** | **7 – 9** on the failing profiles |
| 8 | **1.0000** (all 7) | ≤ 0.0534 | **0** |
| 12 | **1.0000** (all 7) | ≤ 0.0394 | **0** |

---

## 2. Shared vocabulary, different referents

| Term | Fluid / Schauberger referent | Quantum referent | Same referent? |
|---|---|---|---|
| vortex | Schauberger implosion vortex; water/flow structure | phase singularity of ψ, winding ±1 | **No** — flow vs phase topology |
| egg | "Oktav-Ei" geometric construction (EQ-07/08/09) | _not present_ | No |
| circle | section/cutting plane of the egg | circle fit to winding crossings (rev4) | **Partially** — both are fitting primitives |
| ball / sphere | _not present in this corpus_ | Riemann/Möbius sphere projections elsewhere in the stack | n/a |
| ring / torus | vortex ring (fluid) | vortex line/tube in 3-D grid | **Partially** |
| coverage | angular sections of the egg construction | fraction of valid angular crossings | **Yes — this is the candidate bridge** |
| core | vortex core / implosion centre | density hole at the singularity | **Partially** |

---

## 3. The one genuinely interoperable quantity: angular coverage

Both sides fail in the *same way* when angular information is incomplete:

- **Quantum:** at `L = 6`, profiles with a missing sector of 80–100° produce errors up to 0.5473;
  closing the domain to `L ≥ 8` removes every domain exit and recovers coverage to exactly
  1.0000 with error ≤ 0.0534.
- **Fluid/PKS:** the egg is defined by cutting planes and angular parameters (EQ-08/EQ-09,
  `tan α = ±1/7`, `±4/7`). EQ-09 is flagged `SIGN_CONVENTION_UNRESOLVED` precisely because the
  angular bookkeeping could not be closed from the transcribed text.

**Hypothesis H1.** "Angular coverage" is a transferable figure of merit between the two
representations: a construction is *closed* when its angular bookkeeping admits no missing
sector. EQ-05 (`CLOSURE_PROVEN`) and the `L ≥ 8` quantum result (coverage 1.0000) are then two
instances of the same closure condition.

**What would falsify H1.** Show that PKS closure is purely algebraic (EQ-03 is already flagged
as "an identity, not a physical law") while quantum closure is a numerical-domain effect with
no geometric meaning. The `DISCREPANCY_PRESERVED` status of EQ-10 is existing counter-evidence.

## 4. Guardrails — where the isomorphism breaks

1. **Algebraic vs physical.** EQ-03 `x·y = 1` is self-consistent by construction; the audit
   itself says it is "not evidence of a physical law". The quantum results are measurements
   with error bars and domain constraints.
2. **Topology.** Quantum winding is an integer topological invariant (±1); fluid circulation
   Γ is continuous. No mapping between them is established here.
3. **Unresolved sign convention.** EQ-08 vs EQ-09 disagree in sign and are flagged unresolved.
   Any isomorphism built now would inherit that ambiguity.
4. **Different roles for "circle".** In PKS the circle/conic is a *construction primitive* for
   the egg; in rev4 the circle is a *fitting primitive* for measured crossings. Same word,
   different epistemic role.

## 5. Proposed next step (not performed)

A focused test of H1: express the EQ-08/EQ-09 angular parameters as a coverage fraction and
check whether the `L = 6 → 8` transition has a counterpart in the PKS parameter space
(`z0 = 6/7`, `tan α = 1/7`). This requires the printed diagram the audit already flags as
missing (EQ-09 resolution). **Blocked on that source.**

---

## 6. Provenance note

Every number above is either (a) read from a committed artifact with a recorded SHA-256, or
(b) produced by a fresh re-run of a frozen script (estimator `0b108d82…`). No CPU/GPU backend
is recorded in any of these outputs — see §3.5 of the execution-verified audit.
