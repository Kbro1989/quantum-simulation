import os, sys

AUD = r'C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20'
sp = os.path.join(AUD, '.venv_p3_audit', 'Lib', 'site-packages')

print("sys.prefix:", sys.prefix)
print("executable:", sys.executable)
print("version:", sys.version)
print("path[0]:", sys.path[0])
print("site-packages on path:", [p for p in sys.path if 'site-packages' in p])

pil_img = os.path.join(sp, 'PIL', '_imaging.cp311-win_amd64.pyd')
print("\n_pyd path:", pil_img)
print("exists on disk:", os.path.exists(pil_img))
if os.path.exists(pil_img):
    print("size:", os.path.getsize(pil_img))

import PIL
print("\nimport PIL OK from", PIL.__file__)
try:
    import _imaging
    print("import _imaging OK from", _imaging.__file__)
except Exception as e:
    print("import _imaging FAILED:", type(e).__name__, e)
