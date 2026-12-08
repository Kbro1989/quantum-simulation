# Baseline Manifest Integrity & Provenance Audit Report

**Audit Target:** `cpd_certification_manifest.json`  
**Workspace:** `https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20`  
**Date:** 2026-11-26  
**Auditor Mode:** Read-Only Baseline Integrity & Byte Verification  
**Primary Reference Artifact:** `benchmarks/manifest_integrity_audit_2026-11-26.json`  
**Artifact SHA-256:** `7bf70dc0082160a6dd9cd27859a85ead8a2c00cc9c47aea26efe157e676be71a`

---

## 1. Executive Summary & Priority 1 Findings

| Check | Result | Verification Detail |
| :--- | :---: | :--- |
| **Manifest File Hash** | **VERIFIED** | Actual SHA-256 of `cpd_certification_manifest.json` is `fdd2beaf274790dc6bb72ede69145027d5c73c20c5e179839734c52400f57ec5` (10,381 bytes). |
| **Defect Register Hash** | **VERIFIED** | Actual SHA-256 of `cpd_defect_register.json` is `214721bf103b57f73486961b35c33b0e8d729e37bc1f3c670961f040071902e1` (10,546 bytes). |
| **Self-Inclusion Anomaly** | **RESOLVED** | The manifest does **not** include itself. The previous reconciliation report mistakenly cited the defect register's hash (`214721bf...`) in the manifest header line. |
| **Declared Entries Census** | **72 / 72 ACCOUNTED** | 34 byte-for-byte matches, 32 verified absent declarations, 0 unexpected missing, 0 unexpected present, 6 modified in later audit epochs. |

---

## 2. Manifest Hash Disambiguation

An apparent structural anomaly was identified where the SHA-256 string `214721bf...` appeared both as the entry for `cpd_defect_register.json` and as the reported manifest hash in the previous report.

An independent byte-level inspection resolves this:
1. **`cpd_defect_register.json`**:
   - Size: 10,546 bytes
   - SHA-256: `214721bf103b57f73486961b35c33b0e8d729e37bc1f3c670961f040071902e1`
   - Entry in manifest: Exact match (`214721bf...`).
2. **`cpd_certification_manifest.json`**:
   - Size: 10,381 bytes
   - SHA-256: `fdd2beaf274790dc6bb72ede69145027d5c73c20c5e179839734c52400f57ec5`
   - Manifest entry check: `cpd_certification_manifest.json` is **not** an entry within itself.

**Conclusion:** The manifest is mathematically sound and uncorrupted. The previous report header inadvertently transposed the defect register hash into the manifest citation line.

---

## 3. Census of All 72 Manifest Entries

### 3.1 Preserved and Verified Present Files (34 files)
All 34 files match the v1.0 baseline (2026-11-21) in both exact size in bytes and SHA-256 hash:
- Core Defect & Producer Registers: `cpd_defect_register.json`, `cpd_producer_inventory.md`, `cpd_relationship_graph.json`, `cpd_traceability_27plus.json`, `cpd_mock_and_fixture_register.json`, `cpd_domain_verdict_register.json`, `cpd_evidence_index.json`, `cpd_evidence_lineage_graph.json`.
- Analysis & Contracts: `cpd_mathematical_validation_report.md`, `cpd_physics_validation_matrix.md`, `cpd_remediation_plan.md`, `cpd_solver_api_contract.md`, `cpd_solver_fix_evidence.md`, `cpd_solver_lifecycle_audit.md`, `cpd_solver_usage_audit.md`, `cpd_domain_variable_evidence_matrix.md`, `cpd_consumer_inventory.md`.
- Probes: `probes/probe_01_strang_ordering.py`, `probes/probe_02_hermiticity.py`, `probes/probe_03_normalization.py`, `probes/probe_04_fourier.py`, `probes/probe_05_potentials.py`, `probes/probe_06_time_dependent.py`, `probes/probe_07_convergence.py`, `probes/probe_08_energy_momentum.py`, `probes/probe_09_vortex.py`, `probes/probe_10_absorber.py`, `probes/probe_11_cpu_gpu.py`, `probes/probe_12_resolution.py`.
- Domain 27 Artifacts: `nvidia_validation/domain27_zero_floor/domain27_zero_floor_physics.json`, `nvidia_validation/domain27_zero_floor/domain27_zero_floor_comparison.json`, `nvidia_validation/domain27_zero_floor/pix2text_extraction_report.json`, `nvidia_validation/domain27_zero_floor/zero_floor_classification.py`, `nvidia_validation/domain27_zero_floor/physics_integration.py`.

### 3.2 Preserved and Verified Absent Declarations (32 files)
All 32 entries declared with `"absent": true` in v1.0 were verified to be **completely absent from disk**, preserving intentional absence and negative-control records:
- Domain 27 absent records: `domain27_zero_floor_physics.json`, `domain27_zero_floor_comparison.json`, `pix2text_extraction_report.json`.
- Domain 19–24 absent folders: `domain19_cuda_residency/*`, `domain20_fft_performance/*`, `domain21_precision_zero_floor/*`, `domain22_memory_scaling/*`, `domain23_power_thermal/*`, `domain24_architecture_comparison/*`.
- Probe absent raw text outputs: `probes/probe_01_strang_ordering.txt` through `probes/probe_12_resolution.txt`.

### 3.3 Modified Files Accounted by Later Epochs (6 files)
Six files have evolved since manifest v1.0 (2026-11-21). Their current disk states match the subsequent baseline manifests (`cpd_certification_manifest_v8.json`, dated 2026-11-23):
1. `CUSTOM-INSTRUCTIONS.md`: 22,091 B $\rightarrow$ 24,702 B (SHA-256: `07448a7c45af...`)
2. `cpd_final_audit.md`: 8,846 B $\rightarrow$ 17,811 B (SHA-256: `1395005461ab...`, matches v8)
3. `cpd_producer_authenticity_audit.md`: 5,175 B $\rightarrow$ 5,172 B (SHA-256: `95f4fb6b3188...`, matches v8)
4. `cpd_independent_physics_validation.md`: 1,996 B $\rightarrow$ 2,726 B (SHA-256: `e8f0f9b366fa...`, matches v8)
5. `cpd_detached_inventory.md`: 5,550 B $\rightarrow$ 5,643 B (SHA-256: `86e31bbf413f...`, matches v8)
6. `nvidia_validation/domain27_zero_floor/generate_validation_artifacts.py`: 15,062 B $\rightarrow$ 15,107 B (SHA-256: `220eaac1bfcc...`)

---

## 4. Manifest Lineage Map

| Manifest Artifact | Date | File Count | Byte Volume | Scope / Epoch |
| :--- | :---: | :---: | :---: | :--- |
| `cpd_certification_manifest.json` (v1.0) | 2026-11-21 | 72 | 1,051,846 B | Initial CPD baseline freeze |
| `cpd_certification_manifest_v2.json` | 2026-11-22 | 260 | ~35 MB | Intermediate expansion |
| `cpd_certification_manifest_v8.json` (v8.0) | 2026-11-23 | 406 | 52,833,922 B | Complete pre-remediation freeze |

---

## 5. Next Steps Alignment (Priorities 2 & 3)

1. **Priority 2 — GPU Execution & Measurement Certification:**
   - Execute controlled profiling with live `nvidia-smi` telemetry to verify whether laptop clock transitions account for $N=32$ timing variance.
   - Refactor benchmark reporting terminology to classify `step_sequence()` as a **solver execution interval including transfers**, reserving "kernel-only" strictly for synchronized in-VRAM kernel execution.
2. **Priority 3 — Production Dependency Compatibility:**
   - Define a clean, isolated virtual environment to test installation reproducibility from declared metadata without mutating the shared production install.
   - Reconcile `pyproject.toml:43` (`cupy-cuda12x` vs `cupy-cuda13x`) and `requirements.txt`.
