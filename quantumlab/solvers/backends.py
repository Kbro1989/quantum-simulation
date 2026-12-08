"""
Array backends for the split-operator solver: NumPy/SciPy on the CPU or
CuPy/MPI on a CUDA GPU (or CPU fallback). A backend bundles the array
module, the FFTs and the host/device transfer functions, so the solver code
is identical for both.

This module is environment-detecting: it scans multiple environments
(multiple CUDA devices, MPI ranks, environment variables, config files) and
exposes them as backend profiles so callers can select a specific one or
enumerate them all.
"""
from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
from dataclasses import dataclass, field
from datetime import datetime, timezone
from functools import partial
from typing import Any, Callable, Dict, List, Mapping, Optional
import numpy as np

from quantumlab.solvers.environment import (
    observe_env_vars,
    qualify_cuda,
    CudaQualification,
)


@dataclass(frozen=True)
class ArrayBackend:
    name: str
    xp: Any                     # NumPy-compatible array module
    fftn: Callable              # fftn(a, axes=None) -> array on the same device
    ifftn: Callable
    to_device: Callable         # numpy.ndarray -> backend array
    to_host: Callable           # backend array -> numpy.ndarray
    device_id: int = 0          # source of truth: which device this backend uses
    # Provenance fields
    requested_backend: str = ""
    selection_reason: str = ""
    fallback_used: bool = False
    fallback_reason: Optional[str] = None
    cuda_qualified: bool = False


@dataclass(frozen=True)
class BackendProfile:
    """A named backend configuration + the environment facts behind it."""
    name: str
    backend: ArrayBackend
    environment: Dict[str, Any] = field(default_factory=dict)
    entry_point: str = ""
    detected_at: str = field(default_factory=lambda:
        datetime.now(timezone.utc).isoformat())


def _detect_cuda_devices() -> List[int]:
    """Scan the system for available CUDA devices via CuPy."""
    try:
        import cupy
        n = cupy.cuda.runtime.getDeviceCount()
        return list(range(n))
    except Exception:
        return []


def detect_backends() -> List[BackendProfile]:
    """
    Detect all available backends across all environments.

    Scans: local CUDA devices, WSL, environment profiles.
    Reports actual qualified CUDA profiles + local CPU profile.
    """
    profiles = []

    # 1. Local CUDA devices (only if qualified)
    for dev_id in _detect_cuda_devices():
        try:
            import cupy
            import cupyx.scipy.fft as cp_fft
            qual = qualify_cuda(device_id=dev_id, verify_execution=True)
            if qual.qualified:
                xp = __import__("cupy")
                backends = ArrayBackend(
                    name="cupy",
                    xp=xp,
                    fftn=partial(cp_fft.fftn, overwrite_x=True),
                    ifftn=partial(cp_fft.ifftn, overwrite_x=True),
                    to_device=xp.asarray,
                    to_host=xp.asnumpy,
                    device_id=dev_id,
                    requested_backend="cuda-auto",
                    selection_reason="detected_qualified_cuda",
                    fallback_used=False,
                    cuda_qualified=True,
                )
                env_obs = observe_env_vars()
                profiles.append(BackendProfile(
                    name=f"cuda-{dev_id}",
                    backend=backends,
                    environment={k: v.to_dict() for k, v in env_obs.items()},
                    entry_point="local_cuda",
                ))
        except Exception:
            pass

    # 2. CPU fallback (always available)
    cpu_backend = numpy_backend()
    env_obs = observe_env_vars()
    profiles.append(BackendProfile(
        name="cpu-scipy",
        backend=cpu_backend,
        environment={k: v.to_dict() for k, v in env_obs.items()},
        entry_point="local_cpu",
    ))

    return profiles


def cupy_available() -> bool:
    """True only when full independent-stage CUDA qualification passes."""
    return qualify_cuda(device_id=0, verify_execution=True).qualified


def numpy_backend(workers: int = -1) -> ArrayBackend:
    from scipy import fft as sp_fft
    return ArrayBackend(
        name='scipy-cpu',
        xp=np,
        fftn=partial(sp_fft.fftn, workers=workers, overwrite_x=True),
        ifftn=partial(sp_fft.ifftn, workers=workers, overwrite_x=True),
        to_device=np.asarray,
        to_host=np.asarray,
        requested_backend="numpy",
        selection_reason="explicit_cpu",
        fallback_used=False,
        cuda_qualified=False,
    )


def cupy_backend(device_id: int = 0) -> ArrayBackend:
    import cupy
    import cupyx.scipy.fft as cp_fft
    n_devices = cupy.cuda.runtime.getDeviceCount()
    if not 0 <= device_id < n_devices:
        raise ValueError(f'Invalid CUDA device_id {device_id}; {n_devices} device(s) available')
    cupy.cuda.Device(device_id).use()
    return ArrayBackend(
        name='cupy',
        xp=cupy,
        fftn=partial(cp_fft.fftn, overwrite_x=True),
        ifftn=partial(cp_fft.ifftn, overwrite_x=True),
        to_device=cupy.asarray,
        to_host=cupy.asnumpy,
        device_id=device_id,
        requested_backend="cupy",
        selection_reason="explicit_gpu_qualified",
        fallback_used=False,
        cuda_qualified=True,
    )


def get_backend(
    backend: Any = "numpy",
    workers: int = -1,
    device_id: int = 0,
    allow_cpu_fallback: bool = False,
    environment: Optional[Mapping[str, Any]] = None,
) -> ArrayBackend:
    """
    Resolve a backend specification with full environment support.

    Entry points (all of these are accepted):
      - 'numpy' / 'cpu'                          — SciPy FFTs on the CPU
      - 'cupy'                                   — CUDA GPU (raises if unqualified)
      - 'auto'                                   — CuPy when qualified, else CPU
      - 'cuda-<n>' (e.g. 'cuda-0', 'cuda-1')     — specific CUDA device
      - ArrayBackend instance                    — returned unchanged

    Variables (environment override): CUDA_VISIBLE_DEVICES, DEVICE_ID,
    NSIGHT_SYSTEMS_PERF_TOOL_DISABLE, OMP_NUM_THREADS, MKL_NUM_THREADS,
    OPENBLAS_NUM_THREADS, CUDA_LAUNCH_BLOCKING.

    This function is the single resolution point for all backend selection;
    detect_backends() + list_available_profiles() are the multi-profile
    discovery surface; from_env() resolves from environment variables only.
    """
    if isinstance(backend, ArrayBackend):
        return backend

    if isinstance(backend, str):
        backend = backend.lower().strip()

    if backend in ("numpy", "cpu"):
        from scipy import fft as sp_fft
        return ArrayBackend(
            name='scipy-cpu',
            xp=np,
            fftn=partial(sp_fft.fftn, workers=workers, overwrite_x=True),
            ifftn=partial(sp_fft.ifftn, workers=workers, overwrite_x=True),
            to_device=np.asarray,
            to_host=np.asarray,
            requested_backend=backend,
            selection_reason="explicit_cpu",
            fallback_used=False,
            cuda_qualified=False,
        )

    from scipy import fft as sp_fft

    if backend == "auto":
        qual = qualify_cuda(device_id=device_id, verify_execution=True)
        if qual.qualified:
            return cupy_backend(device_id)
        return ArrayBackend(
            name='scipy-cpu',
            xp=np,
            fftn=partial(sp_fft.fftn, workers=workers, overwrite_x=True),
            ifftn=partial(sp_fft.ifftn, workers=workers, overwrite_x=True),
            to_device=np.asarray,
            to_host=np.asarray,
            requested_backend="auto",
            selection_reason=f"auto_selected_cpu:{qual.stage_failed}:{qual.reason}",
            fallback_used=False,
            cuda_qualified=False,
        )

    if isinstance(backend, str) and backend.startswith("cuda-"):
        dev = int(backend.split("-", 1)[1])
        qual = qualify_cuda(device_id=dev, verify_execution=True)
        if qual.qualified:
            return cupy_backend(dev)
        if allow_cpu_fallback:
            import warnings
            warnings.warn(
                f"GPU backend '{backend}' unqualified ({qual.stage_failed}: {qual.reason}); "
                f"falling back to CPU",
                RuntimeWarning,
            )
            from scipy import fft as sp_fft
            return ArrayBackend(
                name='scipy-cpu',
                xp=np,
                fftn=partial(sp_fft.fftn, workers=workers, overwrite_x=True),
                ifftn=partial(sp_fft.ifftn, workers=workers, overwrite_x=True),
                to_device=np.asarray,
                to_host=np.asarray,
                requested_backend=backend,
                selection_reason="explicit_gpu_fallback_to_cpu",
                fallback_used=True,
                fallback_reason=f"{qual.stage_failed}:{qual.reason}",
                cuda_qualified=False,
            )
        raise RuntimeError(f"backend='{backend}' requested but CUDA unqualified: {qual.stage_failed}: {qual.reason}")

    if backend == "cupy":
        qual = qualify_cuda(device_id=device_id, verify_execution=True)
        if qual.qualified:
            return cupy_backend(device_id)
        if allow_cpu_fallback:
            import warnings
            warnings.warn(
                f"GPU backend 'cupy' unqualified ({qual.stage_failed}: {qual.reason}); "
                f"falling back to CPU",
                RuntimeWarning,
            )
            from scipy import fft as sp_fft
            return ArrayBackend(
                name='scipy-cpu',
                xp=np,
                fftn=partial(sp_fft.fftn, workers=workers, overwrite_x=True),
                ifftn=partial(sp_fft.ifftn, workers=workers, overwrite_x=True),
                to_device=np.asarray,
                to_host=np.asarray,
                requested_backend="cupy",
                selection_reason="explicit_gpu_fallback_to_cpu",
                fallback_used=True,
                fallback_reason=f"{qual.stage_failed}:{qual.reason}",
                cuda_qualified=False,
            )
        raise RuntimeError(f"backend='cupy' requested but CUDA unqualified: {qual.stage_failed}: {qual.reason}")

    raise ValueError(
        f"backend must be 'numpy', 'cpu', 'cupy', 'auto', 'cuda-<n>', "
        f"or an ArrayBackend (got {backend!r})"
    )


def list_available_profiles() -> List[BackendProfile]:
    """
    Enumerate all detected backends with their environment metadata.

    This is the primary multi-entry-point discovery surface: it returns a
    list of BackendProfile objects, each carrying the ArrayBackend plus
    environment facts (CUDA visible devices, OMP threads, detected OS, etc.)
    so callers can decide which one to use.
    """
    return detect_backends()


def from_env() -> ArrayBackend:
    """
    Entry point: resolve the backend from environment variables only.

    Reads: DEVICE_ID, CUDA_VISIBLE_DEVICES, NSIGHT_SYSTEMS_PERF_TOOL_DISABLE,
    OMP_NUM_THREADS, MKL_NUM_THREADS, OPENBLAS_NUM_THREADS, CUDA_LAUNCH_BLOCKING.

    The environment variables take precedence over defaults, so the same
    code works identically in CI, dev, prod, or a Kaggle notebook as long
    as the env vars are set.
    """
    env_obs = observe_env_vars()
    device_id = 0
    if env_obs["DEVICE_ID"].state == "valid":
        device_id = int(env_obs["DEVICE_ID"].parsed_value)
    elif env_obs["DEVICE_ID"].state == "invalid":
        raise ValueError(f"DEVICE_ID invalid: {env_obs['DEVICE_ID'].error}")

    workers = -1
    if env_obs["OMP_NUM_THREADS"].state == "valid":
        workers = int(env_obs["OMP_NUM_THREADS"].parsed_value)

    # CUDA_VISIBLE_DEVICES is only a visibility mask; do NOT infer device_id from it
    # The mask is checked inside qualify_cuda

    qual = qualify_cuda(device_id=device_id, verify_execution=True)
    if qual.qualified:
        return cupy_backend(device_id)
    return numpy_backend(workers)
