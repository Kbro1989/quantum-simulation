import os, sys

AUD = r'C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20'
sp = os.path.join(AUD, '.venv_p3_audit', 'Lib', 'site-packages')
py = os.path.join(AUD, '.venv_p3_audit', 'Scripts', 'python.exe')

print("=== project venv python direct checks ===")
print("python.exe:", py)
print("exists:", os.path.exists(py))
print("PIL dir in site-packages:", os.path.isdir(os.path.join(sp, 'PIL')))
print("_imaging pyd path:", os.path.join(sp, 'PIL', '_imaging.cp311-win_amd64.pyd'))
print("pyd exists:", os.path.exists(os.path.join(sp, 'PIL', '_imaging.cp311-win_amd64.pyd')))
print("size of _imaging pyd:", os.path.getsize(os.path.join(sp, 'PIL', '_imaging.cp311-win_amd64.pyd')) if os.path.exists(os.path.join(sp, 'PIL', '_imaging.cp311-win_amd64.pyd')) else 'N/A')
