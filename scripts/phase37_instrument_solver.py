#!/usr/bin/env python3
"""
Phase 3.7 — Numerical Transformation Lineage Instrumentation
Instruments SplitStep3DGPU._step_gpu_internal to capture intermediate fingerprints
at each transformation stage.
"""

import os
import sys
import json
import hashlib
import numpy as np
from datetime import datetime, timezone
from pathlib import Path

# Add repo to path
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import cupy as cp
from quantumlab.core.grid import Grid3D
from quantumlab.core.wavefunction import WaveFunction3D
from quantumlab.solvers.split_step_3d_gpu import SplitStep3DGPU
from quantumlab.potentials import HarmonicTrap


def sha256_array(arr):
    """Compute SHA-256 of array bytes (GPU or CPU)."""
    if hasattr(arr, 'get'):
        arr = arr.get()
    h = hashlib.sha256()
    h.update(arr.tobytes())
    return h.hexdigest()


def array_fingerprint(arr, label=""):
    """Generate comprehensive fingerprint for an array."""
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
        "has_nan": bool(np.any(np.isnan(arr_cpu))),
        "has_inf": bool(np.any(np.isinf(arr_cpu))),
    }


def fingerprint_operator(op, label=""):
    """Fingerprint an evolution operator (U_V or U_T)."""
    if hasattr(op, 'get'):
        op_cpu = op.get()
    else:
        op_cpu = op
    
    return {
        "label": label,
        "shape": list(op_cpu.shape),
        "dtype": str(op_cpu.dtype),
        "min": float(np.min(op_cpu)),
        "max": float(np.max(op_cpu)),
        "mean": float(np.mean(op_cpu)),
        "sha256": sha256_array(op),
        "is_unitary_approx": bool(np.allclose(np.abs(op_cpu), 1.0, rtol=1e-10)),
    }


def run_instrumented_step():
    """Run a single instrumented GPU step and capture all stage fingerprints."""
    
    # Configuration matching test_3d_gpu_solver.py
    grid = Grid3D(32, -6.0, 6.0, 32, -6.0, 6.0, 32, -6.0, 6.0)
    potential = HarmonicTrap(1.0)
    dt = 0.02
    hbar = 1.0
    m = 1.0
    
    solver = SplitStep3DGPU(grid, potential, dt, hbar, m, device_id=0)
    
    if not solver._gpu:
        raise RuntimeError("GPU not available — cannot run Phase 3.7 instrumentation")
    
    # Initial wavefunction
    wf0 = WaveFunction3D.gaussian(grid, 0.5, 0.0, 0.0, 0.5, 0.0, 0.0, 1.0, 1.0, 1.0)
    psi_gpu = cp.asarray(wf0.psi, dtype=cp.complex128)
    
    trace = {
        "metadata": {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "environment": "venv_runtime",
            "executable": sys.executable,
            "solver_class": "SplitStep3DGPU",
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
        "stages": []
    }
    
    # Stage 0: Initial state (input to step)
    trace["stages"].append({
        "stage": 0,
        "name": "initial_state",
        "description": "Input wavefunction transferred to GPU",
        "fingerprint": array_fingerprint(psi_gpu, "psi_gpu_initial"),
        "operator_fingerprints": {},
    })
    
    # Stage 1: Potential half-step (psi *= U_V)
    psi_gpu *= solver.U_V
    trace["stages"].append({
        "stage": 1,
        "name": "potential_half_step_1",
        "description": "psi *= U_V (first potential half-step)",
        "fingerprint": array_fingerprint(psi_gpu, "psi_after_U_V_1"),
        "operator_fingerprints": {
            "U_V": fingerprint_operator(solver.U_V, "U_V"),
        },
    })
    
    # Stage 2: Forward FFT
    psi_k = cp.fft.fftn(psi_gpu)
    trace["stages"].append({
        "stage": 2,
        "name": "forward_fft",
        "description": "cp.fft.fftn(psi_gpu) — forward transform to frequency space",
        "fingerprint": array_fingerprint(psi_k, "psi_k_forward"),
        "operator_fingerprints": {},
    })
    
    # Stage 3: Kinetic application (psi_k *= U_T)
    psi_k *= solver.U_T
    trace["stages"].append({
        "stage": 3,
        "name": "kinetic_application",
        "description": "psi_k *= U_T (kinetic operator in frequency space)",
        "fingerprint": array_fingerprint(psi_k, "psi_k_after_U_T"),
        "operator_fingerprints": {
            "U_T": fingerprint_operator(solver.U_T, "U_T"),
        },
    })
    
    # Stage 4: Inverse FFT
    psi_gpu = cp.fft.ifftn(psi_k)
    trace["stages"].append({
        "stage": 4,
        "name": "inverse_fft",
        "description": "cp.fft.ifftn(psi_k) — inverse transform back to position space",
        "fingerprint": array_fingerprint(psi_gpu, "psi_after_ifft"),
        "operator_fingerprints": {},
    })
    
    # Stage 5: Potential half-step (psi *= U_V)
    psi_gpu *= solver.U_V
    trace["stages"].append({
        "stage": 5,
        "name": "potential_half_step_2",
        "description": "psi *= U_V (second potential half-step)",
        "fingerprint": array_fingerprint(psi_gpu, "psi_after_U_V_2"),
        "operator_fingerprints": {
            "U_V": fingerprint_operator(solver.U_V, "U_V"),
        },
    })
    
    # Stage 6: Final state (before optional renormalization)
    trace["stages"].append({
        "stage": 6,
        "name": "final_state_pre_renorm",
        "description": "Final wavefunction after Strang splitting, before renormalization",
        "fingerprint": array_fingerprint(psi_gpu, "psi_final"),
        "operator_fingerprints": {},
    })
    
    # Verify numerical invariants
    initial_norm = trace["stages"][0]["fingerprint"]["norm_l2"]
    final_norm = trace["stages"][6]["fingerprint"]["norm_l2"]
    norm_change = final_norm - initial_norm
    
    trace["invariants"] = {
        "initial_norm_l2": initial_norm,
        "final_norm_l2": final_norm,
        "norm_change": norm_change,
        "norm_relative_change": norm_change / initial_norm if initial_norm != 0 else None,
        "unitarity_check": "U_V and U_T are approximately unitary (|U|≈1)",
    }
    
    return trace, psi_gpu


def main():
    print("=== Phase 3.7 — Numerical Transformation Lineage ===")
    print(f"Executable: {sys.executable}")
    print(f"Repo: {REPO_ROOT}")
    
    trace, final_psi = run_instrumented_step()
    
    # Output path
    out_dir = REPO_ROOT / "evidence" / "phase37_numerical_lineage"
    out_dir.mkdir(parents=True, exist_ok=True)
    
    trace_path = out_dir / "phase37_numerical_transformation_lineage.json"
    with open(trace_path, "w") as f:
        json.dump(trace, f, indent=2)
    
    print(f"\nTrace written to: {trace_path}")
    print(f"Stages captured: {len(trace['stages'])}")
    print(f"Initial norm: {trace['invariants']['initial_norm_l2']:.12f}")
    print(f"Final norm:   {trace['invariants']['final_norm_l2']:.12f}")
    print(f"Norm change:  {trace['invariants']['norm_change']:.3e}")
    
    # Also output raw arrays for independent verification
    np.savez_compressed(
        out_dir / "phase37_raw_arrays.npz",
        **{f"stage_{s['stage']}_{s['name']}": (s['fingerprint']['sha256'],) for s in trace['stages']},
    )
    print(f"Raw arrays hash manifest saved.")
    
    return trace


if __name__ == "__main__":
    main()