"""Probe: correct detector for Pillow behavior in each project venv.

Per the reviewer's correction: exercise PIL's public API, not top-level
import _imaging.  Runs with inherited PYTHONPATH removed.
Output domains: interpreter identity, package resolution, native extension,
image creation, PNG encode/decode, execution authenticated.
"""
import os
import subprocess
import sys
from io import BytesIO

AUD = r"C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20"
AUDIT = r"C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20"
# NOTE: fix path below if the write turned it into an absolute Windows path.
CODE = r"""
import sys, os
print("Executable:", sys.executable)
print("Prefix:", sys.prefix)
print("Base prefix:", sys.base_prefix)
print("PYTHONPATH set:", bool(os.environ.get("PYTHONPATH")))
import PIL
from PIL import Image, _imaging
print("PIL:", PIL.__file__)
print("_imaging:", _imaging.__file__)
print("Pillow version:", PIL.__version__)
buffer = BytesIO()
Image.new("RGB", (64, 64), (255, 0, 0)).save(buffer, format="PNG")
buffer.seek(0)
image = Image.open(buffer)
image.load()
print("IMAGE_ROUNDTRIP:", image.size, image.mode)
"""

for name, venv in (("audit", AUDIT + r"\.venv_p3_audit\Scripts\python.exe"),
                   ("cu12_runtime", AUDIT + r"\.venv_p3_cu12_runtime\Scripts\python.exe")):
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    r = subprocess.run([venv, "-c", CODE], capture_output=True, text=True,
                       env=env, cwd=AUDIT, timeout=120)
    print("=" * 20, name, "rc=%d" % r.returncode, "=" * 20)
    print(r.stdout)
    if r.stderr.strip():
        print("STDERR:", r.stderr.strip()[:800])
    print()
