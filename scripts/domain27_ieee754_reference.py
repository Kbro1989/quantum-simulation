"""
Domain 27 — Numerical Zero-Floor Taxonomy — Domain 27.1: IEEE-754 Reference

This script establishes CPU reference classifications for the zero-floor
taxonomy defined in the Domain 27 research plan.

Classification schema:
    EXACT_ZERO        - value == 0.0
    SUBNORMAL         - nonzero, abs(value) < finfo(float64).tiny
    NORMAL            - representable normal
    UNDERFLOW_ZERO    - nonzero mathematical result rounded to zero
    GPU_FTZ_ZERO      - subnormal flushed to zero by GPU (note: only GPU)
    CANCELLATION_ZERO - 0/0, inf-inf, or other NaN-generating cancellation
    NAN               - NaN
    POS_INF           - +inf
    NEG_INF           - -inf
    NULL              - missing measurement (None / np.nan treated as missing)

Run from quantum-simulation-main root:
    python scripts/domain27_ieee754_reference.py
"""

import sys
import os
import json
import hashlib
import struct

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

import numpy as np
from quantumlab.solvers.backends import numpy_backend, cupy_available

# =============================================================================
# Domain 27: Numerical Zero-Floor Taxonomy - Classification
# =============================================================================

# The taxonomy: ordered by decreasing mathematical significance
CLASSIFICATION = {
    'NULL': 0,      # Missing/unavailable
    'NAN': 1,       # Not-a-Number
    'POS_INF': 2,   # +infinity
    'NEG_INF': 3,   # -infinity
    'GPU_FTZ_ZERO': 4,  # Subnormal forcibly zeroed by GPU (FTZ enabled)
    'UNDERFLOW_ZERO': 5,  # Nonzero result that underflowed to zero
    'EXACT_ZERO': 6,      # Numerically zero
    'SUBNORMAL': 7,       # Nonzero subnormal
    'NORMAL': 8,          # Normal floating-point value
}

def classify_value(value, device='cpu', precision=np.float64):
    """
    Classify a numerical value into the Domain 27 zero-floor taxonomy.

    Args:
        value: numeric scalar or numpy array
        device: 'cpu' or 'cuda'
        precision: numpy dtype

    Returns:
        str: one of CLASSIFICATION values
    """
    # NULL check
    if value is None:
        return 'NULL'

    # Handle numpy arrays (element-wise)
    if isinstance(value, np.ndarray):
        result = np.empty(value.shape, dtype='U32')
        for idx in np.ndindex(value.shape):
            result[idx] = classify_value(value[idx], device, precision)
        return result

    # NaN check
    if np.isnan(value):
        return 'NAN'

    # Infinity check
    if np.isinf(value):
        return 'POS_INF' if value > 0 else 'NEG_INF'

    # Zero check
    if value == 0:
        return 'EXACT_ZERO'

    # Subnormal check (below smallest normal)
    if abs(value) < np.finfo(precision).tiny:
        return 'SUBNORMAL'

    return 'NORMAL'


def classify_array(value, device='cpu', precision=np.float64):
    """
    Classify array values, returning structured classification with raw values.

    Returns:
        dict with keys:
            - 'classification': str or array of str
            - 'raw_values': raw values
            - 'device': device name
            - 'precision': precision string
    """
    # Handle None
    if value is None:
        return {
            'classification': 'NULL',
            'raw_values': None,
            'device': device,
            'precision': str(precision),
        }

    # Convert to numpy array for analysis
    arr = np.asarray(value, dtype=precision)

    # Classify element-wise
    classifications = np.empty(arr.shape, dtype='U32')
    for idx in np.ndindex(arr.shape):
        classifications[idx] = classify_value(arr[idx], device, precision)

    return {
        'classification': classifications,
        'raw_values': arr,
        'device': device,
        'precision': str(arr.dtype),
    }


def get_distinct_values(values):
    """Get distinct classification categories in order of appearance (excluding NULL)."""
    seen = []
    for v in values.flatten():
        if v != 'NULL' and v not in seen:
            seen.append(v)
    return seen


# =============================================================================
# G0 — Baseline preservation
# =============================================================================

def hash_file(path, algo='sha256', chunk_size=1024*1024):
    """Hash a file with the specified algorithm."""
    h = hashlib.new(algo)
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(chunk_size), b''):
            h.update(chunk)
    return h.hexdigest()


def build_baseline_report():
    """G0: Hash existing Domain 17/21 evidence and create baseline manifest."""
    baseline = {
        'domain': 27,
        'task': 'G0_baseline_preservation',
        'target_repositories': {
            'quantum-simulation-main': {
                'path': 'quantum-simulation-main',
                'files': [
                    'quantumlab/solvers/split_operator.py',
                    'quantumlab/solvers/backends.py',
                    'quantumlab/solvers/split_step_3d_gpu.py',
                    'quantumlab/solvers/split_step_3d.py',
                    'quantumlab/solvers/split_step_2d.py',
                    'quantumlab/solvers/split_step_1d.py',
                    'quantumlab/core/grid.py',
                    'quantumlab/core/spectral.py',
                ],
            },
        },
        'files': [],
        'hashes': {},
    }

    files_to_hash = [
        'quantumlab/solvers/split_operator.py',
        'quantumlab/solvers/backends.py',
        'quantumlab/solvers/split_step_3d_gpu.py',
        'quantumlab/solvers/split_step_3d.py',
        'quantumlab/solvers/split_step_2d.py',
        'quantumlab/solvers/split_step_1d.py',
        'quantumlab/core/grid.py',
        'quantumlab/core/spectral.py',
    ]

    for rel_path in files_to_hash:
        full_path = os.path.join(REPO_ROOT, rel_path)
        if os.path.exists(full_path):
            h = hash_file(full_path)
            baseline['files'].append(rel_path)
            baseline['hashes'][rel_path] = h
        else:
            baseline['files'].append(rel_path)
            baseline['hashes'][rel_path] = 'MISSING'

    return baseline


def main():
    print('=' * 70)
    print('DOMAIN 27: Numerical Zero-Floor Taxonomy')
    print('  G0 — Baseline Preservation')
    print('=' * 70)

    # Build baseline and hash files
    baseline = build_baseline_report()

    print(f'\nBaseline computed:')
    print(f'  Domain 27 files hashed: {len(baseline["files"])}')

    # Print SHA-256 for each file
    print('\nSHA-256 hashes:')
    for rel_path, h in baseline['hashes'].items():
        print(f'  {rel_path}: {h}')

    # Classify sample values
    print('\n\n=== Classifying sample values ===')
    precision = np.float64
    samples = {
        'exact_zero': 0.0,
        'subnormal_b': np.nextafter(0.0, 1.0, dtype=precision),  # smallest subnormal
        'largest_subnormal': np.finfo(precision).min * np.finfo(precision).eps * 0.5,
        'smallest_normal': np.finfo(precision).tiny,
        'machine_epsilon': np.finfo(precision).eps,
        'negative_machine_epsilon': -np.finfo(precision).eps,
        'large_negative_float': -np.finfo(precision).max,
        'large_positive_float': np.finfo(precision).max,
        'positive_inf': np.inf,
        'negative_inf': -np.inf,
        'nan': np.nan,
    }

    # Also test complex64 and float32
    for precision_name, precision_val in [
        ('float64', np.float64),
        ('float32', np.float32),
        ('complex128', np.complex128),
        ('complex64', np.complex64),
    ]:
        finfo = np.finfo(precision_val)
        samples[f'tiny_{precision_name}'] = np.finfo(precision_val).tiny
        samples[f'max_{precision_name}'] = np.finfo(precision_val).max

    print('\nClassification of boundary values:')
    print(f"{'value':<30} {'device':<8} {'precision':<12} {'classification'}")
    print('-' * 70)

    for name, value in samples.items():
        # Only test scalar values
        if isinstance(value, np.ndarray):
            continue
        cls = classify_value(value, device='cpu', precision=precision)
        print(f'{str(value):<30} {str(precision):<12} {cls}')

    # Test nextafter chain
    print('\nNext-after chain (float64):')
    print(f"{'name':<25} {'value':<20} {'classification'}")
    print('-' * 60)
    for name, v in [
        ('0.0', 0.0),
        ('nextafter(0, 1)', np.nextafter(0.0, 1.0, dtype=np.float64)),
        ('smallest_normal', np.finfo(np.float64).tiny),
        ('max_normal', np.finfo(np.float64).max),
    ]:
        cls = classify_value(v, device='cpu', precision=np.float64)
        print(f'{name:<25} {v!r:<20} {cls}')

    # Test nextafter chain
    print('\nNext-after chain (float64):')
    print(f"{'name':<30} {'value':<20} {'classification'}")
    print('-' * 60)
    for name, v in [
        ('0.0', 0.0),
        ('nextafter(0, 1)', np.nextafter(0.0, 1.0, dtype=np.float64)),
        ('smallest_normal', np.finfo(np.float64).tiny),
        ('max_normal', np.finfo(np.float64).max),
    ]:
        cls = classify_value(v, device='cpu', precision=np.float64)
        print(f'{name:<25} {v!r:<20} {cls}')

    # Also test complex64 and float32 boundary values
    print('\nPrecision comparison (float64 vs float32):')
    print(f"{'value':<30} {'float64':<12} {'float32':<12} {'classification64':<18} {'classification32'}")
    print('-' * 100)
    test_values = [0.0, np.finfo(np.float64).tiny, np.finfo(np.float64).max]
    for val in test_values:
        c64 = classify_value(val, device='cpu', precision=np.float64)
        f32 = np.float32(val) if val != 0.0 or val == 0.0 else val
        cls32 = classify_value(f32, device='cpu', precision=np.float32)
        print(f'{str(val):<30} {str(np.float64(val)):<12} {str(np.float32(val)):<12} {c64:<18} {cls32}')

    # Save baseline
    baseline_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'benchmarks', 'domain27', 'baseline_preservation.json'))
    os.makedirs(os.path.dirname(baseline_path), exist_ok=True)
    with open(baseline_path, 'w') as f:
        json.dump(baseline, f, indent=2, default=lambda o: o.item() if isinstance(o, (np.integer, np.floating)) else str(o))

    print(f'\nBaseline saved: {baseline_path}')

    # Also write a classification check
    check_path = os.path.join(REPO_ROOT, 'benchmarks', 'domain27', 'classification_check.json')
    os.makedirs(os.path.dirname(check_path), exist_ok=True)
    with open(check_path, 'w') as f:
        json.dump({
            'domain': 27,
            'task': 'D27.1_ieee754_reference',
            'test_values': samples,
            'classification': {
                name: classify_value(v, device='cpu')
                for name, v in samples.items()
                if not isinstance(v, np.ndarray)
            },
            'baseline_files': baseline['files'],
            'baseline_sha256': baseline['hashes'],
        }, f, indent=2, default=lambda o: o.item() if hasattr(o, 'item') else str(o))

    print(f'Classification check saved: {check_path}')
    print('\nDomain 27.1 (IEEE-754 Reference) complete.')
    print('Next: D27.2 — CUDA comparison (FTZ, subnormal preservation).')


if __name__ == '__main__':
    main()
