#!/usr/bin/env python3
"""
Experiment A — Warmup and Steady-State Characterization

Phases:
  1. Cold initialization: fresh process, record context init, CuPy init, kernel compilation, first execution
  2. Warm-up: 10-20 untimed solver iterations
  3. Consecutive steady-state: 100 measured iterations without idle gaps
  4. Idle recovery: repeat after idle interval
  5. Repeat: 5 independent process sessions

Output:
  cold_start.json, steady_state_samples.jsonl, idle_recovery.json
"""

import json
import sys
import time
import os

# Ensure repo root is on sys.path
sys.path.insert(0, "/c/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20")

import cupy as cp
from quantumlab.solvers.split_step_3d_gpu import SplitStep3DGPU


def measure_phase(times, fmt_str):
    """Run a phase with CUDA event timing, record metrics."""
    wall_start = time.perf_counter()
    for _ in range(times):
        pass  # placeholder
    wall_end = time.perf_counter()
    return wall_end - wall_start


def run_experiment_a():
    results = {
        "session": os.getpid(),
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "cold_start": {},
        "steady_state": [],
        "idle_recovery": {},
    }

    # --- Phase 1: Cold Initialization ---
    print("Running cold initialization...")
    cold_wall_start = time.perf_counter()

    # Fresh process: GPU and context initialization
    dev_count = cp.cuda.runtime.getDeviceCount()
    print(f"  GPU devices: {dev_count}")
    props = cp.cuda.runtime.getDeviceProperties(0)
    print(f"  Device: {props['name'].decode() if isinstance(props['name'], bytes) else props['name']}")

    # CUDA context initialization
    cuda_start = time.perf_counter()
    cp.cuda.runtime.setDevice(0)
    cuda_end = time.perf_counter()
    results["cold_start"]["cuda_context_init"] = cuda_end - cuda_start

    # CuPy init (imported)
    cupy_init = time.perf_counter()
    import cupy
    cupy_end = time.perf_counter()
    results["cold_start"]["cupy_import"] = cupy_end - cupy_init

    # Kernel compilation
    kernel_start = time.perf_counter()
    backend = f"cupy-cuda{cp.cuda.get_device_id()}"
    print(f"  Backend: {backend}")
    results["cold_start"]["backend_query"] = time.perf_counter() - kernel_start

    # First real solver invocation (includes compilation)
    init_start = time.perf_counter()
    from quantumlab.core.grid import Grid3D
    from quantumlab.core.wavefunction import WaveFunction3D
    from quantumlab.potentials import Gaussian3DBarrier
    grid = Grid3D(32, -10.0, 10.0, 32, -10.0, 10.0, 32, -10.0, 10.0)
    wf = WaveFunction3D.gaussian(grid, x0=-3.0, y0=0.0, z0=0.0, k0_x=1.5, k0_y=0.0, k0_z=0.0, sigma_x=1.0, sigma_y=1.0, sigma_z=1.0)
    barrier = Gaussian3DBarrier(V0=4.0, width=2.0)
    solver = SplitStep3DGPU(grid, barrier, dt=0.02)
    wf_current = wf
    wf_current = solver.step(wf_current)
    init_end = time.perf_counter()
    results["cold_start"]["first_solver_invocation"] = init_end - init_start

    # Kernel compilation time (creep)
    kernel_compile = time.perf_counter()
    wf_current = solver.step(wf_current)
    results["cold_start"]["kernel_compile"] = time.perf_counter() - kernel_compile

    cold_wall_end = time.perf_counter()
    results["cold_start"]["total_wall"] = cold_wall_end - cold_wall_start

    # --- Phase 2: Warm-up (10 untimed iterations) ---
    print("Running 10 warm-up iterations...")
    wf_current = wf
    warmup_times = []
    for i in range(10):
        wf_current = solver.step(wf_current)
        wall = time.perf_counter()
        wf_current = solver.step(wf_current)
        wall2 = time.perf_counter()
        warmup_times.append(wall2 - wall)
    results["warmup"] = {
        "iterations": 10,
        "mean_timing_overhead": sum(warmup_times) / len(warmup_times),
        "notes": "Timing included for overhead measurement, not performance"
    }

    # --- Phase 3: Consecutive Steady-State (100 iterations, no idle gaps) ---
    print("Running 100 consecutive steady-state iterations...")
    n_iter = 100
    batch = 10
    for batch_idx in range(n_iter // batch):
        batch_start = time.perf_counter()
        for _ in range(batch):
            wf_current = solver.step(wf_current)
        batch_end = time.perf_counter()
        results["steady_state"].append({
            "batch": batch_idx + 1,
            "n_iter_in_batch": batch,
            "wall_seconds": batch_end - batch_start,
        })
        if (batch_idx + 1) % 10 == 0:
            print(f"  Batch {batch_idx + 1}/10 done")

    # --- Phase 4: Idle Recovery ---
    print("Waiting 30 seconds to simulate idle...")
    time.sleep(30.0)

    print("Running 5 idle recovery iterations...")
    recovery_times = []
    for i in range(5):
        wf_current = solver.step(wf_current)
        wall2 = time.perf_counter()
        recovery_times.append(wall2 - wall)
    results["idle_recovery"] = {
        "idle_seconds": 30.0,
        "iterations": 5,
        "mean_timing_overhead": sum(recovery_times) / len(recovery_times),
    }

    # --- Phase 5: Repeat (5 independent process sessions) ---
    # Tracked via PID for now; in production, re-run this script 5 times
    results["repeat_sessions"] = {
        "count": 5,
        "note": "Run this script 5 times, process PID will be recorded",
    }

    return results


if __name__ == "__main__":
    output_path = sys.argv[1] if len(sys.argv) > 1 else "warmup_characterization/cold_start.json"
    results = run_experiment_a()

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Wrote {output_path}")
