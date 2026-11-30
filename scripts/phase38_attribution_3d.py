#!/usr/bin/env python3
"""
Phase 3.8 — Visualization Attribution Instrumentation (3D)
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

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from quantumlab.core.grid import Grid3D
from quantumlab.core.wavefunction import WaveFunction3D
from quantumlab.solvers.split_step_3d import SplitStep3DSolver
from quantumlab.potentials import GaussianBarrier


def sha256_array(arr):
    h = hashlib.sha256()
    h.update(arr.tobytes())
    return h.hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def array_fingerprint(arr, label=""):
    return {
        "label": label,
        "shape": list(arr.shape),
        "dtype": str(arr.dtype),
        "norm_l2": float(np.sqrt(np.sum(np.abs(arr)**2))),
        "max_abs": float(np.max(np.abs(arr))),
        "mean_abs": float(np.mean(np.abs(arr))),
        "sha256": sha256_array(arr),
        "is_finite": bool(np.all(np.isfinite(arr))),
    }


def render_3d_density_slice(wf, idx, cfg, out_dir):
    """EXACT COPY from temporal_simulation_evidence_pipeline.py"""
    fig = plt.figure(figsize=(8, 6))
    ax = fig.add_subplot(111)
    z_idx = wf.grid.N_z // 2
    slice_density = wf.probability_density[:, :, z_idx]
    im = ax.pcolormesh(wf.grid.X[:, :, z_idx], wf.grid.Y[:, :, z_idx],
                       slice_density, shading="auto", cmap="viridis")
    ax.set_xlabel("x (a.u.)", fontsize=11)
    ax.set_ylabel("y (a.u.)", fontsize=11)
    ax.set_title(f"3D Wavepacket (z = {wf.grid.z[z_idx]:.2f} a.u.)  |  t = {idx * cfg['dt']:.2f} a.u.", fontsize=12)
    fig.colorbar(im, ax=ax, label=r"$|\psi|^2$ (z-slice)")
    fig.tight_layout()
    return fig


def run_attribution_pipeline():
    cfg = {
        "N_x": 32, "x_min": -5.0, "x_max": 5.0,
        "N_y": 32, "y_min": -5.0, "y_max": 5.0,
        "N_z": 32, "z_min": -5.0, "z_max": 5.0,
        "dt": 0.05, "T": 0.5,
        "hbar": 1.0, "m": 1.0, "V0": 2.0, "barrier_width": 0.5,
    }
    
    out_dir = REPO_ROOT / "evidence" / "phase38_visualization_attribution" / "3d"
    frame_dir = out_dir / "frames"
    numerical_dir = out_dir / "numerical"
    frame_dir.mkdir(parents=True, exist_ok=True)
    numerical_dir.mkdir(parents=True, exist_ok=True)
    
    trace = {
        "metadata": {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "environment": "venv_runtime",
            "executable": sys.executable,
            "dimension": "3d",
            "configuration": cfg,
        },
        "attribution_chain": []
    }
    
    grid = Grid3D(cfg["N_x"], cfg["x_min"], cfg["x_max"],
                  cfg["N_y"], cfg["y_min"], cfg["y_max"],
                  cfg["N_z"], cfg["z_min"], cfg["z_max"])
    potential = GaussianBarrier(V0=cfg["V0"], width=cfg["barrier_width"])
    solver = SplitStep3DSolver(grid=grid, potential=potential,
                                dt=cfg["dt"], hbar=cfg["hbar"], m=cfg["m"])
    wf0 = WaveFunction3D.gaussian(grid, 0.0, 0.0, 0.0, 0.8, 0.4, 0.2, 0.5, 0.5, 0.5)
    
    n_total = int(cfg["T"] / cfg["dt"])
    wfs = []
    for i in range(n_total + 1):
        if i == 0:
            wfs.append(wf0)
        else:
            wfs.append(solver.step(wfs[-1]))
    
    idxs = np.linspace(0, n_total, 10, dtype=int)
    checkpoints = [wfs[i] for i in idxs]
    checkpoint_times = [float(i * cfg["dt"]) for i in idxs]
    
    # NPZ archive
    npz_path = numerical_dir / "numerical_3d.npz"
    psi_real = np.array([wf.psi.real for wf in checkpoints])
    psi_imag = np.array([wf.psi.imag for wf in checkpoints])
    prob = np.array([wf.probability_density for wf in checkpoints])
    
    np.savez_compressed(
        npz_path,
        x=grid.x, y=grid.y, z=grid.z,
        time=np.array(checkpoint_times),
        psi_real=psi_real, psi_imag=psi_imag,
        probability_density=prob,
        norm=checkpoints[0].norm()
    )
    npz_sha = sha256_file(npz_path)
    
    for ckpt_idx, (wf, t) in enumerate(zip(checkpoints, checkpoint_times)):
        step_idx = idxs[ckpt_idx]
        
        solver_timestep = {
            "checkpoint_index": ckpt_idx,
            "solver_step": int(step_idx),
            "time": t,
            "time_units": "a.u.",
        }
        
        npz_identity = {
            "npz_path": str(npz_path.relative_to(REPO_ROOT)),
            "npz_sha256": npz_sha,
            "array_key": "probability_density",
            "array_index": ckpt_idx,
            "array_fingerprint": array_fingerprint(prob[ckpt_idx], f"probability_density[{ckpt_idx}]"),
        }
        
        # Verify density = |psi|^2 (for 3D, prob is 3D array)
        recomputed_prob = np.abs(wf.psi)**2
        density_match = np.allclose(recomputed_prob, prob[ckpt_idx], rtol=1e-14, atol=1e-14)
        density_sha = sha256_array(prob[ckpt_idx])
        recomputed_sha = sha256_array(recomputed_prob)
        
        density_transform = {
            "operation": "probability_density = |psi|^2",
            "source_wavefunction_fingerprint": array_fingerprint(wf.psi, f"psi[{ckpt_idx}]"),
            "npz_density_sha256": density_sha,
            "recomputed_density_sha256": recomputed_sha,
            "match": bool(density_match),
            "max_diff": float(np.max(np.abs(recomputed_prob - prob[ckpt_idx]))) if not density_match else 0.0,
        }
        
        # Renderer params (z-slice at mid-z)
        z_idx = wf.grid.N_z // 2
        renderer_params = {
            "function": "render_3d_density_slice",
            "figure_size": [8, 6],
            "dpi": 150,
            "cmap": "viridis",
            "shading": "auto",
            "z_slice_index": int(z_idx),
            "z_slice_value": float(wf.grid.z[z_idx]),
            "xlabel": "x (a.u.)",
            "ylabel": "y (a.u.)",
            "title_template": "3D Wavepacket (z = {wf.grid.z[z_idx]:.2f} a.u.)  |  t = {idx * cfg['dt']:.2f} a.u.",
            "colorbar_label": "|psi|^2 (z-slice)",
            "tight_layout": True,
        }
        
        frame_name = f"frame_{ckpt_idx:03d}_t{t:.3f}s.png"
        frame_path = frame_dir / frame_name
        
        fig = render_3d_density_slice(wf, ckpt_idx, cfg, frame_dir)
        fig.savefig(frame_path, dpi=150)
        plt.close(fig)
        
        frame_sha = sha256_file(frame_path)
        
        frame_identity = {
            "frame_name": frame_name,
            "frame_path": str(frame_path.relative_to(REPO_ROOT)),
            "frame_sha256": frame_sha,
            "frame_size_bytes": frame_path.stat().st_size,
        }
        
        # Verify render reproducibility
        fig2 = render_3d_density_slice(wf, ckpt_idx, cfg, frame_dir)
        verify_path = frame_dir / f"verify_{frame_name}"
        fig2.savefig(verify_path, dpi=150)
        plt.close(fig2)
        verify_sha = sha256_file(verify_path)
        render_reproducible = (frame_sha == verify_sha)
        verify_path.unlink()
        
        entry = {
            "solver_timestep": solver_timestep,
            "npz_array": npz_identity,
            "density_transformation": density_transform,
            "renderer_parameters": renderer_params,
            "output_frame": frame_identity,
            "verification": {
                "density_reconstruction_match": density_match,
                "render_reproducible": render_reproducible,
                "reconstructed_frame_sha256": verify_sha if not render_reproducible else None,
            },
        }
        
        trace["attribution_chain"].append(entry)
        print(f"  Checkpoint {ckpt_idx}: step={step_idx}, t={t:.3f}, density_match={density_match}, render_repro={render_reproducible}, frame_sha={frame_sha[:16]}...")
    
    # GIF
    gif_path = out_dir / "simulation_3d.gif"
    from PIL import Image
    frames = []
    for f in sorted(frame_dir.glob("frame_*.png")):
        frames.append(Image.open(f))
    frames[0].save(gif_path, format="GIF", append_images=frames[1:], save_all=True, duration=200, loop=0)
    gif_sha = sha256_file(gif_path)
    
    trace["gif_attribution"] = {
        "gif_path": str(gif_path.relative_to(REPO_ROOT)),
        "gif_sha256": gif_sha,
        "gif_size_bytes": gif_path.stat().st_size,
        "frame_count": len(frames),
        "duration_ms": 200,
        "loop": 0,
    }
    
    trace["combined_attribution"] = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "dimension": "3d",
        "npz_sha256": npz_sha,
        "gif_sha256": gif_sha,
        "frame_count": len(trace["attribution_chain"]),
        "all_frames_reproducible": all(e["verification"]["render_reproducible"] for e in trace["attribution_chain"]),
        "all_densities_match": all(e["density_transformation"]["match"] for e in trace["attribution_chain"]),
    }
    
    return trace


def main():
    print("=== Phase 3.8 — Visualization Attribution (3D) ===")
    trace = run_attribution_pipeline()
    
    out_dir = REPO_ROOT / "evidence" / "phase38_visualization_attribution" / "3d"
    out_dir.mkdir(parents=True, exist_ok=True)
    
    trace_path = out_dir / "phase38_visualization_attribution_3d.json"
    with open(trace_path, "w") as f:
        json.dump(trace, f, indent=2)
    
    print(f"\nAttribution trace written to: {trace_path}")
    print(f"Checkpoints traced: {len(trace['attribution_chain'])}")
    print(f"All densities match: {trace['combined_attribution']['all_densities_match']}")
    print(f"All frames reproducible: {trace['combined_attribution']['all_frames_reproducible']}")
    print(f"NPZ SHA-256: {trace['combined_attribution']['npz_sha256'][:16]}...")
    print(f"GIF SHA-256: {trace['combined_attribution']['gif_sha256'][:16]}...")
    
    return trace


if __name__ == "__main__":
    main()