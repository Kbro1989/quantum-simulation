#!/usr/bin/env python3
"""
Phase 3.9 — Historical Geometry Provenance: A_vortex_line Reproduction
Reproduces the exact A_vortex_line experiment with full attribution chain:
  solver config → wavefunction → density → isosurface → PLY/OBJ → renderer → PNG/GIF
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

# Add production repo for historical code
PROD_REPO = Path(r"C:\Users\krist\Desktop\quantum-simulation-main\quantum-simulation-main")
if str(PROD_REPO) not in sys.path:
    sys.path.insert(0, str(PROD_REPO))

import imageio.v2 as imageio
from matplotlib.colors import hsv_to_rgb
from scipy.ndimage import map_coordinates

from quantumlab.core.grid import Grid3D
from quantumlab.core.wavefunction import WaveFunction3D
from quantumlab.potentials.traps import HarmonicTrap
from quantumlab.solvers.split_operator import SplitOperatorSolver
from quantumlab.visualization.volume_3d import extract_isosurface, IsosurfaceRenderer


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


def phase_colours(psi: np.ndarray, verts: np.ndarray, grid: Grid3D) -> np.ndarray:
    """EXACT COPY from cpd_quantum_3d_asset_suite.py"""
    idx = np.stack([(verts[:, 0] - grid.x[0]) / grid.dx,
                    (verts[:, 1] - grid.y[0]) / grid.dy,
                    (verts[:, 2] - grid.z[0]) / grid.dz])
    re = map_coordinates(psi.real, idx, order=1, mode="nearest")
    im = map_coordinates(psi.imag, idx, order=1, mode="nearest")
    hue = (np.arctan2(im, re) / (2.0 * np.pi)) % 1.0
    return hsv_to_rgb(np.stack([hue, np.ones_like(hue), np.ones_like(hue)], axis=1))


def write_ply(path: Path, verts, faces, rgb) -> None:
    """EXACT COPY from cpd_quantum_3d_asset_suite.py"""
    rgb8 = np.clip(np.round(rgb * 255.0), 0, 255).astype(int)
    L = ["ply", "format ascii 1.0", f"element vertex {len(verts)}",
         "property float x", "property float y", "property float z",
         "property uchar red", "property uchar green", "property uchar blue",
         f"element face {len(faces)}", "property list uchar int vertex_indices", "end_header"]
    for v, c in zip(verts, rgb8):
        L.append(f"{v[0]:.6f} {v[1]:.6f} {v[2]:.6f} {c[0]} {c[1]} {c[2]}")
    for f in faces:
        L.append(f"3 {int(f[0])} {int(f[1])} {int(f[2])}")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def write_obj(path: Path, verts, faces, rgb) -> None:
    """EXACT COPY from cpd_quantum_3d_asset_suite.py"""
    L = ["# quantum-simulation isosurface -- colour = local arg(psi)"]
    for v, c in zip(verts, np.clip(rgb, 0, 1)):
        L.append(f"v {v[0]:.6f} {v[1]:.6f} {v[2]:.6f} {c[0]:.4f} {c[1]:.4f} {c[2]:.4f}")
    for f in faces:
        L.append(f"f {int(f[0])+1} {int(f[1])+1} {int(f[2])+1}")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def run_vortex_line_reproduction():
    """Reproduce A_vortex_line exactly as historical implementation."""
    
    # EXACT historical configuration
    grid = Grid3D(48, -6, 6, 48, -6, 6, 48, -6, 6)
    trap = HarmonicTrap(omegas=1.0, m=1.0)
    
    # Vortex line initial state (EXACT COPY)
    X, Y, Z = grid.X, grid.Y, grid.Z
    theta = np.arctan2(Y, X)
    psi = np.exp(-(X ** 2 + Y ** 2 + Z ** 2) / (4.0 * 1.0 ** 2)) * np.exp(1j * 1 * theta)
    wf0 = WaveFunction3D(grid, psi.astype(complex))
    wf0.normalize()
    
    # Solver: SplitOperatorSolver, order=2, backend=numpy
    solver = SplitOperatorSolver(grid, trap, 0.005, 1.0, 1.0, order=2, backend="numpy")
    
    # Frame steps: 0, 10, 20, 30, 40 (EXACT from historical)
    FRAMES = (0, 10, 20, 30, 40)
    
    # Run evolution
    frames_dict = {0: wf0.psi.copy()}
    psi = wf0
    for k in range(1, 41):
        psi = solver.step(psi)
        if k in FRAMES:
            frames_dict[k] = psi.psi.copy()
    
    # Output directory
    out_dir = REPO_ROOT / "evidence" / "phase39_historical_geometry" / "A_vortex_line"
    out_dir.mkdir(parents=True, exist_ok=True)
    
    trace = {
        "metadata": {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "environment": "venv_runtime",
            "executable": sys.executable,
            "case": "A_vortex_line_reproduction",
            "source_implementation": "cpd_quantum_3d_asset_suite.py (historical)",
            "repository": str(PROD_REPO),
            "repository_head": "44f30e30654c064b75f760833741ab55b392ff20",
        },
        "solver_config": {
            "class": "SplitOperatorSolver",
            "backend": "numpy",
            "order": 2,
            "dt": 0.005,
            "hbar": 1.0,
            "m": 1.0,
            "steps": 40,
            "frame_steps": list(FRAMES),
        },
        "grid": {
            "N_x": 48, "N_y": 48, "N_z": 48,
            "x_min": -6, "x_max": 6,
            "y_min": -6, "y_max": 6,
            "z_min": -6, "z_max": 6,
            "dx": grid.dx, "dy": grid.dy, "dz": grid.dz,
        },
        "potential": {
            "class": "HarmonicTrap",
            "omegas": 1.0,
            "m": 1.0,
        },
        "initial_state": {
            "type": "vortex_line",
            "charge": 1,
            "sigma": 1.0,
            "formula": "exp(-(x^2+y^2+z^2)/4) * exp(i*theta)",
            "fingerprint": array_fingerprint(wf0.psi, "wf0"),
        },
        "isosurface_levels": [0.5, 0.15, 0.03],
        "mesh_artifacts": [],
        "frame_evidence": [],
        "gif_evidence": [],
    }
    
    # 1. Generate meshes (PLY/OBJ) at final state
    print("Generating isosurface meshes...")
    rho_final = np.abs(psi.psi) ** 2
    rho_max = float(rho_final.max())
    
    for frac in [0.5, 0.15, 0.03]:
        level_value = frac * rho_max
        iso = extract_isosurface(rho_final, level_value, grid)
        if iso is None:
            continue
        verts, faces, _ = iso
        rgb = phase_colours(psi.psi, verts, grid)
        
        tag = f"vortex_line_rho_{str(frac).replace('.', 'p')}"
        ply_path = out_dir / f"{tag}.ply"
        obj_path = out_dir / f"{tag}.obj"
        
        write_ply(ply_path, verts, faces, rgb)
        write_obj(obj_path, verts, faces, rgb)
        
        ply_sha = sha256_file(ply_path)
        obj_sha = sha256_file(obj_path)
        
        # Verify readback
        txt = ply_path.read_text(encoding="utf-8").splitlines()
        he = txt.index("end_header")
        nv = int([l for l in txt[:he] if l.startswith("element vertex")][0].split()[-1])
        nf = int([l for l in txt[:he] if l.startswith("element face")][0].split()[-1])
        readback_ok = (nv == len(verts) and nf == len(faces))
        
        mesh_entry = {
            "level_fraction": frac,
            "level_value": level_value,
            "vertices": int(len(verts)),
            "faces": int(len(faces)),
            "ply": {
                "path": str(ply_path.relative_to(REPO_ROOT)),
                "bytes": ply_path.stat().st_size,
                "sha256": ply_sha,
                "readback_ok": readback_ok,
            },
            "obj": {
                "path": str(obj_path.relative_to(REPO_ROOT)),
                "bytes": obj_path.stat().st_size,
                "sha256": obj_sha,
            },
            "isosurface_extraction": {
                "method": "marching_cubes (extract_isosurface)",
                "level_value": level_value,
                "rho_max": rho_max,
            },
        }
        trace["mesh_artifacts"].append(mesh_entry)
        print(f"  Mesh {tag}: {len(verts)} verts, {len(faces)} faces, PLY={ply_sha[:16]}...")
    
    # 2. Generate frames using IsosurfaceRenderer (EXACT historical renderer)
    print("Rendering frames with IsosurfaceRenderer...")
    LEVELS = [0.5, 0.15, 0.03]
    renderer = IsosurfaceRenderer(grid, levels=LEVELS)
    
    for step_idx in FRAMES:
        psi_frame = frames_dict[step_idx]
        time = step_idx * 0.005
        
        frame_name = f"vortex_line_frame_{step_idx:03d}.png"
        frame_path = out_dir / frame_name
        
        renderer.save(psi_frame, frame_path, t=step_idx, 
                     title=f"A_vortex_line  step {step_idx}", dpi=110)
        
        frame_sha = sha256_file(frame_path)
        
        frame_entry = {
            "step_index": step_idx,
            "time": time,
            "time_units": "a.u.",
            "wavefunction_fingerprint": array_fingerprint(psi_frame, f"psi_step_{step_idx}"),
            "density_max": float(np.max(np.abs(psi_frame)**2)),
            "renderer": {
                "class": "IsosurfaceRenderer",
                "levels": LEVELS,
                "dpi": 110,
                "title_template": "A_vortex_line  step {step_idx}",
            },
            "output_frame": {
                "frame_name": frame_name,
                "path": str(frame_path.relative_to(REPO_ROOT)),
                "sha256": frame_sha,
                "bytes": frame_path.stat().st_size,
            },
        }
        trace["frame_evidence"].append(frame_entry)
        print(f"  Frame step {step_idx}: SHA={frame_sha[:16]}...")
    
    renderer.close()
    
    # 3. Generate GIF (EXACT historical parameters)
    print("Generating GIF...")
    gif_path = out_dir / "vortex_line_evolution.gif"
    imgs = []
    for step_idx in FRAMES:
        frame_name = f"vortex_line_frame_{step_idx:03d}.png"
        imgs.append(imageio.imread(out_dir / frame_name))
    imageio.mimsave(gif_path, imgs, duration=0.5, loop=0)
    
    gif_sha = sha256_file(gif_path)
    trace["gif_evidence"].append({
        "gif_name": "vortex_line_evolution.gif",
        "path": str(gif_path.relative_to(REPO_ROOT)),
        "sha256": gif_sha,
        "bytes": gif_path.stat().st_size,
        "frame_count": len(FRAMES),
        "duration_s": 0.5,
        "loop": 0,
    })
    print(f"  GIF: {gif_sha[:16]}...")
    
    # 4. Generate v2 GIF (historical had two versions)
    gif_path_v2 = out_dir / "vortex_line_evolution_v2.gif"
    imageio.mimsave(gif_path_v2, imgs, duration=0.5, loop=0)
    gif_sha_v2 = sha256_file(gif_path_v2)
    trace["gif_evidence"].append({
        "gif_name": "vortex_line_evolution_v2.gif",
        "path": str(gif_path_v2.relative_to(REPO_ROOT)),
        "sha256": gif_sha_v2,
        "bytes": gif_path_v2.stat().st_size,
        "frame_count": len(FRAMES),
        "duration_s": 0.5,
        "loop": 0,
    })
    
    return trace, frames_dict, psi


def main():
    print("=== Phase 3.9 — Historical Geometry Provenance: A_vortex_line ===")
    print(f"Executable: {sys.executable}")
    print(f"Source repo: {PROD_REPO}")
    
    trace, frames_dict, final_psi = run_vortex_line_reproduction()
    
    # Compare with historical artifacts
    print("\n=== Comparison with Historical Artifacts ===")
    hist_dir = REPO_ROOT / "quantum_3d_asset_suite" / "A_vortex_line"
    
    print(f"\nHistorical frames: {hist_dir}")
    for step_idx in [0, 10, 20, 30, 40]:
        hist_frame = hist_dir / f"vortex_line_frame_{step_idx:03d}.png"
        new_frame = REPO_ROOT / "evidence" / "phase39_historical_geometry" / "A_vortex_line" / f"vortex_line_frame_{step_idx:03d}.png"
        
        if hist_frame.exists() and new_frame.exists():
            hist_sha = sha256_file(hist_frame)
            new_sha = sha256_file(new_frame)
            match = "✅ MATCH" if hist_sha == new_sha else "❌ DIFFER"
            print(f"  Step {step_idx}: historical={hist_sha[:16]}... new={new_sha[:16]}... {match}")
    
    # Compare GIFs
    hist_gif = hist_dir / "vortex_line_evolution.gif"
    new_gif = REPO_ROOT / "evidence" / "phase39_historical_geometry" / "A_vortex_line" / "vortex_line_evolution.gif"
    if hist_gif.exists() and new_gif.exists():
        hist_sha = sha256_file(hist_gif)
        new_sha = sha256_file(new_gif)
        match = "✅ MATCH" if hist_sha == new_sha else "❌ DIFFER"
        print(f"\nGIF: historical={hist_sha[:16]}... new={new_sha[:16]}... {match}")
    
    hist_gif_v2 = hist_dir / "vortex_line_evolution_v2.gif"
    new_gif_v2 = REPO_ROOT / "evidence" / "phase39_historical_geometry" / "A_vortex_line" / "vortex_line_evolution_v2.gif"
    if hist_gif_v2.exists() and new_gif_v2.exists():
        hist_sha = sha256_file(hist_gif_v2)
        new_sha = sha256_file(new_gif_v2)
        match = "✅ MATCH" if hist_sha == new_sha else "❌ DIFFER"
        print(f"GIF v2: historical={hist_sha[:16]}... new={new_sha[:16]}... {match}")
    
    # Compare meshes
    print("\n=== Mesh Comparison ===")
    for frac in [0.5, 0.15, 0.03]:
        tag = f"vortex_line_rho_{str(frac).replace('.', 'p')}"
        hist_ply = hist_dir / f"{tag}.ply"
        new_ply = REPO_ROOT / "evidence" / "phase39_historical_geometry" / "A_vortex_line" / f"{tag}.ply"
        if hist_ply.exists() and new_ply.exists():
            hist_sha = sha256_file(hist_ply)
            new_sha = sha256_file(new_ply)
            match = "✅ MATCH" if hist_sha == new_sha else "❌ DIFFER"
            print(f"  PLY {tag}: historical={hist_sha[:16]}... new={new_sha[:16]}... {match}")
    
    # Save trace
    out_dir = REPO_ROOT / "evidence" / "phase39_historical_geometry" / "A_vortex_line"
    trace_path = out_dir / "phase39_vortex_line_provenance.json"
    with open(trace_path, "w") as f:
        json.dump(trace, f, indent=2)
    
    print(f"\nProvenance trace written to: {trace_path}")
    print(f"Mesh artifacts: {len(trace['mesh_artifacts'])}")
    print(f"Frame evidence: {len(trace['frame_evidence'])}")
    print(f"GIF evidence: {len(trace['gif_evidence'])}")
    
    return trace


if __name__ == "__main__":
    main()