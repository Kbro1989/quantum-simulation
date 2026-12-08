# Repository Environment & Artifact Contract

**Scope:** `quantum-simulation-cpd-audit-2026-11-20`
**Date:** 2026-11-30
**Status:** Read-only baseline specification

---

## 1. Purpose and Scope

This document defines the standards by which repository-owned files are measured.

It is an **assortment contract**, not a solver-level change contract. It covers:

1. **Path resolution** — how scripts locate the repository root and what paths
   they may legitimately contain.
2. **Environment capture** — what environmental data is collected, how it is
   labelled, and how it is recorded.
3. **Backend detection** — what the backends module reports and how it differs
   from platform qualification.
4. **Output provenance** — what generated artifacts exist, which script produced
   them, and what metadata accompanies them.
5. **Failure classification** — the taxonomy used to distinguish driver, runtime,
   toolkit, header, and configuration defects.

This document does not define solver semantics. It does not modify the
split-operator solver, backend selection, or any simulation code.

---

## 2. Path Resolution

### 2.1 Definitions

| Term | Meaning |
|------|---------|
| **Execution path** | Where the original run actually occurred (captured at runtime). |
| **Repository path** | Where the current checkout resides. |
| **Resolved path** | The canonical path used by the current process. |

### 2.2 Path resolution rules

#### Repository root for scripts

For scripts owned by the repository, derive the root from the script location:

```python
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]  # adjust depth per script
sys.path.insert(0, str(REPO_ROOT))
```

The number of `.parents[N]` traversals must match the script's actual location
in the repository tree.

#### Paths in forensic or instrumentation scripts

Forensic scripts may legitimately contain the execution path at the time of
capture. This is **not** necessarily a portability defect.

- Execution scripts: store the execution path as recorded metadata.
- Repository scripts: derive root from script location.
- Do not silently overwrite historical evidence with a later checkout path.

#### Windows path convention

On Windows, paths must be unambiguous:

- Use forward slashes in Python code: `C:/Users/krist/...`
- Do not rely on Git Bash `/c/Users/...` unless the script is documented as
  Git Bash-specific.
- Path comparison must be case-insensitive on Windows.

---

## 3. Environment Capture

### 3.1 Environment classification

Environment variables must be classified into one of the following categories:

| Category | Variables | Purpose |
|----------|-----------|---------|
| **Device selection** | `CUDA_VISIBLE_DEVICES`, `DEVICE_ID` | GPU visibility and selection |
| **Runtime diagnostics** | `CUDA_LAUNCH_BLOCKING`, `NSIGHT_SYSTEMS_PERF_TOOL_DISABLE` | Debugging and profiling behaviour |
| **CPU threading** | `OMP_NUM_THREADS`, `MKL_NUM_THREADS`, `OPENBLAS_NUM_THREADS` | Thread-pool configuration |
| **Python isolation** | `PYTHONNOUSERSITE`, `PYTHONPATH` | Import resolution and site-package isolation |
| **Platform paths** | `USERPROFILE`, `TEMP`, `TMPDIR`, `CUDA_PATH` | User and toolchain environment |
| **Unknown / unclassified** | Anything else | Record with tag `uncategorised` |

### 3.2 Environment fingerprint schema

Every script that captures environment data must write a JSON sidecar with:

```json
{
  "schema_version": 1,
  "captured_at": "ISO-8601 timestamp",
  "hostname": "string",
  "platform": { "system": "string", "release": "string", "machine": "string" },
  "python": { "version": "string", "executable": "string" },
  "environment": {
    "device_selection": { "CUDA_VISIBLE_DEVICES": "string", "DEVICE_ID": "string or null" },
    "runtime_diagnostics": { "CUDA_LAUNCH_BLOCKING": "string", "NSIGHT_SYSTEMS_PERF_TOOL_DISABLE": "string" },
    "cpu_threading": { "OMP_NUM_THREADS": "string", "MKL_NUM_THREADS": "string", "OPENBLAS_NUM_THREADS": "string" },
    "python_isolation": { "PYTHONNOUSERSITE": "string or null", "PYTHONPATH": "string or null" },
    "platform_paths": { "USERPROFILE": "string", "TEMP": "string", "TMPDIR": "string", "CUDA_PATH": "string or null" }
  },
  "cupy_available": "boolean or null",
  "cuda_device_count": "integer or null",
  "note": "description of the probe's environment"
}
```

### 3.3 Environment variable states

Each environment variable that is probed must record one of four states:

| State | Meaning |
|-------|---------|
| `absent` | Variable was not set in the environment |
| `empty` | Variable was set but had no value |
| `invalid` | Variable was set but with a value that cannot be parsed/used |
| `valid` | Variable was set and usable |

The state must be recorded, not collapsed to a default value.

---

## 4. Backend Detection

### 4.1 Layers

Backend detection is one layer of a larger runtime stack. The layers are:

| Layer | Responsibility |
|-------|----------------|
| **Runtime** | Python, NumPy, CuPy, SciPy versions |
| **Device** | CPU/GPU identity and availability (device_count, memory) |
| **Backend** | Backend selection and fallback (numpy vs cupy) |
| **Platform** | Windows, WSL2, Linux, Android — separate layer |
| **Toolchain** | CUDA Toolkit, compiler, headers, driver versions |
| **Execution** | Test command, exit code, logs, timing |

### 4.2 Backend module responsibilities (backends.py)

The backends module (`quantumlab/solvers/backends.py`) is **not** a
platform-qualification module. It should answer:

- Which numerical backend is active (`scipy-cpu`, `cupy`, etc.)?
- Which device is selected?
- Is GPU execution actually available?
- Did the requested backend fall back to another backend?

Platform qualification (Windows, WSL2, Linux, Android) is a **separate layer**.

### 4.3 Backend detection rules

The backends module must not speculate about unknown platforms. Missing
detectors (Android/ADB, WSL) are documented as **unsupported** — not invented.

---

## 5. Output Provenance

### 5.1 Directory roles

Each repository directory has a distinct forensic role:

| Directory | Likely role |
|-----------|-------------|
| `benchmarks/` | Benchmark definitions; may contain generated benchmark results |
| `artifacts/` | Execution-specific numerical artefacts |
| `evidence/` | Preserved evidence and captured outputs |
| `output/` | Generated presentation or visualisation output |
| `validation_artifacts/` | Validation-specific images and outputs |

### 5.2 Artifact contract

Every generated artefact must satisfy:

1. **Producing script**: every artefact has a producing command or script
   recorded in its parent directory.
2. **Run ID**: every execution has a unique `run_id` embedded in the output
   filename or sidecar JSON.
3. **Source revision**: every artefact records the source revision (Git SHA)
   that produced it.
4. **Environment fingerprint**: every execution records environment metadata
   (see section 3).
5. **Data quality**: every result records whether it is `raw`, `derived`, or
   `presentation-only`.
6. **Immutability**: existing evidence is not overwritten by a new execution.
7. **Missing measurements**: missing measurements remain `null` with an explicit
   explanation, never silently substituted.

### 5.3 Unified index (not unified directory)

A unified index file is more valuable than a unified physical directory:

- `outputs/index.json` — machine-readable index of all generated artefacts,
  keyed by artefact ID.
- Each artefact entry contains: `id`, `script`, `input_revision`, `environment_fingerprint`,
  `run_id`, `data_quality` (`raw`\|`derived`\|`presentation-only`), `path`.

---

## 6. Failure Classification

### 6.1 CUDA/NVIDIA failure taxonomy

When a CUDA-related probe fails, the taxonomy must be applied explicitly:

| Failure | What it establishes | What it does not establish |
|---------|----------------------|----------------------------|
| Invalid `nvidia-smi` field | The query is malformed for the installed tool | That the GPU driver is broken |
| Missing CUDA headers | The required headers were not found | That CuPy runtime execution is impossible |
| Missing `curand` DLL | A required dynamic library could not be resolved | That every CUDA operation is unavailable |

These are distinct problems and must be reported separately.

### 6.2 Environment probe verdict

Every environment probe must produce a verdict with:

| Field | Meaning |
|-------|---------|
| `verdict` | `PASS`, `FAIL`, `PARTIAL`, or `NA` |
| `confidentiality` | `confidential`, `internal`, or `public` |
| `reason` | explicit failure reason (never "unknown" or "test skipped") |
| `params` | the environment variables probed |
| `toolchain_version` | CUDA driver, runtime, headers, compiler versions |
| `platform` | Windows, WSL2, Linux, Android |
| `timestamp` | when the probe ran |

A probe result of `FAIL` must state which layer failed (device, backend, toolchain,
runtime), not just "test failed".

---

## 7. Documentation Standards

### 7.1 Inventory counts

Markdown inventory counts must include:

- The exact HEAD or commit used for the count.
- The scope/definition of what counts as a "file" or "document".
- The date of the count.

### 7.2 Historical discrepancies

A previous count of N versus a later count of M is **not** automatically an
error. The inventory must document:

- The scope of the count.
- The upgrade/policy change that explains the difference.

### 7.3 TODO entries

TODO entries must be explicitly classified:

- **Retained**: a known incomplete item allowed to remain.
- **Resolved**: a TODO that has been completed and marked resolved.
- **Removed**: a TODO that was removed.

---

## 8. Checklist

Before any repository-owned script is modified or shipped:

- [ ] Path resolves from script location, not hardcoded absolute path.
- [ ] Environment variables are probed and their states recorded (absent/empty/invalid/valid).
- [ ] Backend detection returns one of `scipy-cpu` or `cupy`, and reports the device.
- [ ] Output artifacts have a producing script, run_id, source revision, and environment fingerprint.
- [ ] Failure classes are distinct (driver, runtime, toolkit, header, library).
- [ ] Every markdown inventory count documents its HEAD, scope, and date.

---

## 9. References

- `quantumlab/solvers/backends.py` — backend detection module
- `cpd_phase35_1_audit_report_2026-11-28.md` — audit findings (baseline, do not edit)
- `cpd_remediation_plan.md` — remediation plan (read-only reference)
