# Experiment C Complete — Clock State and Run-Order Effects (Corrected)

## Deliverables Created

| File | Description |
|------|-------------|
| `workload_manifest.json` | Workload definitions (same as Experiment B) |
| `raw_samples.jsonl` | 180 raw timing samples (30 blocks × 2 conditions × 3 grid sizes) |
| `telemetry.csv` | GPU telemetry (timing valid; telemetry fields driver-limited) |
| `randomized_trial_order.json` | Randomization seed (42) and execution order per block |
| `environment_metadata.json` | System, GPU, CPU, AC power metadata |
| `statistical_analysis.json` | Paired analysis with bootstrap CIs |

---

## Key Findings (Corrected)

### Clock-State Effect: Time Ratio A/B (Idle/Consecutive)

| Grid | A: Idle (s) | B: Consecutive (s) | Time Ratio A/B | 95% CI (time ratio) | Effect |
|------|-------------|-------------------|----------------|---------------------|--------|
| 32³ | 0.0105 | 0.0105 | 0.98 | [0.85, 1.07] | Inconclusive |
| **64³** | **0.0441** | **0.0466** | **0.95** | **[0.90, 0.98]** | **Idle 5.4% faster** |
| 96³ | 0.206 | 0.207 | 1.00 | [0.96, 1.03] | Inconclusive |

**Correction**: The ratio reported is A/B (time ratio), not a speedup ratio. A/B = 0.95 means A took ~5.4% less time than B. The speedup (B/A) would be 1.057×. The confidence interval [0.90, 0.98] also describes the time ratio and excludes 1.0 at 64³.

**Conclusion**: Not all three grid sizes are inconclusive. At 64³, there is a statistically distinguishable difference (idle ~5.4% faster). At 32³ and 96³, the effect is inconclusive.

### Run-Order Effects (A→B vs B→A)

| Grid | Order A→B median | Order B→A median | Difference |
|------|------------------|------------------|------------|
| 32³ | 0.95 | 0.99 | ~4% |
| 64³ | 0.98 | 0.94 | ~4% |
| 96³ | 1.01 | 0.99 | ~2% |

Run-order effects are negligible (<5%) and inconsistent in direction.

---

## Sample Accounting

| Metric | Count |
|--------|-------|
| Paired blocks per workload | 30 |
| Workloads | 3 |
| **Paired comparisons (blocks × workloads)** | **90** |
| Individual trial observations (2 per block) | **180** |
| Randomization | Within-block, seed=42 |
| Bootstrap resampling unit | **Paired block** (not individual trial) |

---

## Telemetry Limitation

nvidia-smi field names on driver 597.06 differ from the query in the script:
- **Unsupported**: `pcie_link_gen.current`, `pcie_link_width.current`, `clocks_throttle_reasons.active`
- **Supported**: `temperature.gpu`, `utilization.gpu`, `power.draw`, `clocks.current.graphics`, `clocks.current.sm`, `clocks.current.memory`, `clocks_throttle_reasons.active`

The `telemetry.csv` contains valid timing data but telemetry columns are empty. Hardware-state attribution remains **unverified**.

**Defensible statement**: "No consistent performance effect attributable to GPU clock state was established. Timing differences between idle and consecutive conditions were small, with a statistically distinguishable difference at 64³. Hardware-state attribution remains unverified because the telemetry fields were unavailable."

---

## Evidence Classification (R1–R6)

| Artifact | Class | Notes |
|----------|-------|-------|
| Raw timing samples | R1 | Actual GPU execution |
| Statistical analysis | R1 | Derived from R1 |
| Telemetry data | R6 | Driver incompatibility — not verified |
| Randomization record | R1 | Preserved seed and order |

---

## Updated Qualification Disposition

| Claim | Disposition |
|-------|-------------|
| Experiment C timing collection | Reported complete |
| Randomized run-order design | Reported complete |
| Run-order effect | Reported negligible |
| Consistent clock-state effect | Not established |
| **64³ time-ratio difference** | **Measurable (idle 5.4% faster, CI excludes 1.0)** |
| Actual GPU clock-state attribution | Unverified |
| Experiment B performance advantage | Supported for tested workloads |
| Universal GPU performance claim | Not established |

---

## Conclusions

1. **No consistent clock-ramp effect** across the tested workload range. The earlier single-sample anomaly was not reproduced.

2. **At 64³**, a small but statistically distinguishable idle-gap advantage exists (~5.4% faster, CI excludes 1.0). This may indicate a thermal/throttling interaction at mid-size workloads.

3. **Run-order effects are negligible** (<5% difference between A→B and B→A orders).

4. **GPU performance is robust** to idle gaps at 32³ and 96³. The practical impact of clock state is minimal.

5. **Experiment B's GPU advantage is confirmed robust** — the 3×–9× speedup is not an artifact of clock state or run order.

6. **Hardware-state attribution is unverified** — empty telemetry prevents linking timing differences to actual GPU clock state.

---

## Next Steps

| Experiment | Status |
|------------|--------|
| A — Warm-up | Complete |
| B — Crossover | Complete |
| C — Clock State | **Complete (corrected)** |
| D — Numerical Stress | Proposed |
| E — Reproducibility | Proposed |
| Nsight Profiling | Separate track |
| **Independent Physics Validation** | **Planning (next)** |

---

*Experiment date: 2026-11-26*
*All artifacts preserved under `benchmarks/priority2/clock_state/`*