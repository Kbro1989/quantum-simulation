#!/bin/bash
# Priority 2: GPU profiling harness launcher
# Usage: run_priority2_p3.sh

set -euo pipefail

REPO_ROOT="/c/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20"
CONTROLLED_VENV="${REPO_ROOT}/.venv_p3_cu12_runtime/Scripts/python.exe"
OUTPUT_DIR="${REPO_ROOT}/benchmarks/priority2/results_cu12_controlled"

echo "=== Priority 2 GPU Profiling — Controlled CUDA 12.x Environment ==="
echo "Repository: ${REPO_ROOT}"
echo "Python: ${CONTROLLED_VENV}"
echo "Output: ${OUTPUT_DIR}"
echo ""

echo "Running p2_profiling_harness.py..."
"${CONTROLLED_VENV}" \
  "${REPO_ROOT}/benchmarks/priority2/p2_profiling_harness.py" \
  --epoch-label "p3_cu12_controlled" \
  --output-dir "${OUTPUT_DIR}" \
  --sizes 32 64 96 --steps 10 --samples 10

echo ""
echo "=== Profiling complete ==="
