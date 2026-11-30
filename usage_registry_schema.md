# Usage Registry Schema — `usage_registry_recovered.json`

Recovered usage registry for the **quantum-simulation** repository, built for agent
consumption. First deliverable of the agentic usage-recovery program (review
`pasted_content_2026-11-28_06-03-57-716_130cf0.txt`).

## 6-tier usage-status taxonomy

| Status | Meaning |
|---|---|
| `discovered` | Artifact exists; not yet traced. |
| `source_verified` | Imports/call graph recovered by AST/source extraction. |
| `dependency_resolved` | Dependency graph confirmed against installed packages. |
| `invocation_identified` | Concrete call relationships (example -> solver) recovered. |
| `execution_tested` | Ran end-to-end and produced output. |
| `execution_authenticated` | Signed/verified execution record, e.g. provenance + hash. |

All registry entries above start at `invocation_identified`; the GPU solver and the
temporal evidence pipeline are `execution_tested`.

## Top-level sections

| Section | Purpose |
|---|---|
| `capability_graph.solvers` | Solver entry points: dimension, file, dependencies, backend, uses. |
| `capability_graph.backends` | NumPy/SciPy (CPU) and CuPy (CUDA GPU) array backends. |
| `capability_graph.visualization` | Rendering surface: plots_*d.py, volume_3d. |
| `invocation_graph.entry_points` | Examples (01-13), benchmarks, scripts -> solver/entry. |
| `invocation_graph.edges` | Concrete invocation relationships (source-verified). |
| `environment_compatibility.matrix` | Per-environment capability table (audit vs cu12_runtime). |
| `scientific_outputs_and_consumers` | Producers -> outputs -> consumers. |
| `provenance` | Reproduction commands and frozen artifact list. |

## Environment matrices (guardrails)

- `.venv_p3_audit`: numpy 2.4.6, scipy 1.17.1, cupy 14.2.0 with **CUDA headers missing**.
  `SplitStep3DGPU` **fails** here (no CUDA headers); CPU paths fine.
- `.venv_p3_cu12_runtime`: cupy 14.2.0 / CUDA 13.2, 1 device. `SplitStep3DGPU` is
  `execution_tested` (backend=cupy, diff_norm 0.352).

**Guardrail:** do not run `SplitStep3DGPU` with `backend='cupy'` under `.venv_p3_audit`;
use `.venv_p3_cu12_runtime` for GPU. Nothing about the main repo is changed without
audit-repo tests passing first.
