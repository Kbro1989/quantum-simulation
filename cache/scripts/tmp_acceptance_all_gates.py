import os, subprocess, sys

AUDIT = r'C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20'
AUD_CUDA = os.path.join(AUDIT, '.venv_p3_cu12_runtime', 'Scripts', 'python.exe')
AUD_PY = os.path.join(AUDIT, '.venv_p3_audit', 'Scripts', 'python.exe')

results = {}

def run_case(name, cmd, cwd=AUDIT):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=1800)
    lines = [l for l in (r.stdout + r.stderr).splitlines() if 'PASSED' in l or 'FAILED' in l or 'ERROR' in l or 'skipped' in l.lower() or 'no tests ran' in l]
    summary = [l for l in (r.stdout + r.stderr).splitlines() if 'passed' in l or 'failed' in l or 'error' in l]
    return r.returncode, lines, summary

# Gates 1-7 (parser-level, run under audit python)
cases = [
    ("G1 PIL isolation",      [AUD_PY, '-c',
        'import os,sys; sys.path.insert(0, r"' + AUDIT + r'"); from usage_parser.checks import test_pillow_isolation; r= test_pillow_isolation(); print(r[0], r[1]); assert r[0]']),
    ("G2 GPU capability",     [AUD_PY, '-c',
        'import sys; sys.path.insert(0, r"' + AUDIT + r'"); from usage_parser.checks import test_gpu_capability_separation; r= test_gpu_capability_separation(); print(r[0], r[1]); assert r[0]']),
    ("G3 env specificity",    [AUD_PY, '-c',
        'import sys; sys.path.insert(0, r"' + AUDIT + r'"); from usage_parser.checks import test_environment_specificity; r= test_environment_specificity(); print(r[0], r[1]); assert r[0]']),
    ("G4 evidence maturity",  [AUD_PY, '-c',
        'import sys; sys.path.insert(0, r"' + AUDIT + r'"); from usage_parser.checks import test_evidence_maturity; r= test_evidence_maturity(); print(r[0], r[1]); assert r[0]']),
    ("G5 provenance",         [AUD_PY, '-c',
        'import sys; sys.path.insert(0, r"' + AUDIT + r'"); from usage_parser.checks import test_provenance; r= test_provenance(); print(r[0], r[1]); assert r[0]']),
    ("G6 no silent fallback", [AUD_PY, '-c',
        'import sys; sys.path.insert(0, r"' + AUDIT + r'"); from usage_parser.checks import test_no_silent_fallback; r= test_no_silent_fallback(); print(r[0], r[1]); assert r[0]']),
    ("G7 registry integrity", [AUD_PY, '-c',
        'import sys; sys.path.insert(0, r"' + AUDIT + r'"); from usage_parser.checks import test_registry_integrity; r= test_registry_integrity(); print(r[0], r[1]); assert r[0]']),
    # G8 regression (full suite, cu12 runner)
    ("G8 regression",         [AUD_CUDA, '-m', 'pytest', 'tests/', '-q', '--tb=short']),
]

for name, cmd in cases:
    rc, lines, summary = run_case(name, cmd)
    print(f"\n{name}: EXIT={rc}")
    for s in summary:
        print("   ", s.strip()[:160])
    for l in lines[:8]:
        print("   |", l[:160])
