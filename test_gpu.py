import sys
sys.path.insert(0, '.')

from quantumlab.solvers.backends import get_backend, cupy_available, detect_backends

print(f'cupy_available: {cupy_available()}')

b = get_backend('auto')
print(f'get_backend auto: name={b.name}, requested={b.requested_backend}, selection={b.selection_reason}')

profiles = detect_backends()
print(f'detect_backends: {len(profiles)} profiles')
for p in profiles:
    print(f'  {p.name}: entry_point={p.entry_point}')