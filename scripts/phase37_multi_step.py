#!/usr/bin/env python3
"""
Phase 3.7 — Multi-Step Numerical Transformation Lineage
Runs N steps and captures stage fingerprints at each step boundary.
"""

import os
import sys
import json
import hashlib
import numpy as np
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import cupy as cp
from quantumlab.core.grid import Grid3D
from quantumlab.core.wavefunction import WaveFunction3D
from quantumlab.solvers.split_step_3d_gpu import SplitStep3DGPU
from quantumlab.potentials import HarmonicTrap


def sha256_array(arr):
    if hasattr(arr, 'get'):
        arr = arr.get()
    h = hashlib.sha256()
    h.update(arr.tobytes())
    return h.hexdigest()


def array_fingerprint(arr, label=""):
    if hasattr(arr, 'get'):
        arr_cpu = arr.get()
        device = "GPU"
    else:
        arr_cpu = arr
        device = "CPU"
    
    return {
        "label": label,
        "device": device,
        "shape": list(arr_cpu.shape),
        "dtype": str(arr_cpu.dtype),
        "norm_l2": float(np.sqrt(np.sum(np.abs(arr_cpu)**2))),
        "norm_l1": float(np.sum(np.abs(arr_cpu))),
        "max_abs": float(np.max(np.abs(arr_cpu))),
        "mean_abs": float(np.mean(np.abs(arr_cpu))),
        "sha256": sha256_array(arr),
        "is_finite": bool(np.all(np.isfinite(arr_cpu))),
    }


def run_multi_step_trace(num_steps=5):
    """Run multiple instrumented steps, capturing state at each step boundary."""
    
    grid = Grid3D(32, -6.0, 6.0, 32, -6.0, 6.0, 32, -6.0, 6.0)
    potential = HarmonicTrap(1.0)
    dt = 0.02
    hbar = 1.0
    m = 1.0
    
    solver = SplitStep3DGPU(grid, potential, dt, hbar, m, device_id=0)
    
    if not solver._gpu:
        raise RuntimeError("GPU not available")
    
    wf0 = WaveFunction3D.gaussian(grid, 0.5, 0.0, 0.0, 0.5, 0.0, 0.0, 1.0, 1.0, 1.0)
    psi_gpu = cp.asarray(wf0.psi, dtype=cp.complex128)
    
    trace = {
        "metadata": {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "environment": "venv_runtime",
            "executable": sys.executable,
            "solver_class": "SplitStep3DGPU",
            "num_steps": num_steps,
            "grid": {
                "N_x": grid.N_x, "N_y": grid.N_y, "N_z": grid.N_z,
                "x_min": grid.x_min, "x_max": grid.x_max,
                "y_min": grid.y_min, "y_max": grid.y_max,
                "z_min": grid.z_min, "z_max": grid.z_max,
                "dx": grid.dx, "dy": grid.dy, "dz": grid.dz,
            },
            "solver_config": {
                "dt": dt, "hbar": hbar, "m": m,
                "potential": "HarmonicTrap(omega=1.0)",
                "device_id": 0,
                "renormalize_interval": 0,
            },
            "cupy_version": cp.__version__,
            "cuda_runtime": cp.cuda.runtime.runtimeGetVersion(),
        },
        "step_boundaries": []
    }
    
    for step in range(num_steps + 1):
        if step == 0:
            # Initial state
            trace["step_boundaries"].append({
                "step": 0,
                "description": "Initial state before any propagation",
                "fingerprint": array_fingerprint(psi_gpu, f"psi_step_{step}"),
            })
        else:
            # Perform one GPU step
            solver._step_count += 1
            psi_gpu = solver._step_gpu_internal(psi_gpu)
            
            trace["step_boundaries"].append({
                "step": step,
                "description": f"State after step {step}",
                "fingerprint": array_fingerprint(psi_gpu, f"psi_step_{step}"),
            })
    
    # Compute invariants across all steps
    norms = [s["fingerprint"]["norm_l2"] for s in trace["step_boundaries"]]
    trace["invariants"] = {
        "norms_per_step": norms,
        "max_norm_deviation": float(np.max(np.abs(np.array(norms) - norms[0]))),
        "norm_conservation": "exact" if np.allclose(norms, norms[0], rtol=1e-14) else "approximate",
    }
    
    return trace


def main():
    print("=== Phase 3.7 — Multi-Step Numerical Transformation Lineage ===")
    
    trace = run_multi_step_trace(num_steps=10)
    
    out_dir = REPO_ROOT / "evidence" / "phase37_numerical_lineage"
    out_dir.mkdir(parents=True, exist_ok=True)
    
    trace_path = out_dir / "phase37_multi_step_lineage.json"
    with open(trace_path, "w") as f:
        json.dump(trace, f, indent=2)
    
    print(f"\nTrace written to: {trace_path}")
    print(f"Steps captured: {len(trace['step_boundaries']) - 1}")
    print(f"Norms: {[f'{n:.12f}' for n in trace['invariants']['norms_per_step']]}")
    print(f"Max deviation: {trace['invariants']['max_norm_deviation']:.3e}")
    print(f"Conservation: {trace['invariants']['norm_conservation']}")
    
    return trace


if __name__ == "__main__":
    main()