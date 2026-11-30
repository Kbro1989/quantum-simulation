import json
import numpy as np
from pathlib import Path

OUT = Path('scripts/evidence/simulation_visualization')

print('=== Cross-Dimension Energy Comparison (checkpoint 0) ===')
print()
header = f"{'Dimension':<10} | {'Kinetic Energy':<25} | {'Potential Energy':<25} | {'Total Energy':<25} | {'Norm':<10}"
print(header)
print('-' * 110)
for dim in ['1d', '2d', '3d']:
    with open(OUT / dim / 'manifest.json') as f:
        m = json.load(f)
    fm = m['frame_metrics'][0]
    print(f"{dim.upper():<11} | {fm['kinetic_energy_raw']:<25} ({fm['kinetic_energy_status']}) | "
          f"{fm['potential_energy_raw']:<25} ({fm['kinetic_energy_within_tolerance']}) | "
          f"{fm['total_energy_raw']:<25} | {fm['norm']:<10.4f}")

print()
print('=== Frame Metrics: Norm conservation across checkpoints ===')
for dim in ['1d', '2d', '3d']:
    with open(OUT / dim / 'frame_metrics.csv') as f:
        lines = f.readlines()
    norms = [float(l.split(',')[3]) for l in lines[1:]]
    print(f"{dim}: norms = {[f'{n:.4f}' for n in norms]}, drift = {abs(norms[-1]-norms[0]):.2e}")

print()
print('=== Kinetic Energy Tolerances ===')
for dim in ['1d', '2d', '3d']:
    with open(OUT / dim / 'manifest.json') as f:
        m = json.load(f)
    fm = m['frame_metrics'][0]
    print(f"{dim}: T_raw={fm['kinetic_energy_raw']:.6f}, T_within_tolerance={fm['kinetic_energy_within_tolerance']}, "
          f"T_tolerance={fm['kinetic_energy_tolerance']:.2e}")
