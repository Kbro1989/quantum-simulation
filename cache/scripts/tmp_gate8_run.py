import os, subprocess, sys

AUDIT = r'C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20'
AUD_CUDA = os.path.join(AUDIT, '.venv_p3_cu12_runtime', 'Scripts', 'python.exe')

cmd = [AUD_CUDA, '-m', 'pytest', 'tests/test_usage_acceptance.py::test_08_regression',
       '-v', '--tb=short', '-q']
r = subprocess.run(cmd, cwd=AUDIT, capture_output=True, text=True, timeout=1200)
print("PYTEST_EXIT_CODE:", r.returncode)
print("=== STDOUT ===")
print(r.stdout[-4000:])
print("=== STDERR ===")
print(r.stderr[-1500:])
