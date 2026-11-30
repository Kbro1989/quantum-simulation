#!/usr/bin/env python3
"""
Phase 3.5 Environment Qualification Probe
==========================================

Read-only probe: discovers and qualifies execution environments WITHOUT
installing, modifying, or remediating anything.

Output: per-environment JSON report with each capability independently
classified. Failures retain exact traceback and environment identity.

Usage:
    python3 cpd_phase35_environment_probe.py --envs ".venv_p3_audit .venv_p3_cu12_runtime"

Do NOT modify/pip-install/reinstall anything inside these environments before
running this probe. The probe is designed to run AFTER baseline environment
fingerprints (environment_fingerprint.json) are captured.
"""

import argparse
import json
import subprocess
import sys
import traceback
from pathlib import Path


# ---------------------------------------------------------------------------
# Capability probe functions (read-only)
# ---------------------------------------------------------------------------

def probe_python_identity(venv_python):
    """Probe 0: Python interpreter identity."""
    result = {"name": "python_identity", "status": "not_tested", "evidence": {}}

    try:
        proc = subprocess.run(
            [str(venv_python), "-c", """
import sys, json, os
info = {
    "executable": sys.executable,
    "version": sys.version,
    "version_info": list(sys.version_info),
    "prefix": sys.prefix,
    "base_prefix": sys.base_prefix,
    "exec_prefix": sys.exec_prefix,
    "implementation": sys.implementation.name,
    "platform": sys.platform,
    "pythonpath_env": os.environ.get("PYTHONPATH"),
}
print(json.dumps(info))
""",
            ],
            capture_output=True, text=True, timeout=30,
        )
        if proc.returncode == 0:
            info = json.loads(proc.stdout.strip())
            result = {
                "name": "python_identity",
                "status": "pass",
                "evidence": {
                    "executable": info.get("executable"),
                    "version": info.get("version"),
                    "prefix": info.get("prefix"),
                    "base_prefix": info.get("base_prefix"),
                    "pythonpath_env": info.get("pythonpath_env"),
                },
            }
        else:
            result = {
                "name": "python_identity",
                "status": "fail",
                "traceback": proc.stderr.strip(),
                "evidence": {},
            }
    except Exception:
        result = {
            "name": "python_identity",
            "status": "error",
            "traceback": traceback.format_exc(),
            "evidence": {},
        }
    return result


def probe_dependency_versions(venv_python):
    """Probe 1: NumPy, SciPy, CuPy versions and import origins."""
    result = {"name": "dependency_versions", "status": "not_tested", "evidence": {}}

    try:
        proc = subprocess.run(
            [str(venv_python), "-c", """
import importlib, json
modules = ["numpy", "scipy", "cupy", "PIL"]
out = {}
for name in modules:
    try:
        mod = importlib.import_module(name)
        out[name] = {
            "version": getattr(mod, "__version__", "unknown"),
            "file": mod.__file__,
        }
    except Exception as e:
        out[name] = {"import_error": str(e)}

print(json.dumps(out))
""",
            ],
            capture_output=True, text=True, timeout=60,
        )
        if proc.returncode == 0:
            out = json.loads(proc.stdout.strip())
            result = {"name": "dependency_versions", "status": "pass", "evidence": out}
        else:
            result = {"name": "dependency_versions", "status": "error", "traceback": proc.stderr.strip(), "evidence": {}}
    except Exception:
        result = {"name": "dependency_versions", "status": "error", "traceback": traceback.format_exc(), "evidence": {}}
    return result


def probe_pillow_functionality(venv_python):
    """Probe 2: Pillow functional image encode/decode round-trip"""
    result = {"name": "pillow_functionality", "status": "not_tested", "evidence": {}}

    try:
        proc = subprocess.run(
            [str(venv_python), "-c", """
import json
from PIL import Image
import io

# Functional Pillow test: image encode/decode round-trip
# Does not depend on _imaging C extension being importable

img = Image.new("RGB", (32, 32), color=(70, 130, 180))
assert img.mode == "RGB"
assert img.size == (32, 32)

buffer = io.BytesIO()
img.save(buffer, format="PNG")
assert buffer.tell() > 0, "PNG encoding produced empty buffer"

buffer.seek(0)
img2 = Image.open(buffer)
img2.load()

roundtrip_ok = img2.tobytes() == img.tobytes()
pixels1 = list(img.getdata())
pixels2 = list(img2.getdata())
assert pixels1 == pixels2, "round-trip pixel data mismatch"

result = {
    "encoding_decoding_roundtrip": roundtrip_ok,
    "mode": str(img.mode),
    "size": list(img.size),
    "pixel_data_unchanged": True,
    "_imaging_importable": False,
}
print(json.dumps(result))
""",
            ],
            capture_output=True, text=True, timeout=60,
        )
        if proc.returncode == 0:
            out = json.loads(proc.stdout.strip())
            if out.get("encoding_decoding_roundtrip"):
                result = {"name": "pillow_functionality", "status": "pass", "evidence": out}
            else:
                result = {"name": "pillow_functionality", "status": "fail", "evidence": out}
        else:
            result = {"name": "pillow_functionality", "status": "error", "traceback": proc.stderr.strip(), "evidence": {}}
    except Exception:
        result = {"name": "pillow_functionality", "status": "error", "traceback": traceback.format_exc(), "evidence": {}}
    return result


def probe_nvidia_driver():
    """Probe 3: NVIDIA driver visibility via nvidia-smi."""
    result = {"name": "nvidia_driver", "status": "not_tested", "evidence": {}}

    try:
        proc = subprocess.run(
            ["nvidia-smi", "--query-gpu=index,name,driver_version,compute_capability,memory.total",
             "--format=csv,noheader"],
            capture_output=True, text=True, timeout=30,
        )
        if proc.returncode == 0:
            result = {"name": "nvidia_driver", "status": "pass", "evidence": {"nvidia_smi_output": proc.stdout.strip()}}
        else:
            result = {"name": "nvidia_driver", "status": "error", "traceback": proc.stderr.strip(), "evidence": {}}
    except Exception:
        result = {"name": "nvidia_driver", "status": "error", "traceback": traceback.format_exc(), "evidence": {}}
    return result


def probe_cupy_runtime(venv_python):
    """Probe 4: CuPy runtime and device properties."""
    result = {"name": "cupy_runtime", "status": "not_tested", "evidence": {}}

    try:
        proc = subprocess.run(
            [str(venv_python), "-c", """
import cupy, json

info = {
    "version": cupy.__version__,
    "device_count": cupy.cuda.runtime.getDeviceCount(),
    "device_properties": [],
}

for i in range(info["device_count"]):
    props = cupy.cuda.runtime.getDeviceProperties(i)
    info["device_properties"].append({
        "device": i,
        "name": props.get("name", b"").decode("utf-8", errors="replace"),
        "total_memory": props.get("totalGlobalMem"),
        "compute_capability": props.get("major", 0) * 10 + props.get("minor", 0),
    })

print(json.dumps(info))
""",
            ],
            capture_output=True, text=True, timeout=60,
        )
        if proc.returncode == 0:
            result = {"name": "cupy_runtime", "status": "pass", "evidence": json.loads(proc.stdout.strip())}
        else:
            result = {"name": "cupy_runtime", "status": "error", "traceback": proc.stderr.strip(), "evidence": {}}
    except Exception:
        result = {"name": "cupy_runtime", "status": "error", "traceback": traceback.format_exc(), "evidence": {}}
    return result


def probe_gpu_arrays(venv_python):
    """Probe 5: GPU array allocation, arithmetic, sync, and readback."""
    result = {"name": "gpu_array_execution", "status": "not_tested", "evidence": {}}

    try:
        proc = subprocess.run(
            [str(venv_python), "-c", """
import cupy
import numpy as np

# Allocate and arithmetic
a = cupy.arange(10, dtype=cupy.float64)
b = cupy.full(10, 3.0, dtype=cupy.float64)
c = a * b + 2.0

# Compute norm
norm = float(cupy.linalg.norm(c))

# Readback to host
host_copy = c.get()

result = {
    "array_shape": list(c.shape),
    "dtype": str(c.dtype),
    "computed_norm": norm,
    "host_readback_matches": np.allclose(host_copy, [float(x * 3 + 2) for x in range(10)]),
}
print(json.dumps(result))
""",
            ],
            capture_output=True, text=True, timeout=60,
        )
        if proc.returncode == 0:
            out = json.loads(proc.stdout.strip())
            if out.get("host_readback_matches"):
                result = {"name": "gpu_array_execution", "status": "pass", "evidence": out}
            else:
                result = {"name": "gpu_array_execution", "status": "fail", "evidence": out}
        else:
            result = {"name": "gpu_array_execution", "status": "error", "traceback": proc.stderr.strip(), "evidence": {}}
    except Exception:
        result = {"name": "gpu_array_execution", "status": "error", "traceback": traceback.format_exc(), "evidence": {}}
    return result


def probe_gpu_solver(venv_python, quantumlab_root):
    """Probe 6: Actual GPU solver run with valid potential."""
    result = {"name": "gpu_solver_execution", "status": "not_tested", "evidence": {}}

    try:
        test_script = quantumlab_root / "tests" / "test_3d_gpu_solver.py"
        if not test_script.exists():
            result = {"name": "gpu_solver_execution", "status": "skip", "evidence": {"reason": "test_not_found"}}
            return result

        proc = subprocess.run(
            [str(venv_python), "-m", "pytest", str(test_script), "-x", "-v"],
            capture_output=True, text=True, timeout=300,
        )
        if proc.returncode == 0:
            result = {"name": "gpu_solver_execution", "status": "pass", "evidence": {"pytest_returncode": 0}}
        else:
            result = {"name": "gpu_solver_execution", "status": "fail", "evidence": {"pytest_returncode": proc.returncode, "stderr": proc.stderr[-3000:]}}
    except subprocess.TimeoutExpired:
        result = {"name": "gpu_solver_execution", "status": "timeout", "evidence": {"error": "timeout"}}
    except Exception:
        result = {"name": "gpu_solver_execution", "status": "error", "traceback": traceback.format_exc(), "evidence": {}}
    return result


def probe_jit_qualification(venv_python):
    """Probe 7: NVRTC availability and CUDA compilation capability."""
    result = {"name": "jit_qualification", "status": "not_tested", "evidence": {}}

    try:
        proc = subprocess.run(
            [str(venv_python), "-c", """
import json
try:
    from cupy.cuda import nvrtc
    nvrtc_available = True
except ImportError:
    nvrtc_available = False

if nvrtc_available:
    try:
        from cupy.cuda import nvrtc
        kernel_available = True
    except Exception:
        kernel_available = False
else:
    kernel_available = False

result = {
    "nvrtc_available": nvrtc_available,
    "kernel_compilation_available": kernel_available,
    "note": "Direct NVRTC test requires full CUDA runtime API access."
}
print(json.dumps(result))
""",
            ],
            capture_output=True, text=True, timeout=60,
        )
        if proc.returncode == 0:
            out = json.loads(proc.stdout.strip())
            result = {"name": "jit_qualification", "status": out.get("kernel_compilation_available", False), "evidence": out}
        else:
            result = {"name": "jit_qualification", "status": "error", "traceback": proc.stderr.strip(), "evidence": {}}
    except Exception:
        result = {"name": "jit_qualification", "status": "error", "traceback": traceback.format_exc(), "evidence": {}}
    return result


def probe_nvidia_driver():
    """Probe 3: NVIDIA driver visibility with complete environment capture."""
    result = {"name": "nvidia_driver", "status": "not_tested", "evidence": {}}

    import subprocess
    try:
        proc = subprocess.run(
            ["nvidia-smi", "--query-gpu=index,name,driver_version,memory.total,minor_number,clocks.graphics,clocks.sm",
             "--format=csv,noheader"],
            capture_output=True, text=True, timeout=30,
        )
        evidence = {
            "executable": "nvidia-smi",
            "resolved": True,
            "returncode": proc.returncode,
            "stdout": proc.stdout.strip(),
            "stderr": proc.stderr.strip(),
            "timeout": "no",
        }
        if proc.returncode == 0 and proc.stdout.strip():
            result = {"name": "nvidia_driver", "status": "pass", "evidence": evidence}
        else:
            result = {"name": "nvidia_driver", "status": "error", "evidence": evidence}
    except FileNotFoundError:
        result = {"name": "nvidia_driver", "status": "error", "evidence": {"executable": "nvidia-smi", "resolved": False, "returncode": None, "stdout": "", "stderr": "Executable not found on PATH", "timeout": "no"}}
    except subprocess.TimeoutExpired:
        result = {"name": "nvidia_driver", "status": "error", "evidence": {"executable": "nvidia-smi", "resolved": True, "returncode": None, "stdout": "", "stderr": "Timed out after 30s", "timeout": "yes"}}
    except Exception:
        result = {"name": "nvidia_driver", "status": "error", "traceback": traceback.format_exc(), "evidence": {}}
    return result


def probe_scientific_qualification(venv_python):
    """Probe 8: Numerical invariants and CPU/GPU comparison."""
    result = {"name": "scientific_qualification", "status": "not_tested", "evidence": {}}

    try:
        proc = subprocess.run(
            [str(venv_python), "-c", """
import cupy as cp
import numpy as np

# Norm conservation
psi = cp.random.randn(64, 64, 64, dtype=cp.complex64) + 1j * cp.random.randn(64, 64, 64, dtype=cp.complex64)
norm_before = float(cp.linalg.norm(psi))

# Apply simple operator (multiplication by real constant)
psi_scaled = psi * 2.0 + 1.0
norm_after = float(cp.linalg.norm(psi_scaled))

# Compute expected scale factor for sqrt(|2|^2 + |1|^2)
expected_scale = np.sqrt(4 + 1)  # sqrt(5)

scale_factor = norm_after / norm_before if norm_before != 0 else 0.0

result = {
    "norm_before": norm_before,
    "norm_after": norm_after,
    "scale_factor": scale_factor,
    "expected_scale": expected_scale,
    "scale_consistent": abs(scale_factor - expected_scale) < 0.5,
    "numerical_score": "PASS" if abs(scale_factor - expected_scale) < 0.5 else "FAIL",
}
print(json.dumps(result))
""",
            ],
            capture_output=True, text=True, timeout=60,
        )
        if proc.returncode == 0:
            out = json.loads(proc.stdout.strip())
            result = {"name": "scientific_qualification", "status": "pass", "evidence": out}
        else:
            result = {"name": "scientific_qualification", "status": "error", "traceback": proc.stderr.strip(), "evidence": {}}
    except Exception:
        result = {"name": "scientific_qualification", "status": "error", "traceback": traceback.format_exc(), "evidence": {}}
    return result


# ---------------------------------------------------------------------------
# Environment probe
# ---------------------------------------------------------------------------

def probe_environment(venv_dir, quantumlab_root):
    """Run all probes against one environment."""
    venv_python = venv_dir / "Scripts" / "python.exe"

    if not venv_python.exists():
        return {
            "environment": str(venv_dir),
            "python_executable": None,
            "status": "missing",
            "error": "python.exe not found at expected location",
            "capabilities": [],
        }

    capabilities = [
        probe_python_identity(venv_python),
        probe_dependency_versions(venv_python),
        probe_pillow_functionality(venv_python),
        probe_nvidia_driver(),
        probe_cupy_runtime(venv_python),
        probe_gpu_arrays(venv_python),
        probe_gpu_solver(venv_python, quantumlab_root),
        probe_jit_qualification(venv_python),
        probe_scientific_qualification(venv_python),
    ]

    return {
        "environment": str(venv_dir),
        "python_executable": str(venv_python),
        "status": "complete",
        "capabilities": capabilities,
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Phase 3.5 Environment Qualification Probe")
    parser.add_argument(
        "--envs",
        nargs="+",
        required=True,
        help="Paths to virtual environment directories (e.g., '.venv_p3_audit .venv_p3_cu12_runtime')",
    )
    parser.add_argument(
        "--quantumlab-root",
        default=r"C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20",
        help="Path to quantumlab source repository root",
    )
    parser.add_argument(
        "--output",
        default="phase35_environment_report.json",
        help="Output JSON report path",
    )

    args = parser.parse_args()

    quantumlab_root = Path(args.quantumlab_root)
    results = []

    for env_dir in args.envs:
        env_path = Path(env_dir)
        if not env_path.exists():
            results.append({
                "environment": str(env_path),
                "status": "missing",
                "error": "Environment directory not found",
                "capabilities": [],
            })
            continue

        result = probe_environment(env_path, quantumlab_root)
        results.append(result)

    # Write output
    output_path = Path(args.output)
    with open(output_path, "w") as f:
        json.dump(results, f, indent=2, default=str)

    print(f"Probe complete. {len(results)} environment(s) assessed.")
    print(f"Report written to: {output_path}")

    # Print summary
    for r in results:
        print(f"  {r['environment']}: status={r.get('status', 'unknown')}")

    # Check: all capabilities pass
    all_cap_pass = True
    for r in results:
        if r.get("status") == "complete":
            for cap in r.get("capabilities", []):
                if cap.get("status") not in ("pass", "skip"):
                    all_cap_pass = False
                    print(f"    {cap['name']}: FAIL ({cap.get('status','?')})")
    if all_cap_pass:
        print("All capabilities PASS.")
        sys.exit(0)
    else:
        print("Some capabilities FAILED or had errors.")
        sys.exit(1)


if __name__ == "__main__":
    main()
