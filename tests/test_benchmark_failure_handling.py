"""Failure-handling and evidence-integrity tests for benchmarks/perf_comparison.py.

Covers the remediation of audit defect C1: unavailable GPU measurements must be JSON
null (never 0 or any other sentinel), the reason must be recorded separately and probed
rather than assumed, a failed row must still be written, and the run must carry an
environment metadata block.

`benchmarks/` is not an importable package, so the generator is loaded from its path.
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from quantumlab.solvers.backends import cupy_available
GENERATOR = REPO / "benchmarks" / "perf_comparison.py"


def _load():
    spec = importlib.util.spec_from_file_location("perf_comparison", GENERATOR)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _unavailable():
    return {"state": "unavailable",
            "reason": "cupy_not_installed:ImportError",
            "device": None, "cuda": None, "cupy": None}


# ---------------------------------------------------------------------------
# 1. Missing measurements are null, never a sentinel
# ---------------------------------------------------------------------------

def test_missing_gpu_measurements_are_null(monkeypatch):
    mod = _load()
    monkeypatch.setattr(mod, "probe_gpu_status", _unavailable)

    rec = mod.benchmark(32, steps=2, num_runs=1, warmup_steps=1)

    assert rec["gpu_time_mean"] is None
    assert rec["gpu_time_std"] is None
    assert rec["speedup"] is None
    assert rec["relative_error"] is None
    # no zero / negative sentinel anywhere in the measurement fields
    for key in ("gpu_time_mean", "gpu_time_std", "speedup", "relative_error"):
        assert rec[key] is None, f"{key} must be null, got {rec[key]!r}"
    assert rec["run_status"] == "UNAVAILABLE"
    assert rec["backend"] == "unavailable"


def test_zero_substitution_is_gone():
    """The generator must not contain the old `else 0.0` sentinel."""
    src = GENERATOR.read_text(encoding="utf-8")
    assert "speedup = 0.0" not in src
    assert "rel_diff = 0.0" not in src
    assert "else 0.0" not in src


# ---------------------------------------------------------------------------
# 2. The reason is probed, not assumed
# ---------------------------------------------------------------------------

def test_probe_gpu_status_reports_a_real_state():
    mod = _load()
    status = mod.probe_gpu_status()
    assert status["state"] in {"ok", "unavailable", "error"}
    assert isinstance(status["reason"], str) and status["reason"]
    # on a healthy host the reason must be 'ok'; otherwise it must name a cause
    if status["state"] == "ok":
        assert status["reason"] == "ok"
    else:
        assert status["reason"] != "ok"


def test_reason_is_recorded_in_the_row(monkeypatch):
    mod = _load()
    monkeypatch.setattr(mod, "probe_gpu_status", _unavailable)
    rec = mod.benchmark(32, steps=2, num_runs=1, warmup_steps=1)
    assert rec["gpu_status"] == "cupy_not_installed:ImportError"


# ---------------------------------------------------------------------------
# 3. Partial execution preserves successful rows and records the failure
# ---------------------------------------------------------------------------

@pytest.mark.skipif(not cupy_available(), reason='CuPy with a CUDA device is not available')
def test_partial_run_preserves_earlier_rows_and_records_failure(monkeypatch, tmp_path):
    mod = _load()
    out = tmp_path / "rows.json"
    real_benchmark = mod.benchmark

    def flaky(N, **kwargs):
        if N == 64:
            raise RuntimeError("simulated device failure")
        return real_benchmark(N, **kwargs)

    monkeypatch.setattr(mod, "benchmark", flaky)
    monkeypatch.setattr(sys, "argv", [
        "perf_comparison.py", "--output", str(out),
        "--sizes", "32", "64", "--steps", "2", "--num-runs", "1", "--warmup-steps", "1",
    ])
    mod.main()

    rows = json.loads(out.read_text(encoding="utf-8"))
    assert [r["N"] for r in rows] == [32, 64]

    first, second = rows
    assert first["run_status"] == "PASSED"
    assert first["cpu_time_mean"] is not None

    assert second["run_status"] == "FAILED"
    for key in ("cpu_time_mean", "cpu_time_std", "gpu_time_mean",
                "gpu_time_std", "speedup", "relative_error"):
        assert second[key] is None, f"{key} must be null, got {second[key]!r}"
    assert "RuntimeError" in second["gpu_status"]


# ---------------------------------------------------------------------------
# 4. Environment provenance
# ---------------------------------------------------------------------------

def test_environment_metadata_is_complete():
    mod = _load()
    meta = mod.collect_environment(argv=["x"], sizes=[32], steps=2, num_runs=1, warmup_steps=1)
    required = ("timestamp_utc", "os", "machine", "python", "numpy", "scipy",
                "cupy", "cuda_driver", "gpu", "git_sha", "git_branch", "git_dirty")
    for key in required:
        assert key in meta, f"missing metadata key: {key}"
    assert isinstance(meta["timestamp_utc"], str) and meta["timestamp_utc"]
    assert isinstance(meta["python"], str) and meta["python"]
    assert isinstance(meta["numpy"], str) and meta["numpy"]
    assert isinstance(meta["scipy"], str) and meta["scipy"]


@pytest.mark.skipif(not cupy_available(), reason='CuPy with a CUDA device is not available')
def test_run_writes_metadata_sidecar(monkeypatch, tmp_path):
    mod = _load()
    out = tmp_path / "rows.json"
    monkeypatch.setattr(sys, "argv", [
        "perf_comparison.py", "--output", str(out),
        "--sizes", "32", "--steps", "2", "--num-runs", "1", "--warmup-steps", "1",
    ])
    mod.main()

    meta_path = tmp_path / "rows.meta.json"
    assert meta_path.exists(), "metadata sidecar was not written"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    assert meta["rows"] == 1
    assert meta["run_status_counts"] == {"PASSED": 1}
    assert meta["output"].endswith("rows.json")


# ---------------------------------------------------------------------------
# 5. Historical artifact must not be rewritten by the remediation
# ---------------------------------------------------------------------------

def test_historical_results_file_untouched():
    """The committed benchmarks/results.json must remain byte-identical to HEAD~ baseline.

    The remediation writes new artifacts elsewhere; it must never rewrite history.
    """
    import subprocess
    historical = REPO / "benchmarks" / "results.json"
    assert historical.exists()
    # The file is tracked and must show no modification relative to the baseline commit.
    diff = subprocess.run(["git", "status", "--porcelain", "--", "benchmarks/results.json"],
                          cwd=str(REPO), capture_output=True, text=True)
    assert diff.stdout.strip() == "", "benchmarks/results.json was modified"


# ---------------------------------------------------------------------------
# 6. Measured-value integrity: precision, sign, and zero-vs-missing
# ---------------------------------------------------------------------------

def test_relative_error_is_finite_and_nonnegative(monkeypatch):
    """A measured relative error must be a real, finite, nonnegative number."""
    mod = _load()
    rec = mod.benchmark(32, steps=2, num_runs=1, warmup_steps=1)
    err = rec["relative_error"]
    if err is not None:
        assert np.isfinite(err), f"relative_error must be finite, got {err!r}"
        assert err >= 0.0, f"relative_error must be nonnegative, got {err!r}"


def test_measured_zero_is_distinguishable_from_missing(monkeypatch):
    """A genuine 0.0 (bit-identical states) must survive as 0.0, not become null.

    The stand-in solver delegates to the real CPU solver, so the two states really
    are identical; this exercises the benchmark's evidence plumbing, not the physics.
    """
    mod = _load()

    class MirrorCpuSolver:
        backend = "cupy"

        def __init__(self, grid, potential, dt=0.02, **kwargs):
            self._cpu = mod.SplitStep3DSolver(grid, potential, dt=dt)
            self.grid = grid

        def step(self, wf):
            return self._cpu.step(wf)

        def step_sequence(self, wf, steps):
            out = wf
            for _ in range(steps):
                out = self._cpu.step(out)
            return out

    monkeypatch.setattr(mod, "SplitStep3DGPU", MirrorCpuSolver)
    monkeypatch.setattr(mod, "probe_gpu_status",
                        lambda: {"state": "ok", "reason": "ok", "device": "mirror",
                                 "cuda": None, "cupy": None})

    rec = mod.benchmark(32, steps=2, num_runs=1, warmup_steps=1)
    assert rec["relative_error"] == 0.0, "a genuinely zero error must be recorded as 0.0"
    assert rec["relative_error"] is not None, "zero must not be coerced to missing"


def test_missing_and_zero_are_different_states(monkeypatch):
    mod = _load()
    monkeypatch.setattr(mod, "probe_gpu_status", _unavailable)
    missing = mod.benchmark(32, steps=2, num_runs=1, warmup_steps=1)
    assert missing["relative_error"] is None
    assert missing["run_status"] == "UNAVAILABLE"


def test_cpu_fallback_is_not_reported_as_a_gpu_measurement(monkeypatch):
    """If the solver silently falls back to CPU, no GPU measurement exists.

    Reporting a cpu-vs-cpu speedup or parity would be a fabricated GPU result, so
    every GPU field must be null and the reason recorded.
    """
    mod = _load()
    real_gpu = mod.SplitStep3DGPU

    def forcing_fallback(grid, potential, dt=0.02, **kwargs):
        # device_id=999 makes SplitStep3DGPU fall back to its scipy-cpu path
        return real_gpu(grid, potential, dt=dt, device_id=999)

    monkeypatch.setattr(mod, "SplitStep3DGPU", forcing_fallback)
    monkeypatch.setattr(mod, "probe_gpu_status",
                        lambda: {"state": "ok", "reason": "ok", "device": "probe-ok",
                                 "cuda": None, "cupy": None})

    rec = mod.benchmark(32, steps=2, num_runs=1, warmup_steps=1)
    assert rec["backend"] == "scipy-cpu"
    assert rec["gpu_time_mean"] is None
    assert rec["gpu_time_std"] is None
    assert rec["speedup"] is None
    assert rec["relative_error"] is None
    assert rec["run_status"] == "UNAVAILABLE"
    assert "fell_back" in rec["gpu_status"]


@pytest.mark.skipif(not cupy_available(), reason='CuPy with a CUDA device is not available')
def test_pre_warm_covers_the_timed_entry_point(monkeypatch):
    """The timed path is `step_sequence`, so warm-up must cover that entry point too.

    Before this guard existed, warm-up only called `step()`, so the first timed
    `step_sequence` paid allocator/FFT-plan setup and produced a large spurious
    first-run outlier (observed: N=128 GPU mean 4.20 s with std 2.48 s, versus
    0.596 s / 0.0003 s after the warm-up was extended).
    """
    mod = _load()
    calls = {"step": 0, "step_sequence": 0}
    real_gpu = mod.SplitStep3DGPU

    class Counting(real_gpu):
        def step(self, wf):
            calls["step"] += 1
            return super().step(wf)

        def step_sequence(self, wf, steps):
            calls["step_sequence"] += 1
            return super().step_sequence(wf, steps)

    monkeypatch.setattr(mod, "SplitStep3DGPU", Counting)

    warmup, steps, runs = 2, 3, 1
    rec = mod.benchmark(32, steps=steps, num_runs=runs, warmup_steps=warmup)

    assert rec["run_status"] == "PASSED"
    assert calls["step"] == warmup, f"step() warm-up count {calls['step']} != {warmup}"
    assert calls["step_sequence"] == 1 + runs, (
        f"step_sequence call count {calls['step_sequence']} != 1 warm-up + {runs} timed"
    )


@pytest.mark.skipif(not cupy_available(), reason='CuPy with a CUDA device is not available')
def test_timed_region_is_not_polluted_by_warm_up(monkeypatch):
    """Warm-up must not be counted as a timed run.

    With num_runs=2 and steps=5 the reported gpu_time_mean must be the mean of
    exactly 2 measurements, not 3 (warm-up included).
    """
    mod = _load()
    seq_calls = {"n": 0}
    real_gpu = mod.SplitStep3DGPU

    class Counting(real_gpu):
        def step_sequence(self, wf, steps):
            seq_calls["n"] += 1
            return super().step_sequence(wf, steps)

    monkeypatch.setattr(mod, "SplitStep3DGPU", Counting)

    steps, runs, warmup = 5, 2, 3
    mod.benchmark(32, steps=steps, num_runs=runs, warmup_steps=warmup)
    # 1 warm-up call + `runs` timed calls
    assert seq_calls["n"] == 1 + runs, (
        f"step_sequence called {seq_calls['n']} times, expected {1 + runs}"
    )
