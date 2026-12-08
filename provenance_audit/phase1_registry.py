"""
Five-State Environment Observation Module

Implements the provenance contract's five-state observation model:
- not_observed: No observation was performed
- absent: Variable does not exist in environment
- empty: Variable exists but is empty/whitespace-only
- invalid: Value exists but fails validation
- valid: Value exists and passes validation

This module separates observation states from execution states.
"""

from __future__ import annotations

import os
import sys
import shutil
import json
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Mapping, Optional, Literal
from datetime import datetime, timezone

# ============================================================
# Five-State Observation Model
# ============================================================

ObservationState = Literal["not_observed", "absent", "empty", "invalid", "valid"]
ExecutionState = Literal["not_attempted", "running", "passed", "failed", "blocked"]


@dataclass(frozen=True)
class EnvVarObservation:
    """Observation of a single environment variable in five states."""
    name: str
    category: str
    state: ObservationState
    raw_value: Optional[str]
    parsed_value: Any = None
    effective_value: Any = None
    effective_source: Optional[str] = None
    consumer_value: Any = None
    error: Optional[str] = None
    parser_name: Optional[str] = None
    validation_rule: Optional[str] = None
    producer: Optional[str] = None
    reader_module: Optional[str] = None
    consumer_module: Optional[str] = None
    effect: Optional[str] = None
    evidence_refs: List[str] = field(default_factory=list)
    observed_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    observed_by: str = field(default_factory=lambda: f"{os.getpid()}@{sys.executable}")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "category": self.category,
            "state": self.state,
            "raw_value": self.raw_value,
            "parsed_value": self.parsed_value,
            "effective_value": self.effective_value,
            "effective_source": self.effective_source,
            "consumer_value": self.consumer_value,
            "error": self.error,
            "parser_name": self.parser_name,
            "validation_rule": self.validation_rule,
            "producer": self.producer,
            "reader_module": self.reader_module,
            "consumer_module": self.consumer_module,
            "effect": self.effect,
            "evidence_refs": self.evidence_refs,
            "observed_at": self.observed_at,
            "observed_by": self.observed_by,
        }


# ============================================================
# Variable Registry - 29 Canonical Variables
# ============================================================

# Each entry: (name, category, parser, validation_rule, producer, reader_module, consumer_module, effect)
# parser: None = opaque string, or callable(raw) -> parsed_value
# validation_rule: description of validation constraints

VARIABLE_REGISTRY = {
    # GPU visibility and selection
    "CUDA_VISIBLE_DEVICES": {
        "category": "gpu_visibility",
        "parser": lambda v: v.strip(),
        "validation_rule": "comma-separated device ordinals or UUIDs",
        "producer": "OS/shell/CI/parent_process",
        "reader_module": "cuda.pathfinder / cupy.cuda.runtime",
        "consumer_module": "qualify_cuda stage 2 / SplitStep3DGPU",
        "effect": "Controls visible CUDA device count and logical ordinal mapping",
        "producer_type": "environment",
    },
    "DEVICE_ID": {
        "category": "gpu_visibility",
        "parser": lambda v: int(v.strip()),
        "validation_rule": "non-negative integer",
        "producer": "API_parameter / constructor_argument / env_var",
        "reader_module": "SplitStep3DGPU.__init__ / get_backend / qualify_cuda",
        "consumer_module": "SplitStep3DGPU / qualify_cuda stage 3",
        "effect": "Selects logical CUDA device ordinal within visible set",
        "producer_type": "config_input",
    },

    # CUDA toolkit and libraries
    "CUDA_PATH": {
        "category": "cuda_toolkit",
        "parser": lambda v: v.strip(),
        "validation_rule": "absolute path to CUDA toolkit",
        "producer": "OS/shell/CI/user_config",
        "reader_module": "cuda.pathfinder / environment.py probe_site_cuda_assets",
        "consumer_module": "qualify_cuda stage 4/5 / probe_site_cuda_assets",
        "effect": "CUDA toolkit discovery path for headers/libraries",
        "producer_type": "environment",
    },
    "CUDA_HOME": {
        "category": "cuda_toolkit",
        "parser": lambda v: v.strip(),
        "validation_rule": "absolute path to CUDA toolkit (alternative)",
        "producer": "OS/shell/CI/user_config",
        "reader_module": "cuda.pathfinder / environment.py probe_site_cuda_assets",
        "consumer_module": "qualify_cuda stage 4/5 / probe_site_cuda_assets",
        "effect": "Alternative CUDA toolkit location",
        "producer_type": "environment",
    },
    "CUDA_ROOT": {
        "category": "cuda_toolkit",
        "parser": lambda v: v.strip(),
        "validation_rule": "absolute path to CUDA toolkit (alternative)",
        "producer": "OS/shell/CI/user_config",
        "reader_module": "cuda.pathfinder / environment.py probe_site_cuda_assets",
        "consumer_module": "qualify_cuda stage 4/5 / probe_site_cuda_assets",
        "effect": "Alternative CUDA toolkit root",
        "producer_type": "environment",
    },
    "CUPY_CUDA_LIB_PATH": {
        "category": "cuda_toolkit",
        "parser": lambda v: v.strip(),
        "validation_rule": "absolute path to CUDA libraries",
        "producer": "OS/shell/CI/user_config",
        "reader_module": "cuda.pathfinder / environment.py probe_site_cuda_assets",
        "consumer_module": "qualify_cuda stage 5 / probe_site_cuda_assets",
        "effect": "CuPy CUDA library discovery path",
        "producer_type": "environment",
    },

    # CUDA compilation and runtime diagnostics
    "CUDA_LAUNCH_BLOCKING": {
        "category": "cuda_runtime_diagnostics",
        "parser": lambda v: v.strip().lower() in ("1", "true", "yes", "on"),
        "validation_rule": "boolean",
        "producer": "OS/shell/CI/user_config",
        "reader_module": "CUDA runtime / CuPy",
        "consumer_module": "CUDA kernel launches",
        "effect": "Forces synchronous kernel launches for debugging",
        "producer_type": "environment",
    },
    "CUPY_DEBUG_LIBRARY_LOAD": {
        "category": "cuda_runtime_diagnostics",
        "parser": lambda v: v.strip().lower() in ("1", "true", "yes", "on"),
        "validation_rule": "boolean",
        "producer": "OS/shell/CI/user_config",
        "reader_module": "CuPy library loader",
        "consumer_module": "CuPy dynamic library loading",
        "effect": "Enables verbose CUDA library loading diagnostics",
        "producer_type": "environment",
    },
    "CUPY_COMPILE_WITH_PTX": {
        "category": "cuda_runtime_diagnostics",
        "parser": lambda v: v.strip().lower() in ("1", "true", "yes", "on"),
        "validation_rule": "boolean",
        "producer": "OS/shell/CI/user_config",
        "reader_module": "CuPy compiler",
        "consumer_module": "CuPy kernel compilation",
        "effect": "Compile kernels to PTX assembly",
        "producer_type": "environment",
    },
    "CUPY_NVRTC_USE_PCH": {
        "category": "cuda_runtime_diagnostics",
        "parser": lambda v: v.strip().lower() in ("1", "true", "yes", "on"),
        "validation_rule": "boolean",
        "producer": "OS/shell/CI/user_config",
        "reader_module": "CuPy NVRTC",
        "consumer_module": "NVRTC compilation",
        "effect": "Use precompiled headers for NVRTC",
        "producer_type": "environment",
    },
    "CUPY_DEBUG_LIBRARY_LOAD": {  # duplicate in source - will be deduped
        "category": "cuda_runtime_diagnostics",
        "parser": lambda v: v.strip().lower() in ("1", "true", "yes", "on"),
        "validation_rule": "boolean",
        "producer": "OS/shell/CI/user_config",
        "reader_module": "CuPy library loader",
        "consumer_module": "CuPy dynamic library loading",
        "effect": "Enables verbose CUDA library loading diagnostics",
        "producer_type": "environment",
    },

    # CuPy cache
    "CUPY_CACHE_DIR": {
        "category": "cupy_cache",
        "parser": lambda v: v.strip(),
        "validation_rule": "absolute path",
        "producer": "OS/shell/CI/user_config",
        "reader_module": "cupy.cuda.get_default_cache_dir()",
        "consumer_module": "CuPy kernel compilation cache",
        "effect": "Kernel compilation cache location, hit/miss, timing",
        "producer_type": "environment",
    },

    # CPU threading
    "OMP_NUM_THREADS": {
        "category": "cpu_threading",
        "parser": lambda v: int(v.strip()),
        "validation_rule": "positive integer >= 1",
        "producer": "OS/shell/CI/user_config",
        "reader_module": "OpenMP / numpy_backend(workers=...)",
        "consumer_module": "OpenMP / SciPy FFT / NumPy BLAS",
        "effect": "OpenMP thread count, controls parallel CPU execution",
        "producer_type": "environment",
    },
    "MKL_NUM_THREADS": {
        "category": "cpu_threading",
        "parser": lambda v: int(v.strip()),
        "validation_rule": "positive integer >= 1",
        "producer": "OS/shell/CI/user_config",
        "reader_module": "Intel MKL",
        "consumer_module": "Intel MKL threading",
        "effect": "Intel MKL thread count (independent of OMP)",
        "producer_type": "environment",
    },
    "OPENBLAS_NUM_THREADS": {
        "category": "cpu_threading",
        "parser": lambda v: int(v.strip()),
        "validation_rule": "positive integer >= 1",
        "producer": "OS/shell/CI/user_config",
        "reader_module": "OpenBLAS",
        "consumer_module": "OpenBLAS threading",
        "effect": "OpenBLAS thread count (independent of OMP/MKL)",
        "producer_type": "environment",
    },

    # Python isolation and imports
    "PYTHONNOUSERSITE": {
        "category": "python_isolation",
        "parser": lambda v: v.strip().lower() in ("1", "true", "yes", "on"),
        "validation_rule": "boolean",
        "producer": "OS/shell/CI/user_config",
        "reader_module": "Python interpreter",
        "consumer_module": "sys.flags.no_user_site / site module",
        "effect": "Disables user site-packages for isolation",
        "producer_type": "environment",
    },
    "PYTHONPATH": {
        "category": "python_isolation",
        "parser": lambda v: v.strip(),
        "validation_rule": "path list (os.pathsep separated)",
        "producer": "OS/shell/CI/user_config",
        "reader_module": "Python interpreter / sys.path",
        "consumer_module": "Module resolution / sys.path",
        "effect": "Additional module search locations",
        "producer_type": "environment",
    },
    "PYTHONUTF8": {
        "category": "python_isolation",
        "parser": lambda v: v.strip().lower() in ("1", "true", "yes", "on"),
        "validation_rule": "boolean",
        "producer": "OS/shell/CI/user_config",
        "reader_module": "Python interpreter",
        "consumer_module": "sys.flags.utf8_mode",
        "effect": "Forces UTF-8 mode for text I/O",
        "producer_type": "environment",
    },

    # Platform and environment roots
    "CONDA_PREFIX": {
        "category": "platform_roots",
        "parser": lambda v: v.strip(),
        "validation_rule": "absolute path",
        "producer": "Conda",
        "reader_module": "os.environ / sys.prefix",
        "consumer_module": "Conda environment detection",
        "effect": "Active Conda environment root",
        "producer_type": "environment",
    },
    "USERPROFILE": {
        "category": "platform_roots",
        "parser": lambda v: v.strip(),
        "validation_rule": "absolute path",
        "producer": "Windows OS",
        "reader_module": "os.environ / pathlib.Path.home()",
        "consumer_module": "User config/cache discovery (Windows)",
        "effect": "Windows user profile directory",
        "producer_type": "environment",
    },
    "HOME": {
        "category": "platform_roots",
        "parser": lambda v: v.strip(),
        "validation_rule": "absolute path",
        "producer": "Unix OS / shell",
        "reader_module": "os.environ / pathlib.Path.home()",
        "consumer_module": "User config/cache discovery (Unix)",
        "effect": "Unix user home directory",
        "producer_type": "environment",
    },
    "TEMP": {
        "category": "platform_roots",
        "parser": lambda v: v.strip(),
        "validation_rule": "absolute path",
        "producer": "Windows OS",
        "reader_module": "os.environ / tempfile.gettempdir()",
        "consumer_module": "Temporary file creation",
        "effect": "Windows temporary directory",
        "producer_type": "environment",
    },
    "TMPDIR": {
        "category": "platform_roots",
        "parser": lambda v: v.strip(),
        "validation_rule": "absolute path",
        "producer": "Unix OS / shell",
        "reader_module": "os.environ / tempfile.gettempdir()",
        "consumer_module": "Temporary file creation",
        "effect": "Unix temporary directory",
        "producer_type": "environment",
    },
    "WSLENV": {
        "category": "platform_roots",
        "parser": lambda v: v.strip(),
        "validation_rule": "comma-separated variable forwarding list",
        "producer": "WSL / Windows",
        "reader_module": "WSL environment forwarding",
        "consumer_module": "Windows-to-WSL variable propagation",
        "effect": "Controls Windows-to-WSL environment variable forwarding",
        "producer_type": "environment",
    },

    # Compiler and platform contamination
    "INCLUDE": {
        "category": "compiler_environment",
        "parser": lambda v: v.strip(),
        "validation_rule": "semicolon-separated paths",
        "producer": "Windows SDK / VS / user_config",
        "reader_module": "MSVC compiler / cl.exe",
        "consumer_module": "Header search paths",
        "effect": "Additional compiler header search directories",
        "producer_type": "environment",
    },
    "LIB": {
        "category": "compiler_environment",
        "parser": lambda v: v.strip(),
        "validation_rule": "semicolon-separated paths",
        "producer": "Windows SDK / VS / user_config",
        "reader_module": "MSVC linker / link.exe",
        "consumer_module": "Library search paths",
        "effect": "Additional linker library search directories",
        "producer_type": "environment",
    },
    "VS140COMNTOOLS": {
        "category": "compiler_environment",
        "parser": lambda v: v.strip(),
        "validation_rule": "absolute path to VS tools",
        "producer": "Visual Studio 2015+ installer",
        "reader_module": "MSBuild / VS tooling discovery",
        "consumer_module": "Legacy toolchain detection",
        "effect": "Visual Studio 2015+ common tools path (contamination indicator)",
        "producer_type": "environment",
    },

    # Visualization
    "MPLBACKEND": {
        "category": "visualization",
        "parser": lambda v: v.strip(),
        "validation_rule": "matplotlib backend name",
        "producer": "OS/shell/CI/user_config",
        "reader_module": "matplotlib / matplotlib.use()",
        "consumer_module": "Matplotlib renderer/backend selection",
        "effect": "Matplotlib rendering backend selection",
        "producer_type": "environment",
    },

    # Executable discovery (not env vars but tracked)
    "NVCC": {
        "category": "executable_discovery",
        "parser": None,  # shutil.which
        "validation_rule": "executable path or None",
        "producer": "CUDA Toolkit installer / PATH",
        "reader_module": "shutil.which('nvcc') / environment.py:probe_site_cuda_assets",
        "consumer_module": "probe_site_cuda_assets / NVCC compilation",
        "effect": "NVCC compiler discovery and version",
        "producer_type": "executable_discovery",
    },
    "NVCC": {  # duplicate in source - will be deduped
        "category": "executable_discovery",
        "parser": None,
        "validation_rule": "executable path or None",
        "producer": "CUDA Toolkit installer / PATH",
        "reader_module": "shutil.which('nvcc') / environment.py:probe_site_cuda_assets",
        "consumer_module": "probe_site_cuda_assets / NVCC compilation",
        "effect": "NVCC compiler discovery and version",
        "producer_type": "executable_discovery",
    },

    # Additional from source
    "CUDA_LAUNCH_BLOCKING": {  # duplicate
        "category": "cuda_runtime_diagnostics",
        "parser": lambda v: v.strip().lower() in ("1", "true", "yes", "on"),
        "validation_rule": "boolean",
        "producer": "OS/shell/CI/user_config",
        "reader_module": "CUDA runtime / CuPy",
        "consumer_module": "CUDA kernel launches",
        "effect": "Forces synchronous kernel launches for debugging",
        "producer_type": "environment",
    },
    "CUPY_NVRTC_USE_PCH": {  # duplicate
        "category": "cuda_runtime_diagnostics",
        "parser": lambda v: v.strip().lower() in ("1", "true", "yes", "on"),
        "validation_rule": "boolean",
        "producer": "OS/shell/CI/user_config",
        "reader_module": "CuPy NVRTC",
        "consumer_module": "NVRTC compilation",
        "effect": "Use precompiled headers for NVRTC",
        "producer_type": "environment",
    },
    "CUPY_DEBUG_LIBRARY_LOAD": {  # duplicate
        "category": "cuda_runtime_diagnostics",
        "parser": lambda v: v.strip().lower() in ("1", "true", "yes", "on"),
        "validation_rule": "boolean",
        "producer": "OS/shell/CI/user_config",
        "reader_module": "CuPy library loader",
        "consumer_module": "CuPy dynamic library loading",
        "effect": "Enables verbose CUDA library loading diagnostics",
        "producer_type": "environment",
    },
    "CUPY_CACHE_DIR": {  # duplicate
        "category": "cupy_cache",
        "parser": lambda v: v.strip(),
        "validation_rule": "absolute path",
        "producer": "OS/shell/CI/user_config",
        "reader_module": "cupy.cuda.get_default_cache_dir()",
        "consumer_module": "CuPy kernel compilation cache",
        "effect": "Kernel compilation cache location, hit/miss, timing",
        "producer_type": "environment",
    },
}


# ============================================================
# Deduplication and Canonical Registry
# ============================================================

def build_canonical_registry() -> Dict[str, Dict]:
    """Build deduplicated canonical registry from raw VARIABLE_REGISTRY."""
    seen = {}
    canonical = {}
    
    for name, spec in VARIABLE_REGISTRY.items():
        if name not in seen:
            seen[name] = True
            canonical[name] = spec
    
    return canonical


CANONICAL_REGISTRY = build_canonical_registry()

# Count by category
from collections import Counter
category_counts = Counter(spec["category"] for spec in CANONICAL_REGISTRY.values())

print(f"=== Canonical Registry ===")
print(f"Total unique variables: {len(CANONICAL_REGISTRY)}")
print(f"Categories: {dict(category_counts)}")
print()
for name, spec in sorted(CANONICAL_REGISTRY.items()):
    print(f"  {name}: {spec['category']} | producer={spec['producer_type']} | reader={spec['reader_module']}")
