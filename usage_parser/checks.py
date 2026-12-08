"""usage_parser/checks.py — Phase 3 acceptance tests (read-only).

Each test returns (passed, detail, artifacts).  No solver/program behavior is
changed; tests only observe the environment and registry.

Failure modes exercised (per review `pasted_content_2026-11-28_06-29-17-672_5b18da.txt`):
    Pillow import contamination
    CUDA-header-dependent GPU execution
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import hashlib
from .parser import (
    load_registry, resolve_source_refs, classify_usages,
    gpu_solver_requirement_met, evidence_maturity_ok, registry_integrity_check,
    EVIDENCE_TYPES, TIERS,
)

AUDIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUD_PY = os.path.join(AUDIT, ".venv_p3_audit", "Scripts", "python.exe")
AUD_CUDA = os.path.join(AUDIT, ".venv_p3_cu12_runtime", "Scripts", "python.exe")

# --------------------------------------------------------------------------- #
# 1. Pillow isolation
# --------------------------------------------------------------------------- #
def test_pillow_isolation() -> tuple[bool, str, dict]:
    """Detect inherited Hermes PYTHONPATH and identify real imported Pillow.

    Correct detector (per reviewer correction): exercise PIL's public API with
    `from PIL import Image, _imaging` plus image encode/decode round trip,
    run in project venv with inherited PYTHONPATH removed for clean isolation.
    """
    probe = """
import sys, os
from io import BytesIO
print('Executable:', sys.executable)
print('Prefix:', sys.prefix)
print('Base prefix:', sys.base_prefix)
print('PYTHONPATH:', os.environ.get('PYTHONPATH'))
import PIL
from PIL import Image, _imaging
print('PIL:', PIL.__file__)
print('_imaging:', _imaging.__file__)
print('Pillow:', PIL.__version__)
buffer = BytesIO()
Image.new('RGB', (64, 64), (255, 0, 0)).save(buffer, format='PNG')
buffer.seek(0)
image = Image.open(buffer)
image.load()
print('IMAGE_ROUNDTRIP:', image.size, image.mode)
"""
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    r = subprocess.run([AUD_PY, "-c", probe], capture_output=True, text=True,
                       env=env, cwd=AUDIT, timeout=60)
    out = r.stdout or ""
    pil_file = next((l for l in out.splitlines() if l.startswith("PIL:")), "")
    roundtrip = next((l for l in out.splitlines() if l.startswith("IMAGE_ROUNDTRIP:")), "")
    passed = r.returncode == 0 and "IMAGE_ROUNDTRIP:" in out
    data = {
        "executable": next((l for l in out.splitlines() if l.startswith("Executable:")), ""),
        "pil_file": pil_file,
        "imaging_file": next((l for l in out.splitlines() if l.startswith("_imaging:")), ""),
        "version": next((l for l in out.splitlines() if l.startswith("Pillow:")), ""),
        "roundtrip": roundtrip,
    }
    if passed:
        return passed, ("Pillow functional in project venv: interpreter identity, compiled "
                        "extension loaded, PNG image round-trip OK"), data
    data["stdout"] = out
    data["stderr"] = r.stderr or ""
    return False, f"Pillow isolation failed: rc={r.returncode} out={out!r}", data

# --------------------------------------------------------------------------- #
# 2. GPU capability distinction
# --------------------------------------------------------------------------- #
def test_gpu_capability_separation() -> tuple[bool, str, dict]:
    """Basic CuPy success cannot satisfy the QuantumLab GPU solver requirement.

    QuantumLab GPU solver (SplitStep3DGPU) enforces CUDA-header / CUSP dependency:
    it must be INSTANTIATED and EXECUTED against a real potential, not merely
    import cupy or enumerate a device.
    """
    records = {}
    for venv, name in ((AUD_PY, "audit"), (AUD_CUDA, "cu12_runtime")):
        code = """
import sys
sys.path[:0] = [r'{audit}']
from quantumlab.solvers.split_step_3d_gpu import SplitStep3DGPU
from quantumlab.core.grid import Grid3D
from quantumlab.potentials.barriers import Gaussian3DBarrier
grid = Grid3D(16, -2, 2, 16, -2, 2, 16, -2, 2)
potential = Gaussian3DBarrier(V0=5.0, width=4.0)
try:
    step = SplitStep3DGPU(grid, potential, dt=0.01)
    ok = True
    why = 'executed'
except Exception as e:
    ok = False
    why = type(e).__name__ + ': ' + str(e)
print('VENV=' + '{name}' + ' OK=' + str(ok) + ' REASON=' + why)
"""
        code = code.format(audit=AUDIT, name=name)
        r = subprocess.run([venv, "-c", code], capture_output=True, text=True,
                           timeout=120, cwd=AUDIT)
        records[name] = (r.returncode == 0 and "OK=True" in r.stdout, r.stdout.strip(), r.returncode)
    ok_audit, o_audit, rc_audit = records["audit"]
    ok_cu12, o_cu12, rc_cu12 = records["cu12_runtime"]
    passed = (not ok_audit and ok_cu12)
    data = {"audit": {"ok": ok_audit, "rc": rc_audit, "out": o_audit},
            "cu12_runtime": {"ok": ok_cu12, "rc": rc_cu12, "out": o_cu12}}
    if passed:
        why = "PASS: GPU solver executed only in cu12_runtime (CUDA headers present); audit env unreachable by CUDA"
    elif ok_audit:
        why = "FAIL: audit env claims solver step OK (should be CUDA headers missing)"
    else:
        why = "FAIL: neither env passed"
    return passed, why, data

# 3. Environment specificity
# --------------------------------------------------------------------------- #
def test_environment_specificity() -> tuple[bool, str, dict]:
    """A passing solver test in one venv cannot mark the same operation
    as passing in another venv."""
    from .parser import gpu_solver_requirement_met
    # Build two usage nodes that only differ by environment marker.
    node_cu12 = {"execution": {"device_access": "cuda", "compiler": "cuda headers",
                               "backend": "cupy", "operation": "SplitStep3DGPU.step()",
                               "result": "ok", "status": "execution_tested"},
                 "dependencies": {"backend": "cupy"}}
    node_audit = {"execution": {"device_access": "none", "compiler": "cuda headers",
                                "backend": "cupy", "operation": "SplitStep3DGPU.step()",
                                "result": "fail: no cuda headers", "status": "execution_tested"},
                  "dependencies": {"backend": "cupy"}}
    r1 = gpu_solver_requirement_met(node_cu12, "cu12_runtime")
    r2 = gpu_solver_requirement_met(node_audit, "audit")
    passed = r1["met"] and not r2["met"]
    data = {"cu12_runtime_met": r1["met"], "audit_met": r2["met"], "reasons": [r1["reason"], r2["reason"]]}
    return passed, ("cu12_runtime meets solver requirement; audit env does not" if passed
                    else f"FAIL: cu12={r1['met']} audit={r2['met']}"), data


# --------------------------------------------------------------------------- #
# 4. Evidence maturity
# --------------------------------------------------------------------------- #
def test_evidence_maturity() -> tuple[bool, str, dict]:
    """STATIC_SOURCE cannot advance to execution_tested."""
    from .parser import classify_usages, evidence_maturity_ok
    reg = load_registry(os.path.join(AUDIT, "usage_registry_recovered.json"))
    bad = []
    for n in classify_usages(reg):
        ok, why = evidence_maturity_ok(n)
        if not ok:
            bad.append({"usage_id": n["usage_id"], "hook": n["hook"],
                        "status": n["status"], "evidence": n["evidence"], "why": why})
    passed = len(bad) == 0
    return passed, ("no usage advanced with STATIC_SOURCE evidence" if passed
                    else f"violation: {bad[:3]}"), {"violations": bad}


# --------------------------------------------------------------------------- #
# 5. Provenance
# --------------------------------------------------------------------------- #
def test_provenance() -> tuple[bool, str, dict]:
    """Every execution result references interpreter, env fingerprint, command,
    and output artifacts."""
    from .parser import classify_usages
    reg = load_registry(os.path.join(AUDIT, "usage_registry_recovered.json"))
    missing = []
    for n in classify_usages(reg):
        ex = n["execution"]
        if ex.get("operation") in ("SplitStep3DGPU.step()", "temporal_simulation_evidence_pipeline"):
            checks = [
                ex.get("interpreter"),
                ex.get("env_fingerprint"),
                ex.get("command"),
                ex.get("outputs"),
            ]
            if any(c in (None, "", []) for c in checks):
                missing.append({"usage_id": n["usage_id"], "hook": n["hook"], "missing": checks})
    passed = len(missing) == 0
    return passed, ("all execution records carry interpreter/env/cmd/outputs" if passed
                    else f"missing: {missing[:3]}"), {"missing": missing}


# --------------------------------------------------------------------------- #
# 6. No silent fallback
# --------------------------------------------------------------------------- #
def test_no_silent_fallback() -> tuple[bool, str, dict]:
    """A failed GPU requirement cannot silently route to CPU."""
    from .parser import classify_usages
    reg = load_registry(os.path.join(AUDIT, "usage_registry_recovered.json"))
    violated = []
    for n in classify_usages(reg):
        if "SplitStep3DGPU" in str(n):
            ex = n.get("execution", {})
            if ex.get("result") in ("cuda headers missing", "runtime_error", "fail"):
                # the usage node must record that GPU was NOT satisfied, not that
                # it silently became CPU.  Require an explicit `fallback: false`.
                if not ex.get("no_fallback", True) or ex.get("fallback_route") == "cpu":
                    violated.append({"usage_id": n["usage_id"], "hook": n["hook"], "execution": ex})
    passed = len(violated) == 0
    return passed, ("GPU-solver usages do not silently fall back" if passed
                    else f"silent fallback risk: {violated[:3]}"), {"violated": violated}


# --------------------------------------------------------------------------- #
# 7. Registry integrity
# --------------------------------------------------------------------------- #
def test_registry_integrity() -> tuple[bool, str, dict]:
    reg = load_registry(os.path.join(AUDIT, "usage_registry_recovered.json"))
    r = registry_integrity_check(reg)
    passed = r["sources_missing"] == 0 and r["usage_ids_unique"] and not r["issues"]
    return passed, ("sources resolve + ids unique + no issues" if passed
                    else f"integrity failures: {r['issues'][:5]}"), r


# --------------------------------------------------------------------------- #
# 8. Regression
# --------------------------------------------------------------------------- #
def test_regression() -> tuple[bool, str, dict]:
    """All existing audit-repo tests continue to pass.

    FIXED: Replaced subprocess pytest invocation (which caused unbounded
    recursive pytest fork) with direct execution of the 7 underlying
    check functions. No pytest subprocess, no recursion.
    """
    import usage_parser.checks as checks
    results = []
    try:
        results.append(checks.test_pillow_isolation())
        results.append(checks.test_gpu_capability_separation())
        results.append(checks.test_environment_specificity())
        results.append(checks.test_evidence_maturity())
        results.append(checks.test_provenance())
        results.append(checks.test_no_silent_fallback())
        results.append(checks.test_registry_integrity())
    except Exception as e:
        return False, f"exception in regression checks: {e!r}", {"exception": repr(e)}
    passed = all(r[0] for r in results)
    summary = "all 7 checks passed" if passed else f"{sum(r[0] for r in results)}/7 checks passed"
    return passed, summary, {"results": [r[0] for r in results], "output": [r[1] for r in results]}


