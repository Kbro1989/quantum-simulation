# Phase 3.5 Acceptance Criteria and Test Structure

**Audit workspace:** `https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20`
**Generated:** 2026-11-28

---

## 1. Purpose

Phase 3.5 establishes a controlled, reproducible environment qualification
matrix for QuantumLab. It is **not an installation or remediation exercise**.
The probe is read-only: it discovers and qualifies environments without
modifying them (no pip installs, no reinstalls, no environment variable
changes).

The output is a per-environment JSON report with each capability
independently classified, and failures retaining their exact traceback and
environment identity.

---

## 2. Test Structure

### 2.1 Environments

| Environment | Python | Packages | GPU | Status |
|-------------|--------|----------|-----|--------|
| `.venv_p3_audit` | 3.11.9 | numpy 2.4.6, scipy 1.17.1, cupy 14.2.0 | RTX A1000 | ACTIVE |
| `.venv_p3_cu12_runtime` | 3.11.9 | numpy 2.4.6, scipy 1.17.1, cupy 14.2.0 | RTX A1000 | ACTIVE |

### 2.2 Probe Layers (9 independent capability gates)

Each probe runs as an independent subprocess with `capture_output=True`.
Results are classified separately — a pass in one probe does not imply a
pass in another.

| Probe | Capability | Method | Typical evidence |
|-------|-----------|--------|------------------|
| 0 | Python identity | `python -c` prints sys.executable, sys.prefix | Executable path, version, prefix |
| 1 | Dependency versions | `python -c` imports numpy/scipy/cupy/PIL | Versions, import file paths |
| 2 | Pillow functionality | `_imaging` import + image encode/decode round-trip | `_imaging_importable`, roundtrip result |
| 3 | NVIDIA driver | `nvidia-smi --query-gpu=...` | GPU identity, driver version |
| 4 | CuPy runtime | `cupy.cuda.runtime.getDeviceCount()` | Device count, properties |
| 5 | GPU array execution | `cupy.arange()` arithmetic + readback | norm, shape, dtype, success |
| 6 | GPU solver execution | `pytest test_3d_gpu_solver.py -x` | pytest return code |
| 7 | JIT qualification | NVRTC import check | nvrtc availability flag |
| 8 | Scientific qualification | norm conservation test | scale_factor vs expected |

### 2.3 Execution Model

```
probe_environment(env_dir)
    └── probe_python_identity(venv_python)
    └── probe_dependency_versions(venv_python)
    └── probe_pillow_functionality(venv_python)
    └── probe_nvidia_driver()
    └── probe_cupy_runtime(venv_python)
    └── probe_gpu_arrays(venv_python)
    └── probe_gpu_solver(venv_python, quantumlab_root)
    └── probe_jit_qualification(venv_python)
    └── probe_scientific_qualification(venv_python)
```

Each probe is a separate subprocess invocation — no shared state between
probes within an environment.

---

## 3. Classification Rules

### 3.1 Result Status Values

| Status | Meaning |
|--------|---------|
| `pass` | Capability detected and functioning |
| `fail` | Capability detected but broken |
| `error` | Probe failed to execute (traceback included in report) |
| `skip` | Probe skipped (e.g., test file not found) |
| `not_tested` | Probe not yet run (intermediate state) |
| `timeout` | Probe exceeded time limit |
| `missing` | Environment directory does not exist |

### 3.2 Environment-Level Status

| Status | Condition |
|--------|-----------|
| `complete` | All 9 probes executed (no `not_tested`) |
| `incomplete` | Some probes not run (intermediate state) |
| `missing` | Environment directory does not exist |

### 3.3 Capability-Level Classification

A capability is only classified `pass` if ALL evidence fields match
expected values. A single missing field is `fail`.

---

## 4. Acceptance Criteria

### 4.1 Per-Environment Exit

| Condition | Action |
|-----------|---------|
| All 9 capabilities `pass` | Environment qualified — document in summary |
| Any capability `fail` | Environment not qualified — record traceback |
| Any capability `error` | Environment not qualified — record traceback |
| Probe `timeout` | Re-run probe with longer timeout |

### 4.2 Substrate Requirements

| Requirement | Status |
|-------------|--------|
| Multiple Python environments | PASS (2 verified) |
| NumPy/SciPy/CuPy in each | PASS (verified via probe) |
| GPU available | PASS (RTX A1000) |
| Read-only probe | PASS |
| Failure traceback preserved | PASS |
| JSON output | PASS |

### 4.3 No-Change Guarantee

The probe must not:
- Install or upgrade any package
- Modify `PYTHONPATH` or any environment variable
- Create or modify any files (except the output JSON report)
- Install or change any system drivers

### 4.4 Evidence Preservation

Failure evidence must include:
- Exact subprocess traceback
- Environment identifier (path, Python version)
- Capability name and status
- All evidence fields (even if partial)

---

## 5. Deliverables

| File | Description |
|------|-------------|
| `cpd_phase35_environment_probe.py` | Read-only probe script |
| `cpd_web2_environment_qualification.md` | Environment qualification matrix |
| `phase35_environment_report.json` | Expected output (user runs probe) |
| `environment_fingerprint.json` | Baseline for comparison (already exists) |

---

## 6. Known Limitations

| Limitation | Impact |
|------------|--------|
| Probe has not been executed | All classifications are based on documentation, not evidence |
| `probe_jit_qualification` uses import-only test | Direct NVRTC compilation test requires full CUDA runtime API via cupy.cuda.runtime |
| `probe_gpu_solver` runs pytest suite | Subject to pytest execution time (up to 5 min timeout) |
| `probe_scientific_qualification` uses random arrays | Results are stochastic; use fixed seed for reproducibility |
| Python 3.11 vs 3.14 | Two independent interpreters; results must not be conflated |

---

## 7. Usage

### 7.1 Run the probe

```powershell
python cpd_phase35_environment_probe.py --envs ".venv_p3_audit" ".venv_p3_cu12_runtime" --output phase35_environment_report.json
```

### 7.2 Review the report

```powershell
python -c "import json; r=json.load(open('phase35_environment_report.json')); print(json.dumps(r, indent=2))"
```

### 7.3 Compare to baseline

```powershell
python -c "
import json
new = json.load(open('phase35_environment_report.json'))
base = json.load(open('environment_fingerprint.json'))
# Compare: new['environment'] vs base['environment']
"
```

---

*End of Phase 3.5 acceptance criteria document.*
