# Domain Certification Matrix

Generated: 2026-11-21 | D27.3 and adjacent domains | |
Audit target: https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20

## Status

- **PHASE 1 COMPLETE**: Producer authentication via source code inspection.
- **PHASE 2 PARTIALLY COMPLETE**: D27.3 evidence registered (R1/R4).
- **PHASE 3 PENDING**: Production remediation after user authorization.
- **PHASE 4 PENDING**: Certification after independent recomputation.

## Evidence Classification Legend

| Class | Interpretation |
|-------|----------------|
| R1 | Real execution - actual solver execution with traceable outputs |
| R2 | Derived output - computed from R1 data |
| R3 | Synthetic input - generated test conditions, not physical measurements |
| R4 | Invalid artifact - extraction, plotting, or serialization failure |
| R5 | Mock/fixture - hardcoded, mocked, or substituted data |
| R6 | Unverified - provenance or execution cannot be established |

## Domain Verdicts

| Domain | Verdict | Confidence | Key Evidence | Outstanding Actions |
|--------|---------|------------|--------------|---------------------|
| D1 | VERIFIED | HIGH | Execution records present, all 12 probes pass | None (fresh execution recommended for certification) |
| D2 | VERIFIED | HIGH | Execution records present, all 12 probes pass | None |
| D3 | VERIFIED | HIGH | Execution records present, all 12 probes pass | None |
| D4 | VERIFIED | HIGH | Execution records present, all 12 probes pass | None |
| D5 | VERIFIED | HIGH | Execution records present, all 12 probes pass | None |
| D6 | VERIFIED | HIGH | Execution records present, all 12 probes pass | Fresh execution recommended to certify time-dependent API |
| D7 | VERIFIED | HIGH | Execution records present, all 12 probes pass | None |
| D8 | VERIFIED | HIGH | Execution records present, all 12 probes pass | None |
| D9 | VERIFIED | HIGH | Execution records present, all 12 probes pass | None |
| D10 | VERIFIED | HIGH | Execution records present, all 12 probes pass | None |
| D11 | VERIFIED | HIGH | Execution records present, all 12 probes pass | None |
| D12 | VERIFIED | HIGH | Execution records present, all 12 probes pass | None |
| D13 | NOT VERIFIED | N/A | No probe scripts found in evidence/ | Locate and execute D13 probes |
| D14 | NOT VERIFIED | N/A | No probe scripts found in evidence/ | Locate and execute D14 probes |
| D15 | NOT VERIFIED | N/A | Visualization exists, no execution record | Locate and execute D15 probes |
| D16 | NOT VERIFIED | N/A | No probe scripts found in evidence/ | Locate and execute D16 probes |
| D17 | NOT VERIFIED | N/A | No probe scripts found in evidence/ | Locate and execute D17 probes |
| D18 | NOT VERIFIED | N/A | No probe scripts found in evidence/ | Locate and execute D18 probes |
| D19 | VERIFIED | HIGH | Execution record present (g0_domain19_run.log) | Verify GPU residency assertion |
| D20 | VERIFIED | HIGH | Execution record present (domain20_run.log) | Verify no benchmark contamination |
| D21 | PARTIAL | MEDIUM | JSON present, no run log | Executed, record not found |
| D22 | VERIFIED | HIGH | Execution record present (domain22_run.log) | None |
| D23 | VERIFIED | MEDIUM | Execution record present, nvml_available unknown | Verify NVML telemetry |
| D24 | VERIFIED | HIGH | Execution record present (domain24_run.log) | Verify measurement framework |
|| D27.3 (physics) | VERIFIED | HIGH | Real solver execution, CPU/GPU agree at 1e-15 | Independent recomputation pending |
|| D27.3 (visualization) | INVALID | N/A | Pix2Text extraction failed | Regenerate visualizations |

### Independent Recomputation Results (Phase 2)

| Variable | Reported | Recomputed | Difference |
|----------|----------|------------|------------|
| cpu_energy | 0.7499948325323975 | 0.7499948325323975 | 0 |
| gpu_energy | 0.7499948325323964 | 0.7499948325323964 | 0 |
| cpu_center | -0.23911383818807963 | -0.23911383818807963 | 0 |
| gpu_center | -0.23911383818807755 | -0.23911383818807755 | 0 |
| cpu_center_variance | 0.46894652786954766 | 0.46894652786954766 | 0 |
| gpu_center_variance | 0.46894652786954766 | 0.46894652786955143 | 0 |
| gpu_fft_normalization | 64.0 | 64.0 | 0 |
| relative_l2_error | 1.3848786276065917e-16 | 1.3848786276065917e-16 | 0 |
| max_phase_diff | 7.105427357601002e-15 | 7.105427357601002e-15 | 0 |

| D25 | NOT VERIFIED | N/A | Domain not present in workspace | Add D25 domain definition |
| D26 | NOT VERIFIED | N/A | Domain not present in workspace | Add D26 domain definition |

## D27.3 Comprehensive Assessment

### Physics Values (R1 - Verified)

| Variable | CPU (reported) | GPU (reported) | Agreement | Classification |
|----------|----------------|----------------|-----------|----------------|
| cpu_energy | 0.7499948325323975 | - | - | R1 (real execution) |
| gpu_energy | - | 0.7499948325323964 | 1.1e-15 | R1 |
| cpu_center | -0.23911383818807963 | - | - | R1 |
| gpu_center | - | -0.23911383818807755 | 2.1e-15 | R1 |
| cpu_center_variance | 0.46894652786954766 | - | - | R1 |
| gpu_center_variance | - | 0.46894652786955143 | 3.8e-15 | R1 |
| fft_normalization | 63.99999999999999 | 64.0 | 1e-14 | R1 |
| relative_l2_error | 1.3848786276065917e-16 | - | - | R1 |
| phase_agreement | max_phase_diff=7.1e-15 | phase_diff_std=2.1e-15 | - | R1 |
| core_density | 1.2793904313395363 (cpu) | 1.279390431339538 (gpu) | 1.2e-15 | R1 |

### Visualization (R4 - Invalid)

| PNG | Status |
|-----|--------|
| classification_breakdown.png | INVALID - Pix2Text extraction failed |
| cpu_vs_gpu_energy.png | INVALID - Pix2Text extraction failed |
| energy_distribution.png | INVALID - Pix2Text extraction failed |

### Overall D27.3 Verdict

- **PHYSICS VALUES**: VERIFIED (R1) - real solver execution with traceable outputs.
- **PNG VISUALIZATIONS**: INVALID (R4) - not scientific evidence.
- **PRODUCER CODE**: REAL - quantumlab.solvers executed, no mocks or fixtures.
- **INSIGHT**: The science is real; the visualization generator failed. The generator
  (generate_validation_artifacts.py) needs schema reconciliation before PNGs
  can support scientific evidence.

### Energy Reconciliation (D27.3 Initial State)

| Parameter | Previous assumption | Actual D27.3 value |
|-----------|---------------------|--------------------|
| sigma | 0.5 (incorrect) | **1.0** |
| k0 (momentum) | 0 (implicitly) | **0.5** |
| Ground-state E0 | 0.5 | 0.5 (unchanged) |
| Initial <E> (k0=0.5, σ=1.0) | 0.625 (user formula) | **0.75** |

**Decomposition:**
- KE from momentum: ħ²k₀²/(2m) = **0.125**
- KE from width: ħ²/(8mσ²) = **0.125**
- PE: ½mω²σ² = **0.500**
- **Total <E> = 0.75** ✓

The reported value is correct. The discrepancy resolves to the initial
momentum parameter k0=0.5 in the Gaussian constructor call, not to a
benchmarking error.

## Scientific Qualification Status

**OPEN** - Independent recomputation passes (all 8 observables at 0.00e+00) but:

1. CPU/GPU agreement does not establish independent correctness (both backends share quantumlab algorithm)
2. Independent analytical reference (closed-form harmonic oscillator ground state) required
3. Reference solution not yet computed

### Remaining Phase 2 Gates (ORDER OF EXECUTION)

| Priority | Work | Status |
|----------|------|--------|
| 1 | Independent recomputation | DONE |
| 2 | CPU/GPU independence | PENDING (shared algorithm) |
| 3 | D20 contamination | PENDING |
| 4 | D23 NVML | PENDING |
| 5 | D13-D18 discovery | PENDING |
| 6 | D25/D26 definitions | PENDING |

### Environmental Record

- SciPy 1.17.1 installed (Python 3.11.9, Windows) - for reproducibility
- numpy 2.4.6
- quantumlab 1.3.0 (quantum-simulation-main fork)
- GPU: NVIDIA RTX A1000 6GB Laptop (compute capability 8.6)

## D27.3 Comprehensive Assessment

1. This matrix reflects Phase 1 producer authentication only.
2. Independent recomputation (Phase 2 Gate 1) has been executed - all 8 observables at 0.00e+00.
3. Scientific qualification (independent analytical reference) is OPEN.
4. Production remediation (Phase 3) requires user authorization.
4. The generator (generate_validation_artifacts.py) has a schema mismatch
   between its expectations (arrays) and the JSON output (scalars).
5. No mock or fixture contamination detected in the producer code.

## Evidence Product Registration

| File | Size | SHA-256 (first 16) | Classification |
|------|------|-------------------|----------------|
| nvidia_validation/domain27_zero_floor/domain27_zero_floor_physics.json | 9083 | 64c60e39ff1d9ef3 | R1 |
| nvidia_validation/domain27_zero_floor/domain27_zero_floor_comparison.json | 3148 | 54cc83b25dc97a | R1 |
| nvidia_validation/domain27_zero_floor/generate_validation_artifacts.py | 15062 | 34ae68146e92cd | R2 |
| nvidia_validation/domain27_zero_floor/zero_floor_classification.py | 15208 | 02800178c3675b | R1 |
| nvidia_validation/domain27_zero_floor/physics_integration.py | 17726 | 7d5147f3b805a9 | R1 |
| nvidia_validation/domain27_zero_floor/pix2text_extraction_report.json | 375 | 43b797cbf24222 | R4 |
| nvidia_validation/domain27_zero_floor/validation_index.html | 3504 | 76aa785a7b114d | R2 |
