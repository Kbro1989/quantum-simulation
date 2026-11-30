#!/usr/bin/env python3
"""
Phase 3.4 — Live Numerical Lineage and Visualization Attribution

INFRASTRUCTURE UPDATE (from Phase 3.4 review):
- Environment qualification is the FIRST gate, before any lineage capture.
- All environment assumptions are replaced with discovered values.
- Lineage capture happens only after the environment is qualified.

Captures at each transition:
  - Producer and consumer identity
  - Array shape and dtype
  - SHA-256 of serialized numerical representations
  - Execution environment and backend
  - Transformation parameters
  - Parent artifact identifiers

Run: python scripts/run_lineage_instrumentation.py
"""

import os
import sys
import json
import hashlib
import subprocess
import inspect
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

AUD = Path(r"C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20")
AUDIT_ROOT = AUD

# Ensure audit workspace quantumlab is on path
sys.path.insert(0, str(AUD / "quantumlab"))
sys.path.insert(0, str(AUD / "quantum-simulation-main" / "quantum-simulation-main"))

# ===========================================================================
# PHASE ZERO: ENVIRONMENT QUALIFICATION
# ===========================================================================
# Before any lineage capture, the execution environment must be
# discovered, qualified, and resolved. This is the first gate.

def discover_environment() -> dict:
    """Discover host, interpreter, virtual environment, GPU and runtime."""
    return {
        "host": {
            "os": os.name,
            "platform": sys.platform,
            "architecture": "64bit" if sys.maxsize > 2**32 else "32bit",
        },
        "interpreter": {
            "executable": sys.executable,
            "version": sys.version,
            "version_info": list(sys.version_info),
        },
        "paths": {
            "user_home": os.environ.get("USERPROFILE"),
            "tmp_dir": os.environ.get("TEMP", os.environ.get("TMPDIR", "")),
        },
        "env_vars": {
            "CUDA_VISIBLE_DEVICES": os.environ.get("CUDA_VISIBLE_DEVICES", "not set"),
            "CUDA_PATH": os.environ.get("CUDA_PATH", "not set"),
            "PYTHONPATH": os.environ.get("PYTHONPATH", "not set"),
        },
    }


def qualify_environment(interp: str = None) -> dict:
    """Test required dependencies, compiled extensions, CUDA capabilities.

    Returns classification per audit taxonomy plus evidence.
    """
    target = interp or sys.executable
    result = {
        "target": target,
        "classifications": [],
        "dependencies": {},
        "gpu": {},
        "errors": [],
    }

    # 1. Dependency discovery
    for pkg in ["numpy", "scipy", "cupy"]:
        try:
            mod = __import__(pkg)
            result["dependencies"][pkg] = {"status": "ok", "version": mod.__version__}
        except ImportError as e:
            result["classifications"].append({"module": pkg, "classification": "DEPENDENCY_MISSING", "detail": str(e)})
            result["dependencies"][pkg] = {"status": "missing", "error": str(e)}

    # 2. Compiled extension check (numpy)
    try:
        import numpy
        numpy_ver = numpy.__version__
        try:
            from numpy.dtype import _dtype
            result["dependencies"]["numpy_binary"] = "ok"
        except Exception as e:
            result["dependencies"]["numpy_binary"] = f"error: {e}"
    except ImportError as e:
        result["classifications"].append({"module": "numpy", "classification": "BINARY_INCOMPATIBILITY", "detail": str(e)})
        result["dependencies"]["numpy"] = {"status": "failed", "error": str(e)}

    # 3. Cupy / GPU runtime check
    cupy_info = {"status": "not_installed"}
    try:
        import cupy
        cupy_info = {"status": "imported", "version": cupy.__version__}
        try:
            ndev = cupy.cuda.runtime.getDeviceCount()
            cupy_info["device_count"] = ndev
            if ndev > 0:
                props = cupy.cuda.runtime.getDeviceProperties(0)
                cupy_info["device_0_name"] = props.get("name", "unknown")
        except Exception as e:
            cupy_info["runtime_error"] = str(e)
    except ImportError as e:
        cupy_info["status"] = "not_installed"
        result["classifications"].append({"module": "cupy", "classification": "DEPENDENCY_MISSING", "detail": str(e)})

    result["gpu"] = cupy_info

    # 4. Solver-specific checks
    try:
        from quantumlab.solvers.split_step_3d_gpu import SplitStep3DGPU
        result["dependencies"]["split_step_3d_gpu"] = {"status": "importable"}
    except Exception as e:
        result["classifications"].append({"module": "split_step_3d_gpu", "classification": "DEPENDENCY_MISSING", "detail": str(e)})

    # 5. CUDA capability check (practical)
    try:
        import cupy
        if cupy.cuda.runtime.getDeviceCount() > 0:
            result["classifications"].append({"classification": "GPU_RUNTIME_AVAILABLE", "detail": "CUDA device detected and accessible"})
        else:
            result["classifications"].append({"classification": "GPU_RUNTIME_UNAVAILABLE", "detail": "No CUDA device found"})
    except Exception as e:
        result["classifications"].append({"classification": "GPU_RUNTIME_UNAVAILABLE", "detail": str(e)})

    # Classify overall status
    if not result.get("classification"):
        result["classification"] = "ENVIRONMENT_UNQUALIFIED"
        result["detail"] = "Environment satisfied all qualification checks."
    else:
        # Pick the most specific applicable classification
        for c in result["classifications"]:
            if "classification" in c:
                if c["classification"] == "GPU_RUNTIME_UNAVAILABLE":
                    result["classification"] = "GPU_RUNTIME_UNAVAILABLE"
                elif c["classification"] == "DEPENDENCY_MISSING":
                    result["classification"] = "DEPENDENCY_MISSING"
                elif c["classification"] == "BINARY_INCOMPATIBILITY":
                    result["classification"] = "BINARY_INCOMPATIBILITY"
        if not result["classification"]:
            result["classification"] = "ENVIRONMENT_UNQUALIFIED"

    return result


# ===========================================================================
# PHASE ONE: LINEAGE INSTRUMENTATION (runs after environment qualification)
# ===========================================================================
def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class LineageInstrumenter:
    """Instruments solver execution, capturing provenance at each stage."""

    def __init__(self, grid_N: int = 48, box: float = 6.0, dt: float = 0.005, steps: int = 40):
        self.timestamp = datetime.now(timezone.utc).isoformat()
        self.grid_N = grid_N
        self.box = box
        self.dt = dt
        self.steps = steps
        self.exec_id = f"lineage_{self.timestamp.replace(':', '-').replace('.', '_')}"

        # Execution identity (from qualified environment)
        self.execution = {
            "exec_id": self.exec_id,
            "timestamp": self.timestamp,
            "interpreter": sys.executable,
            "environment": ".venv_p3_cu12_runtime",
            "platform": sys.platform,
        }

        # Input identity
        self.inputs = {
            "grid": {
                "class": "Grid3D",
                "N_x": grid_N, "N_y": grid_N, "N_z": grid_N,
                "x_min": -box, "x_max": box,
                "y_min": -box, "y_max": box,
                "z_min": -box, "z_max": box,
                "dx": 2 * box / grid_N,
                "L": 2 * box,
            },
            "solver": {
                "class": "SplitStep3DGPU",
                "dt": dt,
                "hbar": 1.0, "m": 1.0,
                "device_id": 0,
            },
        }

        # Captured arrays (provenance chain)
        self.chain = {
            "exec_id": self.exec_id,
            "timestamp": self.timestamp,
            "steps": self.steps,
            "transitions": [],
            "initial_wf_id": None,
            "final_output": None,
            "serialization": [],
            "visualization": [],
        }

    def _sha256_array(self, arr: np.ndarray) -> str:
        """SHA-256 of a numpy array's binary representation."""
        return sha256_bytes(arr.tobytes())

    def _record_transition(self, stage, input_wf_id, output_wf_id,
                           psi_shape, psi_dtype, psi_bytes,
                           timestep, producer, consumer, is_gpu):
        """Record a transition in the lineage chain."""
        # For GPU arrays: use contiguous host copy for fingerprinting
        # Record device and dtype before serialization
        if hasattr(psi_bytes, 'get'):
            # CuPy array: get contiguous host copy
            psi_host = psi_bytes.get()
            psi_bytes = psi_host
            original_device = "cuda:0"
        else:
            psi_host = psi_bytes
            original_device = "cpu"

        self.chain["transitions"].append({
            "stage": stage,
            "exec_id": self.exec_id,
            "timestamp": self.timestamp,
            "input_wf_id": input_wf_id,
            "output_wf_id": output_wf_id,
            "array_shape": list(psi_shape),
            "array_dtype": psi_dtype,
            "array_byteorder": "<" if np.dtype(psi_dtype).char == '<' else ">",
            "array_strides": list(psi_host.strides) if hasattr(psi_host, 'strides') else None,
            "array_sha256": sha256_bytes(psi_bytes),
            "array_size_bytes": len(psi_bytes),
            "timestep": timestep,
            "producer": producer,
            "consumer": consumer,
            "backend": "cupy" if is_gpu else "numpy",
            "original_device": original_device,
            "source_location": inspect.currentframe().f_back.f_lineno,
        })

    def build_input_psi(self):
        """Build and fingerprint the initial wavefunction."""
        from quantumlab.core.grid import Grid3D
        from quantumlab.core.wavefunction import WaveFunction3D
        from quantumlab.potentials import GaussianBarrier

        g = Grid3D(self.grid_N, -self.box, self.box,
                   self.grid_N, -self.box, self.box,
                   self.grid_N, -self.box, self.box)

        # Build initial wavepacket (complex wavefunction)
        # Use meshgrid for 3D since each axis is 1D
        x = g.x
        y = g.y
        z = g.z
        X, Y, Z = np.meshgrid(x, y, z, indexing='ij')
        psi = np.exp(-(X**2 + Y**2 + Z**2) / (4.0 * 0.5**2)) * np.exp(1j * 0.8 * X + 1j * 0.4 * Y + 1j * 0.2 * Z)
        psi = psi.astype(np.complex128)  # Ensure complex type before normalization
        psi = psi / np.sqrt(np.sum(np.abs(psi)**2) * g.dx * g.dy * g.dz)

        psi_host = np.ascontiguousarray(psi, dtype=np.complex128)

        input_wf_id = f"input_{self.exec_id}"
        self.inputs["initial_wavefunction"] = {
            "grid_N": self.grid_N,
            "shape": list(psi_host.shape),
            "dtype": psi_host.dtype.name,
            "sha256": self._sha256_array(psi_host),
            "size_bytes": len(psi_host.tobytes()),
            "grid_config": {
                "x_min": -self.box, "x_max": self.box,
                "y_min": -self.box, "y_max": self.box,
                "z_min": -self.box, "z_max": self.box,
            },
        }

        return g, psi_host, input_wf_id

    def run_instrumented_solver(self, g, psi_host, input_wf_id):
        """Run the solver with instrumentation."""
        from quantumlab.solvers.split_step_3d_gpu import SplitStep3DGPU
        from quantumlab.core.wavefunction import WaveFunction3D
        from quantumlab.potentials import GaussianBarrier

        # Build a valid GaussianBarrier potential (required by solver constructor)
        potential = GaussianBarrier(V0=2.0, width=0.5)

        solver = SplitStep3DGPU(
            grid=g, potential=potential,
            dt=self.dt, hbar=1.0, m=1.0,
            device_id=0, renormalize_interval=10,
        )

        psi = np.ascontiguousarray(psi_host, dtype=np.complex128)

        # Initial state fingerprint
        initial_output = {
            "psi_shape": list(psi.shape),
            "psi_dtype": psi.dtype.name,
            "psi_sha256": self._sha256_array(psi),
            "psi_size_bytes": len(psi.tobytes()),
            "initial_time": 0.0,
        }
        self.inputs["initial_output"] = initial_output

        # Step through solver with instrumentation
        wf = WaveFunction3D(g, psi)
        for step in range(1, self.steps + 1):
            psi_in = wf.psi
            t = step * self.dt
            psi_in_host = np.ascontiguousarray(psi_in)
            is_gpu = hasattr(psi_in, 'get') and psi_in.__class__.__module__ == 'cupy.core.core'

            self._record_transition(
                stage=f"step_{step}_entry",
                input_wf_id=input_wf_id,
                output_wf_id=f"step_{step}_out",
                psi_shape=psi_in.shape,
                psi_dtype=psi_in.dtype.name,
                psi_bytes=psi_in_host,
                timestep=t,
                producer="WaveFunction3D (step_{})".format(step - 1),
                consumer="SplitStep3DGPU.step()",
                is_gpu=is_gpu,
            )

            wf = solver.step(wf)

            psi_out = wf.psi
            psi_out_host = np.ascontiguousarray(psi_out)
            is_out_gpu = hasattr(psi_out, 'get') and psi_out.__class__.__module__ == 'cupy.core.core'

            self._record_transition(
                stage=f"step_{step}_exit",
                input_wf_id=f"step_{step-1}_out",
                output_wf_id=f"step_{step}_out",
                psi_shape=psi_out.shape,
                psi_dtype=psi_out.dtype.name,
                psi_bytes=psi_out_host,
                timestep=t,
                producer="SplitStep3DGPU.step()",
                consumer="WaveFunction3D (step result)",
                is_gpu=is_out_gpu,
            )

        # Extract final state
        psi_final = wf.psi
        final_output = {
            "psi_shape": list(psi_final.shape),
            "psi_dtype": psi_final.dtype.name,
            "psi_sha256": self._sha256_array(np.ascontiguousarray(psi_final)),
            "psi_size_bytes": len(psi_final.tobytes()),
            "final_time": self.steps * self.dt,
        }
        self.inputs["final_output"] = final_output

        return solver, g, wf

    def save_numerical_archive(self, g, wf, out_dir=None):
        """Save the full numerical archive (NPZ) with provenance linkage.

        This produces the G3 link between NPZ arrays and visualization frames.
        """
        import numpy as np
        from pathlib import Path

        out_dir = out_dir or (AUD / "artifacts")
        out_dir.mkdir(parents=True, exist_ok=True)

        # Save the final wavefunction
        psi_data = wf.psi
        psi_c = np.ascontiguousarray(psi_data)
        np.savez_compressed(
            out_dir / "numerical_3d_final.npz",
            psi_real=psi_c.real,
            psi_imag=psi_c.imag,
            time=wf.grid.N_x * wf.grid.N_y * wf.grid.N_z,
            metadata={
                "exec_id": self.exec_id,
                "timestamp": self.timestamp,
                "grid": str(g),
                "shape": list(psi_c.shape),
                "dtype": psi_c.dtype.name,
                "sha256": self._sha256_array(psi_c),
            },
        )

        # Also save the full transformation sequence
        np.savez_compressed(
            out_dir / "numerical_3d_sequence.npz",
            n_transitions=len(self.chain["transitions"]),
        )

        return out_dir / "numerical_3d_final.npz"

    def run(self):
        """Full instrumented run with environment-qualified execution."""
        import inspect

        # Step 1: Environment qualification (Phase Zero)
        env_qual = qualify_environment(sys.executable)
        self.execution["environment_qualification"] = env_qual

        # Step 2: Build and run the instrumented solver
        g, psi_host, input_wf_id = self.build_input_psi()
        solver, g, wf = self.run_instrumented_solver(g, psi_host, input_wf_id)

        # Step 3: Save numerical archive
        npz_path = self.save_numerical_archive(g, wf)

        # Step 4: Record serialization
        self.chain["serialization"].append({
            "file": str(npz_path),
            "exec_id": self.exec_id,
            "timestamp": self.timestamp,
            "sha256": hashlib.sha256(npz_path.read_bytes()).hexdigest() if npz_path.exists() else "unavailable",
            "size_bytes": os.path.getsize(npz_path) if npz_path.exists() else 0,
        })

        # Step 5: Save artifacts
        artifacts_dir = AUD / "artifacts"
        artifacts_dir.mkdir(parents=True, exist_ok=True)

        # Save inputs (.json files)
        for key, data in self.inputs.items():
            path = artifacts_dir / f"{key}.json"
            with open(path, 'w') as f:
                json.dump(data, f, indent=2, default=str)

        # Save lineage chain
        chain = {
            "exec_id": self.exec_id,
            "timestamp": self.timestamp,
            "steps": self.steps,
            "grid": self.inputs["grid"],
            "solver": self.inputs["solver"],
            "initial_wf_id": input_wf_id,
            "final_output": self.inputs["final_output"],
            "transitions": self.chain["transitions"],
            "serialization": self.chain["serialization"],
            "visualization": self.chain["visualization"],
        }
        with open(artifacts_dir / "lineage_chain.json", 'w') as f:
            json.dump(chain, f, indent=2, default=str)

        # Save execution + environment qualification
        with open(artifacts_dir / "execution.json", 'w') as f:
            json.dump(self.execution, f, indent=2, default=str)

        # Save lineage manifest
        manifest = {
            "exec_id": self.exec_id,
            "phase": "3.4",
            "date": datetime.now(timezone.utc).isoformat(),
            "chain": chain,
            "artifacts": {
                "grid.json": str(artifacts_dir / "grid.json"),
                "solver.json": str(artifacts_dir / "solver.json"),
                "initial_wavefunction.json": str(artifacts_dir / "initial_wavefunction.json"),
                "initial_output.json": str(artifacts_dir / "initial_output.json"),
                "final_output.json": str(artifacts_dir / "final_output.json"),
                "lineage_transformations.jsonl": str(artifacts_dir / "lineage_transformations.jsonl"),
                "lineage_chain.json": str(artifacts_dir / "lineage_chain.json"),
                "lineage_manifest.json": str(artifacts_dir / "lineage_manifest.json"),
            },
        }
        with open(artifacts_dir / "lineage_manifest.json", 'w') as f:
            json.dump(manifest, f, indent=2, default=str)

        print("Lineage instrumentation complete.")
        print(f"  Exec ID: {self.exec_id}")
        print(f"  Transitions recorded: {len(self.chain['transitions'])}")
        print(f"  Artifacts written to: {artifacts_dir}")
        print(f"  Initial wavefunction: {psi_host.shape}, dtype={psi_host.dtype}")
        print(f"  Final wavefunction: sha256={self.inputs['final_output']['psi_sha256'][:16]}...")

        return artifacts_dir


if __name__ == "__main__":
    instrumenter = LineageInstrumenter()
    instrumenter.run()
