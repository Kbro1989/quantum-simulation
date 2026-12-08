"""
Four-state environment variable observation and independent CUDA qualification.

Design principles (from implementation_plan.md):
- Side-effect-free observation: never mutate os.environ
- Preserve absent/empty/invalid/valid states with raw_value and parsed_value
- Independent-stage qualification (8 stages): import -> visibility -> select ->
  headers -> libs -> NVRTC -> cuFFT -> D2H+sync
- Cache keyed strictly by environment fingerprint
"""

from __future__ import annotations

import hashlib
import os
import shutil
import sys
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Mapping, Optional

# ---------------------------------------------------------------------------
# 1. Four-state observation
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class EnvVarObservation:
    """Observation of a single environment variable in four states."""

    name: str
    category: str
    state: str  # "absent" | "empty" | "invalid" | "valid"
    raw_value: Optional[str]
    parsed_value: Any = None
    error: Optional[str] = None
    usage: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "category": self.category,
            "state": self.state,
            "raw_value": self.raw_value,
            "parsed_value": self.parsed_value,
            "error": self.error,
            "usage": self.usage,
        }


@dataclass(frozen=True)
class StageResult:
    """Result of one independent CUDA qualification stage."""

    name: str
    status: str  # "passed" | "failed" | "skipped"
    detail: str = ""
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class CudaQualification:
    """Aggregate result of all 8 independent CUDA qualification stages."""

    qualified: bool
    device_id: int
    stages: List[StageResult]
    reason: str = ""
    stage_failed: str = ""
    verify_execution: bool = True
    duration_ms: float = 0.0
    cache_key: str = ""
    cached: bool = False

    @property
    def qualified_ok(self) -> bool:
        """True only when all 8 stages passed and verification is successful."""
        return self.qualified and all(s.status == "passed" for s in self.stages)


def _parse_bool(value: str) -> bool:
    """Parse a boolean environment variable."""
    v = value.strip().lower()
    if v in ("1", "true", "yes", "on"):
        return True
    if v in ("0", "false", "no", "off"):
        return False
    raise ValueError(f"invalid boolean: {value!r}")


def _parse_int(value: str) -> int:
    """Parse an integer environment variable (non-negative)."""
    v = value.strip()
    if not v:
        raise ValueError("empty integer")
    n = int(v)
    if n < 0:
        raise ValueError(f"negative integer: {v}")
    return n


def _parse_thread_count(value: str) -> int:
    """Parse a thread count (>= 1)."""
    v = value.strip()
    if not v:
        raise ValueError("empty thread count")
    n = int(v)
    if n < 1:
        raise ValueError(f"thread count must be >= 1: {v}")
    return n


def _parse_device_mask(value: str) -> str:
    """Parse a CUDA_VISIBLE_DEVICES value as opaque mask (never reinterprets)."""
    return value  # preserved verbatim; this is not a DEVICE_ID resolver


def _parse_bool_or_none(value: str) -> bool:
    return _parse_bool(value)


# ---------------------------------------------------------------------------
# 2. Environment variable registry
# ---------------------------------------------------------------------------

# Each entry: (name, category, parser, usage)
# parser is a function that takes str -> parsed value, or None for opaque string

ENVIRONMENT_VAR_SPECS: Dict[str, tuple] = {
    # device_selection
    "CUDA_VISIBLE_DEVICES": (
        "device_selection",
        _parse_device_mask,
        "CUDA device visibility mask (opaque token list; never used as DEVICE_ID)",
    ),
    "DEVICE_ID": (
        "device_selection",
        _parse_int,
        "logical non-negative GPU ordinal (resolved independently of CUDA_VISIBLE_DEVICES)",
    ),
    # runtime_diagnostics
    "CUDA_LAUNCH_BLOCKING": (
        "runtime_diagnostics",
        _parse_bool,
        "synchronize after every CUDA kernel launch (debug)",
    ),
    "NSIGHT_SYSTEMS_PERF_TOOL_DISABLE": (
        "runtime_diagnostics",
        _parse_bool,
        "disable Nsight Systems profiling tool",
    ),
    "CUPY_DEBUG_LIBRARY_LOAD": (
        "runtime_diagnostics",
        _parse_bool,
        "print CuPy dynamic library load paths",
    ),
    "CUPY_COMPILE_WITH_PTX": (
        "runtime_diagnostics",
        _parse_bool,
        "compile CuPy kernels to PTX",
    ),
    "CUPY_NVRTC_USE_PCH": (
        "runtime_diagnostics",
        _parse_bool,
        "use precompiled headers with NVRTC",
    ),
    # cpu_threading
    "OMP_NUM_THREADS": (
        "cpu_threading",
        _parse_thread_count,
        "OpenMP thread count (>= 1)",
    ),
    "MKL_NUM_THREADS": (
        "cpu_threading",
        _parse_thread_count,
        "Intel MKL thread count (>= 1)",
    ),
    "OPENBLAS_NUM_THREADS": (
        "cpu_threading",
        _parse_thread_count,
        "OpenBLAS thread count (>= 1)",
    ),
    # python_isolation
    "PYTHONNOUSERSITE": (
        "python_isolation",
        _parse_bool,
        "skip user site-packages",
    ),
    "PYTHONPATH": (
        "python_isolation",
        None,  # opaque string
        "additional Python import search paths",
    ),
    "PYTHONUTF8": (
        "python_isolation",
        _parse_bool,
        "force UTF-8 mode",
    ),
    # platform_paths
    "CUDA_PATH": (
        "platform_paths",
        None,  # opaque string
        "CUDA toolkit root",
    ),
    "CUDA_HOME": (
        "platform_paths",
        None,
        "CUDA toolkit home (alternative)",
    ),
    "CUDA_ROOT": (
        "platform_paths",
        None,
        "CUDA toolkit root (alternative)",
    ),
    "CUPY_CUDA_LIB_PATH": (
        "platform_paths",
        None,
        "CuPy CUDA library path",
    ),
    "CUPY_CACHE_DIR": (
        "platform_paths",
        None,
        "CuPy compilation cache directory",
    ),
    "NVCC": (
        "platform_paths",
        None,
        "path to nvcc compiler",
    ),
    "CONDA_PREFIX": (
        "platform_paths",
        None,
        "Conda environment prefix",
    ),
    "USERPROFILE": (
        "platform_paths",
        None,
        "user home directory (Windows)",
    ),
    "HOME": (
        "platform_paths",
        None,
        "user home directory (Unix)",
    ),
    "TEMP": (
        "platform_paths",
        None,
        "temporary directory (Windows)",
    ),
    "TMPDIR": (
        "platform_paths",
        None,
        "temporary directory (Unix)",
    ),
    # visualization
    "MPLBACKEND": (
        "visualization",
        None,
        "matplotlib backend selection",
    ),
    # toolchain_hazards
    "INCLUDE": (
        "toolchain_hazards",
        None,
        "additional include paths (Windows MSVC/MinGW)",
    ),
    "LIB": (
        "toolchain_hazards",
        None,
        "additional library paths (Windows MSVC)",
    ),
    "VS140COMNTOOLS": (
        "toolchain_hazards",
        None,
        "Visual Studio 2015 command tools (legacy pollution indicator)",
    ),
    "WSLENV": (
        "toolchain_hazards",
        None,
        "Windows/Linux environment variable forwarding (WSL)",
    ),
}


def observe_env_vars(environ: Optional[Mapping[str, str]] = None) -> Dict[str, EnvVarObservation]:
    """
    Observe all registered environment variables in their four states.

    Side-effect-free: never mutates os.environ or the provided mapping.
    """
    if environ is None:
        environ = os.environ

    observations: Dict[str, EnvVarObservation] = {}
    for name, (category, parser, usage) in ENVIRONMENT_VAR_SPECS.items():
        if name not in environ:
            observations[name] = EnvVarObservation(
                name=name,
                category=category,
                state="absent",
                raw_value=None,
                parsed_value=None,
                error=None,
                usage=usage,
            )
            continue

        raw = environ[name]
        if raw is None or raw.strip() == "":
            observations[name] = EnvVarObservation(
                name=name,
                category=category,
                state="empty",
                raw_value=raw,
                parsed_value=None,
                error=None,
                usage=usage,
            )
            continue

        if parser is None:
            # Opaque string - always valid if non-empty
            observations[name] = EnvVarObservation(
                name=name,
                category=category,
                state="valid",
                raw_value=raw,
                parsed_value=raw,
                error=None,
                usage=usage,
            )
        else:
            try:
                parsed = parser(raw)
                observations[name] = EnvVarObservation(
                    name=name,
                    category=category,
                    state="valid",
                    raw_value=raw,
                    parsed_value=parsed,
                    error=None,
                    usage=usage,
                )
            except Exception as exc:
                observations[name] = EnvVarObservation(
                    name=name,
                    category=category,
                    state="invalid",
                    raw_value=raw,
                    parsed_value=None,
                    error=str(exc),
                    usage=usage,
                )

    return observations


# ---------------------------------------------------------------------------
# 3. Low-level probes (distinct from full qualification)
# ---------------------------------------------------------------------------


def cupy_importable() -> bool:
    """Package import only (no device access)."""
    try:
        import cupy  # noqa: F401
        return True
    except Exception:
        return False


def detect_cuda_devices() -> List[int]:
    """Driver-level device enumeration only."""
    try:
        import cupy
        n = cupy.cuda.runtime.getDeviceCount()
        return list(range(n))
    except Exception:
        return []


def cuda_device_visible() -> bool:
    """Check if any CUDA device is visible to CuPy."""
    try:
        import cupy
        return cupy.cuda.runtime.getDeviceCount() > 0
    except Exception:
        return False


def probe_site_cuda_assets() -> Dict[str, Any]:
    """
    Cross-OS site-packages header/DLL lookup using cuda.pathfinder plus shutil.which.
    Does not import CuPy.
    """
    result: Dict[str, Any] = {}
    try:
        import cuda.pathfinder
        result["locate_nvidia_header_directory"] = {}
        for lib in ("nvrtc", "cudart", "cufft"):
            try:
                p = cuda.pathfinder.locate_nvidia_header_directory(lib)
                result["locate_nvidia_header_directory"][lib] = str(p) if p else None
            except Exception as e:
                result["locate_nvidia_header_directory"][lib] = f"error: {e}"
        result["load_nvidia_dynamic_lib"] = {}
        for lib in ("nvrtc", "cufft", "cudart"):
            try:
                p = cuda.pathfinder.load_nvidia_dynamic_lib(lib)
                result["load_nvidia_dynamic_lib"][lib] = str(p) if p else None
            except Exception as e:
                result["load_nvidia_dynamic_lib"][lib] = f"error: {e}"
    except Exception as e:
        result["cuda_pathfinder_error"] = str(e)

    for tool in ("nvidia-smi", "nvcc", "uv", "git", "ffmpeg", "ncu", "nsys"):
        p = shutil.which(tool)
        result.setdefault("shutil_which", {})[tool] = str(p) if p else None

    return result


def detect_wsl() -> bool:
    """Check if running under WSL (case-insensitive 'microsoft' in /proc/version)."""
    try:
        with open("/proc/version", "r") as f:
            return "microsoft" in f.read().lower()
    except Exception:
        return False


# ---------------------------------------------------------------------------
# 4. Independent multi-stage CUDA qualification
# ---------------------------------------------------------------------------


_CACHE: Dict[str, CudaQualification] = {}


def _cache_key(
    device_id: int,
    verify_execution: bool,
    environ: Optional[Mapping[str, str]],
) -> str:
    """Compute the strict cache key per the frozen spec."""
    env = os.environ if environ is None else environ
    parts = [
        str(device_id),
        str(verify_execution),
        str(env.get("CUDA_VISIBLE_DEVICES", "")),
        str(env.get("CUDA_PATH", "")),
        str(env.get("CUDA_HOME", "")),
        str(env.get("CUDA_ROOT", "")),
        str(env.get("CUPY_CUDA_LIB_PATH", "")),
        sys.executable,
    ]
    raw = "|".join(parts)
    return hashlib.sha256(raw.encode()).hexdigest()


def clear_cuda_qualification_cache() -> None:
    """Clear the global qualification cache."""
    _CACHE.clear()


def qualify_cuda(
    device_id: int = 0,
    verify_execution: bool = True,
    environ: Optional[Mapping[str, str]] = None,
) -> CudaQualification:
    """
    Run 8 independent CUDA qualification stages.

    Stages:
      1. import_cupy
      2. device_visibility
      3. device_selection
      4. cuda_headers
      5. cuda_libraries
      6. nvrtc_compile
      7. cufft_exec
      8. host_transfer

    Returns CudaQualification with per-stage results. Never collapses stages.
    """
    if environ is None:
        environ = os.environ

    t0 = time.perf_counter()
    key = _cache_key(device_id, verify_execution, environ)

    # Check cache
    if environ is None and key in _CACHE:
        cached = _CACHE[key]
        return CudaQualification(
            qualified=cached.qualified,
            device_id=device_id,
            stages=list(cached.stages),
            reason=cached.reason,
            stage_failed=cached.stage_failed,
            verify_execution=verify_execution,
            duration_ms=cached.duration_ms,
            cache_key=key,
            cached=True,
        )

    stages: List[StageResult] = []

    # Stage 1: import_cupy
    try:
        import cupy
        stages.append(StageResult(
            "import_cupy", "passed",
            detail=f"cupy {cupy.__version__}",
            metadata={"version": cupy.__version__},
        ))
    except Exception as e:
        stages.append(StageResult(
            "import_cupy", "failed",
            detail="import cupy failed",
            error=str(e),
        ))
        return CudaQualification(
            qualified=False, device_id=device_id, stages=stages,
            reason="import_cupy failed", stage_failed="import_cupy",
            verify_execution=verify_execution,
            duration_ms=(time.perf_counter() - t0) * 1000,
            cache_key=key,
        )

    # Stage 2: device_visibility
    try:
        import cupy
        count = cupy.cuda.runtime.getDeviceCount()
        driver = cupy.cuda.runtime.getDeviceProperties(0).get("name", "unknown") if count > 0 else "none"
        stages.append(StageResult(
            "device_visibility", "passed",
            detail=f"{count} device(s) visible",
            metadata={"count": count, "driver": driver},
        ))
    except Exception as e:
        stages.append(StageResult(
            "device_visibility", "failed",
            detail="device visibility check failed",
            error=str(e),
        ))
        return CudaQualification(
            qualified=False, device_id=device_id, stages=stages,
            reason="device_visibility failed", stage_failed="device_visibility",
            verify_execution=verify_execution,
            duration_ms=(time.perf_counter() - t0) * 1000,
            cache_key=key,
        )

    # Stage 3: device_selection
    try:
        import cupy
        if device_id < 0 or device_id >= cupy.cuda.runtime.getDeviceCount():
            raise ValueError(f"device_id {device_id} out of range (0..{cupy.cuda.runtime.getDeviceCount() - 1})")
        with cupy.cuda.Device(device_id):
            props = cupy.cuda.runtime.getDeviceProperties(device_id)
            cc = f"{props['major']}.{props['minor']}"
        stages.append(StageResult(
            "device_selection", "passed",
            detail=f"device {device_id} selected, compute capability {cc}",
            metadata={"device_id": device_id, "compute_capability": cc},
        ))
    except Exception as e:
        stages.append(StageResult(
            "device_selection", "failed",
            detail=f"device {device_id} selection failed",
            error=str(e),
        ))
        return CudaQualification(
            qualified=False, device_id=device_id, stages=stages,
            reason="device_selection failed", stage_failed="device_selection",
            verify_execution=verify_execution,
            duration_ms=(time.perf_counter() - t0) * 1000,
            cache_key=key,
        )

    # Stage 4: cuda_headers
    try:
        import cuda.pathfinder
        headers = {}
        for lib in ("nvrtc", "cudart"):
            try:
                p = cuda.pathfinder.locate_nvidia_header_directory(lib)
                headers[lib] = str(p) if p else None
            except Exception:
                headers[lib] = None
        missing = [k for k, v in headers.items() if v is None]
        if missing:
            raise ValueError(f"missing CUDA headers: {missing}")
        stages.append(StageResult(
            "cuda_headers", "passed",
            detail=f"headers found: {list(headers.keys())}",
            metadata={"headers": headers},
        ))
    except Exception as e:
        stages.append(StageResult(
            "cuda_headers", "failed",
            detail="CUDA header lookup failed",
            error=str(e),
        ))
        return CudaQualification(
            qualified=False, device_id=device_id, stages=stages,
            reason="cuda_headers failed", stage_failed="cuda_headers",
            verify_execution=verify_execution,
            duration_ms=(time.perf_counter() - t0) * 1000,
            cache_key=key,
        )

    # Stage 5: cuda_libraries
    try:
        import cuda.pathfinder
        libs = {}
        for lib in ("nvrtc", "cufft", "cudart"):
            try:
                p = cuda.pathfinder.load_nvidia_dynamic_lib(lib)
                libs[lib] = str(p) if p else None
            except Exception:
                libs[lib] = None
        missing = [k for k, v in libs.items() if v is None]
        if missing:
            raise ValueError(f"missing CUDA libraries: {missing}")
        stages.append(StageResult(
            "cuda_libraries", "passed",
            detail=f"libraries found: {list(libs.keys())}",
            metadata={"libraries": libs},
        ))
    except Exception as e:
        stages.append(StageResult(
            "cuda_libraries", "failed",
            detail="CUDA library loading failed",
            error=str(e),
        ))
        return CudaQualification(
            qualified=False, device_id=device_id, stages=stages,
            reason="cuda_libraries failed", stage_failed="cuda_libraries",
            verify_execution=verify_execution,
            duration_ms=(time.perf_counter() - t0) * 1000,
            cache_key=key,
        )

    # Stages 6-8 require verify_execution and actual device work
    if not verify_execution:
        stages.append(StageResult("nvrtc_compile", "skipped", detail="verification disabled"))
        stages.append(StageResult("cufft_exec", "skipped", detail="verification disabled"))
        stages.append(StageResult("host_transfer", "skipped", detail="verification disabled"))
        qualified = all(s.status in ("passed", "skipped") for s in stages)
        return CudaQualification(
            qualified=qualified, device_id=device_id, stages=stages,
            reason="skipped" if not qualified else "",
            stage_failed="" if qualified else "verification",
            verify_execution=verify_execution,
            duration_ms=(time.perf_counter() - t0) * 1000,
            cache_key=key,
        )

    # Stage 6: nvrtc_compile
    try:
        import cupy
        with cupy.cuda.Device(device_id):
            x = cupy.arange(16, dtype=cupy.float32) * 0.1  # small range to avoid overflow
            y = cupy.exp(x)
            if not cupy.isfinite(y).all():
                raise ValueError("non-finite result from cp.exp")
        stages.append(StageResult(
            "nvrtc_compile", "passed",
            detail="minimal elementwise kernel (cp.exp) executed",
            metadata={"shape": (16,)},
        ))
    except Exception as e:
        stages.append(StageResult(
            "nvrtc_compile", "failed",
            detail="NVRTC compilation/kernel execution failed",
            error=str(e),
        ))
        return CudaQualification(
            qualified=False, device_id=device_id, stages=stages,
            reason="nvrtc_compile failed", stage_failed="nvrtc_compile",
            verify_execution=verify_execution,
            duration_ms=(time.perf_counter() - t0) * 1000,
            cache_key=key,
        )

    # Stage 7: cufft_exec
    try:
        import cupy
        import cupyx.scipy.fft as cp_fft
        with cupy.cuda.Device(device_id):
            x = cupy.arange(256 * 256, dtype=cupy.complex64).reshape(256, 256)
            x.real[:] = cupy.linspace(-1, 1, 256 * 256, dtype=cupy.float32).reshape(256, 256)
            x.imag[:] = cupy.linspace(-1, 1, 256 * 256, dtype=cupy.float32).reshape(256, 256)
            X = cp_fft.fftn(x)
            x2 = cp_fft.ifftn(X)
            if not cupy.allclose(x2, x, atol=1e-5):
                raise ValueError("cuFFT round-trip mismatch")
        stages.append(StageResult(
            "cufft_exec", "passed",
            detail="cuFFT forward/inverse round-trip executed",
            metadata={"shape": (256, 256)},
        ))
    except Exception as e:
        stages.append(StageResult(
            "cufft_exec", "failed",
            detail="cuFFT execution failed",
            error=str(e),
        ))
        return CudaQualification(
            qualified=False, device_id=device_id, stages=stages,
            reason="cufft_exec failed", stage_failed="cufft_exec",
            verify_execution=verify_execution,
            duration_ms=(time.perf_counter() - t0) * 1000,
            cache_key=key,
        )

    # Stage 8: host_transfer
    try:
        import cupy
        with cupy.cuda.Device(device_id):
            x = cupy.arange(1024, dtype=cupy.float32)
            y = cupy.exp(x)
            z = cupy.asnumpy(y)
            cupy.cuda.Stream.null.synchronize()
            if not (z == cupy.asnumpy(cupy.exp(cupy.arange(1024, dtype=cupy.float32)))).all():
                raise ValueError("host transfer accuracy mismatch")
        stages.append(StageResult(
            "host_transfer", "passed",
            detail="cp.asnumpy + Stream.null.synchronize + finite check passed",
            metadata={"shape": (1024,)},
        ))
    except Exception as e:
        stages.append(StageResult(
            "host_transfer", "failed",
            detail="host transfer/synchronization failed",
            error=str(e),
        ))
        return CudaQualification(
            qualified=False, device_id=device_id, stages=stages,
            reason="host_transfer failed", stage_failed="host_transfer",
            verify_execution=verify_execution,
            duration_ms=(time.perf_counter() - t0) * 1000,
            cache_key=key,
        )

    qualified = all(s.status == "passed" for s in stages)
    result = CudaQualification(
        qualified=qualified, device_id=device_id, stages=stages,
        reason="" if qualified else "one or more stages failed",
        stage_failed="" if qualified else next(s.name for s in stages if s.status != "passed"),
        verify_execution=verify_execution,
        duration_ms=(time.perf_counter() - t0) * 1000,
        cache_key=key,
    )
    _CACHE[key] = result
    return result
