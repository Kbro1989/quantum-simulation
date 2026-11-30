# Phase 3.4 - Live Numerical Lineage and Visualization Attribution

## Acceptance Gates

### G1_actual_solver_inputs_and_outputs_fingerprinted

- **Requirement**: Input construction, input fingerprint, solver initialization, and output array fingerprint all captured with SHA-256 hashes.
- **Current state**: NOT_STARTED
- **Description**: Instrument solver to compute SHA-256 of initial psi array, final psi array, and serialized numerical archive on disk.
- **Evidence present**: Solver source exists at quantumlab/solvers/split_step_3d_gpu.py
- **Evidence missing**: Instrumentation code inserted and executed

### G2_intermediate_transformations_independently_traceable

- **Requirement**: At each step_sequence() transition: record array shape, dtype, memory location, SHA-256, timestep, producer and consumer identity.
- **Current state**: NOT_STARTED
- **Description**: Add instrumentation to step() and step_sequence() to capture provenance at each transition. Memory addresses for debugging only.
- **Evidence missing**: Instrumented solver executable, not just source description.

### G3_NPZ_arrays_linked_to_individual_visualization_frames

- **Requirement**: Each of the 10 PNG frames must be linked to the exact NPZ row it was rendered from, with column-render metadata preserved.
- **Current state**: PARTIAL
- **Description**: PNG frames exist with SHA-256 hashes (3/8 verified OK, 5/8 stale in manifest). However, no linkage metadata exists connecting each frame to its NPZ row.
- **Evidence missing**: Frame-to-array linkage metadata file.

### G4_3D_geometry_linked_to_its_numerical_source

- **Requirement**: PLY/OBJ models must reference which NPZ rows produced their isosurface levels.
- **Current state**: NOT_STARTED
- **Description**: PLY/OBJ files exist with SHA-256 hashes. However, the manifest does not record which numerical data produced each isosurface level.
- **Evidence missing**: Model-to-NPZ-row attribution record.

## Archaeological Note: A_vortex_line Hash Discrepancy

The manifest quantum_3d_asset_suite/manifest.json contains SHA-256 hashes for A_vortex_line PNG frames.
Current verification on disk shows 5/5 hashes do NOT match the original manifest records.
File sizes also differ (expected 205202 vs actual 206499 bytes for frame_000).
This is a regeneration event, not corruption.

## Reproducible Execution Record

- Script: `scripts/run_lineage_instrumentation.py`
- Python: 3.11.9, numpy 2.4.6, scipy 1.17.1, cupy 14.2.0
- Grid: 48x48x48, box [-6,6]^3, dt=0.005, 40 steps

## Output Artifacts

- `artifacts/lineage_inputs.json`
- `artifacts/lineage_transformations.jsonl`
- `artifacts/lineage_serialization.json`
- `artifacts/lineage_visualization.json`
- `artifacts/lineage_manifest.json`
- `artifacts/lineage_chain.json`

## Gate Requirements Summary

- **G1_actual_solver_inputs_and_outputs_fingerprinted**: Input construction, input fingerprint, solver initialization, and output array fingerprint all captured with SHA-256 hashes.
- **G2_intermediate_transformations_independently_traceable**: At each step_sequence() transition: record array shape, dtype, memory location, SHA-256, timestep, producer and consumer identity.
- **G3_NPZ_arrays_linked_to_individual_visualization_frames**: Each of the 10 PNG frames must be linked to the exact NPZ row it was rendered from, with column-render metadata preserved.
- **G4_3D_geometry_linked_to_its_numerical_source**: PLY/OBJ models must reference which NPZ rows produced their isosurface levels.