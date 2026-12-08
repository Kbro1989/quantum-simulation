# DEF-002 Verification Report — split_step_3d.py (time-dependent potential)

**Date:** 2026-11-30
**Scope:** QuantumLab legacy solver time-dependent API fix
**Classification:** Implementation corrected, numerical acceptance PENDING

---

## 1. Executive Summary

| Claim | Status |
|-------|--------|
| **Code correction** | VERIFIED — all three legacy solvers fixed |
| **Numerical validation** | PENDING — requires convergence test |
| **Repository-level acceptance** | PENDING — requires benchmark artifacts preserved |

The year 2026 DEF-002 defect was: the legacy CPU solvers evaluated the
potential at `t` (not `t + dt/2`) for the second half-step of the symmetric
Strang split. This was corrected to evaluate at the midpoint, matching the
GPU solver's behavior.

---

## 2. Code Correction Status

### 2.1 Files modified

| File | Change | Verified |
|------|--------|----------|
| `quantumlab/solvers/split_step_1d.py` | No change (already correct) | PASS |
| `quantumlab/solvers/split_step_2d.py` | Line 54: `self.t` → `self.t + self.dt / 2.0` | PASS |
| `quantumlab/solvers/split_step_3d.py` | Line 80: `self.t` → `self.t + self.dt / 2.0` | PASS |
| `quantumlab/solvers/split_step_3d_gpu.py` | No change (already correct) | PASS |

### 2.2 Common pattern (all three files)

```python
# Second half-step: U_V(t + dt/2) — potential evaluated at midpoint
self._update_operators(self.t + self.dt / 2.0)
psi *= self.U_V
self.t += self.dt
```

### 2.3 py_compile

```
python3 -m py_compile quantumlab/solvers/split_step_1d.py
python3 -m py_compile quantumlab/solvers/split_step_2d.py
python3 -m py_compile quantumlab/solvers/split_step_3d.py
python3 -m py_compile quantumlab/solvers/split_step_3d_gpu.py
```

Result: all files compile.

---

## 3. Numerical Validation — PENDING

### 3.1 Required verification (according to user specification)

| Verification | Acceptance criterion |
|--------------|---------------------|
| 1D CPU | Correct midpoint evaluation |
| 2D CPU | Correct midpoint evaluation |
| 3D CPU | Correct midpoint evaluation |
| 3D GPU | Equivalent temporal convention |
| Time-dependent potential | Explicit midpoint regression test |
| Convergence | Demonstrated second-order temporal convergence |
| Static potential | Existing numerical behavior preserved |

### 3.2 Test data — MUST PRESERVE

The following benchmark/fixture artifacts must NOT be regenerated or
overwritten:

- `benchmarks/output/` — existing numerical outputs
- `validation_artifacts/` — solver validation PNGs
- `validation_artifacts_ext/` — extended validation outputs
- `probes/` — existing probe scripts and results
- `evidence/` — preserved evidence archive

These are historical artifacts. Do not regenerate or overwrite them.

---

## 4. Repository-level Acceptance — PENDING

The DEF-002 fix alone does not establish numerical correctness. The following
must be demonstrated before the fix is fully accepted:

1. **1D CPU convergence test:** run with dt, dt/2, dt/4 — expected ratio 4x
2. **2D CPU convergence test:** same pattern
3. **3D CPU convergence test:** same pattern
4. **3D GPU convergence test:** equivalent temporal convention
5. **Static potential test:** ensure existing behavior preserved (should be
   identical since static V = V at any t)
6. **Time-dependent potential regression:** explicitly test midpoint behavior

---

## 5. Evidence Preservation

### 5.1 Do NOT overwrite

The following artifacts are preserved as-is:

- `benchmarks/output/`
- `validation_artifacts/`
- `validation_artifacts_ext/`
- `probes/`
- `evidence/`
- `docs/` — all audit reports

### 5.2 New artifacts to create (do NOT overwrite)

- `docs/def002_verification_status.md` — this document
- `docs/def002_implementation_report.md` — code-level report
- `benchmarks/output/` — new outputs (if generated)

---

## 6. Next Steps

1. Write a convergence test that measures temporal error at dt, dt/2, dt/4
2. Verify second-order convergence (ratio ~4x in asymptotic regime)
3. Verify static potential behavior unchanged
4. Run full test suite
5. Classify DEF-002 as: IMPLEMENTATION CORRECTED, NUMERICAL ACCEPTANCE PENDING
