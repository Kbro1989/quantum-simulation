
import sys
import os
# Add project root to path so quantumlab imports work
sys.path.insert(0, r'C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20')
os.environ['PYTHONPATH'] = r'C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20' + os.pathsep + os.environ.get('PYTHONPATH', '')
exec(open(r'C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20\inspect_dipole.py').read())
