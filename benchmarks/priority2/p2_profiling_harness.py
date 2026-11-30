"""
Priority 2 — Controlled GPU Execution & Telemetry Profiling Harness
===================================================================

Read-only with respect to repository source and historical benchmarks.
Designed to run in the controlled isolated environment (.venv_p3_cu12_runtime)
AND in the preserved remediation comparison epoch (P2) into separate output
directories.

Separates:
  1. Pure GPU device-resident kernel execution (CuPy CUDA Event timing, zero H2D/D2H)
  2. Host-to-device (H2D) transfer time
  3. Device-to-host (D2H) transfer time
  4. End-to-end `SplitStep3DGPU.step_sequence` wall time
  5. Workload-correlated `nvidia-smi` telemetry (SM/mem clocks, pstate, power, temp, util)
  6. Clock-ramp hypothesis test: Cold/idle-gap burst vs clock-stabilized sustained burst
"""
import argparse
import csv
import datetime
import importlib.metadata
import io
import json
import os
import site
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

import numpy as np


def verify_gpu_environment(allow_cpu_fallback: bool = False) -> dict:
    """Strictly verify GPU runtime, NVRTC, cuFFT, and QuantumLab origin. Refuses silent CPU fallback."""
    if allow_cpu_fallback:
        raise ValueError("Priority 2 harness never permits CPU fallback as a GPU result.")

    import cupy as cp
    import cupyx.scipy.fft as cp_fft
    import quantumlab
    from quantumlab.solvers.backends import cupy_available, get_backend

    # Debug: log what cupy_available sees
    try:
        dev_count = cp.cuda.runtime.getDeviceCount()
        cupy_available_flag = cupy_available()
        print(f"[DEBUG] dev_count={dev_count}, cupy_available()={cupy_available_flag}", file=sys.stderr)
    except Exception as e:
        print(f"[DEBUG] cupy check failed: {type(e).__name__}: {e}", file=sys.stderr)
        raise

    if not cupy_available():
        raise RuntimeError(f"cupy_available() returned False. dev_count={cp.cuda.runtime.getDeviceCount()}, error: {cp.cuda.runtime.getDeviceProperties(0) if hasattr(cp.cuda.runtime, 'getDeviceProperties') else 'N/A'}")

    # Initialize memory pool to allow small allocations for probe
    cp.cuda.set_allocator(cp.cuda.MemoryPool().malloc)

    # Verify NVRTC and cuFFT explicitly before timing
    nvrtc_ver = list(cp.cuda.nvrtc.getVersion())
    probe_arr = cp.array([1.0 + 0j, 2.0 + 0j], dtype=cp.complex128)
    _ = cp_fft.fftn(probe_arr)
    _ = probe_arr * 2.0
    cp.cuda.Stream.null.synchronize()

    be = get_backend("cupy")
    ql_dist = importlib.metadata.distribution("quantumlab")
    direct_url = json.loads(ql_dist.read_text("direct_url.json"))

    cupy_dist = None
    for pkg in ("cupy-cuda12x", "cupy-cuda13x", "cupy"):
        try:
            cupy_dist = f"{pkg}=={importlib.metadata.version(pkg)}"
            break
        except importlib.metadata.PackageNotFoundError:
            pass

    props = cp.cuda.runtime.getDeviceProperties(0)
    return {
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "python_executable": sys.executable,
        "python_version": sys.version.split()[0],
        "sys_prefix": sys.prefix,
        "enable_user_site": site.ENABLE_USER_SITE,
        "quantumlab_file": str(Path(quantumlab.__file__).resolve()),
        "quantumlab_direct_url": direct_url,
        "cupy_distribution": cupy_dist,
        "cupy_version": cp.__version__,
        "cuda_driver_version": int(cp.cuda.runtime.driverGetVersion()),
        "cuda_runtime_version": int(cp.cuda.runtime.runtimeGetVersion()),
        "nvrtc_version": nvrtc_ver,
        "device_name": props["name"].decode(errors="replace"),
        "compute_capability": f"{props['major']}.{props['minor']}",
        "backend_name": be.name,
    }


def query_nvidia_smi_once() -> dict:
    """Capture a single GPU telemetry snapshot via nvidia-smi."""
    fields = [
        "timestamp",
        "pstate",
        "clocks.current.sm",
        "clocks.current.memory",
        "clocks.max.sm",
        "clocks.max.memory",
        "power.draw",
        "temperature.gpu",
        "utilization.gpu",
        "utilization.memory",
    ]
    cmd = [
        "nvidia-smi",
        f"--query-gpu={','.join(fields)}",
        "--format=csv,noheader,nounits",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
    if res.returncode != 0 or not res.stdout.strip():
        return {"error": res.stderr.strip() or f"rc={res.returncode}"}
    row = next(csv.reader(io.StringIO(res.stdout.strip().splitlines()[0])))
    parsed = {}
    for k, v in zip(fields, row):
        val = v.strip()
        if k in ("timestamp", "pstate"):
            parsed[k] = val
        else:
            try:
                parsed[k] = float(val)
            except ValueError:
                parsed[k] = val
    parsed["host_perf_counter"] = time.perf_counter()
    return parsed


class TelemetrySampler:
    """Background workload-correlated nvidia-smi telemetry collector."""

    def __init__(self, interval_s: float = 0.2):
        self.interval_s = interval_s
        self.samples = []
        self._stop = threading.Event()
        self._thread = None

    def _run(self):
        while not self._stop.is_set():
            snap = query_nvidia_smi_once()
            self.samples.append(snap)
            self._stop.wait(self.interval_s)

    def start(self):
        self.samples = [query_nvidia_smi_once()]
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=5)
        self.samples.append(query_nvidia_smi_once())
        return list(self.samples)


def profile_problem_size(N: int, steps: int, samples: int, idle_gap_s: float, stabilize_s: float) -> dict:
    """Profile separated H2D / pure GPU kernel / D2H / E2E under cold-burst vs clock-stabilized regimes."""
    import cupy as cp
    from quantumlab.core.grid import Grid3D
    from quantumlab.core.wavefunction import WaveFunction3D
    from quantumlab.potentials.barriers import Gaussian3DBarrier
    from quantumlab.solvers.split_step_3d import SplitStep3DSolver
    from quantumlab.solvers.split_step_3d_gpu import SplitStep3DGPU

    L = 60.0
    grid = Grid3D(N, -L / 2, L / 2, N, -L / 2, L / 2, N, -L / 2, L / 2)
    wf0 = WaveFunction3D.gaussian(
        grid, x0=-15.0, y0=0.0, z0=0.0, k0_x=3.0, k0_y=0.0, k0_z=0.0, sigma_x=3.0, sigma_y=3.0, sigma_z=3.0
    )
    potential = Gaussian3DBarrier(V0=5.0, width=4.0)

    solver_gpu = SplitStep3DGPU(grid, potential, dt=0.02)
    if solver_gpu.backend != "cupy":
        raise RuntimeError(f"SplitStep3DGPU fell back to {solver_gpu.backend}")

    # Warm up allocator, JIT kernels, and cuFFT plans (not timed)
    _ = solver_gpu.step(wf0)
    _ = solver_gpu.step_sequence(wf0, steps=3)
    cp.cuda.Stream.null.synchronize()

    # Reference CPU parity check (once per N)
    solver_cpu = SplitStep3DSolver(grid, potential, dt=0.02)
    wf_cpu = wf0
    for _ in range(steps):
        wf_cpu = solver_cpu.step(wf_cpu)
    wf_gpu_ref = solver_gpu.step_sequence(wf0, steps=steps)
    rel_error = float(np.linalg.norm(wf_cpu.psi - wf_gpu_ref.psi) / (np.linalg.norm(wf_cpu.psi) + 1e-30))

    def measure_single_separated(psi_host_in: np.ndarray) -> dict:
        ev_start = cp.cuda.Event()
        ev_end = cp.cuda.Event()

        # 1. H2D
        cp.cuda.Stream.null.synchronize()
        t0 = time.perf_counter()
        psi_gpu = cp.asarray(psi_host_in, dtype=cp.complex128)
        cp.cuda.Stream.null.synchronize()
        t_h2d = time.perf_counter() - t0

        # 2. Pure GPU kernel execution (device-resident, CUDA Events + wall)
        ev_start.record()
        t0 = time.perf_counter()
        cur = psi_gpu
        for _ in range(steps):
            cur = solver_gpu._step_gpu_internal(cur)
        ev_end.record()
        ev_end.synchronize()
        t_kernel_wall = time.perf_counter() - t0
        t_kernel_cuda_s = cp.cuda.get_elapsed_time(ev_start, ev_end) / 1000.0

        # 3. D2H
        t0 = time.perf_counter()
        psi_out = cp.asnumpy(cur)
        cp.cuda.Stream.null.synchronize()
        t_d2h = time.perf_counter() - t0

        # 4. E2E step_sequence
        t0 = time.perf_counter()
        _ = solver_gpu.step_sequence(wf0, steps=steps)
        cp.cuda.Stream.null.synchronize()
        t_e2e = time.perf_counter() - t0

        del psi_out, psi_gpu, cur
        return {
            "h2d_s": t_h2d,
            "kernel_cuda_event_s": t_kernel_cuda_s,
            "kernel_wall_s": t_kernel_wall,
            "d2h_s": t_d2h,
            "e2e_step_sequence_s": t_e2e,
        }

    # Condition A: Idle-gap burst (reproducing short-burst clock transitions)
    sampler_a = TelemetrySampler(interval_s=0.2)
    sampler_a.start()
    cond_a = []
    for _ in range(samples):
        time.sleep(idle_gap_s)
        pre_snap = query_nvidia_smi_once()
        m = measure_single_separated(wf0.psi)
        post_snap = query_nvidia_smi_once()
        m["sm_clock_pre_mhz"] = pre_snap.get("clocks.current.sm")
        m["sm_clock_post_mhz"] = post_snap.get("clocks.current.sm")
        m["pstate_pre"] = pre_snap.get("pstate")
        m["pstate_post"] = post_snap.get("pstate")
        cond_a.append(m)
    tel_a = sampler_a.stop()

    # Condition B: Clock-stabilized sustained burst
    sampler_b = TelemetrySampler(interval_s=0.2)
    sampler_b.start()
    psi_stab = cp.asarray(wf0.psi, dtype=cp.complex128)
    t_stab0 = time.perf_counter()
    while (time.perf_counter() - t_stab0) < stabilize_s:
        psi_stab = solver_gpu._step_gpu_internal(psi_stab)
    cp.cuda.Stream.null.synchronize()
    del psi_stab

    cond_b = []
    for _ in range(samples):
        pre_snap = query_nvidia_smi_once()
        m = measure_single_separated(wf0.psi)
        post_snap = query_nvidia_smi_once()
        m["sm_clock_pre_mhz"] = pre_snap.get("clocks.current.sm")
        m["sm_clock_post_mhz"] = post_snap.get("clocks.current.sm")
        m["pstate_pre"] = pre_snap.get("pstate")
        m["pstate_post"] = post_snap.get("pstate")
        cond_b.append(m)
    tel_b = sampler_b.stop()

    def summarize(rows):
        out = {}
        for key in ("h2d_s", "kernel_cuda_event_s", "kernel_wall_s", "d2h_s", "e2e_step_sequence_s"):
            vals = [r[key] for r in rows]
            mean = statistics.mean(vals)
            stdev = statistics.stdev(vals) if len(vals) > 1 else 0.0
            cv = (stdev / mean * 100.0) if mean > 0 else 0.0
            out[key] = {
                "mean_s": round(mean, 6),
                "stdev_s": round(stdev, 6),
                "cv_pct": round(cv, 2),
                "median_s": round(statistics.median(vals), 6),
                "min_s": round(min(vals), 6),
                "max_s": round(max(vals), 6),
            }
        return out

    return {
        "N": N,
        "steps": steps,
        "samples": samples,
        "array_bytes": int(wf0.psi.nbytes),
        "cpu_gpu_rel_error": rel_error,
        "condition_a_idle_gap": {
            "idle_gap_s": idle_gap_s,
            "summary": summarize(cond_a),
            "raw_samples": cond_a,
            "telemetry_series": tel_a,
        },
        "condition_b_stabilized": {
            "stabilize_s": stabilize_s,
            "summary": summarize(cond_b),
            "raw_samples": cond_b,
            "telemetry_series": tel_b,
        },
    }


def main():
    parser = argparse.ArgumentParser(description="Priority 2 GPU execution and telemetry profiling harness.")
    parser.add_argument("--epoch-label", required=True, help="Label for environment epoch (e.g., p3_cu12_controlled or p2_remediated)")
    parser.add_argument("--output-dir", required=True, help="Output directory for JSON/JSONL profiling artifacts")
    parser.add_argument("--sizes", type=int, nargs="+", default=[32, 64, 96])
    parser.add_argument("--steps", type=int, default=10)
    parser.add_argument("--samples", type=int, default=10)
    parser.add_argument("--idle-gap-s", type=float, default=2.0)
    parser.add_argument("--stabilize-s", type=float, default=1.5)
    parser.add_argument("--verify-only", action="store_true", help="Run GPU/provenance verification only without profiling loop")
    args = parser.parse_args()

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    env_meta = verify_gpu_environment()
    env_meta["epoch_label"] = args.epoch_label

    if args.verify_only:
        (out_dir / f"{args.epoch_label}_verify.json").write_text(json.dumps(env_meta, indent=2), encoding="utf-8")
        print("Verification PASS:", json.dumps(env_meta, indent=2))
        return

    profiles = []
    for N in args.sizes:
        profiles.append(profile_problem_size(N, args.steps, args.samples, args.idle_gap_s, args.stabilize_s))

    result = {"environment": env_meta, "profiles": profiles}
    out_file = out_dir / f"{args.epoch_label}_p2_profile.json"
    out_file.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"Wrote Priority 2 profile to {out_file}")


if __name__ == "__main__":
    main()
