"""usage_parser — read-only Phase 3 usage-aware parser for quantum-simulation.

Reads the recovered usage registry and resolves actual source usages. Does NOT
modify solver behavior or the production repository.

Evidence types (dimensions, NOT maturity tiers):
    STATIC_SOURCE      AST/source discovered call relationships
    RUNTIME_IMPORT     observed import resolution at runtime
    RUNTIME_CALL       runtime call evidence
    EXECUTION_RESULT   observed command/exit/status result
    ARTIFACT_PROVENANCE  inputs/outputs/hashes/producer-consumer

Maturity tiers (6): discovered | source_verified | dependency_resolved |
    invocation_identified | execution_tested | execution_authenticated
"""
from __future__ import annotations

import ast
import json
import os
import sys
from typing import Any, Dict, List, Set, Tuple, Optional

# --------------------------------------------------------------------------- #
# Evidence types (dimensions)
# --------------------------------------------------------------------------- #
EVIDENCE_TYPES = [
    "STATIC_SOURCE",
    "RUNTIME_IMPORT",
    "RUNTIME_CALL",
    "EXECUTION_RESULT",
    "ARTIFACT_PROVENANCE",
]

# Maturity tiers in ascending order (must be respected by transitions)
TIERS = [
    "discovered",
    "source_verified",
    "dependency_resolved",
    "invocation_identified",
    "execution_tested",
    "execution_authenticated",
]

TIER_INDEX = {t: i for i, t in enumerate(TIERS)}

# --------------------------------------------------------------------------- #
# Loading
# --------------------------------------------------------------------------- #
def load_registry(path: str) -> Dict[str, Any]:
    """Load the recovered usage registry JSON."""
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def registry_path(base: str | None = None) -> str:
    """Default registry location (audit workspace)."""
    if base is None:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(os.path.dirname(base), "usage_registry_recovered.json")


# --------------------------------------------------------------------------- #
# Source reference resolution with AST verification
# --------------------------------------------------------------------------- #
def resolve_source_refs(registry: Dict[str, Any], base: str | None = None) -> Dict[str, Any]:
    """Resolve every source reference in the registry against disk.

    Returns:
        {
            "resolved": list[str],       # paths that exist
            "missing": list[str],        # paths absent
            "referrers": {path: [referrers]},  # which entries point at it
            "total_refs": int,
        }
    """
    base = base or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    resolved: List[str] = []
    missing: List[str] = []
    referrers: Dict[str, List[str]] = {}

    def walk(node, where):
        if isinstance(node, dict):
            for k, v in node.items():
                if k in ("file", "artifact_root", "artifact_path", "path", "location", "sha256"):
                    if isinstance(v, str) and v:
                        referrers.setdefault(v, []).append(where or k)
                walk(v, f"{where}.{k}")
        elif isinstance(node, list):
            for i, item in enumerate(node):
                walk(item, f"{where}[{i}]")

    walk(registry, "registry")
    for path in referrers:
        full = os.path.normpath(os.path.join(base, path))
        if os.path.exists(full):
            resolved.append(full)
        else:
            missing.append(path)
    return {"resolved": sorted(resolved), "missing": sorted(missing),
            "referrers": {k: sorted(v) for k, v in referrers.items()},
            "total_refs": len(referrers)}


# --------------------------------------------------------------------------- #
# AST-based import and call analysis
# --------------------------------------------------------------------------- #
def extract_imports_and_calls(filepath: str) -> Dict[str, Any]:
    """Parse a Python file and extract import statements and call patterns.

    Returns:
        {
            "imports": [{"module": str, "names": [str], "level": int, "line": int}],
            "calls": [{"func": str, "args": [str], "line": int}],
            "classes": [str],
            "functions": [str],
        }
    """
    result = {"imports": [], "calls": [], "classes": [], "functions": []}
    if not os.path.exists(filepath):
        return result
    try:
        with open(filepath, encoding="utf-8") as fh:
            source = fh.read()
        tree = ast.parse(source, filename=filepath)
    except Exception:
        return result

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                result["imports"].append({
                    "module": alias.name,
                    "names": [alias.name],
                    "level": 0,
                    "line": node.lineno,
                })
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            for alias in node.names:
                result["imports"].append({
                    "module": module,
                    "names": [alias.name],
                    "level": node.level,
                    "line": node.lineno,
                })
        elif isinstance(node, ast.Call):
            func_name = ""
            if isinstance(node.func, ast.Name):
                func_name = node.func.id
            elif isinstance(node.func, ast.Attribute):
                func_name = node.func.attr
            if func_name:
                result["calls"].append({
                    "func": func_name,
                    "args": [ast.unparse(arg) if hasattr(ast, 'unparse') else repr(arg) for arg in node.args],
                    "line": node.lineno,
                })
        elif isinstance(node, ast.ClassDef):
            result["classes"].append(node.name)
        elif isinstance(node, ast.FunctionDef):
            result["functions"].append(node.name)

    # Sort for deterministic output
    result["imports"].sort(key=lambda x: (x["line"], x["module"]))
    result["calls"].sort(key=lambda x: (x["line"], x["func"]))
    result["classes"].sort()
    result["functions"].sort()
    return result


def resolve_imports_in_file(filepath: str, base: str) -> Dict[str, Any]:
    """Resolve imports in a file against the repository structure.

    Returns:
        {
            "resolved": [{"import": str, "resolved_path": str}],
            "unresolved": [{"import": str, "reason": str}],
            "ambiguous": [{"import": str, "candidates": [str]}],
        }
    """
    ast_data = extract_imports_and_calls(filepath)
    resolved = []
    unresolved = []
    ambiguous = []

    for imp in ast_data["imports"]:
        module = imp["module"]
        if imp["level"] > 0:
            # Relative import - resolve relative to filepath
            rel_base = os.path.dirname(filepath)
            for _ in range(imp["level"] - 1):
                rel_base = os.path.dirname(rel_base)
            candidate = os.path.join(rel_base, module.replace(".", os.sep) + ".py")
            if os.path.exists(candidate):
                resolved.append({"import": module, "resolved_path": os.path.relpath(candidate, base)})
            else:
                unresolved.append({"import": module, "reason": "relative import not found"})
        else:
            # Absolute import - check if it's a local module
            candidate = os.path.join(base, module.replace(".", os.sep) + ".py")
            if os.path.exists(candidate):
                resolved.append({"import": module, "resolved_path": os.path.relpath(candidate, base)})
            else:
                # Check for __init__.py in package
                pkg_dir = os.path.join(base, module.replace(".", os.sep))
                if os.path.isdir(pkg_dir) and os.path.exists(os.path.join(pkg_dir, "__init__.py")):
                    resolved.append({"import": module, "resolved_path": os.path.relpath(pkg_dir, base)})
                else:
                    # Could be stdlib or third-party
                    unresolved.append({"import": module, "reason": "not found in repository (stdlib or external)"})

    return {"resolved": sorted(resolved, key=lambda x: x["import"]),
            "unresolved": sorted(unresolved, key=lambda x: x["import"]),
            "ambiguous": sorted(ambiguous, key=lambda x: x["import"])}


# --------------------------------------------------------------------------- #
# Usage classification with full evidence dimensions
# --------------------------------------------------------------------------- #
def classify_usages(registry: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Classify registry usage nodes into stable UsageNode records.

    Each node maintains five independent evidence dimensions:
    STATIC_SOURCE, RUNTIME_IMPORT, RUNTIME_CALL, EXECUTION_RESULT, ARTIFACT_PROVENANCE
    """
    nodes: List[Dict[str, Any]] = []
    counter = {"n": 0}

    def uid():
        counter["n"] += 1
        return f"usage-{counter['n']:04d}"

    def walk(node, hook, path=""):
        if isinstance(node, dict):
            if "file" in node or "artifact_path" in node or "artifact_root" in node:
                target = node.get("file") or node.get("artifact_path") or node.get("artifact_root") or "?"
                inv = node.get("invocation") or {}
                env = node.get("environment") or {}
                execn = node.get("execution") or {}
                prov = node.get("provenance") or {}
                tier = node.get("status") or node.get("maturity") or "discovered"
                evidence = node.get("evidence") or []
                # Filter to known evidence types
                evidence = [e for e in evidence if e in EVIDENCE_TYPES]

                # Determine evidence dimensions from registry data
                dims = set(evidence)
                if inv:
                    dims.add("STATIC_SOURCE")
                if execn.get("command") or execn.get("operation"):
                    dims.add("RUNTIME_CALL")
                if execn.get("result") or execn.get("exit_status"):
                    dims.add("EXECUTION_RESULT")
                if execn.get("inputs") or execn.get("outputs") or execn.get("hashes"):
                    dims.add("ARTIFACT_PROVENANCE")
                if env.get("import_resolution") or env.get("interpreter"):
                    dims.add("RUNTIME_IMPORT")

                node_meta = {
                    "usage_id": uid(),
                    "identity": {"stable_id": uid(), "source_location": target},
                    "invocation": {"caller": hook, "callee": target,
                                   "entry_point": inv.get("entry_point"),
                                   "mechanism": inv.get("mechanism")},
                    "dependencies": {"imported_modules": inv.get("imports"),
                                     "native_requirements": inv.get("native_requirements")},
                    "environment": {"interpreter": env.get("interpreter"),
                                    "os": env.get("os"),
                                    "env_vars": env.get("env_vars"),
                                    "import_resolution": env.get("import_resolution")},
                    "execution": {"operation": execn.get("operation"),
                                  "command": execn.get("command"),
                                  "result": execn.get("result"),
                                  "exit_status": execn.get("exit_status")},
                    "artifacts": {"inputs": execn.get("inputs"),
                                  "outputs": execn.get("outputs"),
                                  "hashes": execn.get("hashes")},
                    "provenance": {"source_evidence": prov.get("source"),
                                   "runtime_evidence": prov.get("runtime"),
                                   "collection": prov.get("method")},
                    "status": tier,
                    "evidence": sorted(list(dims)),
                    "hook": hook,
                    "path": path,
                }
                nodes.append(node_meta)
            for k, v in node.items():
                walk(v, hook, f"{path}.{k}")
        elif isinstance(node, list):
            for i, item in enumerate(node):
                walk(item, hook, f"{path}[{i}]")

    walk(registry, "registry")
    # Sort for deterministic output
    nodes.sort(key=lambda n: n["usage_id"])
    return nodes


def evidence_dimensions_for_node(node: Dict[str, Any]) -> Dict[str, bool]:
    """Return a deterministic map of evidence dimensions present for a node."""
    ev = node.get("evidence", [])
    return {dim: dim in ev for dim in EVIDENCE_TYPES}


# --------------------------------------------------------------------------- #
# Requirement-based capability gates
# --------------------------------------------------------------------------- #
def gpu_solver_requirement_met(node: Dict[str, Any], runtime_env: str) -> Dict[str, Any]:
    """QuantumLab GPU solver requirement: device=true, compiler=cuda headers,
    backend=cupy, and a successful executed solver step.  A bare ``import cupy``
    or device enumeration is NOT sufficient."""
    dev = node.get("execution", {}).get("device_access")
    comp = node.get("execution", {}).get("compiler")
    backend = node.get("dependencies", {}).get("backend")
    step = node.get("execution", {}).get("operation")
    result = node.get("execution", {}).get("result")
    status = node.get("status")
    ok = (
        dev == "cuda"
        and comp == "cuda headers"
        and backend == "cupy"
        and step == "SplitStep3DGPU.step()"
        and result == "ok"
    )
    return {
        "requirement": "QuantumLab GPU solver (SplitStep3DGPU)",
        "device_access": dev,
        "compiler": comp,
        "backend": backend,
        "solver_step": step,
        "execution_result": result,
        "status": status,
        "met": bool(ok),
        "reason": ("OK: executed solver step against CUDA" if ok
                   else ("FAIL: missing CUDA headers at compile time"
                         if comp != "cuda headers" else "need executed solver step evidence")),
    }


def evidence_maturity_ok(node: Dict[str, Any]) -> Tuple[bool, str]:
    """STATIC_SOURCE must NEVER advance to execution_tested on its own."""
    if "STATIC_SOURCE" in node.get("evidence", []):
        if node.get("status") in ("execution_tested", "execution_authenticated"):
            return False, "STATIC_SOURCE may not advance to execution_tested or above"
    return True, ""


# --------------------------------------------------------------------------- #
# Registry integrity with unresolved tracking
# --------------------------------------------------------------------------- #
def registry_integrity_check(registry: Dict[str, Any]) -> Dict[str, Any]:
    resolved = resolve_source_refs(registry)
    ids = []
    ok = True
    issues: List[str] = []
    for node in classify_usages(registry):
        if node["usage_id"] in ids:
            ok = False
            issues.append(f"duplicate usage_id {node['usage_id']}")
        ids.append(node["usage_id"])
        if node.get("status") not in TIERS:
            ok = False
            issues.append(f"invalid status {node.get('status')}")
    return {
        "sources_resolved": len(resolved["resolved"]),
        "sources_missing": len(resolved["missing"]),
        "usage_ids_unique": ok,
        "issues": issues,
        "missing": resolved["missing"],
    }


# --------------------------------------------------------------------------- #
# Unresolved imports and ambiguous paths tracking
# --------------------------------------------------------------------------- #
def collect_unresolved_imports(registry: Dict[str, Any], base: str | None = None) -> Dict[str, Any]:
    """Scan all referenced Python files and collect unresolved imports."""
    base = base or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    all_resolved = []
    all_unresolved = []
    all_ambiguous = []

    # Walk registry for Python files
    python_files = set()
    def find_py(node):
        if isinstance(node, dict):
            for k, v in node.items():
                if k in ("file", "artifact_path", "artifact_root") and isinstance(v, str) and v.endswith(".py"):
                    python_files.add(v)
                find_py(v)
        elif isinstance(node, list):
            for item in node:
                find_py(item)

    find_py(registry)

    for py_file in sorted(python_files):
        full = os.path.normpath(os.path.join(base, py_file))
        if os.path.exists(full):
            result = resolve_imports_in_file(full, base)
            all_resolved.extend([{"file": py_file, **r} for r in result["resolved"]])
            all_unresolved.extend([{"file": py_file, **u} for u in result["unresolved"]])
            all_ambiguous.extend([{"file": py_file, **a} for a in result["ambiguous"]])

    return {
        "files_scanned": len(python_files),
        "resolved_imports": all_resolved,
        "unresolved_imports": all_unresolved,
        "ambiguous_imports": all_ambiguous,
    }


def detect_ambiguous_call_paths(registry: Dict[str, Any], base: str | None = None) -> List[Dict[str, Any]]:
    """Find call paths where the callee cannot be uniquely determined."""
    base = base or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ambiguous = []

    # From invocation_graph edges
    inv_graph = registry.get("invocation_graph", {})
    edges = inv_graph.get("edges", [])
    for edge in edges:
        target = edge.get("to", "")
        if "." in target and not target.startswith("solvers."):
            # Check if multiple modules could match
            candidates = []
            for root, _, files in os.walk(os.path.join(base, "quantumlab")):
                for f in files:
                    if f.endswith(".py"):
                        rel = os.path.relpath(os.path.join(root, f), base)
                        if target.split(".")[-1].lower() in rel.lower():
                            candidates.append(rel)
            if len(candidates) > 1:
                ambiguous.append({
                    "edge": edge,
                    "target": target,
                    "candidates": candidates,
                })

    return ambiguous


def collect_unverified_producers(registry: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Find producers without execution evidence."""
    producers = registry.get("scientific_outputs_and_consumers", {}).get("producers", {})
    unverified = []
    for name, info in producers.items():
        status = info.get("status", "discovered")
        if status in ("discovered", "source_verified"):
            unverified.append({
                "producer": name,
                "status": status,
                "missing_evidence": [t for t in TIERS if TIER_INDEX[t] > TIER_INDEX[status]],
            })
    return unverified


# --------------------------------------------------------------------------- #
# Deterministic output serialization
# --------------------------------------------------------------------------- #
def serialize_deterministic(obj: Any) -> Any:
    """Recursively sort dicts/lists for deterministic JSON output."""
    if isinstance(obj, dict):
        return {k: serialize_deterministic(v) for k, v in sorted(obj.items())}
    elif isinstance(obj, list):
        return [serialize_deterministic(v) for v in sorted(obj, key=str)]
    return obj


# --------------------------------------------------------------------------- #
# Phase 3 parser runner (read-only, produces analysis artifact)
# --------------------------------------------------------------------------- #
def run_phase3_analysis(registry_path: str | None = None) -> Dict[str, Any]:
    """Run complete Phase 3 analysis and return deterministic result."""
    if registry_path is None:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        registry_path = os.path.join(base, "usage_registry_recovered.json")
    registry = load_registry(registry_path)
    base = os.path.dirname(os.path.dirname(registry_path))

    result = {
        "registry_loaded": True,
        "registry_schema": registry.get("schema"),
        "source_resolution": resolve_source_refs(registry, base),
        "usage_nodes": classify_usages(registry),
        "unresolved_imports": collect_unresolved_imports(registry, base),
        "ambiguous_call_paths": detect_ambiguous_call_paths(registry, base),
        "unverified_producers": collect_unverified_producers(registry),
        "registry_integrity": registry_integrity_check(registry),
    }

    # Add evidence dimension summary
    nodes = result["usage_nodes"]
    dim_counts = {dim: 0 for dim in EVIDENCE_TYPES}
    tier_counts = {tier: 0 for tier in TIERS}
    for n in nodes:
        for dim in EVIDENCE_TYPES:
            if dim in n.get("evidence", []):
                dim_counts[dim] += 1
        tier_counts[n.get("status", "discovered")] += 1

    result["evidence_dimension_counts"] = dim_counts
    result["maturity_tier_counts"] = tier_counts

    return serialize_deterministic(result)
