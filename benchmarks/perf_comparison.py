"""
Deterministic performance benchmark: CPU vs GPU scaling with warm-up, multi-run statistics, and correctness validation.
No randomness. Results are reproducible across runs.

Evidence rules enforced here:
  * A missing measurement is JSON null -- never 0, -1 or any other sentinel. A zero
    reads as a measured speed-up when nothing was measured.
  * The reason a measurement is absent is recorded separately in `gpu_status`, and is
    obtained by probing the environment, never inferred from the branch taken.
  * A row that fails is still written. Dropping it would make a partial run look like
    a clean one; filling it would fabricate a measurement.
  * Each run writes a sidecar metadata block (platform, Python/NumPy/SciPy/CuPy/CUDA,
    GPU, git SHA, timestamp) so the numbers are reproducible and interpretable.

Per-row `run_status` is one of: PASSED, UNAVAILABLE, FAILED.

Run from the project root:
    python benchmarks/perf_comparison.py                       # GPU + CPU, writes results.json
    python benchmarks/perf_comparison.py --output my.json      # write elsewhere
    python benchmarks/perf_comparison.py --sizes 32 64         # subset
"""
import argparse
import datetime
import json
import platform
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
import scipy

from quantumlab.core.grid import Grid3D
from quantumlab.core.wavefunction import WaveFunction3D
from quantumlab.potentials.barriers import Gaussian3DBarrier
from quantumlab.solvers.split_step_3d import SplitStep3DSolver
from quantumlab.solvers.split_step_3d_gpu import SplitStep3DGPU, CUPY_AVAILABLE


def probe_gpu_status():
    """
    Probe the GPU path and report what is actually there.

    This is a measurement of the environment, not an inference from a branch: it tries
    the import, then the device count, then reads the device properties. Returns a dict
    with `state` in {'ok', 'unavailable', 'error'}, a human-readable `reason`, and the
    device / CUDA / CuPy details when they could be read.
    """
    try:
        import cupy
    except ImportError as exc:
        return {"state": "unavailable",
                "reason": f"cupy_not_installed:{type(exc).__name__}",
                "device": None, "cuda": None, "cupy": None}

    try:
        count = int(cupy.cuda.runtime.getDeviceCount())
    except Exception as exc:  # noqa: BLE001
        return {"state": "error",
                "reason": f"device_query_failed:{type(exc).__name__}",
                "device": None, "cuda": None, "cupy": getattr(cupy, "__version__", None)}

    if count == 0:
        return {"state": "unavailable", "reason": "no_cuda_device",
                "device": None, "cuda": None, "cupy": getattr(cupy, "__version__", None)}

    device = cuda = None
    try:
        device = cupy.cuda.runtime.getDeviceProperties(0)["name"].decode(errors="replace")
    except Exception:  # noqa: BLE001
        device = None
    try:
        cuda = str(int(cupy.cuda.runtime.driverGetVersion()))
    except Exception:  # noqa: BLE001
        cuda = None

    return {"state": "ok", "reason": "ok", "device": device, "cuda": cuda,
            "cupy": getattr(cupy, "__version__", None)}


def benchmark(N: int, steps: int = 50, num_runs: int = 3, warmup_steps: int = 3):
    L = 60.0
    grid = Grid3D(N, -L / 2, L / 2, N, -L / 2, L / 2, N, -L / 2, L / 2)
    wf = WaveFunction3D.gaussian(
        grid, x0=-15.0, y0=0.0, z0=0.0,
        k0_x=3.0, k0_y=0.0, k0_z=0.0,
        sigma_x=3.0, sigma_y=3.0, sigma_z=3.0
    )
    potential = Gaussian3DBarrier(V0=5.0, width=4.0)

    # 1. CPU Warm-up & Timing
    solver_cpu = SplitStep3DSolver(grid, potential, dt=0.02)
    wf_cpu = wf
    for _ in range(warmup_steps):
        wf_cpu = solver_cpu.step(wf_cpu)

    cpu_times = []
    for _ in range(num_runs):
        wf_cpu = wf.copy()
        t0 = time.perf_counter()
        for _ in range(steps):
            wf_cpu = solver_cpu.step(wf_cpu)
        cpu_times.append(time.perf_counter() - t0)

    t_cpu_mean = float(np.mean(cpu_times))
    t_cpu_std = float(np.std(cpu_times))

    # 2. GPU: probe first, then attempt. Everything absent stays null.
    status = probe_gpu_status()
    t_gpu_mean = t_gpu_std = speedup = rel_diff = None
    backend = "unavailable"

    if status["state"] == "ok":
        try:
            solver_gpu = SplitStep3DGPU(grid, potential, dt=0.02)
            # GPU Warm-up: cover BOTH entry points. The timed path is step_sequence,
            # whose first call pays allocator/FFT-plan setup that `step` does not.
            wf_gpu = wf
            for _ in range(warmup_steps):
                wf_gpu = solver_gpu.step(wf_gpu)
            solver_gpu.step_sequence(wf.copy(), steps=warmup_steps)

            gpu_times = []
            for _ in range(num_runs):
                t0 = time.perf_counter()
                wf_gpu = solver_gpu.step_sequence(wf.copy(), steps=steps)
                gpu_times.append(time.perf_counter() - t0)

            t_gpu_mean = float(np.mean(gpu_times))
            t_gpu_std = float(np.std(gpu_times))
            speedup = t_cpu_mean / t_gpu_mean if t_gpu_mean and t_gpu_mean > 0 else None
            rel_diff = float(np.linalg.norm(wf_cpu.psi - wf_gpu.psi) /
                             (np.linalg.norm(wf_cpu.psi) + 1e-30))

            backend = solver_gpu.backend
            if backend != "cupy":
                # The solver silently fell back to the CPU path, so no GPU
                # measurement exists. Reporting a cpu-vs-cpu speedup or parity
                # here would be a fabricated GPU result: null every GPU field.
                t_gpu_mean = t_gpu_std = speedup = rel_diff = None
                status = {"state": "unavailable",
                          "reason": f"solver_fell_back_to:{backend}",
                          "device": status.get("device"), "cuda": status.get("cuda"),
                          "cupy": status.get("cupy")}
        except Exception as exc:  # noqa: BLE001
            t_gpu_mean = t_gpu_std = speedup = rel_diff = None
            backend = "unavailable"
            status = {"state": "error",
                      "reason": f"{type(exc).__name__}:{exc}",
                      "device": status.get("device"), "cuda": status.get("cuda"),
                      "cupy": status.get("cupy")}

    run_status = "PASSED" if (status["state"] == "ok" and backend == "cupy") else "UNAVAILABLE"

    memory_mb = (N ** 3 * 16) / (1024 ** 2)  # complex128 array footprint in MB

    return {
        'N': N,
        'grid_points': N ** 3,
        'memory_mb': round(memory_mb, 2),
        'cpu_time_mean': round(t_cpu_mean, 4),
        'cpu_time_std': round(t_cpu_std, 4),
        'gpu_time_mean': round(t_gpu_mean, 4) if t_gpu_mean is not None else None,
        'gpu_time_std': round(t_gpu_std, 4) if t_gpu_std is not None else None,
        'speedup': round(speedup, 2) if speedup is not None else None,
        'backend': backend,
        'gpu_status': status["reason"],
        'gpu_device': status.get("device"),
        'gpu_cuda_version': status.get("cuda"),
        'relative_error': rel_diff,
        'run_status': run_status,
        'steps': steps,
        'num_runs': num_runs,
        'warmup_steps': warmup_steps,
    }


def collect_environment(argv=None, sizes=None, steps=None, num_runs=None, warmup_steps=None):
    """Environment provenance for the run. Absent items are None, never a placeholder."""
    info = {
        'timestamp_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'os': platform.platform(),
        'machine': platform.machine(),
        'python': sys.version.split()[0],
        'numpy': np.__version__,
        'scipy': scipy.__version__,
        'cupy': None,
        'cuda_driver': None,
        'gpu': None,
        'git_sha': None,
        'git_branch': None,
        'git_dirty': None,
        'argv': argv,
        'sizes': sizes,
        'steps': steps,
        'num_runs': num_runs,
        'warmup_steps': warmup_steps,
    }

    try:
        import cupy
        info['cupy'] = getattr(cupy, '__version__', None)
        try:
            info['cuda_driver'] = int(cupy.cuda.runtime.driverGetVersion())
        except Exception:  # noqa: BLE001
            pass
        try:
            if int(cupy.cuda.runtime.getDeviceCount()) > 0:
                info['gpu'] = cupy.cuda.runtime.getDeviceProperties(0)['name'].decode(errors='replace')
        except Exception:  # noqa: BLE001
            pass
    except ImportError:
        pass

    for key, cmd in (('git_sha', ['git', 'rev-parse', 'HEAD']),
                     ('git_branch', ['git', 'rev-parse', '--abbrev-ref', 'HEAD'])):
        try:
            info[key] = subprocess.run(cmd, capture_output=True, text=True,
                                       check=True).stdout.strip()
        except Exception:  # noqa: BLE001
            info[key] = None

    try:
        info['git_dirty'] = bool(
            subprocess.run(['git', 'status', '--porcelain'], capture_output=True,
                           text=True).stdout.strip())
    except Exception:  # noqa: BLE001
        info['git_dirty'] = None

    return info


def _failed_row(N, exc, steps, num_runs, warmup_steps):
    """A row that raised. Preserved, with nulls -- never dropped, never fabricated."""
    return {
        'N': N,
        'grid_points': N ** 3,
        'memory_mb': round((N ** 3 * 16) / (1024 ** 2), 2),
        'cpu_time_mean': None,
        'cpu_time_std': None,
        'gpu_time_mean': None,
        'gpu_time_std': None,
        'speedup': None,
        'backend': 'unavailable',
        'gpu_status': f'{type(exc).__name__}:{exc}',
        'gpu_device': None,
        'gpu_cuda_version': None,
        'relative_error': None,
        'run_status': 'FAILED',
        'steps': steps,
        'num_runs': num_runs,
        'warmup_steps': warmup_steps,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Deterministic CPU vs GPU performance benchmark for the 3D split-step solver."
    )
    parser.add_argument('--output', default='benchmarks/results.json',
                        help="output JSON path (default: benchmarks/results.json, the historical artifact)")
    parser.add_argument('--meta-output', default=None,
                        help="environment metadata sidecar (default: <output stem>.meta.json)")
    parser.add_argument('--sizes', type=int, nargs='+', default=[32, 64, 96, 128, 160, 192])
    parser.add_argument('--steps', type=int, default=50)
    parser.add_argument('--num-runs', type=int, default=3)
    parser.add_argument('--warmup-steps', type=int, default=3)
    args = parser.parse_args()

    meta_path = (Path(args.meta_output) if args.meta_output
                 else Path(args.output).with_suffix('.meta.json'))

    results = []

    print("QuantumLab 3D Research-Grade Performance Benchmark")
    print("=" * 60)
    for N in args.sizes:
        print(f"\nBenchmarking N={N} ({N ** 3:,} grid points, ~{(N**3 * 16)/(1024**2):.1f} MB)...")
        try:
            result = benchmark(N, steps=args.steps, num_runs=args.num_runs,
                               warmup_steps=args.warmup_steps)
        except Exception as exc:  # noqa: BLE001
            result = _failed_row(N, exc, args.steps, args.num_runs, args.warmup_steps)
            print(f"  FAILED: {type(exc).__name__}: {exc}")
        results.append(result)

        print(f"  run_status : {result['run_status']}")
        print(f"  CPU: {result['cpu_time_mean']}s ± {result['cpu_time_std']}s")
        if result['gpu_time_mean'] is not None:
            print(f"  GPU: {result['gpu_time_mean']}s ± {result['gpu_time_std']}s "
                  f"({result['speedup']}x speedup)")
            print(f"  Relative Error ||ψ_cpu - ψ_gpu||: {result['relative_error']:.2e}")
        else:
            print(f"  GPU: {result['gpu_status']} (speedup and relative_error recorded as null)")

    out = Path(args.output)
    out.parent.mkdir(exist_ok=True)
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved: {out}")

    meta = collect_environment(argv=sys.argv, sizes=args.sizes, steps=args.steps,
                               num_runs=args.num_runs, warmup_steps=args.warmup_steps)
    meta['output'] = str(out)
    meta['rows'] = len(results)
    meta['run_status_counts'] = dict(Counter(r['run_status'] for r in results))
    with open(meta_path, 'w', encoding='utf-8') as f:
        json.dump(meta, f, indent=2)
    print(f"Metadata saved: {meta_path}")


if __name__ == '__main__':
    main()
