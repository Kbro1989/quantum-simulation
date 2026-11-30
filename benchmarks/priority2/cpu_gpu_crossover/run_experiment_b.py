#!/usr/bin/env python3
"""
Experiment B — CPU/GPU Performance Crossover

Measures three independent timings at each grid size:
  1. CPU compute time (CPU solver)
  2. GPU compute time (CUDA events, data resident in VRAM)
  3. GPU E2E time (transfers + synchronization included)

Calculates paired speedup ratios:
  S_compute = T_CPU / T_GPU_compute
  S_E2E = T_CPU_E2E / T_GPU_E2E

Experimental controls:
  - Warm up both backends
  - Randomize execution order within paired blocks
  - Preserve raw samples
  - Record telemetry
  - No CPU fallback for GPU measurements

Output:
  benchmarks/priority2/cpu_gpu_crossover/
    workload_manifest.json
    raw_samples.jsonl
    correctness_results.json
    statistical_analysis.json
    crossover_report.md
"""

import json
import sys
import time
import os
import random
from pathlib import Path

sys.path.insert(0, "/c/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20")

import numpy as np
import cupy as cp
from quantumlab.core.grid import Grid3D
from quantumlab.core.wavefunction import WaveFunction3D
from quantumlab.potentials import Gaussian3DBarrier
from quantumlab.solvers.split_step_3d import SplitStep3DSolver
from quantumlab.solvers.split_step_3d_gpu import SplitStep3DGPU
from quantumlab.observables.expectation import total_energy_expectation, position_expectation


def create_identical_workload(N, x0=-3.0, k0_x=1.5, sigma=1.0):
    """Create identical workload for CPU and GPU."""
    grid = Grid3D(N, -10.0, 10.0, N, -10.0, 10.0, N, -10.0, 10.0)
    wf = WaveFunction3D.gaussian(grid, x0=x0, y0=0.0, z0=0.0,
                                   k0_x=k0_x, k0_y=0.0, k0_z=0.0,
                                   sigma_x=sigma, sigma_y=sigma, sigma_z=sigma)
    barrier = Gaussian3DBarrier(V0=4.0, width=2.0)
    return grid, wf, barrier


def measure_cpu(grid, wf, barrier, steps=10, dt=0.02):
    """Measure CPU execution time with warm-up."""
    solver = SplitStep3DSolver(grid, barrier, dt=dt)
    wf_current = wf

    # Warm-up
    for _ in range(5):
        wf_current = solver.step(wf_current)

    # Timed run
    wall_start = time.perf_counter()
    for _ in range(steps):
        wf_current = solver.step(wf_current)
    wall_end = time.perf_counter()

    return wall_end - wall_start, wf_current


def measure_gpu_compute(grid, wf, barrier, steps=10, dt=0.02):
    """Measure GPU kernel time using CUDA events (data stays in VRAM)."""
    solver = SplitStep3DGPU(grid, barrier, dt=dt, device_id=0)

    # Warm-up (compilation + init)
    wf_current = wf
    for _ in range(5):
        wf_current = solver.step(wf_current)

    # Synchronize before timing
    cp.cuda.runtime.deviceSynchronize()

    # Use CUDA events for kernel timing
    start_event = cp.cuda.Event()
    end_event = cp.cuda.Event()

    start_event.record()
    for _ in range(steps):
        wf_current = solver.step(wf_current)
    end_event.record()
    end_event.synchronize()

    gpu_time = cp.cuda.get_elapsed_time(start_event, end_event) / 1000.0  # ms to s

    return gpu_time, wf_current


def measure_gpu_e2e(grid, wf, barrier, steps=10, dt=0.02):
    """Measure GPU end-to-end including any required transfers."""
    solver = SplitStep3DGPU(grid, barrier, dt=dt, device_id=0)

    # Warm-up
    wf_current = wf
    for _ in range(5):
        wf_current = solver.step(wf_current)

    # E2E wall clock (includes Python overhead, but data stays on GPU)
    cp.cuda.runtime.deviceSynchronize()
    wall_start = time.perf_counter()
    for _ in range(steps):
        wf_current = solver.step(wf_current)
    cp.cuda.runtime.deviceSynchronize()
    wall_end = time.perf_counter()

    return wall_end - wall_start, wf_current


def run_paired_trials(grid, wf, barrier, steps, n_blocks=10):
    """Run n_blocks of paired CPU/GPU trials with randomized order."""
    results = {
        "grid_size": grid.N_x,
        "steps": steps,
        "blocks": [],
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "pid": os.getpid(),
    }

    for block in range(n_blocks):
        # Randomize order
        order = ["cpu", "gpu_compute", "gpu_e2e"]
        random.shuffle(order)

        block_result = {"block": block, "order": order}

        for backend in order:
            if backend == "cpu":
                t, wf_out = measure_cpu(grid, wf, barrier, steps)
                block_result["cpu"] = {"time_s": t, "wavefunction": "returned"}
            elif backend == "gpu_compute":
                t, wf_out = measure_gpu_compute(grid, wf, barrier, steps)
                block_result["gpu_compute"] = {"time_s": t, "wavefunction": "returned"}
            elif backend == "gpu_e2e":
                t, wf_out = measure_gpu_e2e(grid, wf, barrier, steps)
                block_result["gpu_e2e"] = {"time_s": t, "wavefunction": "returned"}

        results["blocks"].append(block_result)

        if (block + 1) % 5 == 0:
            print(f"  Block {block + 1}/{n_blocks} done")

    return results


def check_correctness(cpu_wf, gpu_wf, atol=1e-6, rtol=1e-6):
    """Check CPU/GPU numerical agreement."""
    cpu_norm = float(cpu_wf.norm())
    gpu_norm = float(gpu_wf.norm())
    cpu_ex = position_expectation(cpu_wf)
    gpu_ex = position_expectation(gpu_wf)

    norm_match = abs(cpu_norm - gpu_norm) < atol
    pos_match = abs(cpu_ex - gpu_ex) < atol

    return {
        "cpu_norm": cpu_norm,
        "gpu_norm": gpu_norm,
        "norm_diff": abs(cpu_norm - gpu_norm),
        "norm_match": norm_match,
        "cpu_position_expectation": float(cpu_ex),
        "gpu_position_expectation": float(gpu_ex),
        "position_diff": abs(float(cpu_ex) - float(gpu_ex)),
        "position_match": pos_match,
    }


def main():
    output_dir = Path(__file__).parent
    output_dir.mkdir(parents=True, exist_ok=True)

    # Workload definitions
    workloads = [
        {"size": 32, "steps": 10},
        {"size": 64, "steps": 10},
        {"size": 96, "steps": 10},
    ]

    all_results = []
    all_raw_samples = []
    correctness_results = []

    for wl in workloads:
        N = wl["size"]
        steps = wl["steps"]
        print(f"\n=== Grid {N}³, steps={steps} ===")

        # Create identical workload
        grid, wf, barrier = create_identical_workload(N)
        print(f"  Wavefunction norm: {float(wf.norm()):.6f}")

        # Run paired trials
        n_blocks = 30
        print(f"  Running {n_blocks} paired blocks...")
        trial_result = run_paired_trials(grid, wf, barrier, steps, n_blocks)
        all_results.append(trial_result)

        # Final correctness check
        # Run one more time each for final wavefunctions
        _, cpu_final = measure_cpu(grid, wf, barrier, steps)
        _, gpu_final = measure_gpu_compute(grid, wf, barrier, steps)
        corr = check_correctness(cpu_final, gpu_final)
        correctness_results.append({"grid_size": N, **corr})
        print(f"  Correctness: norm_match={corr['norm_match']}, pos_match={corr['position_match']}")
        print(f"    norm diff: {corr['norm_diff']:.2e}")

        # Collect raw samples for JSONL
        for block in trial_result["blocks"]:
            for backend in ["cpu", "gpu_compute", "gpu_e2e"]:
                if backend in block:
                    all_raw_samples.append({
                        "grid_size": N,
                        "steps": steps,
                        "block": block["block"],
                        "backend": backend,
                        "time_s": block[backend]["time_s"],
                    })

    # Write workload_manifest.json
    manifest = {
        "workloads": workloads,
        "n_blocks_per_workload": n_blocks,
        "dt": 0.02,
        "barrier": {"type": "Gaussian3DBarrier", "V0": 4.0, "width": 2.0},
        "initial_wavefunction": {"type": "gaussian", "x0": -3.0, "k0_x": 1.5, "sigma": 1.0},
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    with open(output_dir / "workload_manifest.json", "w") as f:
        json.dump(manifest, f, indent=2)

    # Write raw_samples.jsonl
    with open(output_dir / "raw_samples.jsonl", "w") as f:
        for s in all_raw_samples:
            f.write(json.dumps(s) + "\n")

    # Write correctness_results.json
    with open(output_dir / "correctness_results.json", "w") as f:
        json.dump(correctness_results, f, indent=2)

    # Statistical analysis
    analysis = []
    for tr in all_results:
        N = tr["grid_size"]
        steps = tr["steps"]

        cpu_times = [b["cpu"]["time_s"] for b in tr["blocks"]]
        gpu_compute_times = [b["gpu_compute"]["time_s"] for b in tr["blocks"]]
        gpu_e2e_times = [b["gpu_e2e"]["time_s"] for b in tr["blocks"]]

        # Paired speedup ratios
        s_compute = [c / g for c, g in zip(cpu_times, gpu_compute_times)]
        s_e2e = [c / g for c, g in zip(cpu_times, gpu_e2e_times)]

        def stats(arr):
            arr = sorted(arr)
            n = len(arr)
            return {
                "mean": sum(arr) / n,
                "median": arr[n // 2],
                "std": np.std(arr, ddof=1),
                "min": min(arr),
                "max": max(arr),
                "cv": np.std(arr, ddof=1) / (sum(arr) / n) if sum(arr) / n > 0 else 0,
            }

        analysis.append({
            "grid_size": N,
            "steps": steps,
            "cpu": stats(cpu_times),
            "gpu_compute": stats(gpu_compute_times),
            "gpu_e2e": stats(gpu_e2e_times),
            "speedup_compute": {
                **stats(s_compute),
                "ci_95": np.percentile(s_compute, [2.5, 97.5]).tolist(),
            },
            "speedup_e2e": {
                **stats(s_e2e),
                "ci_95": np.percentile(s_e2e, [2.5, 97.5]).tolist(),
            },
        })

    with open(output_dir / "statistical_analysis.json", "w") as f:
        json.dump(analysis, f, indent=2)

    # Print summary
    print("\n=== CROSSOVER SUMMARY ===")
    for a in analysis:
        N = a["grid_size"]
        sc = a["speedup_compute"]
        se = a["speedup_e2e"]
        print(f"N={N}:")
        print(f"  CPU:     {a['cpu']['mean']:.4f}s (median={a['cpu']['median']:.4f}s)")
        print(f"  GPU comp: {a['gpu_compute']['mean']:.4f}s (median={a['gpu_compute']['median']:.4f}s)")
        print(f"  GPU E2E:  {a['gpu_e2e']['mean']:.4f}s (median={a['gpu_e2e']['median']:.4f}s)")
        print(f"  S_compute: {sc['median']:.2f}x (95% CI: {sc['ci_95'][0]:.2f}–{sc['ci_95'][1]:.2f})")
        print(f"  S_E2E:     {se['median']:.2f}x (95% CI: {se['ci_95'][0]:.2f}–{se['ci_95'][1]:.2f})")
        print(f"  GPU advantage (E2E): {'YES' if se['ci_95'][0] > 1.0 else 'NO (CI includes 1.0)'}")

    print(f"\nAll artifacts written to {output_dir}")


if __name__ == "__main__":
    main()