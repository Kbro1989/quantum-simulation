import os, subprocess

AUD = r'C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20'
AUD_PY = os.path.join(AUD, '.venv_p3_audit', 'Scripts', 'python.exe')
AUD_CUDA = os.path.join(AUD, '.venv_p3_cu12_runtime', 'Scripts', 'python.exe')

code = (
    "import sys\n"
    "print('running on: ' + sys.executable)\n"
    "from quantumlab.potentials.barriers import Gaussian3DBarrier\n"
    "from quantumlab.solvers.split_step_3d_gpu import SplitStep3DGPU\n"
    "from quantumlab.core.grid import Grid3D\n"
    "pot = Gaussian3DBarrier(V0=5.0, width=4.0)\n"
    "grid = Grid3D(16, -2, 2, 16, -2, 2, 16, -2, 2)\n"
    "try:\n"
    "    step = SplitStep3DGPU(grid, pot, dt=0.01)\n"
    "    print('SPLITSTEP3DGPU OK (backend=' + str(step.backend) + ')')\n"
    "except Exception as e:\n"
    "    print('SPLITSTEP3DGPU FAIL: ' + type(e).__name__ + ': ' + str(e))\n"
)

for venv, name in ((AUD_PY, 'audit'), (AUD_CUDA, 'cu12_runtime')):
    r = subprocess.run([venv, '-c', code], capture_output=True, text=True, timeout=120, cwd=AUD)
    print(f"\n[{name}] rc={r.returncode}")
    print("  stdout:", r.stdout.strip())
    if r.stderr.strip():
        print("  stderr:", r.stderr.strip()[:300])
