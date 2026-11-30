# MULTI_ENVIRONMENT_EXECUTION_CONTRACT.md
# QuantumLab — multi-environment qualification contract
**Created:** 2026-11-29
**Purpose:** Define Windows CPU, Windows CUDA, WSL CUDA, and external agent environments, their permitted dependencies, execution commands, hardware requirements, and evidence requirements.

---

## 1. Contract Scope

| Environment | Purpose | Hardware | Executable | Packages | Status |
|---|---|---|---|---|---|
| E0 — Windows CPU audit | Control environment, CPU numerical references | RTX A1000 (non-GPU compute) | `.venv_p3_audit\Scripts\python.exe` | numpy, scipy, pytest, sympy, pillow | **AWAITING QUALIFICATION** |
| E1 — Windows CUDA runtime | GPU execution, CuPy kernels | RTX A1000 + driver 597.06 | `.venv_p3_cu12_runtime\Scripts\python.exe` | numpy, scipy, cupy-cuda12x, pycuda, pytest | **AWAITING QUALIFICATION** |
| E2 — WSL2 CUDA | Independent Linux portability | RTX A1000 via WSL GPU interface | `wsl://Ubuntu/python` | Linux Python, Linux CUDA packages | **NOT CONFIGURED** |
| E3 — External agent | Research automation | Generic cloud/tooling | `hermes.exe` / `python -m` | Hermes agent tooling only | **EXTERNAL** |

---

## 2. Environment Identity Manifest

| Field | Windows CPU (E0) | Windows CUDA (E1) | WSL (E2) |
|---|---|---|---|
| Python executable | `.venv_p3_audit\Scripts\python.exe` | `.venv_p3_cu12_runtime\Scripts\python.exe` | `/usr/bin/python3` |
| Python version | 3.11.9 | 3.11.9 | 3.11+ |
| NumPy | present | present | present |
| SciPy | present | present | present |
| pytest | 9.2.0+ | 9.2.0+ | TBD |
| CuPy | no | 14.2.0 | no |
| SymPy | TBD | TBD | TBD |
| matplotlib | TBD | TBD | TBD |

---

## 3. Execution Contract — Commands

| Command | E0 (CPU) | E1 (CUDA) | E2 (WSL) |
|---|---|---|---|
| Test suite | `.venv_p3_audit\Scripts\python.exe -m pytest tests -q` | `.venv_p3_cu12_runtime\Scripts\python.exe -m pytest tests -q` | `wsl python -m pytest tests -q` |
| Environment probe | `.venv_p3_audit\Scripts\python.exe -c "import sys; print(sys.executable)"` | `.venv_p3_cu12_runtime\Scripts\python.exe -c "import sys; print(sys.executable); import cupy"` | `wsl python -c "import sys; print(sys.executable)"` |
| GPU smoke test | N/A | `.venv_p3_cu12_runtime\Scripts\python.exe -c "import cupy as cp; x=cp.arange(1_000_000); y=cp.sin(x); print(cp.sum(y)); cp.cuda.Stream.null.synchronize()"` | `wsl python -c "..."` |
| Test with coverage | `.venv_p3_audit\Scripts\python.exe -m pytest tests --cov=quantumlab` | `.venv_p3_cu12_runtime\Scripts\python.exe -m pytest tests --cov=quantumlab` | `wsl python -m pytest tests --cov=quantumlab` |

---

## 4. Hardware and Evidence Requirements

| Requirement | E0 (CPU) | E1 (CUDA) | E2 (WSL) |
|---|---|---|---|
| GPU | MX130/integrated (not used) | NVIDIA RTX A1000 6GB | RTX A1000 via WSL |
| VRAM | N/A | 6144 MiB | Shared (via Windows) |
| Driver | 597.06 | 597.06 | Same as Windows |
| CUDA runtime | N/A | 12 (via cupy-cuda12x) | Linux CUDA |
| `nvcc` | N/A | unavailable | optional |
| RAM | 16 GB+ | 16 GB+ | shared |
| Storage | 50 GB+ | 50 GB+ | shared |

**Evidence capture commands:**
```
nvidia-smi -q
python -m pip freeze
python -m pip check
python -m pip inspect
python -c "import sys,platform; print(sys.version); print(platform.platform()); print(platform.machine())"
```

---

## 5. Qualification Stages

| Stage | Question | Evidence |
|---|---|---|
| 0 | Source identity | SHA-256 of source, working-tree dirty state |
| 1 | Environment identity | Python executable, package versions, CUDA runtime |
| 2 | Device qualification | Driver 597.06, device count, allocation test |
| 3 | Backend qualification | Array types, backend names, no silent fallback |
| 4 | Algorithm qualification | Time-dependent potential sampling, midpoint evaluation |
| 5 | Numerical qualification | Norm conservation, CPU/GPU parity, convergence |
| 6 | Performance qualification | Warmed/synchronized timing, memory/transfer profile |

---

## 6. Artifact Layout

```
evidence/
├── contracts/
│   ├── windows_cpu.json
│   ├── windows_cuda12.json
│   └── wsl_linux.json
├── environments/
│   ├── fingerprints/
│   ├── dependency_manifests/
│   └── import_origins/
├── execution/
│   ├── transcripts/
│   └── process_metadata/
├── numerical/
│   ├── def001/
│   ├── def002/
│   └── independent_references/
├── profiling/
│   ├── cpu/
│   ├── gpu/
│   └── crossover/
└── manifests/
    ├── environment_matrix.json
    └── artifact_hashes.json
```

---

## 7. Implementation Status

| Item | Status | Notes |
|---|---|---|
| `MULTI_ENVIRONMENT_EXECUTION_CONTRACT.md` | ✅ This file | Schema defined |
| Environment fingerprint (`environment_fingerprint.json`) | ✅ Exists | Host, GPU, driver, Python identity |
| Dependency provenance (`environment_dependency_inventory.json`) | ✅ Exists | Importability and package origins |
| GPU qualification (`g04_gpu_execution_verification.py`) | ✅ Exists | Backend identity and GPU probes |
| G0 Domain 19 (CUDA residency) | ✅ 11/11 reported | Separately verified |
| DEF-001 numerical acceptance | ⏳ Pending | Requires time-dependent potential probe |
| DEF-002 numerical acceptance | ⏳ Pending | Requires time-dependent GPU probe |
| WSL environment | ⏳ Not configured | Separate Linux clone needed |
| Upstream port assessment | ⏳ Pending | After numerical acceptance |

---

## 8. Cross-Cutting Rules

1. **Never confuse package importability with hardware capability.** Importing `cupy` proves nothing about execution.
2. **Never confuse successful tests with scientific qualification.** Tests require independent numerical references.
3. **Never allow a result in one environment to inherit verification status of another.**
4. **Never share compiled bytecode between Python 3.11 and Python 3.14.**
5. **Always record `sys.executable`, `sys.prefix`, `sys.base_prefix`, `platform.platform()`, `platform.machine()`** in every execution transcript.

---

*Document version: 1.0 — 2026-11-29*
*Owner: QuantumLab audit repository (`quantum-simulation-cpd-audit-2026-11-20`)*
