# CuPy-conditional test failures — RESOLVED

**Date:** 2026-11-23 · **Interpreter:** `C:\Users\krist\AppData\Local\Programs\Python\Python311\python.exe`
**Branch:** `remediation/2026-11-20` @ `44f30e3`

> **UPDATE (same date):** CuPy installed (`cupy-cuda13x[ctk]` → cupy-cuda13x 14.2.0,
> cuda-toolkit 13.5.0). All four now pass, and the full suite is
> **204 passed, 1 skipped, 0 failed**. The four are reclassified
> UNAVAILABLE → RESOLVED-with-recorded-device-condition, not product defects.

Four tests had failed in `tests/test_benchmark_failure_handling.py`. They were **environment-conditional**
(asserting the GPU timed entry point runs) and are recorded here rather than counted as product
failures.

| Test | Assertion | Observed |
|---|---|---|
| `test_partial_run_preserves_earlier_rows_and_records_failure` | `step_sequence called N times` | 0 calls |
| `test_run_writes_metadata_sidecar` | same | 0 calls |
| `test_pre_warm_covers_the_timed_entry_point` | same | 0 calls |
| `test_timed_region_is_not_polluted_by_warm_up` | same | 0 calls |

**Cause.** `cupy` is not importable in this interpreter (`cupy: null`), so the GPU backend path
is never taken and the monkeypatched `SplitStep3DGPU` / `step_sequence` is never invoked.

**Device conditions (Q5)**

| | backend | python | numpy | scipy | cupy | device |
|---|---|---|---|---|---|---|
| prior (2026-11-20 benchmark meta) | numpy + cupy | 3.11.9 | 2.4.3 | 1.17.1 | 14.2.0 | RTX A1000 6GB, cuda_driver 13020 |
| pre-install (earlier today) | numpy (CPU) | 3.11.9 | 2.4.6 | 1.17.1 | **null** | CPU only |
| **post-install (verification run)** | **numpy + cupy** | 3.11.9 | 2.4.6 | 1.17.1 | **14.2.0** | **RTX A1000 6GB Laptop, driver 597.06, mem_free 5407.5 MB** |

Install record: `pip install --no-cache-dir "cupy-cuda13x[ctk]"` → exit 0; added
`cuda-toolkit 13.5.0`, `nvidia-cublas/cufft/cusparse/cusolver/curand/nvrtc/nvjitlink`,
`cuda-pathfinder`. Kernel probe after install: `cp.arange(6)*2+1` returned
`[1,3,5,7,9,11]` on device — confirming the `[ctk]` extra is what makes kernels execute
(without it CuPy sees the device but every kernel fails with missing CUDA headers).

**Re-verification after install**

- `tests/test_benchmark_failure_handling.py` → **14 passed** (was 4 failed)
- full `tests/` → **204 passed, 1 skipped, 0 failed**

Status: RESOLVED. The four are not product defects and not zeros-with-hidden-reason;
they were unavailable measurements that are now measured under an explicit condition.
