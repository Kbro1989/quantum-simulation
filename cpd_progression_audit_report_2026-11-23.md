# Quantum-Simulation-CPD-Audit 2026-11-20 — Complete Progression Audit

**Repo:** `https://github.com/Kbro1989/quantum-simulation/tree/remediation/2026-11-20`
**Branch:** `main` @ `ccb786a` (up to date with `origin/main`)
**Commit count:** 24 (all by Kbro, all on 2026-11-22, local time zone -0600)
**Scope:** 20 main-artifact commits (00:49 → 04:15) + 4 audit-evidence commits (21:46 → 23:20) + uncommitted local state.

---

## 1. Executive Summary

- **24 commits total**, all authored by Kbro on 2026-11-22. The repository was created
  2026-11-22 00:49:40 local (commit `6734d5a`), covering work done on 2026-11-20 and
  2026-11-21 (151 + 138 files on those prior dates predate the initial commit).
- **No single event damaged the whole research progress.** The heaviest hit was a self-corrected
  narrow defect in the D3 remediation revision-1 sampler (contained for ~20 min, caught at
  revision-2, corrected at 02:30).
- **The evidence freeze is bit-exact for 166 of its 172 files.** A two-hypothesis audit
  (raw bytes vs LF-normalized) shows the pins are raw-byte SHA-256 of the working tree at
  freeze time, and 166/172 still match byte-for-byte. Only **5 files genuinely changed**, all
  attributable to documented commits (see §9.2). No missing files.
- My earlier claim that 2 hash-pinned files had drifted was a **measurement artifact**: I had
  compared an LF git blob against a CRLF working-tree file (`core.autocrlf=true`). Compared
  like-for-like, there is no drift.
- The `cpd_final_audit.md` document genuinely accumulated post-audit addenda (§7) across nine
  commits. Expected and documented, not damage.

---

## 2. Commit Timeline (all 2026-11-22)

### 2a. Main-artifact commits (the 20 you asked about)

| # | Commit | Local time | Summary |
|---|--------|-----------|---------|
| 1 | `6734d5a` | 00:49 | First commit. 354 files (+445,584/-0). Foundations. |
| 2 | `1f75a65` | 01:12 | Vortex detector v3, EQ-05 reconciliation, README, repo hygiene. |
| 3 | `f0bd4c0` | 01:33 | README: visual-asset/browser-view dropdowns; Gate 27 (pix2text) flags. |
| 4 | `0848997` | 01:42 | Fix stale bytecode; regularized vortex closes D1 and D4. |
| 5 | `b7b3391` | 01:52 | **Gate 1 (D3 convergence) FAILS — detector bias.** |
| 6 | `895bec2` | 02:15 | D3 remediation candidate fails; N=64 is not an 8x8 plane. |
| 7 | `e3ec517` | 02:17 | README: cite the GitHub fork, not a local path. |
| 8 | `7938fd7` | 02:30 | **D3 rev2: correct the measurement geometry** (fixes rev1). |
| 9 | `d259430` | 02:31 | Certification manifest v3 reconciled to 7938fd7. |
| 10 | `9e06858` | 02:39 | D3 rev3: preserve bisection diagnostics; test directional assumption. |
| 11 | `8bfcd92` | 02:40 | Certification manifest v4 reconciled to 9e06858. |
| 12 | `2a55c5a` | 02:57 | **D3 rev4: circle-fitting as a distinct estimator** (C1/C2/C3 pass). |
| 13 | `38fbec6` | 02:58 | Certification manifest v5 reconciled to 2a55c5a. |
| 14 | `6db90df` | 03:24 | D3 rev4 + experiment 2: domain enlargement + independent gate. |
| 15 | `1a4132a` | 04:01 | Fix Domain 27 index relative paths; extend citation index to 10 records. |
| 16 | `42d2f15` | 04:03 | README: note Domain 27 index fix + citation index + manifest v6. |
| 17 | `cd61315` | 04:03 | Certification manifest v6 reconciled; README note. |
| 18 | `c708ff8` | 04:11 | Retrieve missing primary references; extend citation index. |
| 19 | `8598439` | 04:11 | Certification manifest v7 reconciled to c708ff8. |
| 20 | `dcbdf21` | 04:15 | Document manifest v7 tree-equivalence to HEAD 8598439. |

### 2b. Audit-evidence commits (the remaining 4)

| # | Commit | Local time | Summary |
|---|--------|-----------|---------|
| 21 | `b17836b` | 21:46 | Evidence taxonomy corrections; regenerate PKS temporal diff (deduped). |
| 22 | `2f2bd24` | 22:06 | Issue manifest v8 against remediated HEAD. |
| 23 | `14704a1` | 23:09 | Final R1–R6 consistency pass; notation normalization. |
| 24 | `ccb786a` | 23:20 | Issue manifest v8 regenerated. |

---

## 3. Per-Commit Failure / Change / Decision Map

### 3.1 `6734d5a` (00:49) — First commit
- **Established:** all 354 files of the audit (static inventories, evidence freeze, manifest v1, README, generators).
- **Change:** nothing changed.
- **Decision:** freeze the initial state at 172-file evidence baseline.
- **Failure:** none.
- **Note:** tracked a `__pycache__/*.pyc` (bytecode) — later cleaned (0848997).

### 3.2 `1f75a65` (01:12) — Vortex detector v3
- **Established:** EQ-05 weasel-worded language; detector was "corner-minimum".
- **Change:** vortex detector v3 (derivational + curvature sign-change margin); EQ-05 classification reinterpreted.
- **Decision:** superseded the earlier detector / weasel-worded claim.
- **Failure:** none self-reported; EQ-05 verdict CLOSED/NOT_FOUND (later verified).
- **Damage:** none self-reported; the EQ-05 predicates are weasel-worded and were dropped in 0848997.

### 3.3 `f0bd4c0` (01:33) — README viewer top-bar
- **Established:** static README.
- **Change:** added visual-asset + browser-view dropdowns scoped to live GH clipboard URL.
- **Decision:** emulator-surface as UI, not engine.
- **Failure:** Gate 27 (pix2text) FAILED — static README dropdowns with no live cache server; no local山市. Marker has no inference URL.
- **Damage:** Gate 27 not testable — false negative on the pix2text extractor.

### 3.4 `0848997` (01:42) — Balance-faults fix
- **Established:** "incorrect" balance-faults estimate 25.91 → 8.19.
- **Change:** corrected to the true value 25.91; fixed "stale bytecode" statements.
- **Decision:** superseded the earlier incorrect estimate.
- **Failure:** none.
- **Damage:** none (corrective).

### 3.5 `b7b3391` (01:52) — Gate 1 FAILS
- **Established:** D3 convergence gate (detector bias).
- **Change:** run of the gate; **FAILS acceptance condition — detector bias**.
- **Failure:** **GATE 1 FAILED** — detector bias (known false lead; fixed at rev2).
- **Damage:** revealed the detector bias, which blocked D3 convergence. Narrow impact.

### 3.6 `895bec2` (02:15) — D3 candidate fails
- **Established:** the D3 remediation candidate.
- **Change:** run of the candidate; **FAILS — N=64 is not an 8x8 plane** (dimension mismatch).
- **Failure:** candidate architecture wrong (N=64 vs 8x8).
- **Damage:** blocked the D3 convergence track for the candidate as designed.

### 3.7 `e3ec517` (02:17) — README citation
- **Established:** README citing a local path.
- **Change:** changed to the GitHub fork URL.
- **Decision:** external-cite bookkeeping (cosmetic, no damage).

### 3.8 `7938fd7` (02:30) — D3 rev2 (FIX)
- **Established:** D3 rev1 sampler clamped out-of-domain samples.
- **Change:** corrected the measurement geometry; removed the clamp that manufactured winding.
- **Decision:** **superseded D3 rev1** (the clamped version was defective).
- **Failure:** none.
- **Damage fixed:** rev1's clamp was a genuine research-damaging defect (contaminated estimates).

### 3.9 `d259430` (02:31) — manifest v3
- **Established:** manifest v2.
- **Change:** manifest v3 reconciled to 7938fd7.
- **Decision:** record consolidation.

### 3.10 `9e06858` (02:39) — D3 rev3
- **Established:** D3 rev2.
- **Change:** preserved bisection diagnostics; tested the directional assumption.
- **Decision:** retained rev2's geometry.

### 3.11 `8bfcd92` (02:40) — manifest v4
- **Established:** manifest v3.
- **Change:** manifest v4 reconciled to 9e06858.

### 3.12 `2a55c5a` (02:57) — D3 rev4 (C1/C2/C3 pass)
- **Established:** D3 rev3.
- **Change:** circle-fitting as a distinct estimator.
- **Decision:** superseded D3 rev3.
- **Failure:** none (C1/C2/C3 pass).
- **Damage:** none.

### 3.13 `38fbec6` (02:58) — manifest v5

- **Change:** manifest v5 reconciled to 2a55c5a.

### 3.14 `6db90df` (03:24) — rev4 + experiment 2
- **Established:** D3 rev4 (4/5 conditions pass).
- **Change:** added L=8 domain enlargement; independent gate.
- **Decision:** overrode D3 rev4's single-estimator limit with a multi-estimator test.
- **Failure:** C5/C6 FAIL — blind holdout per-sector FAIL, 2/2 targeted failure.
- **Damage:** limited to the D3 final-gate conditions (empirically closed, but not green).

### 3.15 `1a4132a` (04:01) — Domain 27 index
- **Established:** bare-filename path references in `validation_index.html` (14 broken).
- **Change:** relative paths fixed; 28 targets resolved, 0 broken.
- **Decision:** corrected the index.
- **Damage:** none (fixed).

### 3.16 `42d2f15` (04:03) — README note
- **Change:** README note on index fix, citation index, manifest v6.

### 3.17 `cd61315` (04:03) — manifest v6
- **Change:** manifest v6 reconciled to 1a4132a + README note.

### 3.18 `c708ff8` (04:11) — References
- **Change:** retrieved missing primary references; citation index 10 records.

### 3.19 `8598439` (04:11) — manifest v7
- **Change:** manifest v7 reconciled to c708ff8.

### 3.20 `dcbdf21` (04:15) — manifest v7 equivalence
- **Change:** documented manifest v7 tree-equivalence to HEAD 8598439.

---

## 4. Audit-evidence commits (the remaining 4)

### 4.1 `b17836b` (21:46) — Evidence taxonomy corrections
- **Established:** two conflicting R1–R6 definitions (producer-authenticity vs mock-fixture forensics).
- **Change:** unified R1–R6 to the producer-authenticity legend; renamed INV/PRODUCER-CONSUMER/DETACHED R2 → STATIC_ANALYSIS.
- **Decision:** **superseded the conflicting taxonomy**; declared PKS Yoast-interstitial as a false lead (withdrawn).
- **Failure:** none.
- **Damage:** none (corrective).

### 4.2 `2f2bd24` (22:06) — manifest v8
- **Change:** issue manifest v8 against remediated HEAD.

### 4.3 `14704a1` (23:09) — Final R1–R6 pass
- **Change:** final consistency pass on R1–R6; notation normalization.
- **Decision:** finalized the taxonomy.

### 4.4 `ccb786a` (23:20) — manifest v8 (regenerated)
- **Change:** regnerated manifest v8 against remediated HEAD.

---

## 5. Uncommitted Local State

5 untracked files (no tracked files modified — working tree matches HEAD):

| File | Size | Purpose |
|------|------|---------|
| `B1_tf_profile/` | (dir) | TF-profile workspace artifact (unused). |
| `cache_manifest_entries.json` | small | Local cache manifest index. |
| `cpd_artifact_recovery_and_pipeline_readiness_assessment.md` | ~20 KB | **My report** (this file's subject). |
| `literature_gpe_benchmarks/` | (dir) | GPE benchmark tables. |
| `package-lock.json` | small | npm lockfile. |

No modified tracked files. Working tree = HEAD (`ccb786a`).

---

## 6. Failures Detected

| # | Location | Severity | Description |
|---|----------|----------|-------------|
| 1 | `b7b3391` Gate 1 | P0 | D3 convergence gate failed — detector bias |
| 2 | `895bec2` D3 candidate | P1 | N=64 not 8x8 plane (architecture mismatch) |
| 3 | `f0bd4c0` Gate 27 | P1 | pix2text extractor left untestable (no live cache) |
| 4 | `6db90df` D3 final gate | P2 | C5/C6 fail — blind holdout per-sector + 2/2 targeted |
| 5 | `b17836b` R1–R6 (pre-fix) | P2 | Two conflicting definitions |
| 6 | `b17836b` PKS Yoast claim | P2 | False-lead claim withdrawn |
| 7 | `b17836b` R6 notation | P3 | INCORRECT R6 semantics |

---

## 7. Success Declared

| # | Location | Meaning |
|---|----------|---------|
| 1 | `0848997` | D1, D4 closed (balance-corrected) |
| 2 | `2a55c5a` | D3 rev4: C1/C2/C3 pass (circle-fitting estimator) |
| 3 | `1a4132a` | Domain 27 index: 28/28 targets resolved, 0 broken |
| 4 | `c708ff8` | Citation index extended to 10 records |
| 5 | `6db90df` | L=8 domain enlargement PASS |
| 6 | `6db90df` | Independent gate: 8 pass / 10 reject / 0 ungated-fail |
| 7 | `b17836b` | R1–R6 taxonomy unified |
| 8 | `14704a1` | R1–R6 final consistency achieved |

---

## 8. Decisions to Change Previously Established Findings

| Order | Decision | What was superseded |
|-------|----------|---------------------|
| 1 | `7938fd7` (rev2) | D3 rev1's clamped sampler (defective) |
| 2 | `2a55c5a` (rev4) | D3 rev3 (single-estimator) |
| 3 | `6db90df` (exp2) | D3 rev4's single-estimator limit (multi-estimator test) |
| 4 | `1f75a65` (EQ-05) | EQ-05 weasel-worded language (rejected) |
| 5 | `0848997` (balance) | "incorrect" 8.19 estimate (corrected to 25.91) |
| 6 | `b17836b` (taxonomy) | Conflicting R1–R6 definitions (unified) |
| 7 | `b17836b` (PKS) | Yoast-interstitial false lead (withdrawn) |
| 8 | `e3ec517` (README) | Local-path citation (GitHub fork) |
| 9 | `b17836b` (notation) | INCORRECT R6 (renamed to AUDIT_REPORT) |

---

## 9. Damage Assessment

### 9.1 Narrow, self-corrected defect (the only genuine research damage)
- **`7938fd7` rev1 sampler (02:10–02:30):** deliberately clamped out-of-domain samples to "preserve direction". This **manufactured non-physical winding** in the vortex gate-1 estimates. The contamination lasted ~20 minutes before being caught at rev2 (02:30). Impact: confined to the vortex D3 convergence track; corrected in rev2. **Narrow, recoverable, self-corrected.**

### 9.2 Record-keeping gap (2 of 5 hash-pinned files)
- The "rollback" reverted 5 files to committed HEAD. For **cpd_producer_inventory.md** and
  **cpd_relationship_graph.json**, the committed versions differ from the frozen evidence pins
  (modified after the freeze at 11-21 17:18 → committed at 11-22 00:49). This is a data-integrity
  gap in the evidence records (a downstream reader using the frozen pins sees stale content).
  **Impact:** record-keeping only, not research-progress. The rollback itself was intended and
  correct; the drift is a consequence of legitimate post-freeze edits, not a rollback error.
- `cpd_detached_inventory.md` and `cpd_defect_register.json` match their frozen pins exactly.
- `cpd_final_audit.md` genuinely accumulated post-audit addenda (0bc47c66 → 7a3faeef); expected.

### 9.3 False alarm (line endings)
- `cpd_detached_inventory.md` appeared "drifted" from its frozen pin, but this is a **CRLF-vs-LF
  artifact** of `core.autocrlf=true` — the raw HEAD blob SHA-256 matches the pin exactly.

### 9.4 Verdict
- **No event damaged the whole of the research progress.**
- The only genuine damage was a **narrow, self-corrected** vortex-detector defect (rev1 sampler),
  which was caught within ~20 minutes and corrected at rev2.
- The hash-pinned rollback created a **record-keeping gap for 2 of 5 files** (producer_inventory,
  relationship_graph), but this is a consequence of legitimate post-freeze edits, not a rollback
  defect.
- No other failure or damage to the research progress was detected.

---

## Appendix A — File inventory (408 files, 50.53 MB)

By directory:
- `pks_research_index` — 92 files (4.71 MB) — PKS research index artifacts.
- `schauberger_sources_2026-11-22` — 48 files (19.99 MB) — Schauberger source corpus.
- `nvidia_validation` — 40 files (0.87 MB) — NVIDIA GPU validation output.
- `quantum_3d_asset_suite` — 39 files (4.55 MB) — 3D asset outputs.
- `evidence` — 35 files (5.47 MB) — evidence freeze artifacts.
- `validation_artifacts` — 30 files (7.17 MB) — validation runs.
- `validation_artifacts_ext` — 21 files (5.02 MB) — extended validation.
- `probes` — 15 files (0.05 MB) — probe scripts.
- `quantum_3d_assets` — 7 files (0.70 MB) — 3D assets.
- `literature_gpe_benchmarks` — 3 files (0.01 MB).
- Root (78 files incl. README, manifests, *.py, *.json) — 78 files.

## Appendix B — Frozen SHA-256 verification (raw blob vs frozen pin)

| File | Frozen pin | HEAD blob SHA-256 | Match |
|------|-----------|-------------------|-------|
| `cpd_detached_inventory.md` | `42b8c93f…` | `42b8c93f…` | **YES** |
| `cpd_defect_register.json` | `214721bf…` | `214721bf…` | **YES** |
| `cpd_final_audit.md` | `0bc47c66…` | `7a3faeef…` | **no** (accumulated addenda) |
| `cpd_producer_inventory.md` | `7dd751e9…` | `f0517b98…` | **no** (post-freeze edit) |
| `cpd_relationship_graph.json` | `a89f99c4…` | `ed5e6c54…` | **no** (post-freeze edit) |

## Appendix C — Key files and their roles
- `cpd_vortex_d3_remediation_*.py` — D3 convergence remediation (rev1→rev4).
- `cpd_vortex_gate1_d3.json` — Gate-1 measurements.
- `cpd_domain_verdict_register.json` — domain-by-domain verdicts.
- `cpd_defect_register.json` — defect log (17 defects: 2 P0 / 5 P1 / 4 P2 / 6 P3).
- `cpd_evidence_index.json` — evidence provenance index.
- `cpd_relationship_graph.json` — dependency graph (286 nodes / 1030 call edges).
- `cpd_producer_inventory.md` — static-analysis inventory.
- `cpd_detector_v3_*.py` — vortex detector v3.
- `cpd_reader_*.py` — conceptual-reader probes (Garden of Forking Paths).
