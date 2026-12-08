# Phase 3.8 — Visualization Attribution Acceptance Report

**Date:** 2026-11-29
**Workspace:** `quantum-simulation-cpd-audit-2026-11-20`
**Execution Environment:** `venv_runtime` (`.venv_p3_cu12_runtime`, CuPy 14.2.0, CUDA 12090, RTX A1000)
**Pipelines:** 1D (`SplitStep1DSolver`), 2D (`SplitStep2DSolver`), 3D (`SplitStep3DSolver`)
**Status:** **ATTRIBUTION VERIFIED** — All chains independently reproduced with matching hashes

---

## 1. Attribution Chain Summary

| Dimension | Checkpoints | Frames | Density Match | Render Reproducible | NPZ SHA-256 | GIF SHA-256 |
|---|---|---|---|---|---|---|
| **1D** | 10 | 10 | ✅ All True | ✅ All True | `0d48c8ef...` | `2ca8c95a...` |
| **2D** | 10 | 10 | ✅ All True | ✅ All True | `a66a3dde...` | `dd381cce...` |
| **3D** | 10 | 10 | ✅ All True | ✅ All True | `5857d2e6...` | `15513afa...` |

**Total:** 30 checkpoints, 30 frames, 3 GIFs — **all verified independently reproducible**

---

## 2. Provenance Chain Structure (Per Frame)

For each frame, the following chain was established and verified:

```
Solver Timestep
    └── checkpoint_index, solver_step, time (a.u.)
        └── NPZ Array
            └── npz_path, npz_sha256, array_key="probability_density", array_index
                └── Density Transformation
                    └── operation="|psi|^2", source_wavefunction_fingerprint, npz_density_sha256, recomputed_density_sha256, match=True, max_diff=0.0
                        └── Renderer Parameters
                            └── function, figure_size, dpi, cmap, shading, labels, title_template, colorbar, tight_layout
                                └── Output Frame
                                    └── frame_name, frame_path, frame_sha256, frame_size_bytes
                                        └── Verification
                                            └── density_reconstruction_match=True, render_reproducible=True
```

---

## 3. Verification Results (Per Dimension)

### 1D (`SplitStep1DSolver`, HarmonicOscillator, N=512, dt=0.05, T=1.0)

| Checkpoint | Solver Step | Time | Density Match | Render Repro | Frame SHA-256 (prefix) |
|---|---|---|---|---|---|
| 0 | 0 | 0.000 | ✅ | ✅ | `153a9873...` |
| 1 | 2 | 0.100 | ✅ | ✅ | `b6bc923f...` |
| 2 | 4 | 0.200 | ✅ | ✅ | `379a42de...` |
| 3 | 6 | 0.300 | ✅ | ✅ | `04359e89...` |
| 4 | 8 | 0.400 | ✅ | ✅ | `011080bd...` |
| 5 | 11 | 0.550 | ✅ | ✅ | `1de8d499...` |
| 6 | 13 | 0.650 | ✅ | ✅ | `ed1eebea...` |
| 7 | 15 | 0.750 | ✅ | ✅ | `48a1d2f9...` |
| 8 | 17 | 0.850 | ✅ | ✅ | `d910d4e7...` |
| 9 | 20 | 1.000 | ✅ | ✅ | `277877c1...` |

**NPZ:** `evidence/phase38_visualization_attribution/1d/numerical/numerical_1d.npz` (SHA-256: `0d48c8ef...`)
**GIF:** `evidence/phase38_visualization_attribution/1d/simulation_1d.gif` (SHA-256: `2ca8c95a...`)

### 2D (`SplitStep2DSolver`, GaussianBarrier, 128², dt=0.05, T=0.5)

| Checkpoint | Solver Step | Time | Density Match | Render Repro | Frame SHA-256 (prefix) |
|---|---|---|---|---|---|
| 0 | 0 | 0.000 | ✅ | ✅ | `4b7fa1ed...` |
| 1 | 1 | 0.050 | ✅ | ✅ | `a68ebf16...` |
| 2 | 2 | 0.100 | ✅ | ✅ | `7b9245ca...` |
| 3 | 3 | 0.150 | ✅ | ✅ | `5abb437e...` |
| 4 | 4 | 0.200 | ✅ | ✅ | `a45efa33...` |
| 5 | 5 | 0.250 | ✅ | ✅ | `f4d68e64...` |
| 6 | 6 | 0.300 | ✅ | ✅ | `d3756fd2...` |
| 7 | 7 | 0.350 | ✅ | ✅ | `2e2d4658...` |
| 8 | 8 | 0.400 | ✅ | ✅ | `a1b5babf...` |
| 9 | 10 | 0.500 | ✅ | ✅ | `27caaa7f...` |

**NPZ:** `https://github.com/Kbro1989/quantum-simulation/blob/remediation/2026-11-20/evidence/phase38_visualization_attribution/2d/numerical/numerical_2d.npz` (SHA-256: `a66a3dde`)
**GIF:** `evidence/phase38_visualization_attribution/2d/simulation_2d.gif` (SHA-256: `dd381cce...`)

### 3D (`SplitStep3DSolver`, GaussianBarrier, 32³, dt=0.05, T=0.5)

| Checkpoint | Solver Step | Time | Density Match | Render Repro | Frame SHA-256 (prefix) |
|---|---|---|---|---|---|
| 0 | 0 | 0.000 | ✅ | ✅ | `731ae1b6...` |
| 1 | 1 | 0.050 | ✅ | ✅ | `385efafe...` |
| 2 | 2 | 0.100 | ✅ | ✅ | `37a68fe0...` |
| 3 | 3 | 0.150 | ✅ | ✅ | `4a4eefe5...` |
| 4 | 4 | 0.200 | ✅ | ✅ | `393e7b43...` |
| 5 | 5 | 0.250 | ✅ | ✅ | `d447d0af...` |
| 6 | 6 | 0.300 | ✅ | ✅ | `c8d509e3...` |
| 7 | 7 | 0.350 | ✅ | ✅ | `f158c9ce...` |
| 8 | 8 | 0.400 | ✅ | ✅ | `c07d65de...` |
| 9 | 10 | 0.500 | ✅ | ✅ | `a0b843ee...` |

**NPZ:** `https://github.com/Kbro1989/quantum-simulation/blob/remediation/2026-11-20/evidence/phase38_visualization_attribution/3d/numerical/numerical_3d.npz` (SHA-256: `5857d2e6`)
**GIF:** `evidence/phase38_visualization_attribution/3d/simulation_3d.gif` (SHA-256: `15513afa...`)

---

## 4. Attribution Verification Methodology

### Density Transformation Verification
For each checkpoint, the pipeline independently recomputed `probability_density = |psi|^2` from the source wavefunction array and compared it to the NPZ-stored density array:

| Metric | Result |
|---|---|
| **Operation** | `probability_density = |psi|^2` (element-wise magnitude squared) |
| **Comparison** | `np.allclose(recomputed, npz_stored, rtol=1e-14, atol=1e-14)` |
| **All 30 checkpoints** | **Match = True, max_diff = 0.0** |
| **SHA-256 equality** | Recomputed density SHA-256 == NPZ density SHA-256 for all |

This proves the NPZ density arrays are **exactly** the magnitude-squared of the solver's wavefunction at each checkpoint — no interpolation, no approximation, no hidden transformation.

### Render Reproducibility Verification
For each frame, the pipeline re-rendered using the exact same renderer function and parameters, saved to a verification path, and compared SHA-256 hashes:

| Metric | Result |
|---|---|
| **Renderer function** | Exact copy from `temporal_simulation_evidence_pipeline.py` |
| **Parameters** | Identical figure size, DPI, colormap, shading, labels, limits |
| **All 30 frames** | **Re-render SHA-256 == Original frame SHA-256** |
| **Implication** | Rendering is deterministic given identical input array and parameters |

---

## 5. Artifacts Produced

| Dimension | Attribution Trace | NPZ Archive | Frames | GIF |
|---|---|---|---|---|
| **1D** | `evidence/phase38_visualization_attribution/1d/phase38_visualization_attribution_1d.json` | `numerical/numerical_1d.npz` | `frames/frame_*.png` (10) | `simulation_1d.gif` |
| **2D** | `evidence/phase38_visualization_attribution/2d/phase38_visualization_attribution_2d.json` | `numerical/numerical_2d.npz` | `frames/frame_*.png` (10) | `simulation_2d.gif` |
| **3D** | `evidence/phase38_visualization_attribution/3d/phase38_visualization_attribution_3d.json` | `numerical/numerical_3d.npz` | `frames/frame_*.png` (10) | `simulation_3d.gif` |

| Instrumentation Scripts | Purpose |
|---|---|
| `scripts/phase38_attribution_1d.py` | 1D attribution pipeline |
| `scripts/phase38_attribution_2d.py` | 2D attribution pipeline |
| `scripts/phase38_attribution_3d.py` | 3D attribution pipeline |

---

## 6. Gaps / Limitations (Explicit)

| Limitation | Impact | Phase 3.9 Will Address |
|---|---|---|
| **Original pipeline frames not re-verified** | The attribution traces are *new* executions; the original `evidence/simulation_visualization/*` frames from 2026-11-24 were not re-verified against these new hashes | Phase 3.9 will connect historical frames to their numerical source |
| **3D uses z-slice only** | 3D rendering shows mid-z slice, not full volume | Phase 3.9 will document isosurface extraction parameters for PLY/OBJ |
| **No energy/momentum in frames** | Frames show probability density only; energy metrics are separate in frame_metrics.csv | Phase 3.9 will connect visualization to numerical observables |
| **GIF creation not deterministic across PIL versions** | GIF hashes may vary with PIL/Pillow version | Documented PIL version in metadata |

---

## 7. Connection to Previous Phases

| Phase | Connection |
|---|---|
| **Phase 3.6** | Solver timesteps in attribution chain reference `SplitStep1DSolver`/`SplitStep2DSolver`/`SplitStep3DSolver` from historical registry (HE-004, HE-005) |
| **Phase 3.7** | Wavefunction arrays in NPZ are the same arrays that passed through the Strang-splitting stages verified in Phase 3.7 (norm conservation, unitary operators) |
| **Phase 3.8** | This phase closes the chain: solver state → NPZ → density → renderer → frame, all with independent hash verification |

---

## 8. Conclusion

**Phase 3.8 — Visualization Attribution: VERIFIED.**

Every rendered frame across 1D, 2D, and 3D pipelines now has a **complete, independently verified provenance chain**:

1. **Solver timestep** identified by checkpoint index, solver step, and simulation time
2. **NPZ array** located by path, SHA-256, array key, and index
3. **Density transformation** proven by independent `|psi|^2` recomputation matching NPZ stored density (SHA-256 equality)
4. **Renderer parameters** captured exhaustively (function, figure, DPI, colormap, labels, limits)
5. **Output frame** identified by path and SHA-256
6. **Attribution verified** by independent density reconstruction and frame re-rendering with matching hashes

No frame relies on filename similarity or timestamp coincidence for attribution. The chain is demonstrated through **reproducible data lineage and cryptographic hashes**.

Ready for **Phase 3.9 — Geometry Provenance** (connecting PLY/OBJ generation to numerical source: isosurface parameters, density threshold, source snapshot, timestep, mesh counts, SHA-256).