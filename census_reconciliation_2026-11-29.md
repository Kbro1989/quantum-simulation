# Research: Windows + WSL + Python/CUDA workflow for the QuantumLab audit
# Saved: 2026-11-29

## 1. Census arithmetic error (CONFIRMED on disk)

The user's pasted content claimed:
- .venv_p3_audit: 12,248 files
- .venv_p3_cu12_runtime: 14,289 files
- Other files: 5,334
- Sum claimed: 31,871

**Actual state (verified 2026-11-29):**

| Category | Count | Source |
|---|---|---|
| Tracked (git) | 173 | `git ls-files \| wc -l` |
| Untracked (non-ignored) | 21,871 | `git ls-files --others --exclude-standard \| wc -l` |
| Ignored (git-skipped) | 10,635 | `git ls-files --others --ignored --exclude-standard \| wc -l` |
| **Total non-tracked** | **32,506** | |

**Why the pasted arithmetic is wrong:**
- `.gitignore` has `.venv/` pattern. Git treats `.venv_p3_audit` and `.venv_p3_cu12_runtime` as ignored, not untracked.
- The two venv directories contain 26,537 files (12,248 + 14,289) per `os.walk`, but git only counts 10,635 as ignored (the remainder are `__pycache__/` or excluded).
- `p3_isolated_env` (4,924 files) is NOT ignored — doesn't match `.venv/` pattern — and rolls into the 21,871 untracked count.

**Correct demographic breakdown:**
| Group | Count | Git state |
|---|---|---|
| `.venv_p3_cu12_runtime/Lib/site-packages` | 14,289 | ignored (matches `.venv/` rule) |
| `.venv_p3_audit/Lib/site-packages` | 12,248 | ignored (matches `.venv/` rule) |
| `p3_isolated_env/Lib/site-packages` | 4,924 | **untracked** (does NOT match `.venv/` rule) |
| Other untracked sources | 16,947 | untracked |
| **Totals** | **32,506** | tracked=173, untracked+ignored=32,506 |

---

## 2. Environment architecture

| Environment | Python base | Packages | Role |
|---|---|---|---|
| `.venv_p3_audit` | `C:\Users\krist\AppData\Local\Programs\Python\Python311\python.exe` | numpy 2.4.6, scipy, matplotlib, pillow, networkx, cupy 14.2.0, cuda_pathfinder 1.9.1, pytorch (no), coverage, pytest | **CPU audit, read-only probes** |
| `.venv_p3_cu12_runtime` | same Python base | plus `imageio`, `lazy_loader`, `cupy-cuda12x-14.2.0` | **Windows GPU execution (CUDA 12.x runtime)** |
| `p3_isolated_env` | same Python base | similar | **Broken** — `ModuleNotFoundError: encodings`, `include-system-site-packages=false` |

The pyvenv.cfg for `.venv_p3_audit` and `.venv_p3_cu12_runtime` both point to `C:\Users\krist\AppData\Local\Programs\Python\Python311\python.exe` (the WindowsApps Python 3.11.9). The `p3_isolated_env` pyvenv.cfg points to `C:\Users\krist\AppData\Local\Programs\Python\Python311\python.exe` with `include-system-site-packages=false`.

---

## 3. CUDA / CuPy diagnostics (from pasted content)

| Diagnostic | What it tells you | Does NOT prove |
|---|---|---|
| `nvidia-smi` | Driver sees a GPU; driver/runtime metadata | Your Python process used it |
| `nvcc --version` | CUDA compiler/toolkit availability | CuPy can execute |
| `cupy.__version__` | CuPy package importable | CUDA device usable |
| `cp.cuda.runtime.getDeviceCount()` | Runtime can enumerate devices | Solver used GPU kernels |
| Actual FFT + `cp.cuda.Stream.null.synchronize()` | A GPU computation executed | CPU/GPU numerical parity |

**Verified on disk:**
- `nvidia-smi` → NVIDIA RTX A1000 6GB Laptop GPU (6144 MiB), driver 597.06
- `cupy.__version__` = 14.2.0 in both venvs
- `cupy-cuda12x-14.2.0` installed (matches CUDA 12.9 runtime components)
- `nvcc` not installed: `Nvcc: EXC: [WinError 2] The system cannot find the file specified`
- Driver version 597.06; CUDA 13.2 reported by `nvidia-smi` (driver-driven, not nvcc)

---

## 4. WSL guidance (from pasted content)

- NVIDIA driver on Windows; WSL exposes it via Windows driver (no separate Linux display driver)
- WSL filesystem vs Windows filesystem: keep workloads on NTFS for Windows tools, separate clone for WSL
- Do NOT install Linux NVIDIA display driver in WSL (breaks Windows driver integration)
- `uv` is a FUTURE candidate for a clean-room environment — do NOT migrate existing venvs
- One OS, one interpreter, one venv, one dependency manifest, one execution record per target

---

## 5. DEF-001 / DEF-002 numerical qualification

**DEF-001 (1D Strang splitting):**
- Verify U_V exponent is half-step (`dt/2`), not full step
- Midpoint time must be computed from pre-step `t`
- Both potential half-steps must use the same midpoint operator
- Clock must advance exactly `dt` per step
- Time-dependent potentials: norm conservation and convergence are the acceptance criteria, NOT energy conservation

**DEF-002 (3D GPU time-dependent propagation):**
- B1: `step()` advances time by `dt/2`, not `dt` (CPU and GPU paths)
- B2: `_step_gpu_internal()` does not advance time or recompute operators
- B3: `step_sequence()` GPU path never calls `step()` — time frozen at t=0
- Fix: one ownership model for time advancement — the public stepping method owns it, or a well-defined internal step — not both

**Expected potential sample times (N steps):**
```
t0 + dt/2, t0 + 3dt/2, ..., t0 + (N - 1/2)dt
```
**Final simulation time:** `t0 + N * dt`

---

## 6. Qualification stages (from pasted content)

| Stage | Question | Evidence |
|---|---|---|
| 0. Source identity | Which code was tested? | Commit SHA, dirty state, source hash |
| 1. Environment identity | Which interpreter/packages? | Executable, package inventory, runtime versions |
| 2. Device qualification | Was GPU available? | Driver, device count, allocation, kernel execution |
| 3. Backend qualification | Did the solver use CuPy? | Array types, backend identity, no fallback |
| 4. Algorithm qualification | Did solver advance time correctly? | t0, t0+dt/2, t0+3dt/2, t0+N*dt |
| 5. Numerical qualification | Did results meet acceptance criteria? | Norm conservation, CPU/GPU parity, convergence |
| 6. Performance qualification | How fast? | Warmed/synchronized timings, memory/transfer profile |

---

## 7. Recommended tools (phase-gated)

| Tool | Use | When to add |
|---|---|---|
| `pytest` / `pytest-cov` | Test discovery, coverage | Now (in audit workflow) |
| `ruff` | Linting, import checks | When syntax-level quality gates are needed |
| `pyright` | Type analysis | When backend types need explicit contracts |
| `cupyx.profiler` | GPU-aware timing | When numerical correctness is established |
| `NVIDIA Nsight Systems` | CPU/GPU timeline | After correctness is established |
| `uv` | New environment for reproducibility | Future clean-room environment, NOT after existing venvs |

---

## 8. Recommended command set (future authorized runs)

**Windows PowerShell:**
```
git rev-parse HEAD
git status --short
.\.venv_p3_cu12_runtime\Scripts\python.exe -m pytest tests -q
.\.venv_p3_cu12_runtime\Scripts\python.exe -c "import cupy; print(cp.__version__, cp.cuda.runtime.getDeviceCount())"
nvidia-smi
```

**WSL (once a clone is set up):**
```
git rev-parse HEAD
git status --short
python -c 'import sys; print(sys.executable); print(sys.version)'
nvidia-smi
```

---
