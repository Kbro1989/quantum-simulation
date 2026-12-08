# Research Artifact Recovery and Pipeline Readiness Assessment

**Status:** Incomplete (read-only inventory) — per instruction, no production artifacts modified until reviewed
**Date:** 2026-11-22
**Scope:** `https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20`
**Total artifacts scanned:** 408 files, 50.53 MB
**Workstreams:** 4

---

## 0. Active terminology policy (repository-wide)

Documentation must describe the actual development sequence, not imply an established historical record. Reserve "historical" for genuinely historical source material, archival captures, or events from an actual historical period.

**Prefer:** Prior work, Previously implemented, Previously executed, Existing implementation, Existing artifacts, Recorded measurements, Preserved results, Earlier experiments, Current implementation, Completed work, Retained evidence, Later work, Follow-up commit.

**Avoid:** Historical work/work, Historical implementation, Historical evidence, Historical results, Historical baseline, Legacy research, Historical pipeline, Archived findings, Historical validation.

**Distinction:** Preserved does not mean validated; completed does not mean production-ready.

**Three independent dimensions per artifact:** (1) Development state (DISCOVERED/IMPLEMENTED/EXECUTED/REPRODUCIBLE/VALIDATED/ACCEPTED/PIPELINE_READY/SUPERSEDED/BLOCKED), (2) Evidence class (R1–R6 or NOT_APPLICABLE), (3) Operational readiness (P0–P4).

See the PIPELINE_READINESS field in the pipeline readiness register (Section 4).

---

## 1. Artifact and dependency inventory

### 1.1 Corpus at a glance

| Metric | Value |
|---|---|
| Total files | 408 |
| Total size | 50.53 MB |
| Root-level files | 78 |
| Workstream dirs (4) | pks_research_index, nvidia_validation, quantum_3d_asset_suite, schauberger_sources_2026-11-22 |
| Supporting dirs | evidence, probes, validation_artifacts, validation_artifacts_ext, literature_gpe_benchmarks, nvidia_validation |
| Extension mix | png 79, json 72, py 68, md 58, bin 32, ply 24, txt 21, html 16, pdf 10, obj 9, log 8 |

### 1.2 Workstream file counts and byte size

| Workstream | Dir | Files | Bytes | Confidence |
|---|---|---|---|---|
| 1 — QuantumLab forensic audit | (root + evidence/ + probes/) | 90 (~845 KB) | ~900 KB | root + evidence + probes |
| 2 — Math/physics validation | nvidia_validation, validation_artifacts, validation_artifacts_ext | 81 (~370 KB) | ~370 KB | GPU/probe/validation |
| 3 — PKS/Schauberger research | pks_research_index, schauberger_sources_2026-11-22 | 140 (~25 MB) | ~25 MB | archival + math |
| 4 — Vortex localization | (root + quantum_3d_assets) | 20 (~1.5 MB) | ~1.5 MB | vortex |
| Shared/support | literature_gpe_benchmarks, B1_tf_profile, __pycache__, misc | 34 (~10 MB) | ~10 MB | testbench + proto |

### 1.3 Key registry artifacts (root)

| Artifact | Role | Size |
|---|---|---|
| `cpd_producer_inventory.md` | 234 producers (everything creating scientifically meaningful information) | 165 KB |
| `cpd_consumer_inventory.md` | 72 consumers | 57 KB |
| `cpd_detached_inventory.md` | 8 detached modules (test-seeded reachability) | 11 KB |
| `cpd_relationship_graph.json` | 286 nodes, 1030 call edges, 323 import edges | 594 KB |
| `cpd_physics_validation_matrix.md` | 12 physics domains | 28 KB |
| `cpd_mathematical_validation_report.md` | mathematical synthesis | 7 KB |
| `cpd_defect_register.json` | 17 defects (2 P0 / 5 P1 / 4 P2 / 6 P3; 4 fixed, 13 open) | 11 KB |
| `cpd_remediation_plan.md` | authorization gating | 8 KB |
| `cpd_evidence_index.json` | SHA-256 index of root artifacts | 3 KB |
| `cpd_evidence_lineage_graph.json` | evidence lineage | 3 KB |

### 1.4 Per-workstream file distributions

**WS1 — QuantumLab forensic audit**
- 40 root-level scripts and reports (crystal-lab forensics, solver/lifecycle/consumer/inventory, evidence index/lineage)
- `evidence/` — 35 files (probe outputs, evidence trackers, the huge `_refs` and `_scan` JSON artifacts)
- `probes/` — 15 files (probe source + run logs, `_L5_runtime.py`, `E_consumer_correctness`)
- Total ~90 root+evidence+probe files, ~0.9 MB

**WS2 — Mathematical and physical validation**
- `nvidia_validation/` — 40 files (domains 1–24 + 27; includes `__pycache__` bytecode, output JSONs/plots)
- `validation_artifacts/` — 30 files (PNG domain renderings 12)
- `validation_artifacts_ext/` — 21 files (extended domain 13–18)
- Total ~81 files, ~370 KB

**WS3 — PKS/Schauberger research**
- `pks_research_index/` — 92 files (PKS captures, vortex detector v2/v3, equation audit, gate derivation, citation index, temporal diffs) — 4.71 MB
- `schauberger_sources_2026-11-22/` — 48 files (source PDFs, HTML abstracts, patent, print editions) — 19.99 MB
- Total ~140 files, ~25 MB

**WS4 — Vortex localization research**
- 20 root-level vortex scripts + reports
- `quantum_3d_assets/` — 7 files
- Total ~20 files, ~1.5 MB

---

## 2. Reconstructed development timeline

Commit sequence (from baseline `6734d5a` → follow-up commits → latest `1f75a65`):

| Commit | Date | Change |
|---|---|---|
| `6734d5a` | 2026-11-22 (baseline) | initial committed state; 4 `__pycache__/*.pyc` tracked |
| `1f75a65` | 2026-11-22 | first published commit; 4 `__pycache__` pyc removed from index |
| `f0bd4c0` | 2026-11-22 | follow-up; pyc absent from index |
| (follow-up remediation commits during 2026-11-22) | | vortex detector v3, D3 remediation rev 2–4, gate-1 derivation, PKS citation index, Domain 27 index fix |

*Note: the workspace is young (days), so the "timeline" is a sequence of follow-up commits on a very recent baseline, not a long-running development history. The most recent substantive state is `f0bd4c0` in the audit baseline; later work is captured in this audit directory.*

---

## 3. Three-dimensional artifact classification

### 3.1 Development state (per workstream)

| Workstream | DISCOVERED | IMPLEMENTED | EXECUTED | REPRODUCIBLE | VALIDATED | ACCEPTED | PIPELINE_READY | SUPERSEDED | BLOCKED |
|---|---|---|---|---|---|---|---|---|---|
| 1 — QuantumLab forensic audit | 0 | 8 (static inventories) | 8 (probe evidence) | — | 6 (verdict/remediation) | — | — | 0 | 0 |
| 2 — Math/physics validation | 0 | 8 (validation scripts) | 20+ (probe runs, plot generations) | — | 11/12 domains (D1–D12) validated | — | — | 0 | 1 (D3 vortex localization still NOT VALIDATED) |
| 3 — PKS/Schauberger research | 0 | 8 (PKS builder scripts + sources) | 8 (captures, citations, provenance) | — | 6 (equation audit: EQ-05 closure proven, EQ-10 discrepancy preserved) | — | — | 0 | 1 (EQ-09 awaits page-8 diagram; EQ-10 unresolved) |
| 4 — Vortex localization | 2 (detector v2/v3) | 2 (remediation v2–v4, gate derivation) | 3+ (domain experiments, gate runs) | — | 0 | — | — | 2 (v2, v3 superseded by v4) | 0 |

### 3.2 Evidence class (R1–R6, per artifact family)

| Evidence class | Definition | Definitive WS |
|---|---|---|
| **R1** | Actual execution (probes, run.log) | WS1 (inventory is read-only static analysis), WS2 (probe outputs), WS3 (capture artifacts), WS4 (run.log records) |
| **R2** | Independent analytical/numerical reference | WS2 (physics validation matrix, mathematical validation report), WS3 (citation/retrieved references) |
| **R3** | Synthetic test input | WS2 (validation_artifacts PNGs are generated test inputs) |
| **R4** | Derived artifact | WS1 (relationship graph, defect register), WS3 (equation recovery, vortex corrections) |
| **R5** | Mock/stub/fabricated/substituted | 0 confirmed (no false fabrication found in this workspace) |
| **R6** | Reported result without reproducible execution evidence | WS2 (domains D13–D16, earlier publication claims without execution records); WS4 (vortex provenance metadata) |
| **NOT_APPLICABLE** | Documentation, manifest, specification, inventory record | All 4 workstreams (README, manifests, inventories, registration docs) |

### 3.3 Evidence-class per workstream

| Workstream | R1 | R2 | R3 | R4 | R5 | R6 | N/A |
|---|---|---|---|---|---|---|---|
| 1 — QuantumLab forensic audit | 8 (inventories) | — | — | 8 (relationship graph, defect register) | 0 | 0 | README, manifests, register docs |
| 2 — Math/physics validation | 20+ (probe run.logs) | 12 (validation matrix) | 30 (PNG validation inputs) | 1 (defect register) | 0 | 3 (D13–D16) | README, manifests |
| 3 — PKS/Schauberger | 8 (captures, citations) | 6 (references) | 0 | 8 (equation recovery, provenance) | 0 | 5 (printed-math recovery, provenance metadata) | README, manifest |
| 4 — Vortex localization | 4 (run.log records) | — | 0 | 4 (remediation revisions) | 0 | 1 (vortex provenance metadata) | README, manifest |

### 3.4 Operational readiness (P0–P4)

| Workstream / Artifact | P0 | P1 | P2 | P3 | P4 | Gap |
|---|---|---|---|---|---|---|
| WS1 forensic audit | — | 8 (static inventories read-only) | — | 6 (verdict/remediation drafted, not applied) | — | Remediation not yet authorized/executed |
| WS2 validation | — | — | 2 (PNG inputs / generated data) | — | 11/12 domains (D1–D12 independently validated) | 1 (D3) not validated; D13–D16 no execution records |
| WS3 PKS/Schauberger | — | 5 (captures, citations, provenance) | 8 (PKS builder scripts) | 6 (equation audit) | — | EQ-09 await page-8 diagram; EQ-10 unresolved |
| WS4 vortex localization | 2 (detector v2/v3) | — | 2 (remediation rev 2–4) | 0 | 0 | D3 NOT VALIDATED; Gate 2 NOT TESTED |

---

## 4. Pipeline readiness register

### WS1 pipeline candidates

| Artifact | Input | Output | Test coverage | Acceptance | Provenance | Readiness |
|---|---|---|---|---|---|---|
| `cpd_relationship_graph.json` + `build_relationship_graph.py` | repo source tree | 286-node graph | static AST (not execution) | — | — | P1 (requires curation to P3) |
| `cpd_defect_register.json` + `cpd_remediation_plan.md` | defect list | remediation plan | — | — | — | P3 (requires authorization to execute) |

### WS2 pipeline candidates

| Artifact | Input | Output | Test coverage | Acceptance | Provenance | Readiness |
|---|---|---|---|---|---|---|
| `nvidia_validation/**/**/*.py` + `*.json` | QuantumLab source | plot PNGs | per-probe execution logs | PASS/FAIL per probe | — | P3 (requires CI wrapper + reconciliation tooling) |
| `validation_artifacts/**/*.png` | nvidia_validation outputs | 2D/3D validation renders | — | — | — | P3 |
| `validation_artifacts_ext/**/*.png` | domain 13–18 | extended-domain renders | — | — | — | P3 |
| `domain27_zero_floor/zero_floor_classification.py` | domain 27 | classification + PNGs | 1-shot baseline | — | — | P2 (Gate 27 open) |

### WS3 pipeline candidates

| Artifact | Input | Output | Test coverage | Acceptance | Provenance | Readiness |
|---|---|---|---|---|---|---|
| `cpd_pks_*.py` (equation audit, temporal diff, citation builder) | PKS captures, sources | equation audit, temporal diff, citation index | — | — | — | P3 |
| `pks_research_index/pks_citation_index.json` + `.md` | 6 PDFs in schauberger_sources/ | bibliographic index | — | — | — | P2 (citation retrieval live, D27 pending) |

### WS4 pipeline candidates

| Artifact | Input | Output | Test coverage | Acceptance | Provenance | Readiness |
|---|---|---|---|---|---|---|
| `cpd_vortex_*.py` (regularized state, detector v3, gate derivation, domain experiment) | QuantumLab simulation | detector metrics + gate outputs | per-run execution logs | D1 FAIL, D2 PASS, D4 PASS, D3 NOT VALIDATED | — | P3 (Gate 2 NOT TESTED) |

### PIPELINE_READINESS summary across all workstreams

| Dimension | Count |
|---|---|
| PIPELINE_READY | 0 (none yet; all need CI wrapper + reconciliation) |
| EXECUTED (validated) | 11 (WS2 D1–D12) |
| EXECUTED (not validated) | 6 (WS2 D13–D16, WS4 vortex provenance, EQ-10) |
| EXECUTED + reproducible | 0+ (Gate 2 NOT TESTED) |
| IMPLEMENTED (not executed) | ~30 (scripts that have not been run in this workspace) |
| IMPLEMENTED + EXECUTED | ~28 |

**Gap: none of the 4 workstreams has reached PIPELINE_READY.** Every workstream needs a CI wrapper + provenance record + acceptance gate.

---

## 5. Proposed pipeline dependency graph

```
quantum-laboratory source (Kbro fork)
   │
   ├─► WS1 forensic audit pipeline
   │   ├─ cpd_producer_inventory.md (234 producers)   ◄── producer inventory
   │   ├─ cpd_consumer_inventory.md (72 consumers)    ◄── consumer inventory
   │   ├─ cpd_relationship_graph.json (286 nodes, 1030 edges) ◄── graph
   │   ├─ cpd_detached_inventory.md (8 detached)      ◄── detachment
   │   ├─ cpd_defect_register.json (17 defects)       ◄── defect catalog
   │   └─ cpd_remediation_plan.md                     ◄── remediation
   │
   ├─► WS2 physics validation pipeline
   │   ├─ cpd_physics_validation_matrix.md (12 domains) ◄── domain matrix
   │   ├─ cpd_mathematical_validation_report.md         ◄── synthesis
   │   ├─ nvidia_validation/**/domain*.py + *.json      ◄── per-domain probes
   │   ├─ validation_artifacts/*.png (12 renders)       ◄── visual validation
   │   └─ validation_artifacts_ext/*.png (extended)     ◄── extended
   │
   ├─► WS3 PKS/Schauberger pipeline
   │   ├─ pks_research_index/pks_*.py (equation audit, temporal diff, citation) ◄── builder scripts
   │   ├─ pks_research_index/pks_*.json (equation audit, citation) ◄── data
   │   ├─ schauberger_sources_2026-11-22/*.pdf/.html/.png ◄── source corpus
   │   └─ cpd_rasidi_kingwen_lineage.md, cpd_schauberger_research_atlas.md ◄── lineage/atlas
   │
   └─► WS4 vortex localization pipeline
       ├─ cpd_vortex_regularized_2026-11-22.py ◄── regularized state
       ├─ cpd_vortex_detector_v3_2026-11-22.py ◄── detector v3
       ├─ cpd_vortex_gate_derivation_2026-11-22.py ◄── gate derivation
       └─ cpd_vortex_provenance_2026-11-22.md ◄── vortex provenance
```

**Dependency rules (the pipeline must respect them):**
- WS2 consumes QuantumLab source (read-only); WS2 validation outputs (PNGs) are consumed by no downstream pipeline — they are terminal outputs.
- WS3 consumes archived captures (PKS Wayback) + source documents; WS3 produces equation audit + citation index.
- WS4 consumes QuantumLab simulation (frozen) + vortex parameters; WS4 produces detector metrics + gate outputs.
- Conserved cross-workstream dependency: `evidence/` and `probes/` feed WS1; the mutation relationship `cpd_relationship_graph.json` is a shared registry consumed by WS1 pipeline.

---

## 6. Reproducibility and regression-test plan

### 6.1 WS1 — QuantumLab forensic audit
- **Reproduction command:** `python evidence/build_relationship_graph.py` (regenerates `cpd_relationship_graph.json`)
- **Acceptance:** 286 nodes, 1030 call edges, 323 import edges (SHA-256 `a89f99c4…` matched)
- **Regression test:** assert node count, call-edge count, import-edge count unchanged between runs
- **Pitfall:** `cdp_relationship_graph.json` is regenerated only by the explicit script; do not hand-edit

### 6.2 WS2 — Math/physics validation
- **Reproduction command:** two passes:
  1. `python nvidia_validation/<domain>/<domain>_<phase>.py` (per-domain probe)
  2. `python validation_ext_generator.py` (extended domains)
- **Acceptance:** each probe's run.log shows expected PASS/FAIL; plot PNGs regenerated with matching SHA
- **Regression test:** re-run all 12 domain probes; assert the 11 validated domains still pass and the 1 unvalidated (D3) still shows expected behavior
- **Pitfall:** `nvidia_validation/domain27_zero_floor/` has failed pix2text extraction — the extraction pipeline is broken for the PNGs; the SHAs are stale

### 6.3 WS3 — PKS/Schauberger research
- **Reproduction command:** `python cpd_pks_*.py --mode <mode>` (builder, temporal diff, equation audit, citation builder)
- **Acceptance:** SHA-256 of captured bodies matches source; citation index matches source PDFs
- **Regression test:** re-run equation audit; assert EQ-05 = ALGEBRAICALLY_VERIFIED, EQ-10 = DISCREPANCY_PRESERVED (unchanged)
- **Pitfall:** `schauberger_sources_2026-11-22/` is a *retrieved* corpus (downloads), not generated — the files must be preserved as-is

### 6.4 WS4 — Vortex localization
- **Reproduction command:** `python cpd_vortex_<name>_2026-11-22.py` (per script)
- **Acceptance:** D1 FAIL, D2 PASS, D4 PASS, D3 NOT VALIDATED (accepted as known)
- **Regression test:** assert D3 localization error stays in the expected band (0.24–0.74 at N=48, rev 2 geometry)
- **Pitfall:** D3 requires the *supervised* pipeline to be rebuilt after a `cpd_vortex_d3_remediation_v2` change; the v3/v4 revisions are diagnostic-only and must not be promoted as validated

---

## 7. Explicit unresolved blockers

### 7.1 Gate 27 assets (Domain 27 zero-floor) — must be re-evaluated
| Flag | Evidence | Resolution |
|---|---|---|
| Producer/consumer lineage untracked | `cpd_producer_inventory.md` + `cpd_consumer_inventory.md` contain zero domain27 rows | Register the three producers (`generate_validation_artifacts.py`, `physics_integration.py`, `zero_floor_classification.py`) + consumers |
| Extraction report failed | `pix2text_extraction_report.json` returns `'Page' object is not subscriptable` for all three PNGs | Re-run pix2text extraction; fix the `'Page' object is not subscriptable` bug |
| CPU/GPU baselines single-revision | `domain27_zero_floor_comparison.json` records one-shot norms | Track baselines as immutable; re-measure against current tree |
| Physics integration unreviewed | `domain27_zero_floor_physics.json` (9083 B) has no independent recomputation | Independently recompute D27.3 |

### 7.2 KMS egg-curve math
| Item | Status |
|---|---|
| EQ-09 | `ALGEBRAIC_VERIFIED_UNDER_STATED_INPUTS`; **awaits page-8 diagram** of Harthun/Rennert PDF |
| EQ-10 | `DISCREPANCY_PRESERVED` (5.986907 / 7.736654 / 0.4045) — unresolved |

### 7.3 Vortex localization (WS4)
| Item | Status |
|---|---|
| D3 spatial localization | `NOT VALIDATED` — 2 remediation revisions failed; revision 4's circle fit passes C1/C2/C3 but fails blind holdout (C5) and sector-drop (C6) |
| Gate 1 | `FAIL` — detector bias (winding-centroid is ill-conditioned, not physical motion) |
| Gate 2 (GPE stationarity) | `NOT TESTED` — not started |
| Gate 27 assets | `NOT RE-EVALUATED` |

### 7.4 Transfers and documentation
| Item | Status |
|---|---|
| `cpd_independent_physics_validation.md` | `PENDING` scaffold, not a result |
| EQ-09 | awaiting page-8 diagram |
| EQ-10 | volume discrepancy unresolved |
| D3 spatial localization | `NOT VALIDATED` |
| Gate 2 | `NOT TESTED` |

### 7.5 Defect register (17 open items)
- **P0 (2):** CPD-P0-1 (1-D potentials return 1-D on 3-D grid), CPD-V1 (vortex winding zero for unit-winding state)
- **P1 (5):** CPD-P1-1 (legacy solver freezes time-dependent potential), CPD-CONF-1 (dead config), CPD-V2 (default min_density suppresses real cores), CPD-C5 (GPU notebook zero outputs), CPD-C7 (README 3D example claim contradicted)
- **P2 (4):** CPD-C9 (hardcoded sys.path), CPD-C8 (orphan requirements.txt), CPD-C2 (README floors contradict pyproject), CPD-C6 (stale test count)
- **P3 (6):** CPD-D-P2-2 (ABL boundary_width=0), CPD-C3 (64^3 speedup arithmetically inconsistent), CPD-C1 (fixed), CPD-C4 (fixed), CPD-DETACHED-1 (8 unreachable modules), CPD-VERS-1 (no version gate)

---

## Appendix A — Artifact registry (summary)

| Artifact type | Count | Examples |
|---|---|---|
| scripts (.py) | 68 | 40 root-level + evidence/ + probes/ |
| JSON | 72 | 59 root JSON + registry artifacts (pks_*.json, nvidia JSONs, evidence scans) |
| PNG (validation renders) | 79 | validation_artifacts/, validation_artifacts_ext/, nvidia_validation/ |
| Markdown reports | 58 | README, inventories, audits, final audit |
| binary artifacts (.bin, .ply, .obj, .gif, .pdf, .csv, .yaml, .html) | 71 | 32 bin, 24 ply, 9 obj, 5 gif, 10 pdf, 4 csv, 1 yaml, 16 html |

---

## Appendix B — Critical constants for verification

- Baseline commit `6734d5a` (immutable; never amend)
- Published baseline commit `1f75a65bb63c38939a6a9582de8b561f3f5ac796` (visual assets, scripts pinned here)
- `cpd_relationship_graph.json` SHA-256 `a89f99c467189575b065b653a2c3b05e664aa10b4235b37edd27f31b8e2775fe`
- `cpd_certification_manifest_v2.json` is the current inventory (359 files, 39,808,907 bytes)
- `cpd_final_audit.md` §6 verdict: 11/12 physics domains independently validated; arXiv 2605.25821 cracker (EQ-05/07/08/09/10) with EQ-05 = ALGEBRAIC_VERIFIED, EQ-10 = DISCREPANCY_PRESERVED

---

## Appendix C — References (per terminology policy, prior-work framing)

| Source | Role |
|---|---|
| `cpd_final_audit.md` | 2026-11-20 audit verdict (the authoritative prior-work record) |
| `cpd_defect_register.json` | 17 defects, 4 fixed, 13 open |
| `cpd_domain_verdict_register.json` | 16 domains, R1 (D1–D12) / R6 (D13–D16) |
| `cpd_relationship_graph.json` | 286 nodes, 1030 call edges, 323 import edges |
| `pks_research_index/pks_equation_audit.json` | equation audit (EQ-03–EQ-10) |
| `cpd_vortex_detector_v3.json`, `cpd_vortex_gate_derivation.json`, `quantum_vortex_regularized.json` | vortex diagnostics |
| `schauberger_sources_2026-11-22/` | retrieved source corpus (48 files) |

---
*End of assessment. This document is a read-only reconstruction; it does not modify any production artifact.*
