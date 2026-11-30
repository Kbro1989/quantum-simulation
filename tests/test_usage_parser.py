"""tests/test_usage_parser.py — Phase 3 usage-aware parser tests (read-only).

Covers: registry loading, source-reference resolution, usage classification,
evidence tagging, registry integrity.  Does not modify solvers or the
production repository.
"""
import os
import sys

AUDIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(AUDIT, "usage_parser"))

from usage_parser.parser import (  # noqa: E402
    EVIDENCE_TYPES,
    TIERS,
    load_registry,
    resolve_source_refs,
    classify_usages,
    registry_integrity_check,
    gpu_solver_requirement_met,
    evidence_maturity_ok,
)

REG = os.path.join(AUDIT, "usage_registry_recovered.json")


def test_registry_loads():
    reg = load_registry(REG)
    assert reg["schema"] == "quantum-simulation-usage-registry-1.0"
    assert "solvers" in reg["capability_graph"]
    assert "invocation_graph" in reg


def test_registry_refs_resolve():
    reg = load_registry(REG)
    r = resolve_source_refs(reg)
    assert r["missing"] == []
    # backslashes/native paths must be exact
    assert any(os.path.basename(p) == "split_step_1d.py" for p in r["resolved"])


def test_classify_usages_produces_unique_ids():
    reg = load_registry(REG)
    nodes = classify_usages(reg)
    ids = [n["usage_id"] for n in nodes]
    assert len(ids) == len(set(ids))
    for n in nodes:
        assert n["status"] in TIERS
        assert all(e in EVIDENCE_TYPES for e in n["evidence"])


def test_usage_ids_unique_and_status_valid():
    nodes = classify_usages(load_registry(REG))
    assert nodes


def test_evidence_maturity_rejects_static_to_exec():
    n = {"evidence": ["STATIC_SOURCE"], "status": "execution_tested"}
    ok, why = evidence_maturity_ok(n)
    assert not ok


def test_evidence_maturity_ok_for_runtime():
    n = {"evidence": ["RUNTIME_CALL", "EXECUTION_RESULT"],
         "status": "execution_tested"}
    ok, _ = evidence_maturity_ok(n)
    assert ok


def test_gpu_requirement_met_only_on_executed_step():
    node = {
        "execution": {"device_access": "cuda", "compiler": "cuda headers",
                      "backend": "cupy", "operation": "SplitStep3DGPU.step()",
                      "result": "ok", "status": "execution_tested"},
        "dependencies": {"backend": "cupy"},
    }
    r = gpu_solver_requirement_met(node, "cu12_runtime")
    assert r["met"] is True
    node["execution"]["result"] = "fail"
    r2 = gpu_solver_requirement_met(node, "audit")
    assert r2["met"] is False


def test_registry_integrity_report():
    reg = load_registry(REG)
    r = registry_integrity_check(reg)
    assert r["sources_missing"] == 0
    assert r["usage_ids_unique"] is True
