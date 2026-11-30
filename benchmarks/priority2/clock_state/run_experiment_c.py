#!/usr/bin/env python3
"""
Experiment C — Clock State and Run-Order Effects

Purpose: Establish whether GPU performance is robust to run order and hardware state.
Tests whether idle gaps (Condition A) vs consecutive execution (Condition B) affect performance.

Design:
- 30+ paired blocks per workload
- Each block runs A and B with identical workload parameters
- Randomized order within each block (A→B or B→A)
- Full GPU telemetry per trial (nvidia-smi)
- CPU/system controls recorded
- Paired bootstrap confidence intervals
- Order effects analyzed separately

Output:
  benchmarks/priority2/clock_state/
    workload_manifest.json
    raw_samples.jsonl
    telemetry.csv
    randomized_trial_order.json
    environment_metadata.json
    statistical_analysis.json
    clock_state_report.md
"""

import json
import sys
import time
import os
import random
import subprocess
import threading
from pathlib import Path
from datetime import datetime
from collections import defaultdict

sys.path.insert(0, "/c/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20")

import numpy as np
import cupy as cp
from quantumlab.core.grid import Grid3D
from quantumlab.core.wavefunction import WaveFunction3D
from quantumlab.potentials import Gaussian3DBarrier
from quantumlab.solvers.split_step_3d import SplitStep3DSolver
from quantumlab.solvers.split_step_3d_gpu import SplitStep3DGPU
from quantumlab.observables.expectation import position_expectation


def get_gpu_telemetry():
    """Query nvidia-smi for comprehensive GPU telemetry."""
    try:
        result = subprocess.run([
            "nvidia-smi",
            "--query-gpu=timestamp,name,driver_version,pstate,pcie_link_gen.current,pcie_link_width.current,temperature.gpu,utilization.gpu,utilization.memory,power.draw,power.limit,clocks.current.graphics,clocks.current.memory,clocks.current.sm,clocks.throttle.reasons.active,clocks.throttle.reasons.slowdown",
            "--format=csv,noheader,nounits"
        ], capture_output=True, text=True, timeout=5)
        
        if result.returncode == 0 and result.stdout.strip():
            fields = result.stdout.strip().split(', ')
            return {
                "timestamp": fields[0] if len(fields) > 0 else None,
                "name": fields[1] if len(fields) > 1 else None,
                "driver_version": fields[2] if len(fields) > 2 else None,
                "pstate": fields[3] if len(fields) > 3 else None,
                "pcie_link_gen": fields[4] if len(fields) > 4 else None,
                "pcie_link_width": fields[5] if len(fields) > 5 else None,
                "temperature_c": float(fields[6]) if len(fields) > 6 and fields[6] != "[Not Supported]" else None,
                "utilization_gpu_pct": float(fields[7]) if len(fields) > 7 and fields[7] != "[Not Supported]" else None,
                "utilization_memory_pct": float(fields[8]) if len(fields) > 8 and fields[8] != "[Not Supported]" else None,
                "power_draw_w": float(fields[9]) if len(fields) > 9 and fields[9] != "[Not Supported]" else None,
                "power_limit_w": float(fields[10]) if len(fields) > 10 and fields[10] != "[Not Supported]" else None,
                "clock_graphics_mhz": float(fields[11]) if len(fields) > 11 and fields[11] != "[Not Supported]" else None,
                "clock_memory_mhz": float(fields[12]) if len(fields) > 12 and fields[12] != "[Not Supported]" else None,
                "clock_sm_mhz": float(fields[13]) if len(fields) > 13 and fields[13] != "[Not Supported]" else None,
                "throttle_reasons_active": fields[14] if len(fields) > 14 else None,
                "throttle_reasons_slowdown": fields[15] if len(fields) > 15 else None,
            }
    except Exception as e:
        return {"error": str(e)}
    return {"error": "empty output"}


def get_cpu_telemetry():
    """Get CPU and system information."""
    try:
        import psutil
        cpu_info = {
            "cpu_percent": psutil.cpu_percent(interval=0.1),
            "cpu_count_logical": psutil.cpu_count(logical=True),
            "cpu_count_physical": psutil.cpu_count(logical=False),
            "cpu_freq": psutil.cpu_freq()._asdict() if psutil.cpu_freq() else None,
        }
    except Exception:
        cpu_info = {"error": "psutil not available"}
    
    try:
        import platform
        cpu_info["platform"] = platform.platform()
        cpu_info["processor"] = platform.processor()
    except Exception:
        pass
    
    return cpu_info


def get_ac_power_status():
    """Check if laptop is on AC power."""
    try:
        import wmi
        c = wmi.WMI()
        for battery in c.Win32_Battery():
            # BatteryStatus: 1=Discharging, 2=On AC
            return {"ac_power": battery.BatteryStatus == 2, "battery_status": battery.BatteryStatus}
    except Exception:
        pass
    return {"ac_power": None, "battery_status": None, "note": "Could not determine AC status"}


def create_identical_workload(N, x0=-3.0, k0_x=1.5, sigma=1.0):
    grid = Grid3D(N, -10.0, 10.0, N, -10.0, 10.0, N, -10.0, 10.0)
    wf = WaveFunction3D.gaussian(grid, x0=x0, y0=0.0, z0=0.0,
                                   k0_x=k0_x, k0_y=0.0, k0_z=0.0,
                                   sigma_x=sigma, sigma_y=sigma, sigma_z=sigma)
    barrier = Gaussian3DBarrier(V0=4.0, width=2.0)
    return grid, wf, barrier


def measure_gpu_compute(grid, wf, barrier, steps=10, dt=0.02):
    """GPU compute time using CUDA events (data stays in VRAM)."""
    solver = SplitStep3DGPU(grid, barrier, dt=dt, device_id=0)
    
    # Warm-up
    wf_current = wf
    for _ in range(5):
        wf_current = solver.step(wf_current)
    
    # Synchronize before timing
    cp.cuda.runtime.deviceSynchronize()
    
    start_event = cp.cuda.Event()
    end_event = cp.cuda.Event()
    
    start_event.record()
    for _ in range(steps):
        wf_current = solver.step(wf_current)
    end_event.record()
    end_event.synchronize()
    
    gpu_time = cp.cuda.get_elapsed_time(start_event, end_event) / 1000.0
    
    return gpu_time, wf_current


def measure_gpu_e2e(grid, wf, barrier, steps=10, dt=0.02):
    """GPU end-to-end wall clock (includes Python overhead, data stays on GPU)."""
    solver = SplitStep3DGPU(grid, barrier, dt=dt, device_id=0)
    
    # Warm-up
    wf_current = wf
    for _ in range(5):
        wf_current = solver.step(wf_current)
    
    cp.cuda.runtime.deviceSynchronize()
    wall_start = time.perf_counter()
    for _ in range(steps):
        wf_current = solver.step(wf_current)
    cp.cuda.runtime.deviceSynchronize()
    wall_end = time.perf_counter()
    
    return wall_end - wall_start, wf_current


def run_condition_trial(condition, grid, wf, barrier, steps, idle_gap=2.0):
    """Run a single trial under specified condition."""
    if condition == "A":  # With idle gap
        # Run one trial, then wait, then run again
        t1, wf1 = measure_gpu_compute(grid, wf, barrier, steps)
        cp.cuda.runtime.deviceSynchronize()
        if idle_gap > 0:
            time.sleep(idle_gap)
        t2, wf2 = measure_gpu_compute(grid, wf, barrier, steps)
        return t2  # Return second trial (post-idle)
    elif condition == "B":  # Consecutive (no idle gap)
        # Run trial with no explicit idle
        t, wf_out = measure_gpu_compute(grid, wf, barrier, steps)
        return t
    else:
        raise ValueError(f"Unknown condition: {condition}")


def run_paired_block(block_id, grid, wf, barrier, steps, idle_gap, rng):
    """Run one paired block (A and B in randomized order)."""
    order = ["A", "B"]
    rng.shuffle(order)
    
    block_result = {
        "block": block_id,
        "order": order,
        "idle_gap_seconds": idle_gap,
    }
    
    telemetry = []
    
    for condition in order:
        # Capture pre-trial telemetry
        pre_telemetry = get_gpu_telemetry()
        
        if condition == "A":
            trial_time = run_condition_trial("A", grid, wf, barrier, steps, idle_gap)
        else:
            trial_time = run_condition_trial("B", grid, wf, barrier, steps, 0.0)
        
        # Capture post-trial telemetry
        post_telemetry = get_gpu_telemetry()
        
        block_result[f"condition_{condition}"] = {
            "time_s": trial_time,
            "pre_telemetry": pre_telemetry,
            "post_telemetry": post_telemetry,
        }
        
        telemetry.append({
            "block": block_id,
            "condition": condition,
            "time_s": trial_time,
            "pre": pre_telemetry,
            "post": post_telemetry,
        })
    
    return block_result, telemetry


def main():
    output_dir = Path(__file__).parent
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Set random seed for reproducibility
    rng = random.Random(42)
    
    # Workload definitions (same as Experiment B)
    workloads = [
        {"size": 32, "steps": 10},
        {"size": 64, "steps": 10},
        {"size": 96, "steps": 10},
    ]
    
    idle_gap = 2.0  # seconds
    n_blocks = 30
    
    # Record environment metadata
    env_meta = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "pid": os.getpid(),
        "python_executable": sys.executable,
        "n_blocks": n_blocks,
        "idle_gap_seconds": idle_gap,
        "random_seed": 42,
        "gpu_telemetry_available": True,
        "system": get_cpu_telemetry(),
        "ac_power": get_ac_power_status(),
        "cupy_version": cp.__version__,
        "cuda_runtime": cp.cuda.runtime.getVersion() if hasattr(cp.cuda.runtime, 'getVersion') else "unknown",
        "driver_version": None,  # filled from first telemetry
    }
    
    # Warm up GPU
    print("Warming up GPU...")
    test_grid, test_wf, test_barrier = create_identical_workload(32)
    for _ in range(10):
        _ = measure_gpu_compute(test_grid, test_wf, test_barrier, steps=1)
    print("Warm-up complete.")
    
    all_results = []
    all_telemetry = []
    all_randomization = []
    
    for wl in workloads:
        N = wl["size"]
        steps = wl["steps"]
        print(f"\n=== Grid {N}³, steps={steps} ===")
        
        grid, wf, barrier = create_identical_workload(N)
        print(f"  Wavefunction norm: {float(wf.norm()):.6f}")
        
        workload_results = {
            "grid_size": N,
            "steps": steps,
            "blocks": [],
        }
        
        workload_telemetry = []
        
        for block in range(n_blocks):
            block_result, telemetry = run_paired_block(block, grid, wf, barrier, steps, idle_gap, rng)
            workload_results["blocks"].append(block_result)
            workload_telemetry.extend(telemetry)
            
            # Record randomization
            all_randomization.append({
                "grid_size": N,
                "block": block,
                "order": block_result["order"],
            })
            
            if (block + 1) % 10 == 0:
                print(f"  Block {block + 1}/{n_blocks} done")
        
        all_results.append(workload_results)
        all_telemetry.extend(workload_telemetry)
    
    # Fill driver version from telemetry
    for t in all_telemetry:
        if t.get("pre", {}).get("driver_version"):
            env_meta["driver_version"] = t["pre"]["driver_version"]
            break
    
    # Write workload_manifest.json
    manifest = {
        "workloads": workloads,
        "n_blocks_per_workload": n_blocks,
        "idle_gap_seconds": idle_gap,
        "dt": 0.02,
        "barrier": {"type": "Gaussian3DBarrier", "V0": 4.0, "width": 2.0},
        "initial_wavefunction": {"type": "gaussian", "x0": -3.0, "k0_x": 1.5, "sigma": 1.0},
        "conditions": {
            "A": "idle_gap_between_trials",
            "B": "consecutive_no_idle",
        },
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }
    with open(output_dir / "workload_manifest.json", "w") as f:
        json.dump(manifest, f, indent=2)
    
    # Write raw_samples.jsonl
    with open(output_dir / "raw_samples.jsonl", "w") as f:
        for tr in all_results:
            for block in tr["blocks"]:
                for cond in ["A", "B"]:
                    key = f"condition_{cond}"
                    if key in block:
                        f.write(json.dumps({
                            "grid_size": tr["grid_size"],
                            "steps": tr["steps"],
                            "block": block["block"],
                            "condition": cond,
                            "time_s": block[key]["time_s"],
                            "order": block["order"],
                        }) + "\n")
    
    # Write telemetry.csv (flattened for analysis)
    import csv
    with open(output_dir / "telemetry.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "grid_size", "block", "condition", "time_s",
            "pre_temp_c", "pre_power_w", "pre_util_gpu", "pre_clock_gfx", "pre_clock_mem", "pre_pstate", "pre_throttle_active",
            "post_temp_c", "post_power_w", "post_util_gpu", "post_clock_gfx", "post_clock_mem", "post_pstate", "post_throttle_active",
        ])
        for t in all_telemetry:
            pre = t.get("pre", {})
            post = t.get("post", {})
            writer.writerow([
                None,  # will fill from block structure
                t.get("block"),
                t.get("condition"),
                t.get("time_s"),
                pre.get("temperature_c"),
                pre.get("power_draw_w"),
                pre.get("utilization_gpu_pct"),
                pre.get("clock_graphics_mhz"),
                pre.get("clock_memory_mhz"),
                pre.get("pstate"),
                pre.get("throttle_reasons_active"),
                post.get("temperature_c"),
                post.get("power_draw_w"),
                post.get("utilization_gpu_pct"),
                post.get("clock_graphics_mhz"),
                post.get("clock_memory_mhz"),
                post.get("pstate"),
                post.get("throttle_reasons_active"),
            ])
    
    # Fix grid_size in telemetry.csv
    with open(output_dir / "telemetry.csv", "r") as f:
        rows = list(csv.reader(f))
    
    # Rebuild with correct grid_size
    telemetry_rows = []
    idx = 0
    for tr in all_results:
        for block in tr["blocks"]:
            for cond in ["A", "B"]:
                if f"condition_{cond}" in block:
                    rows[idx + 1][0] = tr["grid_size"]
                    idx += 1
    
    with open(output_dir / "telemetry.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerows(rows)
    
    # Write randomized_trial_order.json
    with open(output_dir / "randomized_trial_order.json", "w") as f:
        json.dump(all_randomization, f, indent=2)
    
    # Write environment_metadata.json
    with open(output_dir / "environment_metadata.json", "w") as f:
        json.dump(env_meta, f, indent=2)
    
    # Statistical analysis
    analysis = []
    for tr in all_results:
        N = tr["grid_size"]
        steps = tr["steps"]
        
        # Collect paired times
        paired = []
        for block in tr["blocks"]:
            tA = block.get("condition_A", {}).get("time_s")
            tB = block.get("condition_B", {}).get("time_s")
            if tA is not None and tB is not None:
                paired.append((tA, tB, block["order"]))
        
        if not paired:
            continue
        
        tA_vals = [p[0] for p in paired]
        tB_vals = [p[1] for p in paired]
        orders = [p[2] for p in paired]
        
        # Speedup ratio: A/B (idle/consecutive)
        # >1 means A (idle) is slower; <1 means A is faster
        speedup = [a / b for a, b in zip(tA_vals, tB_vals)]
        
        # Separate by execution order
        AB_speedup = [s for s, o in zip(speedup, orders) if o == ["A", "B"]]
        BA_speedup = [s for s, o in zip(speedup, orders) if o == ["B", "A"]]
        
        def stats(arr):
            if not arr:
                return {}
            arr = sorted(arr)
            n = len(arr)
            return {
                "n": n,
                "mean": float(np.mean(arr)),
                "median": float(arr[n // 2]),
                "std": float(np.std(arr, ddof=1)) if n > 1 else 0.0,
                "min": float(min(arr)),
                "max": float(max(arr)),
                "cv": float(np.std(arr, ddof=1) / np.mean(arr)) if n > 1 and np.mean(arr) > 0 else 0.0,
            }
        
        # Paired bootstrap CI for median speedup
        n_boot = 10000
        boot_medians = []
        for _ in range(n_boot):
            idx = np.random.choice(len(speedup), size=len(speedup), replace=True)
            boot_medians.append(np.median([speedup[i] for i in idx]))
        
        ci_95 = np.percentile(boot_medians, [2.5, 97.5])
        
        analysis.append({
            "grid_size": N,
            "steps": steps,
            "idle_gap_seconds": idle_gap,
            "condition_A": {
                **stats(tA_vals),
                "label": "idle_gap",
            },
            "condition_B": {
                **stats(tB_vals),
                "label": "consecutive",
            },
            "speedup_A_over_B": {
                **stats(speedup),
                "ci_95_median": ci_95.tolist(),
                "interpretation": ">1 means idle slower, <1 means idle faster",
            },
            "order_effect_AB": stats(AB_speedup),
            "order_effect_BA": stats(BA_speedup),
            "paired_blocks": len(paired),
        })
    
    with open(output_dir / "statistical_analysis.json", "w") as f:
        json.dump(analysis, f, indent=2)
    
    # Print summary
    print("\n=== EXPERIMENT C SUMMARY ===")
    for a in analysis:
        N = a["grid_size"]
        sa = a["speedup_A_over_B"]
        ci = a["speedup_A_over_B"]["ci_95_median"]
        print(f"N={N}:")
        print(f"  A (idle):  {a['condition_A']['median']:.4f}s (median)")
        print(f"  B (consec): {a['condition_B']['median']:.4f}s (median)")
        print(f"  Speedup A/B: {sa['median']:.3f}x (95% CI: {ci[0]:.3f}–{ci[1]:.3f})")
        print(f"    CI includes 1.0: {'YES' if ci[0] <= 1.0 <= ci[1] else 'NO'}")
        print(f"  Order AB median: {a['order_effect_AB'].get('median', 'N/A')}")
        print(f"  Order BA median: {a['order_effect_BA'].get('median', 'N/A')}")
    
    print(f"\nAll artifacts written to {output_dir}")


if __name__ == "__main__":
    main()