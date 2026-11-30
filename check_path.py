
# The file path - this should be the correct Windows path
path = "C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20/quantumlab/solvers/split_step_3d_gpu.py"
print("Path:", path)
print("Path exists:", os.path.exists(path))

# Read current content
with open(path, 'r') as f:
    content = f.read()
