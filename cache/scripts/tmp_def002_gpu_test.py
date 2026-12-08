"""
DEF-002 GPU version of the convergence test (CPU/GPU comparison).

Isolated GPU test: runs the 3D GPU solver and compares against the CPU solver.
Requires: CUDA_PATH set to the CUDA toolkit install, CuPy 14.x with CUDA 12 runtime.

Prerequisite check:
    python -c "import cupy; print(cupy.cuda.runtime.getDeviceCount())"
    -> 1 means a CUDA device is accessible.

On Windows host: set CUDA_PATH=C:\\Program Files\\NVIDIA GPU Computing Toolkit\\CUDA\\v13.5
    before running this script; otherwise CuPy raises "CUDA path could not be
    detected" and the GPU test is skipped.

Result classification (paper trail):
    * GPU device accessible but solver CUDA headers missing
      -> GPU test SKIPPED, classification "BLOCKED: CUDA toolkit headers not
      found; device query passes but solver CUDA path unavailable"
    * GPU device accessible and solver CUDA headers present
      -> test runs, CPU/GPU diff reported, SHALL match within 1e-8
    * GPU test error
      -> classification "FAILED: device query ok, solver execution failed"
"""
import os
import sys
import subprocess

# ── CUDA_PATH setup ───────────────────────────────────────────────────────
# Explicit ref so the test file is self-contained and can be run from any
# shell without depending on the caller's PATH/environment.  Set this before
# any cupy import so CuPy can find the toolkit headers + libraries.
_CUDA_PATH = r"C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v13.5"
if os.environ.get("CUDA_PATH") != _CUDA_PATH:
    os.environ["CUDA_PATH"] = _CUDA_PATH
    os.environ["PATH"] = os.pathsep.join([
        os.path.join(_CUDA_PATH, "bin"),
        os.environ.get("PATH", ""),
    ])

# ── guard: try cupy import FIRST, before anything else ────────────────────
_CUPY_AVAILABLE = None


def _cupy_available():
    global _CUPY_AVAILABLE
    if _CUPY_AVAILABLE is not None:
        return _CUPY_AVAILABLE
    try:
        import cupy  # noqa: F401
        import cupy.cuda.runtime
        n = cupy.cuda.runtime.getDeviceCount()
        _CUPY_AVAILABLE = (True, n)
        return _CUPY_AVAILABLE
    except Exception as e:
        _CUPY_AVAILABLE = (False, str(e))
        return _CUPY_AVAILABLE


def gpu_test_capability():
    """Return (ok, device_count_or_error_string).

    ok=True  -> CUDA device accessible, run GPU comparison
    ok=False -> run CPU-only, report SKIPPED
    """
    ok, val = _cupy_available()
    if ok:
        return True, val
    # On failure, return the exception string so the caller can classify
    # it (missing headers vs kernel error vs device unavailable).
    return False, val


def test_cpu_gpu_consistency():
    """Compare 3D CPU vs GPU solvers.  Returns (passed, detail).

    NOT a convergence test (temporal error is not measured here).  It is a
    parity check: identical numerical result on CPU and GPU.
    """
    ok, val = gpu_test_capability()
    if not ok:
        # report skip reason; caller decides classification
        return False, f"SKIPPED: GPU not accessible ({val})"

    import cupy as cp  # noqa: E402

    from quantumlab.core.grid import Grid3D
    from quantumlab.core.wavefunction import WaveFunction3D
    from quantumlab.solvers.split_step_3d import SplitStep3DSolver
    from quantumlab.solvers.split_step_3d_gpu import SplitStep3DGPU
    from quantumlab.potentials.traps import HarmonicTrap

    grid = Grid3D(32, -5.0, 5.0, 32, -5.0, 5.0, 32, -5.0, 5.0)
    potential = HarmonicTrap([1.0, 1.0, 1.0], m=1.0, center=(0.0, 0.0, 0.0))
    dt = 0.01
    cpu_solver = SplitStep3DSolver(grid, potential, dt=dt)
    gpu_solver = SplitStep3DGPU(grid, potential, dt=dt, device_id=0)

    # Gaussian initial state (convert to cupy for GPU solver)
    psi0 = cp.exp(-0.5 * cp.asarray(grid.x / 0.5) ** 2)
    psi0_3d = psi0[:, None, None] * cp.ones((1, 32, 32))
    wf0 = WaveFunction3D(grid, psi0_3d)

    wf_cpu = cpu_solver.step(wf0)
    wf_gpu = gpu_solver.step(wf0)

    diff = cp.abs(wf_cpu.psi - wf_gpu.psi).max()
    rel = float(diff / cp.abs(wf_cpu.psi).max())
    passed = rel < 1e-8
    return passed, f"CPU/GPU max |diff|={float(diff):.3e}, rel={rel:.3e}, PASS={passed}"


if __name__ == "__main__":
    print("=== DEF-002 GPU/CPU consistency test (isolated GPU version) ===")
    ok, val = gpu_test_capability()
    print(f"GPU capability: {ok}, value={val}")

    if not ok:
        print("RESULT: SKIPPED (no CUDA device / CuPy unavailable)")
        sys.exit(0)

    passed, detail = test_cpu_gpu_consistency()
    print(f"RESULT: {'PASS' if passed else 'FAIL'} - {detail}")
    sys.exit(0 if passed else 1)
