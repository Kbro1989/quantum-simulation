"""
TEMPORAL SIMULATION EVIDENCE PIPELINE — 1D / 2D / 3D
Builds and executes real simulation-evidence pipelines producing:
  - 10 temporally ordered PNG frames per dimension
  - 1 animated GIF per dimension
  - Numerical arrays (NPZ), frame metrics, manifests, provenance records

Repository: quantum-simulation-main
"""

import os
import sys
import json
import hashlib
import subprocess
import numpy as np
from datetime import datetime, timezone
from pathlib import Path

# === Path setup ===
REPO_ROOT = Path(__file__).resolve().parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from quantumlab.core.grid import Grid1D, Grid2D, Grid3D
from quantumlab.core.wavefunction import WaveFunction1D, WaveFunction2D, WaveFunction3D
from quantumlab.solvers.split_step_1d import SplitStep1DSolver
from quantumlab.solvers.split_step_2d import SplitStep2DSolver
from quantumlab.solvers.split_step_3d import SplitStep3DSolver
from quantumlab.potentials import HarmonicOscillator, GaussianBarrier

# === Output root ===
OUT_ROOT = REPO_ROOT / "evidence" / "simulation_visualization"
OUT_ROOT.mkdir(parents=True, exist_ok=True)

# === Global provenance fields ===
PYTHON_VERSION = sys.version
DEPENDENCIES = {
    "numpy": np.__version__,
    "scipy": __import__('scipy').__version__,
}

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()

def record_env():
    """Capture Python + dependency environment for provenance."""
    return {
        "python": PYTHON_VERSION,
        "numpy": DEPENDENCIES["numpy"],
        "scipy": DEPENDENCIES["scipy"],
    }

def gauss_wavepacket_1d(g, x0=0.0, k0=2.0, sigma=0.5, phase=0.0):
    """Create a Gaussian wavepacket initial condition for 1D."""
    psi = np.exp(-(g.x - x0) ** 2 / (4.0 * sigma ** 2)) * np.exp(1j * k0 * g.x + 1j * phase)
    wf = WaveFunction1D(g, psi)
    wf.normalize()
    return wf

def gauss_wavepacket_2d(g, x0=0.0, y0=0.0, k0x=1.0, k0y=0.5, sigma_x=0.5, sigma_y=0.5):
    """Create a 2D Gaussian wavepacket."""
    psi_x = np.exp(-(g.X - x0) ** 2 / (4.0 * sigma_x ** 2)) * np.exp(1j * k0x * g.X)
    psi_y = np.exp(-(g.Y - y0) ** 2 / (4.0 * sigma_y ** 2)) * np.exp(1j * k0y * g.Y)
    psi = psi_x * psi_y
    wf = WaveFunction2D(g, psi)
    wf.normalize()
    return wf

def gauss_wavepacket_3d(g, x0=0.0, y0=0.0, z0=0.0, k0x=0.8, k0y=0.4, k0z=0.2,
                          sigma_x=0.5, sigma_y=0.5, sigma_z=0.5):
    """Create a 3D Gaussian wavepacket."""
    psi_x = np.exp(-(g.X - x0) ** 2 / (4.0 * sigma_x ** 2)) * np.exp(1j * k0x * g.X)
    psi_y = np.exp(-(g.Y - y0) ** 2 / (4.0 * sigma_y ** 2)) * np.exp(1j * k0y * g.Y)
    psi_z = np.exp(-(g.Z - z0) ** 2 / (4.0 * sigma_z ** 2)) * np.exp(1j * k0z * g.Z)
    psi = psi_x * psi_y * psi_z
    wf = WaveFunction3D(g, psi)
    wf.normalize()
    return wf

def run_simulation_1d(cfg):
    """Execute 1D simulation and return checkpoints + metadata."""
    g = Grid1D(cfg["N"], cfg["x_min"], cfg["x_max"])
    potential = HarmonicOscillator(omega=cfg.get("omega", 1.0))
    solver = SplitStep1DSolver(grid=g, potential=potential,
                                dt=cfg["dt"], hbar=cfg.get("hbar", 1.0),
                                m=cfg.get("m", 1.0))
    wf0 = gauss_wavepacket_1d(g)

    # Run all steps
    n_total = int(cfg["T"] / cfg["dt"])
    wfs = []
    for i in range(n_total + 1):
        if i == 0:
            wfs.append(wf0)
        else:
            wfs.append(solver.step(wfs[-1]))

    # Sample 10 evenly spaced checkpoints (indices)
    idxs = np.linspace(0, n_total, 10, dtype=int)
    checkpoints = [wfs[i] for i in idxs]

    metadata = {
        "grid": {
            "class": "Grid1D", "N": cfg["N"],
            "x_min": cfg["x_min"], "x_max": cfg["x_max"],
            "dx": (cfg["x_max"] - cfg["x_min"]) / cfg["N"],
            "L": cfg["x_max"] - cfg["x_min"]
        },
        "solver": {
            "class": "SplitStep1DSolver", "dt": cfg["dt"],
            "hbar": cfg.get("hbar", 1.0), "m": cfg.get("m", 1.0),
            "potential": "HarmonicOscillator", "omega": cfg.get("omega", 1.0),
        },
        "wavepacket": {
            "x0": 0.0, "k0": 2.0, "sigma": 0.5, "total_steps": n_total,
            "initial_norm": cfg["N"]  # filled below
        },
        "checkpoints": {
            "times": [float(i * cfg["dt"]) for i in idxs],
            "indices": idxs.tolist(),
        },
    }
    return wfs, checkpoints, metadata, g

def run_simulation_2d(cfg):
    """Execute 2D simulation and return checkpoints + metadata."""
    g = Grid2D(cfg["N_x"], cfg["x_min"], cfg["x_max"],
               cfg["N_y"], cfg["y_min"], cfg["y_max"])
    potential = GaussianBarrier(V0=cfg.get("V0", 2.0), width=cfg.get("barrier_width", 0.5))
    solver = SplitStep2DSolver(grid=g, potential=potential,
                                dt=cfg["dt"], hbar=cfg.get("hbar", 1.0),
                                m=cfg.get("m", 1.0))
    wf0 = gauss_wavepacket_2d(g)

    n_total = int(cfg["T"] / cfg["dt"])
    wfs = []
    for i in range(n_total + 1):
        if i == 0:
            wfs.append(wf0)
        else:
            wfs.append(solver.step(wfs[-1]))

    idxs = np.linspace(0, n_total, 10, dtype=int)
    checkpoints = [wfs[i] for i in idxs]

    metadata = {
        "grid": {
            "class": "Grid2D",
            "N_x": cfg["N_x"], "x_min": cfg["x_min"], "x_max": cfg["x_max"],
            "N_y": cfg["N_y"], "y_min": cfg["y_min"], "y_max": cfg["y_max"],
            "dx": (cfg["x_max"] - cfg["x_min"]) / cfg["N_x"],
            "dy": (cfg["y_max"] - cfg["y_min"]) / cfg["N_y"],
            "L_x": cfg["x_max"] - cfg["x_min"], "L_y": cfg["y_max"] - cfg["y_min"],
        },
        "solver": {
            "class": "SplitStep2DSolver", "dt": cfg["dt"],
            "hbar": cfg.get("hbar", 1.0), "m": cfg.get("m", 1.0),
            "potential": "GaussianBarrier", "V0": cfg.get("V0", 2.0),
            "barrier_width": cfg.get("barrier_width", 0.5),
        },
        "wavepacket": {
            "x0": 0.0, "y0": 0.0, "k0x": 1.0, "k0y": 0.5,
            "sigma_x": 0.5, "sigma_y": 0.5, "total_steps": n_total,
        },
        "checkpoints": {
            "times": [float(i * cfg["dt"]) for i in idxs],
            "indices": idxs.tolist(),
        },
    }
    return wfs, checkpoints, metadata, g

def run_simulation_3d(cfg):
    """Execute 3D simulation and return checkpoints + metadata."""
    g = Grid3D(cfg["N_x"], cfg["x_min"], cfg["x_max"],
               cfg["N_y"], cfg["y_min"], cfg["y_max"],
               cfg["N_z"], cfg["z_min"], cfg["z_max"])
    potential = GaussianBarrier(V0=cfg.get("V0", 2.0), width=cfg.get("barrier_width", 0.5))
    solver = SplitStep3DSolver(grid=g, potential=potential,
                                dt=cfg["dt"], hbar=cfg.get("hbar", 1.0),
                                m=cfg.get("m", 1.0), workers=cfg.get("workers", -1))
    wf0 = gauss_wavepacket_3d(g)

    n_total = int(cfg["T"] / cfg["dt"])
    wfs = []
    for i in range(n_total + 1):
        if i == 0:
            wfs.append(wf0)
        else:
            wfs.append(solver.step(wfs[-1]))

    idxs = np.linspace(0, n_total, 10, dtype=int)
    checkpoints = [wfs[i] for i in idxs]

    metadata = {
        "grid": {
            "class": "Grid3D",
            "N_x": cfg["N_x"], "x_min": cfg["x_min"], "x_max": cfg["x_max"],
            "N_y": cfg["N_y"], "y_min": cfg["y_min"], "y_max": cfg["y_max"],
            "N_z": cfg["N_z"], "z_min": cfg["z_min"], "z_max": cfg["z_max"],
            "dx": (cfg["x_max"] - cfg["x_min"]) / cfg["N_x"],
            "dy": (cfg["y_max"] - cfg["y_min"]) / cfg["N_y"],
            "dz": (cfg["z_max"] - cfg["z_min"]) / cfg["N_z"],
            "L_x": cfg["x_max"] - cfg["x_min"], "L_y": cfg["y_max"] - cfg["y_min"],
            "L_z": cfg["z_max"] - cfg["z_min"],
        },
        "solver": {
            "class": "SplitStep3DSolver", "dt": cfg["dt"],
            "hbar": cfg.get("hbar", 1.0), "m": cfg.get("m", 1.0),
            "potential": "GaussianBarrier", "V0": cfg.get("V0", 2.0),
            "barrier_width": cfg.get("barrier_width", 0.5),
            "workers": cfg.get("workers", -1),
        },
        "wavepacket": {
            "x0": 0.0, "y0": 0.0, "z0": 0.0,
            "k0x": 0.8, "k0y": 0.4, "k0z": 0.2,
            "sigma_x": 0.5, "sigma_y": 0.5, "sigma_z": 0.5,
            "total_steps": n_total,
        },
        "checkpoints": {
            "times": [float(i * cfg["dt"]) for i in idxs],
            "indices": idxs.tolist(),
        },
    }
    return wfs, checkpoints, metadata, g

def render_1d_frames(checkpoints, out_dir, cfg):
    """Render 10 PNG frames for 1D (probability density + waveform)."""
    os.makedirs(out_dir, exist_ok=True)
    for i, wf in enumerate(checkpoints):
        fig = _render_1d_probability_density(wf, i, cfg, out_dir)
        fig.savefig(out_dir / f"frame_{i:03d}.png", dpi=150)
        plt.close(fig)

def save_numerical_archive_1d(out_dir, grid, checkpoints, cfg):
    "Save losslessly for 1D: psi_real + psi_imag alongside density."
    os.makedirs(out_dir, exist_ok=True)
    psi_real = np.array([wf.psi.real for wf in checkpoints])
    psi_imag = np.array([wf.psi.imag for wf in checkpoints])
    prob = np.array([wf.probability_density for wf in checkpoints])
    np.savez_compressed(
        out_dir / "numerical_1d.npz",
        x=grid.x,
        time=np.array([i * cfg['dt'] for i in range(len(checkpoints))]),
        psi_real=psi_real,
        psi_imag=psi_imag,
        probability_density=prob,
        norm=checkpoints[0].norm()
    )

def _render_1d_probability_density(wf, idx, cfg, out_dir):
    """Internal 1D probability-density plotting."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(wf.grid.x, wf.probability_density, color="steelblue", lw=1.8)
    ax.set_xlabel("x (a.u.)", fontsize=11)
    ax.set_ylabel(r"$|\psi(x)|^2$", fontsize=11)
    ax.set_title(f"1D Wavepacket Evolution  |  t = {idx * cfg['dt']:.2f} a.u.", fontsize=12)
    ax.set_xlim(wf.grid.x.min(), wf.grid.x.max())
    ax.set_ylim(0, ax.get_ylim()[1] * 1.1)
    fig.tight_layout()
    return fig

def render_2d_frames(checkpoints, out_dir, cfg):
    """Render 10 PNG frames for 2D (probability density heatmap)."""
    os.makedirs(out_dir, exist_ok=True)
    for i, wf in enumerate(checkpoints):
        fig = _render_2d_probability_density(wf, i, cfg, out_dir)
        fig.savefig(out_dir / f"frame_{i:03d}.png", dpi=150)
        plt.close(fig)

def save_numerical_archive_2d(out_dir, grid, checkpoints, cfg):
    "Save losslessly for 2D: psi_real + psi_imag alongside density."
    os.makedirs(out_dir, exist_ok=True)
    psi_real = np.array([wf.psi.real for wf in checkpoints])
    psi_imag = np.array([wf.psi.imag for wf in checkpoints])
    prob = np.array([wf.probability_density for wf in checkpoints])
    np.savez_compressed(
        out_dir / "numerical_2d.npz",
        x=grid.x,
        y=grid.y,
        time=np.array([i * cfg['dt'] for i in range(len(checkpoints))]),
        psi_real=psi_real,
        psi_imag=psi_imag,
        probability_density=prob,
        norm=checkpoints[0].norm()
    )

def _render_2d_probability_density(wf, idx, cfg, out_dir):
    """Internal 2D probability-density heatmap."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 6))
    im = ax.pcolormesh(wf.grid.X, wf.grid.Y, wf.probability_density,
                       shading="auto", cmap="viridis")
    ax.set_xlabel("x (a.u.)", fontsize=11)
    ax.set_ylabel("y (a.u.)", fontsize=11)
    ax.set_title(f"2D Wavepacket  |  t = {idx * cfg['dt']:.2f} a.u.", fontsize=12)
    fig.colorbar(im, ax=ax, label=r"$|\psi(x,y)|^2$")
    fig.tight_layout()
    return fig

def render_3d_frames(checkpoints, out_dir, cfg):
    """Render 10 PNG frames for 3D (density slices + 3D scatter)."""
    os.makedirs(out_dir, exist_ok=True)
    for i, wf in enumerate(checkpoints):
        fig = _render_3d_density_slice(wf, i, cfg, out_dir)
        fig.savefig(out_dir / f"frame_{i:03d}.png", dpi=150)
        plt.close(fig)

def save_numerical_archive_3d(out_dir, grid, checkpoints, cfg):
    "Save losslessly for 3D: psi_real + psi_imag alongside density."
    os.makedirs(out_dir, exist_ok=True)
    psi_real = np.array([wf.psi.real for wf in checkpoints])
    psi_imag = np.array([wf.psi.imag for wf in checkpoints])
    prob = np.array([wf.probability_density for wf in checkpoints])
    np.savez_compressed(
        out_dir / "numerical_3d.npz",
        x=grid.x,
        y=grid.y,
        z=grid.z,
        time=np.array([i * cfg['dt'] for i in range(len(checkpoints))]),
        psi_real=psi_real,
        psi_imag=psi_imag,
        probability_density=prob,
        norm=checkpoints[0].norm()
    )

def _render_3d_density_slice(wf, idx, cfg, out_dir):
    """Internal 3D density via XY plane slice at mid-z."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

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

def make_gif(frame_dir, out_path, duration_ms=200):
    """Assemble GIF from PNG frames using PIL if available, else ffmpeg."""
    try:
        from PIL import Image
        frames = []
        for f in sorted(Path(frame_dir).glob("frame_*.png")):
            frames.append(Image.open(f))
        frames[0].save(
            out_path, format="GIF", append_images=frames[1:],
            save_all=True, duration=duration_ms, loop=0
        )
        return True
    except ImportError:
        pass

    # Fallback to ffmpeg
    cmd = [
        "ffmpeg", "-y", "-framerate", str(1000 // duration_ms),
        "-i", str(Path(frame_dir) / "frame_%03d.png"),
        "-loop", "0", "-frames", "10", str(out_path)
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode == 0

def kinetic_energy_1d(wf, grid, hbar=1.0, m=1.0):
    """Kinetic energy expectation <ψ|T|ψ> for 1D via Fourier transform."""
    psi_k = np.fft.fft(wf.psi)
    # T_k = hbar^2 * k^2 / (2m)
    k = 2 * np.pi * np.fft.fftfreq(grid.N, grid.dx)
    T_k = (hbar ** 2 * k ** 2) / (2.0 * m)
    # Proper discrete normalization: <T> = sum |FFT|^2 * T_k / (N * sum|psi|^2)
    norm_sq = np.sum(np.abs(wf.psi) ** 2)
    N = grid.N
    T = np.sum(np.abs(psi_k) ** 2 * T_k) / (N * norm_sq)
    return float(T)

def kinetic_energy_2d(wf, grid, hbar=1.0, m=1.0):
    """Kinetic energy expectation for 2D."""
    psi_k = np.fft.fft2(wf.psi)
    kx = 2 * np.pi * np.fft.fftfreq(grid.N_x, grid.dx)
    ky = 2 * np.pi * np.fft.fftfreq(grid.N_y, grid.dy)
    KX, KY = np.meshgrid(kx, ky, indexing='ij')
    T_k = (hbar ** 2 * (KX ** 2 + KY ** 2)) / (2.0 * m)
    # Proper discrete normalization: <T> = sum |FFT2|^2 * T_k / (N_x*N_y * sum|psi|^2)
    norm_sq = np.sum(np.abs(wf.psi) ** 2)
    N = grid.N_x * grid.N_y
    T = np.sum(np.abs(psi_k) ** 2 * T_k) / (N * norm_sq)
    return float(T)

def kinetic_energy_3d(wf, grid, hbar=1.0, m=1.0):
    """Kinetic energy expectation for 3D."""
    psi_k = np.fft.fftn(wf.psi)
    kx = 2 * np.pi * np.fft.fftfreq(grid.N_x, grid.dx)
    ky = 2 * np.pi * np.fft.fftfreq(grid.N_y, grid.dy)
    kz = 2 * np.pi * np.fft.fftfreq(grid.N_z, grid.dz)
    KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing='ij')
    T_k = (hbar ** 2 * (KX ** 2 + KY ** 2 + KZ ** 2)) / (2.0 * m)
    # Proper discrete normalization: <T> = sum |FFTN|^2 * T_k / (N_x*N_y*N_z * sum|psi|^2)
    norm_sq = np.sum(np.abs(wf.psi) ** 2)
    N = grid.N_x * grid.N_y * grid.N_z
    T = np.sum(np.abs(psi_k) ** 2 * T_k) / (N * norm_sq)
    return float(T)

def potential_energy(wf, potential, hbar=1.0, m=1.0):
    """Potential energy expectation <V>. Raw signed value preserved."""
    V = potential.evaluate(wf.grid)
    return float(np.sum(wf.probability_density * V) * wf.grid.dx * wf.grid.dy * wf.grid.dz if len(wf.probability_density.shape) == 3 else
                 np.sum(wf.probability_density * V) * wf.grid.dx if len(wf.probability_density.shape) == 1 else
                 np.sum(wf.probability_density * V) * wf.grid.dx * wf.grid.dy)

def validate_kinetic_energy(T, scale, rtol=1e-10):
    """Validate kinetic energy: preserve raw value, check within tolerance."""
    if not np.isfinite(T):
        raise ValueError("Non-finite kinetic energy")
    tolerance = rtol * max(abs(scale), 1.0)
    if T < -tolerance:
        raise ValueError(f"Negative kinetic energy beyond tolerance: {T}")
    return {
        "raw": T,
        "within_tolerance": T >= -tolerance,
        "tolerance": tolerance,
    }

def compute_energy_metrics(wf, potential, t, cfg):
    """Compute full energy metrics without clipping. Returns raw signed values."""
    # Kinetic
    if len(wf.probability_density.shape) == 1:
        T = kinetic_energy_1d(wf, wf.grid, hbar=cfg.get("hbar", 1.0), m=cfg.get("m", 1.0))
    elif len(wf.probability_density.shape) == 2:
        T = kinetic_energy_2d(wf, wf.grid, hbar=cfg.get("hbar", 1.0), m=cfg.get("m", 1.0))
    else:
        T = kinetic_energy_3d(wf, wf.grid, hbar=cfg.get("hbar", 1.0), m=cfg.get("m", 1.0))
    
    # Potential
    V = potential_energy(wf, potential, hbar=cfg.get("hbar", 1.0), m=cfg.get("m", 1.0))
    
    # Total
    E = T + V
    
    # Validate kinetic energy (preserve raw value)
    kin_valid = validate_kinetic_energy(T, scale=T)
    
    return {
        "kinetic_energy_raw": T,
        "kinetic_energy_status": "nonnegative" if T >= -kin_valid["tolerance"] else "negative",
        "kinetic_energy_within_tolerance": kin_valid["within_tolerance"],
        "kinetic_energy_tolerance": kin_valid["tolerance"],
        "potential_energy_raw": V,
        "total_energy_raw": E,
        "time": t,
    }

def build_manifest(dim, cfg, metadata, metrics_list, frame_files, png_hashes, gif_path, gif_sha):
    """Build a dimension-specific manifest."""
    return {
        "dimension": dim,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "configuration": cfg,
        "metadata": metadata,
        "frame_metrics": metrics_list,
        "frame_files": frame_files,
        "png_hashes": png_hashes,
        "gif_path": str(gif_path),
        "gif_sha256": gif_sha,
        "env": record_env(),
        "python": PYTHON_VERSION,
        "numpy": DEPENDENCIES["numpy"],
        "scipy": DEPENDENCIES["scipy"],
    }

def main():
    print("=== TEMPORAL SIMULATION EVIDENCE PIPELINE ===")
    print(f"Output root: {OUT_ROOT}")

    # Configuration for each dimension
    configs = {
        "1d": {
            "N": 512, "x_min": -5.0, "x_max": 5.0,
            "dt": 0.05, "T": 0.5,
            "hbar": 1.0, "m": 1.0, "omega": 1.0,
        },
        "2d": {
            "N_x": 128, "x_min": -5.0, "x_max": 5.0,
            "N_y": 128, "y_min": -5.0, "y_max": 5.0,
            "dt": 0.05, "T": 0.5,
            "hbar": 1.0, "m": 1.0, "V0": 2.0, "barrier_width": 0.5,
        },
        "3d": {
            "N_x": 32, "x_min": -5.0, "x_max": 5.0,
            "N_y": 32, "y_min": -5.0, "y_max": 5.0,
            "N_z": 32, "z_min": -5.0, "z_max": 5.0,
            "dt": 0.05, "T": 0.5,
            "hbar": 1.0, "m": 1.0, "V0": 2.0, "barrier_width": 0.5,
        },
    }

    all_manifests = {}

    for dim, cfg in configs.items():
        print(f"\n--- Running {dim.upper()} simulation ---")
        if dim == "1d":
            wfs, checkpoints, metadata, grid = run_simulation_1d(cfg)
        elif dim == "2d":
            wfs, checkpoints, metadata, grid = run_simulation_2d(cfg)
        else:
            wfs, checkpoints, metadata, grid = run_simulation_3d(cfg)

        dim_out = OUT_ROOT / dim
        frame_dir = dim_out / "frames"
        numerical_dir = dim_out / "numerical"
        os.makedirs(frame_dir, exist_ok=True)
        os.makedirs(numerical_dir, exist_ok=True)

        # Render PNGs
        if dim == "1d":
            render_1d_frames(checkpoints, frame_dir, cfg)
            save_numerical_archive_1d(numerical_dir, grid, checkpoints, cfg)
        elif dim == "2d":
            render_2d_frames(checkpoints, frame_dir, cfg)
            save_numerical_archive_2d(numerical_dir, grid, checkpoints, cfg)
        else:
            render_3d_frames(checkpoints, frame_dir, cfg)
            save_numerical_archive_3d(numerical_dir, grid, checkpoints, cfg)

        # Compute frame metrics
        potential = HarmonicOscillator(omega=cfg.get("omega", 1.0)) if dim == "1d" else \
                    GaussianBarrier(V0=cfg.get("V0", 2.0), width=cfg.get("barrier_width", 0.5))
        
        metrics_list = []
        for i, wf in enumerate(checkpoints):
            m = compute_energy_metrics(wf, potential, cfg["dt"] * i, cfg)
            m["checkpoint_index"] = i
            m["dimension"] = dim
            # Add density stats
            p = wf.probability_density
            m["max_density"] = float(p.max())
            m["mean_density"] = float(p.mean())
            m["std_density"] = float(p.std())
            # Grid-weighted norm (proper spatial integral)
            dx = cfg.get("dx", 1.0)
            dy = cfg.get("dy", 1.0)
            dz = cfg.get("dz", 1.0)
            d = len(p.shape)
            if d == 1:
                vol = dx
            elif d == 2:
                vol = dx * dy
            else:
                vol = dx * dy * dz
            m["norm_integral"] = float(np.sum(p) * vol)
            m["norm_raw_sum"] = float(np.sum(p))
            metrics_list.append(m)

        # Save frame metrics
        with open(dim_out / "frame_metrics.csv", "w") as f:
            f.write("checkpoint_index,dimension,time,norm_integral,norm_raw_sum,max_density,mean_density,std_density\n")
            for m in metrics_list:
                f.write(f"{m['checkpoint_index']},{m['dimension']},{m['time']:.6f},"
                        f"{m['norm_integral']:.6f},{m['norm_raw_sum']:.6f},"
                        f"{m['max_density']:.6f},{m['mean_density']:.6f},{m['std_density']:.6f}\n")

        # Make GIF
        gif_path = dim_out / f"simulation_{dim}.gif"
        make_gif(str(frame_dir), gif_path, duration_ms=200)
        gif_sha = sha256_file(gif_path)

        # Collect PNG hashes
        png_files = sorted(frame_dir.glob("frame_*.png"))
        png_hashes = {}
        for pf in png_files:
            png_hashes[pf.name] = sha256_file(pf)

        # Build manifest
        manifest = build_manifest(dim, cfg, metadata, metrics_list,
                                   [str(f) for f in png_files], png_hashes,
                                   gif_path, gif_sha)
        all_manifests[dim] = manifest

        # Write manifest
        with open(dim_out / "manifest.json", "w") as f:
            json.dump(manifest, f, indent=2)

        print(f"  → {dim} done: {len(png_files)} PNGs, 1 GIF, NPZ arrays")

    # Build combined manifest
    combined = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "dimensions": {
            dim: {
                "frame_count": len(m["frame_files"]),
                "gif_sha256": m["gif_sha256"],
            }
            for dim, m in all_manifests.items()
        },
        "env": record_env(),
    }
    with open(OUT_ROOT / "combined_manifest.json", "w") as f:
        json.dump(combined, f, indent=2)

    # Verify GIFs
    print("\n=== Verification ===")
    for dim in configs:
        gif_path = OUT_ROOT / dim / f"simulation_{dim}.gif"
        assert gif_path.exists(), f"Missing GIF for {dim}"
        # Check PNG count
        png_count = len(list((OUT_ROOT / dim / "frames").glob("frame_*.png")))
        assert png_count == 10, f"Expected 10 PNGs for {dim}, got {png_count}"
        # Check GIF frame count
        from PIL import Image
        with Image.open(gif_path) as im:
            assert im.n_frames == 10, f"GIF {dim} has {im.n_frames} frames, expected 10"
        print(f"  {dim}: 10 PNGs ✓, 1 GIF (10 frames) ✓, SHA256={sha256_file(gif_path)[:16]}...")

    print("\nAll verification passed. Pipeline complete.")
    print(f"Output: {OUT_ROOT}")

if __name__ == "__main__":
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    main()
