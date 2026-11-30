# Stage 1 — Remediation Evidence: CPD-P0-1

**Date:** 2026-11-23 · **Branch:** `remediation/2026-11-20` @ `44f30e3`
**Defect:** `CPD-P0-1` (P0, authorship upstream) — *"1-D potentials return a 1-D array on a
3-D grid, applied along z"*
**Registered locations:** `quantumlab/potentials/wells.py:13-18,27-33,42-48`;
`periodic.py:12-16`; `disorder.py:12-25`
**Status:** FIXED + VERIFIED (not committed; see §6)

---

## 1. Test first — expectation from an independent reference

Test: `cpd_stage1_test_cpd_p0_1.py` (audit workspace). It builds `Grid3D(12,-4,4,…)` and
compares each producer against a **reference written directly from the physical definition**,
never calling the production code:

| producer | reference |
|---|---|
| `InfiniteSquareWell`, `FiniteSquareWell` | analytic mask on the meshgrid X |
| `DoubleWell` | `V0·((X−pos)/d)²−1)²` |
| `CrystalPotential` | `V0·sin²(π(X−pos)/a)` |
| `RandomDisorder` | second implementation of the documented cell rule |

**Before the fix (recorded run):**

```
InfiniteSquareWell   produced shape (12,)  expected (12,12,12)   FAIL
FiniteSquareWell     produced shape (12,)  expected (12,12,12)   FAIL
DoubleWell           produced shape (12,)  expected (12,12,12)   FAIL
RESULT: FAIL — 3 invariant violation(s)
```

Root cause confirmed at source: `evaluate()` handles `Grid2D` and then falls through to
`grid.x` for everything else, so a 3-D grid receives a `(N,)` array that numpy broadcasts
along the **last** axis (z).

## 2. Fix — smallest defensible correction (3 files, +3 lines each)

The `Grid2D` path is untouched; the 1-D path is unchanged (`Grid1D` has no `.X`).
Only the fall-through coordinate becomes shape-generic:

```python
axis = grid.X if hasattr(grid, "X") else grid.x
```

Applied in `wells.py` (3 classes), `periodic.py`, `disorder.py`. Exact diff: 3 files,
+9/−3 lines. No restructuring, no new abstraction, no change to any other module.

## 3. Verification after the fix

```
InfiniteSquareWell   (12,12,12)  shape_ok=True  values match analytic reference: True
FiniteSquareWell     (12,12,12)  shape_ok=True  values match analytic reference: True
DoubleWell           (12,12,12)  shape_ok=True  values match analytic reference: True
CrystalPotential     (12,12,12)  shape_ok=True  values match analytic reference: True
RandomDisorder       (12,12,12)  shape_ok=True  values match analytic reference: True
RESULT: PASS
```

Existing suite (no regression):
- `tests/test_potentials.py`, `tests/test_new_potentials_and_observables.py` → **19 passed**
- full `tests/` → **188 passed, 13 skipped, 4 failed**

The 4 failures are `tests/test_benchmark_failure_handling.py`, which assert the **GPU**
entry point runs; this interpreter has no CuPy, so they fail for environmental reasons and are
unrelated to potentials. Not caused by this change.

## 4. Qualifications applied

**Q3 — value classes on this path**

| class | value |
|---|---|
| `defining` | grid `{n=12, x∈[-4,4], y∈[-4,4], z∈[-4,4]}` |
| `constant` | `V_inf=1e9`, `V0`, `width`, `position`, `barrier_distance`, `lattice_spacing`, `W=0.4`, `cell_width=0.5` |
| `number` | the returned potential array (shape + values) |
| `sub` | `shape_ok`, `values_match` |
| `superseded` | the pre-fix `(N,)` output — retained in the "before" run above, replaced by `(N,N,N)` |

**Q4 — agreement on the same input.** All five producers share one input key
(grid + parameters) and all agree with their references simultaneously (`RESULT: PASS`).
No disagreement recorded.

**Q5 — CPU/GPU condition pair**

| | backend | python | numpy | scipy | cupy | device |
|---|---|---|---|---|---|---|
| `now` (this verification) | numpy (CPU) | 3.11.9 | 2.4.6 | 1.17.1 | **absent** | CPU only |
| `prior` (upstream benchmark meta, 2026-11-20) | numpy + cupy | 3.11.9 | 2.4.3 | 1.17.1 | 14.2.0 | NVIDIA RTX A1000 6GB Laptop, cuda_driver 13020 |

Delta: numpy 2.4.3 → 2.4.6; CuPy unavailable in the verifier interpreter. Recorded rather
than assumed.

**Q2 — attribution to leaf.** Producer functions, files, modules and execution context are
named above; the diff is three named files. No module-level hand-waving.

**Q1 — per gated domain.** This item belongs to the physics-chain group (P0 producers) in
`cpd_remediation_plan.md`; it does not confer any verdict on D19–D27.

## 5. Consumer exposure

The registered consumer is `SplitOperatorSolver.__init__` (`split_operator.py:143`) — "no shape
check". That file already carries unrelated WIP edits in the working tree; it was **not**
touched here. Adding an explicit shape assertion there is the natural follow-up (candidate
`CPD-VERS-1` / a new defect entry), to be scoped separately.

## 6. Git state — deliberately narrow

Working tree already contained **pre-existing WIP edits I did not make**:
`ALL-FILES.md`, `examples/06_3d_gaussian_barrier.py`, `quantumlab/runner.py`,
`solvers/__init__.py`, `split_operator.py`, `split_step_1d.py`, `split_step_2d.py`,
`split_step_3d.py`, `split_step_3d_gpu.py`, plus untracked `CUSTOM-INSTRUCTIONS.md`,
`benchmarks/domain27/`, `scripts/`, `test_runner_fix.py`, `test_solver.py`, `test_solver2.py`.

This remediation is confined to the three potentials files. Nothing is staged or committed;
per the standing rule, each file must be classified before staging.
