import json, numpy as np
OUT = 'evidence/simulation_visualization'

print('=== Verify dimensional norm qualification ===')
for dim in ['1d', '2d', '3d']:
    with open(OUT + '/' + dim + '/frame_metrics.csv') as f:
        lines = f.readlines()
    header = lines[0].strip().split(',')
    data = []
    for l in lines[1:]:
        parts = l.strip().split(',')
        row = {}
        for h, v in zip(header, parts):
            try:
                row[h] = float(v)
            except ValueError:
                row[h] = v
        data.append(row)
    
    print(dim + ': CSV columns: ' + str(header))
    ni = [m['norm_integral'] for m in data[:3]]
    ns = [m['norm_raw_sum'] for m in data[:3]]
    print('  norm_integral: ' + str([f'{v:.6f}' for v in ni]) + '...')
    print('  norm_raw_sum: ' + str([f'{v:.6f}' for v in ns]) + '...')
    drift_int = abs(data[-1]['norm_integral'] - data[0]['norm_integral'])
    drift_raw = abs(data[-1]['norm_raw_sum'] - data[0]['norm_raw_sum'])
    print('  norm_integral drift: ' + format(drift_int, '.2e'))
    print('  norm_raw_sum drift: ' + format(drift_raw, '.2e'))
    print()

print('=== Verify raw signed energy values ===')
for dim in ['1d', '2d', '3d']:
    with open(OUT + '/' + dim + '/manifest.json') as f:
        m = json.load(f)
    fm = m['frame_metrics'][0]
    print(dim + ': kinetic=' + format(fm['kinetic_energy_raw'], '.4f') + ' (status=' + fm['kinetic_energy_status'] + '), '
          + 'potential=' + format(fm['potential_energy_raw'], '.4f') + ', total=' + format(fm['total_energy_raw'], '.4f'))
