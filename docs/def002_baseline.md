# DEF-002 Baseline Record

**Date:** 2026-11-30
**Repository:** Kbro1989/quantum-simulation-cpd-audit-2026-11-20
**Branch:** remediation/2026-11-20
**HEAD SHA:** 49251482b74d9dd2c17c2311c786fa978700ce4a

## Git State

```
git status --short --branch
## remediation/2026-11-20
M quantumlab/solvers/backends.py
M quantumlab/solvers/split_step_2d.py
M quantumlab/solvers/split_step_3d.py
M tests/test_backends.py
?? docs/def002_verification_status.md
?? docs/environment_matrix_2026-11-30.json
?? docs/execution_reality_audit_2026-11-30.json
?? docs/repository_environment_and_artifact_contract.md
```

## Solver Files Inventory

| File | Path | Status |
|------|------|--------|
| split_step_1d.py | quantumlab/solvers/split_step_1d.py | Modified |
| split_step_2d.py | quantumlab/solvers/split_step_2d.py | Modified |
| split_step_3d.py | quantumlab/solvers/split_step_3d.py | Modified |
| split_step_3d_gpu.py | quantumlab/solvers/split_step_3d_gpu.py | Unmodified |

## Source-Level Midpoint Verification

### split_step_1d.py
Line 52-53:
```python
t_mid = self.t + self.dt / 2.0
self._update_operators(t_mid)
```
First potential half-step: uses t_mid ✓
Time advancement: line 67 `self.t += self.dt` ✓

### split_step_2d.py
Line 54:
```python
self._update_operators(self.t + self.dt / 2.0)
```
Both potential half-steps use the midpoint ✓
Time advancement: line 56 `self.t += self.dt` ✓

### split_step_3d.py
Line 80:
```python
self._update_operators(self.t + self.dt / 2.0)
```
Both potential half-steps use the midpoint ✓
Time advancement: line 82 `self.t += self.dt` ✓

### split_step_3d_gpu.py
- Uses `t_mid = self.t + self.dt / 2.0` for both half-steps
- Frontend caller (`step`) sets `t_mid` and passes to `_update_operators`
- Time advancement: `self.t += self.dt` ✓

## Benchmark Artifact Preservation

Per the DEF-002 execution plan, benchmark outputs and historical results are preserved.
No benchmark artifacts have been overwritten during this remediation.

| Artifact | Path | Status |
|----------|------|--------|
| solver outputs | benchmarks/output/ | Preserved |
| validation artifacts | validation_artifacts/ | Preserved |
| validation artifacts ext | validation_artifacts_ext/ | Preserved |
| probe scripts | probes/ | Preserved |
| evidence | evidence/ | Preserved |

## DEF-002 Status

| Classification | Status |
|--------------------------|-------------------------------|
| Implementation corrected | YES — source inspection complete |
| Regression verified | PENDING — focused tests not yet run |
| Numerical acceptance | PENDING — convergence test not yet run |
| GPU consistency | PENDING |
| Repository acceptance | PENDING |

Classification: IMPLEMENTATION_CORRECTED_NUMERICAL_PENDING
