"""tests/test_usage_acceptance.py — Phase 3 acceptance gate tests.

Eight mandatory acceptance tests (per review `pasted_content_2026-11-28_06-29-17-672_5b18da.txt`):
  1 Pillow isolation          2 GPU capability distinction
  3 Environment specificity   4 Evidence maturity
  5 Provenance                  6 No silent fallback
  7 Registry integrity          8 Regression
Each returns (passed, detail, data).  Read-only: no solver/program behavior changed.
"""
import os
import subprocess
import sys

AUDIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUD_PY = os.path.join(AUDIT, ".venv_p3_audit", "Scripts", "python.exe")
AUD_CUDA = os.path.join(AUDIT, ".venv_p3_cu12_runtime", "Scripts", "python.exe")
sys.path.insert(0, os.path.join(AUDIT, "usage_parser"))

from usage_parser.checks import (  # noqa: E402
    test_evidence_maturity,
    test_gpu_capability_separation,
    test_environment_specificity,
    test_pillow_isolation,
    test_provenance,
    test_no_silent_fallback,
    test_registry_integrity,
    test_regression,
)


def test_01_pillow_isolation():
    passed, detail, data = test_pillow_isolation()
    assert passed, detail


def test_02_gpu_capability_separation():
    passed, detail, data = test_gpu_capability_separation()
    assert passed, detail


def test_03_environment_specificity():
    passed, detail, data = test_environment_specificity()
    assert passed, detail


def test_04_evidence_maturity():
    passed, detail, data = test_evidence_maturity()
    assert passed, detail


def test_05_provenance():
    passed, detail, data = test_provenance()
    assert passed, detail


def test_06_no_silent_fallback():
    passed, detail, data = test_no_silent_fallback()
    assert passed, detail


def test_07_registry_integrity():
    passed, detail, data = test_registry_integrity()
    assert passed, detail


def test_08_regression():
    passed, detail, data = test_regression()
    assert passed, detail
