---
name: quantum-simulation-audit-prov
description: Evidence-provenance framework for quantum-simulation technical-history assessments. Three-verdict model (Implementation, Execution, Artifact provenance). R3/R4 artifact classifications do not apply to production source code. Pix2Text failure is not solver failure.
---

# Quantum-Simulation Audit Evidence Framework

## Governing Interpretation

This framework governs ALL quantum-simulation and technical-history assessments
in this conversation, including the closed quantum-simulation CPD audit. No
assessment may reopen the closed audit; this framework is the governing
interpretation for everything that follows.

---

## Three-Verdict Model

Every assessment must maintain three INDEPENDENT verdicts. They are separate
authorities and must not be conflated.

| Authority | Question | Answers |
|---|---|---|
| **Implementation** | Does genuine production code exist, and does its implementation support the claimed computation? | Yes/No/Available |
| **Execution** | Did the specific code path actually execute, with identifiable inputs and configuration? | Yes/No/Unverified |
| **Artifact provenance** | Does the resulting artifact faithfully represent that execution? | Verified/Partial/Unverified |

### Correct Language for Each Verdict

- **Implementation:** "quantumlab/ contains genuine production numerical solvers,
  observables, and visualization routines." Do NOT say "the system works."
- **Execution:** "The relevant production path ran with inputs X and configuration
  Y." Do NOT say "the system is proven."
- **Artifact provenance:** "The PNG/GIF was traced to execution E, and the
  rendering faithfully represents the output of E." Do NOT say "the image proves
  the physics."

---

## R3/R4 Artifact Classifications Apply to Objects and Provenance, Not Code

The R3 (synthetic) and R4 (mock) classifications apply to the **generated visual
artifacts and their capture provenance**, NOT automatically to the production
source code that generated the underlying values.

### Correct Language

- "R3-class artifact (synthetic fixture, capture provenance: X)."
- "R4-class artifact (mock output, capture provenance: X, invalid as evidence)."
- "The underlying quantumlab production source code is a separate evidence
  category."

### Incorrect Language (Do Not Use)

- "The production implementation is mocked."
- "The image is fake because the underlying code is real."
- "The code exists, therefore the image is valid evidence."

### Corrected Rule

> A mock artifact does not establish that its underlying production
> implementation is mocked. Equally, real production source code does not
> establish that a particular artifact was generated through a successful
> production execution path.

---

## Pix2Text Extraction Failure Is Separate from Quantum-Solver Failure

A `Page object is not subscriptable` (or any other) Pix2Text extraction failure
is an **OCR/extraction pipeline failure**. It does not establish:

- that the quantum-solver did not run
- that the observable calculation was wrong
- that the resulting image is invalid

### What Pix2Text Failure Establishes

- The capture path did not complete through the full pipeline.
- Any image generated without a successful capture event is NOT verifiable as
  faithful representation.
- The artifact requires separate provenance investigation.

### What Pix2Text Failure Does NOT Establish

- That the quantum-solver failed.
- That the CPU/GPU comparison was invalid.
- That the underlying numerical computation was fabricated.

---

## Four Distinct Properties (Per File or Module)

These must be maintained as separate attributes. A file can satisfy any subset.

| Property | Question | Answer Examples |
|---|---|---|
| Production-source | Is the file genuine production code? | Yes/No, type-level |
| Production-reachable | Is the file reachable from the active application path? | Yes/No |
| Production-executed | Was the file actually executed during a run? | Yes/No/Log needed |
| Independently verified | Was the file's output independently confirmed? | Verified/Partial/Unknown |

A file can be (1), (2), and (3) and still be (4) only if the output is
independently verified.

### Correct Language

- "File X is production-source and reachable, and was executed, but its output
  has not been independently verified."
- "File Y is production-source, reachable, executed, and independently verified
  (test log TL-001, SHA-256 verified)."

### Incorrect Language

- "File Z is production source, therefore it is verified."
- "The file is not in the test suite, therefore it was not executed."
- "The test passed, therefore the file is production-executed." (Tests are
  separate from production execution.)

---

## Pix2Text Failure Provenance Chain (Required for Artifact Admissibility)

Before an image artifact can be admitted as evidence, the causal chain must be
demonstrated:

1. **Capture script** — the script invoked the production computation.
2. **Execution logs** — the execution log shows the computation ran to completion.
3. **Input files** — the input files are identified and available.
4. **Artifact-generation path** — the image was generated by the capture script
   from the actual computation output.

If ANY link in this chain is missing, the artifact is not independently
verifiable and must be classified R4 regardless of the production implementation.

---

## Historical Qualification (Custom Instructions)

The original custom instructions (quantum-simulation-main/CUSTOM-INSTRUCTIONS.md
and quantum-simulation-cpd-audit-2026-11-20/CUSTOM-INSTRUCTIONS.md) remain
UNAVAILABLE in their original form.

- The committed GitHub version (22,091 bytes, SHA-256 e4c3013a...) is a
  documented immutable baseline.
- The local version (24,702 bytes, SHA-256 07448a7c...) is a later, expanded
  reconstruction (MODIFIED_IN_LATER_EPOCH).
- Neither file's existence authenticates the unavailable original instructions.

### Correct Language

- "The original instructions remain unavailable."
- "The local version is a later expanded reconstruction, not an original."
- "Any specification derived from the reconstruction must be labeled as
  reconstructed, not original."

### Incorrect Language

- "The original instructions have been recovered."
- "The local file IS the original instructions."
- "The reconstructed version is the authoritative specification."

---

## Rules for Future Assessments

1. **R3/R4 classifications remain attached to the evidence objects and their
   provenance.** They do NOT transfer to production source code.

2. **Production-source legitimacy does not automatically upgrade an artifact's
   classification.** An R4 artifact stays R4 regardless of the underlying code.

3. **Pix2Text extraction failure must not be conflated with quantum-solver failure.**
   They are separate evidence chains.

4. **No certification claim advances without its own supporting evidence.**
   Implementation, execution, and artifact provenance each require evidence.
   None may be inferred from another.

5. **Documented intent (reconstructed specifications) remains subordinate to
   missing originals.** Do not present reconstructed text as original.

---

## Reference Files

- `cpd_evidence_classification_corrected.md` — standalone classification reference
- `docs/scientific_qualification_inventory.md` — live inventory with corrected evidence classification (Section 8)

---

## Scope

This framework applies to:
- quantum-simulation CPD audit assessments
- any technical-history audit of quantum-simulation repositories
- any review of Pix2Text/OCR extraction artifacts in scientific repositories

This framework does NOT apply to:
- non-quantum-simulation code reviews (use the standard evidence framework)
- user-design preferences or non-technical deliverables
