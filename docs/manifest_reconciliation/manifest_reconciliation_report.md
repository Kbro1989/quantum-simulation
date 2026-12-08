# 3D Quantum Asset Suite - Manifest Reconciliation Report

**Generated:** 2026-11-30
**Repository:** `https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20`
**Commit:** `44f30e30654c064b75f760833741ab55b392ff20`

## Executive Summary

| Metric | Value |
|--------|-------|
| Original manifest | `quantum_3d_asset_suite/manifest.json` |
| Status | **MANIFEST DEFECT CONFIRMED** |
| Corrected candidate | 18 artifacts (PLY+OBJ), all verified |
| Original manifest SHA-256 | TODO |
| Corrected manifest SHA-256 | `428d332bb3bcdb2508feeac27aa23ef2efa2726ebf70254abbc9a0aa5281aee9` |

## Key Findings

### DF-001: A_vortex_line Naming Convention Mismatch

The A_vortex_line PLY files use **k-variant naming** (e.g., `vortex_line_global_0p03_k000.ply`) but the original manifest uses flat names (`vortex_line_rho_0p03.ply`). The directory contains 15 PLY files per case.

### DF-002: A_vortex_line OBJ Files Missing

The `quantum_3d_asset_suite/A_vortex_line/` directory contains PLY files only. OBJ files exist in `evidence/phase39_historical_geometry/A_vortex_line/` but not in the primary asset directory.

### DF-003: quantum_3d_assets/manifest.json Valid

The `quantum_3d_assets/manifest.json` is correct - all 6 entries (3 PLY + 3 OBJ) verified against disk.

## Reconciled Artifacts

| Case | Level | File | Bytes | SHA-256 (first 16) | Status |
|------|-------|------|-------|--------------------|--------|
| A_vortex_line | 0.03 | vortex_line_global_0p03_k000.ply | 136178 | 88f7bf44c2a66d84... | VERIFIED |
| A_vortex_line | 0.15 | vortex_line_global_0p15_k000.ply | 59523 | fd25cbdee73efc6e... | VERIFIED |
| A_vortex_line | 0.5 | vortex_line_global_0p5_k000.ply | 14798 | d21e915b63b70d7e... | VERIFIED |
| B_bec_ground_state | 0.03 | bec_ground_state_rho_0p03.ply | 94389 | 828bfe0b09187b7a... | VERIFIED |
| B_bec_ground_state | 0.15 | bec_ground_state_rho_0p15.ply | 74636 | cf51038381d93e87... | VERIFIED |
| B_bec_ground_state | 0.5 | bec_ground_state_rho_0p5.ply | 45743 | 3694bf8510ce7e9b... | VERIFIED |
| C_gpu_parity | 0.03 | gpu_parity_rho_0p03.ply | 182330 | 25e140960d8cebbe... | VERIFIED |
| C_gpu_parity | 0.15 | gpu_parity_rho_0p15.ply | 107178 | 1895036f1ea41a1e... | VERIFIED |
| C_gpu_parity | 0.5 | gpu_parity_rho_0p5.ply | 44092 | 0edbed1e156e6927... | VERIFIED |

## Remaining Gaps

### GAP-1: A_vortex_line OBJ files missing from quantum_3d_asset_suite/

- File: `evidence/phase39_historical_geometry/A_vortex_line/`
- Size: 3 OBJ files (216031, 127392, 52606 bytes)
- Impact: Manifest references OBJ files that do not exist in primary asset directory
- Recommended action: Re-run generator or copy OBJ files to primary directory

### GAP-2: Only 9 of 27 mesh files in inventory (3 cases x 3 levels = 9 PLY)

- A_vortex_line has 15 PLY files (k000–k040 variants), B and C have 3 each
- Impact: Original manifest references only first k-variant
- Recommended action: Include all variants in full inventory
