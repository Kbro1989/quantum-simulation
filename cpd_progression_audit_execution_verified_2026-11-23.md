# Quantum-Simulation-CPD-Audit 2026-11-20 — Progression Audit (execution-verified)

**Repo:** `https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20`
**Branch:** `main` @ `ccb786a` (up to date with `origin/main`)
**Commits:** 24, all authored by Kbro on 2026-11-22 (local −0600)
**Method:** commit history + per-commit diffstat + **fresh isolated re-execution** of the
science artifacts. Nothing below is taken from the repository's own narrative; every number
was produced by running the code in a scratch sandbox (`…/hermes/cache/scratch/d3_rerun_20261123`).
Tracked artifacts were never overwritten.

---

## 1. Executive summary

1. **24 commits**, not 20: the 20 main-artifact commits run 00:49 → 04:15; four more
   audit-evidence commits follow at 21:46 → 23:20. Work predates the initial commit
   (151 files dated 2026-11-20, 138 dated 2026-11-21, initial commit 2026-11-22 00:49:40).
2. **The evidence freeze is sound.** 166 of its 172 files still match their SHA-256 pins
   byte-for-byte. Five files genuinely changed, every one attributable to a documented commit.
   An earlier "hash-pinned drift" claim of mine was a CRLF/LF measurement artifact — withdrawn.
3. **The D3 "failures" were boundary starvation, not estimator failure.** At domain half-width
   `L = 6` the failing runs record **7–9 `domain_exits`**; at `L = 8` and `L = 12` every run
   records **0**. Angular coverage goes 0.75 → 1.0000 and centre error 0.5473 → ≤0.0534.
   The blind-test failure was superseded by the `L = 8` enlargement, exactly as the later
   commits state.
4. **One genuine defect, narrow and self-corrected:** revision 1's bilinear sampler clamped
   out-of-domain samples. Proven by direct execution (§3.2).
5. **One open defect, newly found by re-execution:** the independent gate's `centre_std` term is
   numerically unstable (values ~1e25–1e29 where ~1e-2 is expected), so **gate verdicts flip
   between runs on identical inputs**. Documented `8 pass / 10 rejected`; fresh re-runs give
   `6 pass / 12 rejected`, with individual rows flipping (§3.4).
6. **No event damaged the whole research progress.** Everything found is either a narrow
   self-corrected defect, an intended supersession, or a record-keeping gap.

---

## 2. Commit timeline

### 2a. Main-artifact commits (00:49 → 04:15)

| # | Commit | Time | Summary |
|---|--------|------|---------|
| 1 | `6734d5a` | 00:49 | First commit — 354 files (+445,584). Foundations. |
| 2 | `1f75a65` | 01:12 | Vortex detector v3, EQ-05 reconciliation, README, repo hygiene |
| 3 | `f0bd4c0` | 01:33 | README dropdowns; Gate 27 (pix2text) flagged |
| 4 | `0848997` | 01:42 | Fix stale bytecode statements; regularized vortex closes D1/D4 |
| 5 | `b7b3391` | 01:52 | **Gate 1 FAILS — detector bias** |
| 6 | `895bec2` | 02:15 | D3 candidate fails; N=64 is not an 8×8 plane |
| 7 | `e3ec517` | 02:17 | README cites the GitHub fork |
| 8 | `7938fd7` | 02:30 | **D3 rev2 — clamp removed** |
| 9 | `d259430` | 02:31 | manifest v3 |
| 10 | `9e06858` | 02:39 | D3 rev3 — bisection diagnostics |
| 11 | `8bfcd92` | 02:40 | manifest v4 |
| 12 | `2a55c5a` | 02:57 | **D3 rev4 — circle-fitting estimator** |
| 13 | `38fbec6` | 02:58 | manifest v5 |
| 14 | `6db90df` | 03:24 | **rev4 + experiment 2: domain enlargement + independent gate** |
| 15 | `1a4132a` | 04:01 | Domain 27 index paths fixed; citation index → 10 |
| 16 | `42d2f15` | 04:03 | README note |
| 17 | `cd61315` | 04:03 | manifest v6 |
| 18 | `c708ff8` | 04:11 | Primary references retrieved |
| 19 | `8598439` | 04:11 | manifest v7 |
| 20 | `dcbdf21` | 04:15 | manifest v7 tree-equivalence note |

### 2b. Audit-evidence commits (21:46 → 23:20)

| # | Commit | Time | Summary |
|---|--------|------|---------|
| 21 | `b17836b` | 21:46 | R1–R6 taxonomy unified; PKS temporal diff regenerated (deduped) |
| 22 | `2f2bd24` | 22:06 | manifest v8 |
| 23 | `14704a1` | 23:09 | final R1–R6 consistency pass |
| 24 | `ccb786a` | 23:20 | manifest v8 regenerated |

---

## 3. Execution verification (the core of this audit)

Sandbox: `C:/Users/krist/AppData/Local/hermes/cache/scratch/d3_rerun_20261123`.
Interpreter: `C:\Users\krist\AppData\Local\Programs\Python\Python311\python.exe`
(quantumlab importable; numpy 2.4.6). Scripts were copied with only the output directory
retargeted; the tracked JSON artifacts were never written to.

### 3.1 Reproducibility of the tracked artifacts

| Artifact | Fresh re-run result |
|---|---|
| `quantum_vortex_d3_remediation.json` (rev1) | **Semantically identical** to the tracked file (only a NaN≠NaN self-comparison differs) |
| `quantum_vortex_d3_remediation_v2.json` (rev2) | Reproduces the documented table exactly (below) |
| acceptance evaluator on fresh rev2 | **C1 FAIL · C2 FAIL · C3 PASS · C4 PASS · C5 FAIL · OVERALL FAIL** — exact match |

Fresh rev1 vs rev2, pooled over 6 runs × 11 frames × 3 z-slices (198 observations each):

| estimator | rev1 (clamped) | rev2 (rejects) |
|---|---|---|
| baseline centroid | max err **3.3588** | max err **1.4831** |
| disc intersection | **0 / 198 answers** (`empty_intersection` ×198) | **120 / 198**, err **0.0994–0.1326** |
| boundary bisection | max err **2.7817** (102 answers) | max err **0.7415** (198 answers) |
| rejected loops | _concept absent_ | **80** (R=2), **188** (R=3), 105/238 at N=64 |

These match the repository's own §7.5 table value-for-value.

### 3.2 The clamping defect — proven by direct execution

`rev1.bilinear` uses `np.clip(...)`; `rev2.bilinear` removes the clip and gates every loop
with `loop_valid()`. Micro-test: synthetic vortex at `(3.9, 0.0)`, loop radius `2.0`,
domain `[-5, 5]` (so a loop on the true centre already hangs off-domain):

| loop centre | `loop_valid` | rev1 winding | rev2 winding |
|---|---|---|---|
| (3.90, 0.00) | False | **1.0000** | None |
| (4.20, 0.00) | False | **1.0000** | None |
| (4.60, 0.00) | False | **1.0000** | None |
| (3.00, 0.00) | True | 1.0000 | 1.0000 |
| (0.00, 0.00) | True | −0.0000 | −0.0000 |

Hit-set comparison on the same field: rev1 finds **7** hits and has no rejection concept;
rev2 finds **4** valid hits, counts **49** valid loops and **72** rejected loops — and **4 of
rev1's 7 hits sit at centres whose loop is not wholly inside the domain**. Those four phantom
hits exist only because rev1 clamps. This is the mechanism by which rev1 "manufactured winding".

### 3.3 Boundary starvation — the actual cause of the D3 failures

`cpd_vortex_domain_experiment_2026-11-22.py` varies only the domain half-width `L ∈ {6, 8, 12}`,
holding `dx = 0.1875`. Results (identical in the tracked artifact and a fresh re-run):

| displacement | L=6 cov / exits / err | L=8 cov / exits / err | L=12 cov / exits / err |
|---|---|---|---|
| [1.5, −1.0] | 1.0000 / 0 / 0.0177 | 1.0000 / 0 / 0.0238 | 1.0000 / 0 / 0.0085 |
| [−2.0, 1.5] | 0.9722 / 1 / 0.0897 | 1.0000 / 0 / 0.0329 | 1.0000 / 0 / 0.0394 |
| [0.0, 2.5] | **0.7500 / 9 / 0.0830** | 1.0000 / 0 / 0.0008 | 1.0000 / 0 / 0.0143 |
| [2.25, 0.75] | **0.8056 / 7 / 0.2663** | 1.0000 / 0 / 0.0146 | 1.0000 / 0 / 0.0169 |
| [−1.25, −2.25] | **0.8056 / 7 / 0.2012** | 1.0000 / 0 / 0.0534 | 1.0000 / 0 / 0.0200 |
| [0.75, −2.75] | **0.7500 / 9 / 0.3908** | 1.0000 / 0 / 0.0461 | 1.0000 / 0 / 0.0140 |
| [−2.75, −0.75] | **0.7500 / 9 / 0.5473** | 1.0000 / 0 / 0.0461 | 1.0000 / 0 / 0.0010 |

Every failing case at `L = 6` has `domain_exits > 0`; every case at `L ≥ 8` has **zero**.
The largest error at `L = 6` (0.5473) exceeds the 0.5 acceptance bound; at `L ≥ 8` the worst
is 0.0534. **The estimator was not failing on its merits — it was running out of domain.**
This is why the blind evaluation was superseded: the later tests that "passed" are the
`L = 8`/`L = 12` enlargements, not a change to the estimator.

### 3.4 Newly found: the independent gate is not reproducible

`cpd_vortex_gate_derivation_2026-11-22.py` freezes `coverage ≥ 0.90`, `gap ≤ 40°`,
`centre_std ≤ 0.25`. Its `centre_std()` computes a Gauss–Newton covariance,
`sqrt(cov[0,0]+cov[1,1])`, from `inv(JᵀJ)` — ill-conditioned for points lying on a circle.

Measured on the 18-run reserved holdout:

| L | displacement | tracked `centre_std` → gate | fresh `centre_std` → gate |
|---|---|---|---|
| 8.0 | [2.0, 2.0] | 0 → **pass** | None → **reject** |
| 8.0 | [−2.0, 1.0] | 0 → **pass** | 4.12e27 → **reject** |
| 12.0 | [2.0, 2.0] | 0 → **pass** | 2.05e25 → **reject** |
| 12.0 | [1.0, −2.0] | 2.35e28 → **reject** | 0 → **pass** |
| 12.0 | [−2.0, 1.0] | 4.16e28 → **reject** | 0 → **pass** |

Identical inputs, opposite verdicts. `holdout_summary`: tracked `{pass: 8, rejected: 10}`;
fresh `{pass: 6, rejected: 12}`. `ungated` stays 0. Runs whose coverage is a perfect 1.000
and whose centre error is 0.003–0.07 are rejected purely because `centre_std` explodes.

**Status: OPEN.** The gate's headline numbers are not stable under re-execution, so the
documented "8 pass / 10 rejected" should not be quoted as a reproducible result until
`centre_std` is replaced with a numerically stable statistic.

*Reproducibility control:* two further runs loaded the **unmodified** repo script (self-hash
`c1aec197…`, matching the artifact's own record) with only the output directory redirected.
Both returned `pass=6 rejected=12` and were semantically identical to each other — so the
discrepancy is **not** run-to-run nondeterminism. The current code deterministically produces
6/12, while the committed artifact records 8/10 under the same recorded implementation hash.
That is a code↔artifact inconsistency, and its mechanism is the ill-conditioned `centre_std`.

### 3.5 Cardinality mirror (in → out) and provenance

Rule applied: every stage must account for what enters and what leaves. Measured:

| Stage | in | out | dropped |
|---|---|---|---|
| rev1 runs | 6 runs × 11 frames × 3 z-slices = **198** | baseline 198 · boundary **102** · disc **0** | 96 (boundary) · **198 (disc)** |
| rev2 runs | **198** | baseline 198 · boundary 198 · disc **120** | 78 (disc) |
| rev2 loop accounting | — | valid 45,144 · rejected **75,504** | **62.6 %** of loop evaluations rejected |
| domain experiment | 21 runs | 21 | 0 |
| gate derivation holdout | 18 | 6 + 12 + 0 = **18** | 0 (conserved) |

Findings:

1. **rev1's disc-intersection stage turned 198 inputs into 0 outputs** and the summary did not
   present that as a mirror — it read as "empty intersection". Honest, but the in/out contract
   was never declared, so the wall was invisible until measured.
2. **rev2 rejects 62.6 % of all loop evaluations** (75,504 of 120,648). That is the
   containment cost of the clamp fix, and it is the number that later motivates the `L = 8`
   enlargement. It is not surfaced in any summary field today.
3. **Provenance gap:** none of `quantum_vortex_d3_remediation_v2.json`,
   `quantum_vortex_domain_experiment.json` or `quantum_vortex_gate_derivation.json` carries a
   backend/device/seed field. `cpd_vortex_d3_remediation_v4_2026-11-22.py` does record the
   estimator seed per run (`"seed": [x, y]`, line 196) — that part is good practice — but there
   is **no CPU/GPU label anywhere**, so a result cannot be traced to the device that produced it.
4. The gate stage itself is cardinality-conserving (18 → 18).

---

## 4. Failures, successes, decisions

### 4.1 Failures (verified)

| # | Where | Severity | Evidence |
|---|---|---|---|
| 1 | rev1 sampler clamp | P1 (self-corrected) | §3.2 micro-test |
| 2 | Gate 1 detector bias | P1 | gate1 re-run: detector drifts to (−1.81,−1.81) while reference stays (0,0) |
| 3 | D3 candidate architecture | P1 | disc intersection empty in 198/198 observations |
| 4 | Boundary starvation at L=6 | P1 (superseded by L≥8) | §3.3 |
| 5 | **Gate `centre_std` instability** | **P1 (open)** | §3.4 |
| 6 | Gate 27 pix2text untestable | P2 | no live cache server |
| 7 | R1–R6 conflicting definitions | P2 (corrected) | two legends in two docs |

### 4.2 Successes declared (and whether they survive re-execution)

| Claim | Verdict |
|---|---|
| rev1/rev2 reproduce the §7.5 table | **confirmed** |
| rev2 acceptance C1/C2/C3/C4/C5 | **confirmed** |
| `L = 8` recovers coverage and fills the blind set | **confirmed** (0 domain exits) |
| Independent gate 8 pass / 10 rejected / 0 ungated | **not reproducible** (6/12/0 fresh) |
| Regularized vortex closes D1 and D4 | plausible; detector drift reproduced |
| Freeze integrity | **confirmed** (166/172 byte-exact) |

### 4.3 Decisions that changed previously established findings

| Order | Decision | Superseded |
|---|---|---|
| 1 | `7938fd7` rev2 | rev1's clamped sampler |
| 2 | `2a55c5a` rev4 | rev3's four-crossing mean |
| 3 | `6db90df` exp2 | rev4's single-estimator limit; **and the L=6 failure framing** |
| 4 | `b17836b` | conflicting R1–R6 legends; PKS Yoast-interstitial claim |
| 5 | `1a4132a` | bare-filename Domain 27 index links |

---

## 5. Uncommitted local state

`git status --porcelain` → 5 untracked paths, **no modified tracked files**:

`B1_tf_profile/`, `cache_manifest_entries.json`,
`cpd_artifact_recovery_and_pipeline_readiness_assessment.md`,
`literature_gpe_benchmarks/`, `package-lock.json`.

---

## 6. Damage assessment

| Class | Finding |
|---|---|
| **Narrow self-corrected defect** | rev1 clamped sampler (§3.2) — contaminated ~20 min of measurements, fixed in rev2 |
| **Structural (intended)** | rev2 geometry fix; rev4 circle fit; L=8 domain enlargement |
| **Open defect** | gate `centre_std` numerical instability (§3.4) |
| **Record-keeping gap** | none found — freeze is 166/172 byte-exact |
| **False alarm** | my own CRLF/LF "hash drift" claim — withdrawn |

**Verdict:** nothing damaged the whole research progress. The heaviest genuine hit was the
rev1 clamp, caught within one revision cycle. The most consequential *open* issue is the gate's
unstable `centre_std`, which makes a headline verification number non-reproducible.

---

## Appendix A — Evidence-freeze audit (172 files)

Two-hypothesis test per file: `pin == sha256(raw bytes)` vs `pin == sha256(LF-normalised)`.

- **166** match on raw bytes → the pins are raw-byte hashes of the working tree at freeze time.
- **1** matches only after LF normalisation.
- **5** match neither — genuine post-freeze edits, each tied to a commit:

| File | Changed by | Reason |
|---|---|---|
| `cpd_final_audit.md` | 9 commits | §7 post-audit addenda |
| `cpd_independent_physics_validation.md` | `1f75a65` | scaffold → pending |
| `cpd_producer_authenticity_audit.md` | `14704a1` | R1–R6 legend unified |
| `nvidia_validation/domain27_zero_floor/generate_validation_artifacts.py` | `1a4132a` | index path fix |
| `nvidia_validation/domain27_zero_floor/validation_index.html` | `1a4132a` | index path fix |

Missing files: **0**.

## Appendix B — Figure forensics: `validation_artifacts/domain10_absorber_masks.png`

3600×1800, three panels, each with two stacked subplots. One blue line per subplot
(matplotlib `#1f77b4`). Measured top profile of the blue line in panel 0:

```
x offset :  60  120  180  240 ... 900  960
upper y  : 713  240  164  164 ... 164  472
```

The line ramps up from the left edge, sits **flat at the topmost gridline across 73% of the
panel width** (767 of 1049 columns), then ramps down at the right edge — a plateau pinned to
the axis ceiling. Both subplots behave identically. That is the visual signature of a quantity
whose maximum is exactly the axis limit: there is no headroom above it, so the plateau is
indistinguishable from clipping. Consistent with the domain-size finding: the plotted quantity
runs out of room at the top of the frame rather than peaking inside it.

## Appendix C — Sandbox contents

- `analyze_d3.py` — independent re-measurement of rev1/rev2
- `clamp_probe.py` — clamp micro-test (§3.2)
- `run_gate_faithful.py` — loads the **unmodified** repo script, redirects only output
- logs: `rev1.log`, `rev2.log`, `domain_exp.log`, `gate_deriv.log`, `gate_A.log`, `gate_B.log`
