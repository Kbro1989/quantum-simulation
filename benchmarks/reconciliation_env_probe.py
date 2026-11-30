import sys
import os
import site
import json
import hashlib
import subprocess

info = {}
info["python_executable"] = sys.executable
info["python_version"] = sys.version
info["sys_prefix"] = sys.prefix
info["sys_base_prefix"] = sys.base_prefix
info["user_site_packages"] = site.getusersitepackages()
try:
    info["site_packages"] = site.getsitepackages()
except AttributeError:
    info["site_packages"] = None

# Environment variables
env_vars = ["CUDA_PATH", "CUDA_HOME", "CUDA_ROOT", "PATH", "PYTHONPATH", "PYTHONUTF8"]
info["environment_variables"] = {k: os.environ.get(k) for k in env_vars}

# Pip list
res = subprocess.run([sys.executable, "-m", "pip", "list", "--format=json"], capture_output=True, text=True)
info["installed_packages"] = json.loads(res.stdout) if res.returncode == 0 else []

# Check editable packages / production shared path
quantumlab_entry = next((p for p in info["installed_packages"] if p.get("name") == "quantumlab"), None)
info["quantumlab_package_entry"] = quantumlab_entry

# GPU / CUDA information
import cupy as cp
info["cupy_version"] = cp.__version__
info["cuda_driver_version"] = int(cp.cuda.runtime.driverGetVersion())
info["cuda_runtime_version"] = int(cp.cuda.runtime.runtimeGetVersion())
info["cuda_path"] = cp.cuda.get_cuda_path()

props = cp.cuda.runtime.getDeviceProperties(0)
info["gpu_device"] = {
    "name": props["name"].decode(errors="replace"),
    "compute_capability": f"{props['major']}.{props['minor']}",
    "total_global_mem_bytes": props["totalGlobalMem"],
    "total_global_mem_mb": props["totalGlobalMem"] / 1e6,
    "multi_processor_count": props["multiProcessorCount"]
}

# Dynamic libraries locations
from cuda.pathfinder import load_nvidia_dynamic_lib
libs = ["nvrtc", "cufft", "cudart"]
info["cuda_libraries"] = {}
for lib in libs:
    try:
        obj = load_nvidia_dynamic_lib(lib)
        info["cuda_libraries"][lib] = {
            "abs_path": obj.abs_path,
            "found_via": obj.found_via,
            "exists": os.path.exists(obj.abs_path)
        }
    except Exception as e:
        info["cuda_libraries"][lib] = {"error": str(e)}

out_path = "benchmarks/reconciliation_env_inventory_2026-11-26.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(info, f, indent=2)

sha = hashlib.sha256(open(out_path, "rb").read()).hexdigest()
print(f"Inventory written to {out_path}")
print(f"SHA256: {sha}")
