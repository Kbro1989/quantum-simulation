import sys
sys.path.insert(0, r'C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20')
from quantumlab.solvers.environment import probe_site_cuda_assets
import json
result = probe_site_cuda_assets()
print(json.dumps(result, indent=2))