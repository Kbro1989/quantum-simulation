import importlib
modules = [
    "quantumlab",
    "quantumlab.core.grid",
    "quantumlab.core.wavefunction",
    "quantumlab.solvers.split_step_1d",
    "quantumlab.solvers.split_step_2d",
    "quantumlab.solvers.split_step_3d",
    "quantumlab.solvers.split_step_3d_gpu",
    "quantumlab.potentials",
    "quantumlab.visualization.volume_3d",
    "numpy", "scipy", "cupy",
]
for m in modules:
    try:
        importlib.import_module(m)
        print(f"OK  {m}")
    except Exception as e:
        print(f"FAIL {m}: {type(e).__name__}: {e}")
