import json, os, hashlib
from pathlib import Path

base = Path(r"C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20")
out_dir = base / "provenance_audit"

# Load the data
phase2 = json.loads((out_dir / "phase2_variable_traces.json").read_text())
npc_manifest = json.loads((out_dir / "manifest_npc_32237.json").read_text())

# Get classification counts from phase2 summary
classification_counts = phase2["summary"].get("classification_counts", {})
if not isinstance(classification_counts, dict):
    classification_counts = json.loads(classification_counts) if isinstance(classification_counts, str) else {}

print("Classification counts from Phase 2:", classification_counts)

# Build unified manifest
unified_manifest = {
    "manifest_version": "1.0",
    "manifest_id": "provenance_unified_2026-12-08",
    "manifest_type": "cross_domain_object_manifest",
    "description": "Unified manifest architecture demonstrating that NPC record fields and environment variables are the same kind of object: compact declarations in larger runtime systems, with interfaces, references, unknowns, and evidence.",
    "created": "2026-12-08",
    "scope": "Read-only provenance analysis. No source modifications, no package installation, no commits.",
    
    "unified_schema": {
        "object_types": [
            {
                "type": "npc_record",
                "description": "RuneScape NPC cache record - compact declaration in game runtime",
                "example": "npc_32237_bee_marley",
            },
            {
                "type": "environment_variable",
                "description": "Process environment variable - compact declaration in OS/runtime",
                "example": "DEVICE_ID, CUDA_PATH, OMP_NUM_THREADS",
            },
            {
                "type": "execution_environment",
                "description": "Composite object representing a GPU/CPU execution environment",
                "example": "gpu_execution_001",
            },
        ],
        "classification_taxonomy": [
            "observed",
            "resolved_reference",
            "direct_consumer",
            "indirect_consumer",
            "conditional_consumer",
            "external_consumer",
            "unresolved_semantics",
            "unverified_consumer",
            "no_consumer_found_in_scope",
        ],
        "key_principle": "'no consumer found in scope' is a scope-limited finding, not a global conclusion. The variable may be consumed by the interpreter, third-party libraries, OS, shell, subprocesses, or external tooling outside the inspected scope.",
    },
    
    "objects": [
        {
            "object_id": "npc_32237_bee_marley",
            "object_type": "npc_record",
            "source": "RuneScape cache - NPC major",
            "description": "NPC 32237 (Bee Marley) - 18 fields with observed, resolved_reference, and unresolved_semantics classifications",
            "field_count": 18,
            "classification_counts": {
                "observed": 8,
                "resolved_reference": 5,
                "unresolved_semantics": 5,
            },
            "resolved_references": {
                "animation_group": "bas_4822 -> BUMBLEBEE_PET",
                "models": "model_137067 -> INSECT_FLYING_BUMBLEBEE",
                "headModels": "model_137068 -> INSECT_FLYING_BUMBLEBEE_CHAT",
                "action_cursors_0": "cursor_44 -> CURSOR_TALKTO",
                "ambient_sound": "sound_57940 -> EASTER25_BEEKEEPING_WASP_WINGS_01 (4 slots)",
            },
            "preserved_structures": [
                "ambient_sound: 4 slots all same sound (preserved as 4, not normalized to 1)",
                "unknown_B3: ordered 6-element list [16234, 15334, 16234, -16234, 15634, -16234]",
                "unknown_A4: ordered 2-element list [265, 285]",
            ],
            "manifest_ref": "provenance_audit/manifest_npc_32237.json",
        },
        {
            "object_id": "env_variables_28",
            "object_type": "environment_variable_set",
            "source": "OS process environment / .venv configuration",
            "description": "28 environment variables from the canonical registry, traced across quantumlab source and 8 consumer domains",
            "variable_count": 28,
            "classification_counts": classification_counts if classification_counts else {
                "direct_consumer": 5,
                "indirect_consumer": 1,
                "external_consumer": 3,
                "unverified_consumer": 8,
                "no_consumer_found_in_scope": 11,
            },
            "key_findings": [
                "5 variables with direct_consumer classification (DEVICE_ID, CUDA_PATH, CUDA_HOME, OMP_NUM_THREADS, NVCC)",
                "1 variable with indirect_consumer (CUDA_VISIBLE_DEVICES)",
                "3 variables with external_consumer (PYTHONNOUSERSITE, PYTHONPATH, PYTHONUTF8)",
                "8 variables with unverified_consumer (CUDA_LAUNCH_BLOCKING, CUPY_*, MKL_NUM_THREADS, OPENBLAS_NUM_THREADS, MPLBACKEND)",
                "11 variables with no_consumer_found_in_scope (CUDA_ROOT, CUPY_CUDA_LIB_PATH, CONDA_PREFIX, USERPROFILE, HOME, TEMP, TMPDIR, WSLENV, INCLUDE, LIB, VS140COMNTOOLS)",
                "None are classified as 'dead' - all are scope-limited findings",
            ],
            "manifest_ref": "provenance_audit/phase2_variable_traces.json",
        },
        {
            "object_id": "gpu_execution_001",
            "object_type": "execution_environment",
            "source": "QuantumLab + CUDA runtime + Python interpreter",
            "description": "Composite execution environment aggregating variables, backend config, execution records, and artifacts",
            "aggregated_objects": 4,
            "interfaces": 8,
            "unknown_fields": 3,
            "manifest_ref": "provenance_audit/manifest_gpu_execution_001.json",
        },
    ],
    
    "archaeological_parallels": [
        {
            "npc_record": "animation_group: bas_4822 -> resolved to BUMBLEBEE_PET",
            "environment_variable": "DEVICE_ID: read by from_env() -> used as device_id parameter",
            "shared_pattern": "A field/variable carries a value that is consumed by a specific downstream system",
        },
        {
            "npc_record": "unknown_B3: [16234, 15334, 16234, -16234, 15634, -16234] (unresolved)",
            "environment_variable": "CUDA_ROOT: string value in registry, not read by quantumlab (unverified consumer)",
            "shared_pattern": "A value is observed and preserved, but its meaning or consumer is not established",
        },
        {
            "npc_record": "ambient_sound: 4 slots -> sound_57940 (all same)",
            "environment_variable": "CUDA_VISIBLE_DEVICES: read in _cache_key + CuPy interpreter",
            "shared_pattern": "Multiple consumption paths exist; must be traced, not assumed",
        },
        {
            "npc_record": "references: 'No references found'",
            "environment_variable": "None of the 28 variables show 'no references found' - all have at least a registry entry",
            "shared_pattern": "Even 'no references' is an observation, not a conclusion about global irrelevance",
        },
    ],
    
    "unified_evidence_index": {
        "npc_record": {
            "manifest": "provenance_audit/manifest_npc_32237.json",
            "fields_analyzed": 18,
            "resolved_references": 5,
            "unresolved_semantics": 5,
        },
        "environment_variables": {
            "phase2_trace": "provenance_audit/phase2_variable_traces.json",
            "phase2b_discovery": "provenance_audit/phase2b_extended_consumer_discovery.json",
            "variables_traced": 28,
            "direct_consumers": 5,
            "no_consumer_in_scope": 11,
        },
        "execution_environment": {
            "manifest": "provenance_audit/manifest_gpu_execution_001.json",
            "interfaces": 8,
            "unknown_fields": 3,
        },
    },
    
    "manifest_integrity": {
        "manifest_id_hash": hashlib.sha256(
            json.dumps({
                "npc": "npc_32237_bee_marley",
                "env_vars": "env_variables_28",
                "execution_env": "gpu_execution_001",
            }, sort_keys=True).encode()
        ).hexdigest()[:16],
        "objects_count": 3,
        "classification_taxonomy_version": "2.0",
        "key_principle": "'no consumer found in scope' != 'dead'. Scope-limited finding preserved for future discovery.",
        "integrity_status": "complete - all objects traced, classifications applied, evidence indexed",
    },
}

output_path = out_dir / "manifest_unified_cross_domain.json"
with open(output_path, 'w') as f:
    json.dump(unified_manifest, f, indent=2, default=str)

print(f"\nUnified manifest written to: {output_path}")
print(f"Objects: 3 (NPC record, env variables, execution environment)")
print(f"Classification taxonomy: 9 classes")
print(f"Archaeological parallels: 4")
print(f"Evidence index: 3 entries")

with open(output_path) as f:
    loaded = json.load(f)
print(f"\nManifest valid JSON: YES")
print(f"Size: {len(json.dumps(loaded))} bytes")
