"""
Priority 3 GPU capability, isolation, and execution probe.
Run from a neutral working directory (e.g., C:\\Users\\krist) so CWD never
masks package resolution. Never treats CPU fallback as GPU success.
"""
import importlib.metadata
import importlib.util
import json
import os
import site
import sys
import traceback
from pathlib import Path


def safe_call(fn):
    try:
        return {"ok": True, "result": fn()}
    except Exception as exc:
        return {
            "ok": False,
            "error_type": type(exc).__name__,
            "error": str(exc),
            "traceback": traceback.format_exc(),
        }


def main():
    out_path = Path(sys.argv[1])
    repo_root = Path(r"C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20")
    prod_root = Path(r"C:\Users\krist\Desktop\quantum-simulation-main\quantum-simulation-main")

    report = {
        "cwd": os.getcwd(),
        "python_executable": sys.executable,
        "python_version": sys.version,
        "sys_prefix": sys.prefix,
        "sys_base_prefix": sys.base_prefix,
        "enable_user_site": site.ENABLE_USER_SITE,
        "pythonnousersite_env": os.environ.get("PYTHONNOUSERSITE"),
        "sys_path": sys.path,
    }

    # 1. QuantumLab import & editable-origin verification
    def check_quantumlab_origin():
        import quantumlab
        dist = importlib.metadata.distribution("quantumlab")
        direct_url = dist.read_text("direct_url.json")
        ql_file = str(Path(quantumlab.__file__).resolve())
        return {
            "version": getattr(quantumlab, "__version__", None),
            "dist_version": dist.version,
            "file": ql_file,
            "points_to_audit_repo": ql_file.lower().startswith(str(repo_root).lower()),
            "points_to_production_repo": ql_file.lower().startswith(str(prod_root).lower()),
            "direct_url": json.loads(direct_url) if direct_url else None,
        }

    report["quantumlab_origin"] = safe_call(check_quantumlab_origin)

    # 2. CuPy distribution & CUDA packages check
    def check_distributions():
        dists = {}
        for name in [
            "cupy",
            "cupy-cuda12x",
            "cupy-cuda13x",
            "cuda-pathfinder",
            "cuda-toolkit",
            "nvidia-cuda-runtime",
            "nvidia-cuda-nvrtc",
            "nvidia-cufft",
            "nvidia-nvjitlink",
            "numpy",
            "scipy",
            "matplotlib",
            "pyyaml",
            "pytest",
        ]:
            try:
                d = importlib.metadata.distribution(name)
                dists[name] = d.version
            except importlib.metadata.PackageNotFoundError:
                dists[name] = None
        return dists

    report["distributions"] = check_distributions()

    # 3. CuPy import & GPU device detection
    def check_cupy_detection():
        import cupy as cp
        cnt = int(cp.cuda.runtime.getDeviceCount())
        props = cp.cuda.runtime.getDeviceProperties(0) if cnt > 0 else {}
        drv = int(cp.cuda.runtime.driverGetVersion())
        rt = int(cp.cuda.runtime.runtimeGetVersion())
        return {
            "cupy_version": cp.__version__,
            "cupy_file": cp.__file__,
            "device_count": cnt,
            "device_name": props.get("name", b"").decode(errors="replace") if cnt > 0 else None,
            "compute_capability": f"{props.get('major')}.{props.get('minor')}" if cnt > 0 else None,
            "driver_version": drv,
            "runtime_version": rt,
            "cuda_path": cp.cuda.get_cuda_path(),
        }

    report["cupy_detection"] = safe_call(check_cupy_detection)

    # 4. CUDA dynamic libraries (cuda.pathfinder + ctypes check)
    def check_cuda_libs():
        from cuda.pathfinder import load_nvidia_dynamic_lib
        out = {}
        for lib in ("cudart", "nvrtc", "cufft", "cublas", "nvjitlink"):
            try:
                obj = load_nvidia_dynamic_lib(lib)
                out[lib] = {
                    "ok": True,
                    "abs_path": obj.abs_path,
                    "found_via": obj.found_via,
                    "exists": os.path.exists(obj.abs_path),
                }
            except Exception as exc:
                out[lib] = {"ok": False, "error_type": type(exc).__name__, "error": str(exc)}
        return out

    report["cuda_dynamic_libs"] = safe_call(check_cuda_libs)

    # 5. Basic GPU array allocation / kernel without NVRTC? (cupy.arange / sum)
    def check_basic_array_ops():
        import cupy as cp
        a = cp.array([1.0, 2.0, 3.0, 4.0], dtype=cp.float64)
        b = a * 2.0 + 1.0
        cp.cuda.Stream.null.synchronize()
        return {
            "type_a": str(type(a)),
            "is_ndarray_gpu": isinstance(a, cp.ndarray),
            "result": cp.asnumpy(b).tolist(),
        }

    report["basic_gpu_array_ops"] = safe_call(check_basic_array_ops)

    # 6. NVRTC version & JIT RawKernel compilation + execution
    def check_nvrtc_rawkernel():
        import cupy as cp
        nvrtc_ver = cp.cuda.nvrtc.getVersion()
        src = r"""
        extern "C" __global__ void add_one(double* x, int n) {
            int i = blockDim.x * blockIdx.x + threadIdx.x;
            if (i < n) x[i] += 1.0;
        }
        """
        k = cp.RawKernel(src, "add_one")
        a = cp.zeros(16, dtype=cp.float64)
        k((1,), (16,), (a, 16))
        cp.cuda.Stream.null.synchronize()
        return {
            "nvrtc_version": list(nvrtc_ver),
            "kernel_result_first4": cp.asnumpy(a[:4]).tolist(),
        }

    report["nvrtc_jit_rawkernel"] = safe_call(check_nvrtc_rawkernel)

    # 7. cuFFT execution (cupy.fft + cupyx.scipy.fft)
    def check_cufft():
        import cupy as cp
        import cupyx.scipy.fft as cp_fft
        import numpy as np
        arr = cp.array([1.0 + 0j, 2.0 + 0j, 3.0 + 0j, 4.0 + 0j], dtype=cp.complex128)
        f1 = cp.fft.fftn(arr)
        f2 = cp_fft.fftn(arr, overwrite_x=False)
        cp.cuda.Stream.null.synchronize()
        return {
            "cupy_fft_is_gpu": isinstance(f1, cp.ndarray),
            "cupyx_fft_is_gpu": isinstance(f2, cp.ndarray),
            "max_diff_vs_numpy": float(np.max(np.abs(cp.asnumpy(f2) - np.fft.fftn(np.array([1.0, 2.0, 3.0, 4.0], dtype=np.complex128))))),
        }

    report["cufft_execution"] = safe_call(check_cufft)

    # 8. QuantumLab backend contract: cupy_available(), get_backend('cupy'), SplitOperatorSolver
    def check_quantumlab_backends():
        from quantumlab.core.grid import Grid3D
        from quantumlab.core.wavefunction import WaveFunction3D
        from quantumlab.potentials.barriers import Gaussian3DBarrier
        from quantumlab.solvers.backends import cupy_available, get_backend
        from quantumlab.solvers.split_operator import SplitOperatorSolver
        from quantumlab.solvers.split_step_3d import SplitStep3DSolver
        from quantumlab.solvers.split_step_3d_gpu import SplitStep3DGPU
        import numpy as np

        avail = cupy_available()
        be_auto = get_backend("auto")
        be_cupy = get_backend("cupy")

        grid = Grid3D(16, -6.0, 6.0, 16, -6.0, 6.0, 16, -6.0, 6.0)
        wf0 = WaveFunction3D.gaussian(grid, 0.0, 0.0, 0.0, 0.5, 0.0, 0.0, 1.0, 1.0, 1.0)
        pot = Gaussian3DBarrier(V0=5.0, width=2.0)

        cpu_out = SplitOperatorSolver(grid, pot, 0.01, backend="numpy").evolve(wf0, 5)
        gpu_solver = SplitOperatorSolver(grid, pot, 0.01, backend="cupy")
        gpu_out = gpu_solver.evolve(wf0, 5)
        rel_err_splitop = float(np.linalg.norm(cpu_out.psi - gpu_out.psi) / (np.linalg.norm(cpu_out.psi) + 1e-30))

        # SplitStep3DGPU contract (must NOT silently fall back to scipy-cpu!)
        s3d_cpu = SplitStep3DSolver(grid, pot, dt=0.01)
        wf_c = wf0
        for _ in range(5):
            wf_c = s3d_cpu.step(wf_c)

        s3d_gpu = SplitStep3DGPU(grid, pot, dt=0.01)
        s3d_gpu_out = s3d_gpu.step_sequence(wf0, steps=5)
        rel_err_3dgpu = float(np.linalg.norm(wf_c.psi - s3d_gpu_out.psi) / (np.linalg.norm(wf_c.psi) + 1e-30))

        return {
            "cupy_available": avail,
            "get_backend_auto_name": be_auto.name,
            "get_backend_cupy_name": be_cupy.name,
            "split_operator_backend": gpu_solver.backend,
            "split_operator_rel_err": rel_err_splitop,
            "split_step_3d_gpu_backend": s3d_gpu.backend,
            "split_step_3d_gpu_is_cupy": (s3d_gpu.backend == "cupy"),
            "split_step_3d_gpu_rel_err": rel_err_3dgpu,
        }

    report["quantumlab_gpu_execution"] = safe_call(check_quantumlab_backends)

    # 9. benchmarks/perf_comparison.py probe_gpu_status()
    def check_perf_probe():
        spec = importlib.util.spec_from_file_location("perf_comparison", repo_root / "benchmarks" / "perf_comparison.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.probe_gpu_status()

    report["perf_comparison_probe"] = safe_call(check_perf_probe)

    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
