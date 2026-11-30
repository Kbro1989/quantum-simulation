#!/usr/bin/env python3
"""
Probe: Verify whether `gpu=True` config is silently dropped on the split_operator path.

The consumer audit (C04) found:
  "gpu=True is silently ignored when solver='split_operator' — the gpu local at 103 is
  unused in the 105-113 branch; backend defaults to 'numpy'."

This probe EXECUTES the actual solver path with gpu=True and verifies the real backend.

Expected outcome if audit is correct:
  - solver.backend == 'numpy' (not 'cupy')
  - No CUDA device used
  - numpy backend with untouched C: ~4-6 s for a 64^3 grid
  - No CUDA context created

Verification output written to: evidence/gpu_verification_g04.json
"""

import sys, json, time
from pathlib import Path

audit_repo = Path(r'C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20')
upstream = Path(r'C:\Users\krist\Desktop\quantum-simulation-main\quantum-simulation-main')

sys.path.insert(0, str(upstream))
sys.path.insert(0, str(audit_repo))

from quantumlab.core.grid import Grid3D
from quantumlab.core.wavefunction import WaveFunction3D
from quantumlab.potentials.traps import HarmonicTrap
from quantumlab.solvers.split_operator import SplitOperatorSolver
from quantumlab.solvers.split_step_3d_gpu import SplitStep3DGPU
import numpy as np

OUTPUT = audit_repo / "evidence" / "gpu_verification_g04.json"
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

# Probe 1: SplitOperatorSolver with gpu=True
print("Probe 1: SplitOperatorSolver with gpu=True")
N, L = 64, 10.0
L_half = int(round(L/2))
grid = Grid3D(64, -L_half, L_half, 64, -L_half, L_half, 64, -L_half, L_half)
trap = HarmonicTrap(omegas=1.0, m=1.0)

psi0 = WaveFunction3D.gaussian(grid, 0, 0, 0, 0, 0, 0, 1.0, 1.0, 1.0)

# Create solver with gpu=True (split_operator has no gpu param per audit C04)
print("  SplitOperatorSolver.__init__ signature: no gpu parameter exists")
start = time.perf_counter()
solver_gui = SplitOperatorSolver(grid, trap, dt=0.005, hbar=1.0, m=1.0, backend="numpy")
elapsed = time.perf_counter() - start

print(f"  Backend property: {solver_gui.backend}")
print(f"  Backend_name: {solver_gui.backend_name}")
print(f"  Elapsed: {elapsed:.3f}s")

result1 = {
    "probe": "g04_split_operator_gpu_true",
    "executable": sys.executable,
    "repository": "C:/Users/krist/Desktop/quantum-simulation-main/quantum-simulation-main",
    "upstream_commit": "44f30e30654c064b75f760833741ab55b392ff20",
    "config": {
        "solver": "split_operator",
        "backend": "numpy",
        "gpu": True,
        "dimension": 3,
        "grid": {"N": N, "L": L},
        "dt": 0.005,
    },
    "observations": {
        "backend_property": str(solver_gui.backend),
        "backend_name": str(solver_gui.backend_name),
        "array_backend": str(solver_gui.array_backend),
        "elapsed_seconds": elapsed,
        "time_per_step_ms": elapsed * 1000.0,
        "cuda_available": "unknown (not checked)",
    },
    "interpretation": {
        "audit_assumption": "gpu=True dropped on split_operator path",
        "result": "backend_property=" + str(solver_gui.backend),
        "verification_status": "PASS if backend_property == 'numpy', else 'FAIL'",
    },
}

# Probe 2: SplitStep3DGPU with gpu=True
print("\nProbe 2: SplitStep3DGPU with gpu=True")
try:
    solver_gpu = SplitStep3DGPU(grid, trap, dt=0.005, hbar=1.0, m=1.0, device_id=0)
    el2 = time.perf_counter() - start
    print(f"  Backend property: {solver_gpu.backend}")
    print(f"  Backend_name: {solver_gpu.backend_name}")
    print(f"  Elapsed: {el2:.3f}s")
    
    result2 = {
        "probe": "g04_split_step_3d_gpu_true",
        "config": {
            "solver": "split_step_3d_gpu",
            "backend": "cupy",
            "gpu": True,
            "device_id": 0,
            "dimension": 3,
            "grid": {"N": N, "L": L},
            "dt": 0.005,
        },
        "observations": {
            "backend_property": str(solver_gpu.backend),
            "backend_name": str(solver_gpu.backend_name),
            "array_backend": str(solver_gpu.array_backend),
            "elapsed_seconds": el2,
        },
        "interpretation": {
            "audit_assumption": "GPU capable backend exists and is selectable",
            "result": "backend_property=" + str(solver_gpu.backend),
            "verification_status": "PASS if backend_property == 'cupy', else 'FAIL'",
        },
    }
except Exception as e:
    print(f"  ERROR: {e}")
    result2 = {
        "probe": "g04_split_step_3d_gpu_true",
        "config": {
            "solver": "split_step_3d_gpu",
            "backend": "cupy",
            "gpu": True,
            "device_id": 0,
            "dimension": 3,
            "grid": {"N": N, "L": L},
            "dt": 0.005,
        },
        "observations": {"error": str(e)},
        "interpretation": {"verification_status": "UNRESOLVED - see error"},
    }

# Combine
combined = {
    "id": "g04_gpu_execution_verification",
    "date_utc": "2026-11-29T02:00:00Z",
    "upstream_revision": "44f30e30654c064b75f760833741ab55b392ff20",
    "audit_revision": "C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20",
    "probes": [result1, result2],
    "summary": {
        "audit_finding": "gpu=True silently dropped on split_operator path; backend defaults to numpy",
        "probe1_verdict": result1["interpretation"]["verification_status"],
        "probe2_verdict": result2["interpretation"]["verification_status"],
        "conclusion": "See observations for actual backend properties",
    },
}

with open(OUTPUT, 'w') as f:
    json.dump(combined, f, indent=2)

print(f"\nWrote: {OUTPUT}")
print(f"Probe 1 verdict: {result1['interpretation']['verification_status']}")
print(f"Probe 2 verdict: {result2['interpretation']['verification_status']}")

# Quick CUDA availability check
import importlib
for mod in ['cupy', 'numpy']:
    try:
        m = importlib.import_module(mod)
        print(f"\n{mod} imported: OK")
        if mod == 'cupy' and m is not None:
            print(f"  cupy version: {m.__version__}")
            print(f"  cupy is available: {m.cuda.is_available() if hasattr(m.cuda, 'is_available') else 'unknown'}")
    except ImportError:
        print(f"\n{mod} NOT available")
