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
    return test_pillow_isolation()


def test_02_gpu_capability_separation():
    return test_gpu_capability_separation()


def test_03_environment_specificity():
    return test_environment_specificity()


def test_04_evidence_maturity():
    return test_evidence_maturity()


def test_05_provenance():
    return test_provenance()


def test_06_no_silent_fallback():
    return test_no_silent_fallback()


def test_07_registry_integrity():
    return test_registry_integrity()


def test_08_regression():
    return test_regression()
