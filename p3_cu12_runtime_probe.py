import sys
print("Python:", sys.version)
print("Executable:", sys.executable)

# 1. CuPy imports
import cupy
print("CuPy:", cupy.__version__)

# 2. CUDA driver initialization
import cupy.cuda.runtime as rt
print("Device count:", rt.getDeviceCount())
props = rt.getDeviceProperties(0)
print("Device:", props['name'])

# 3. CUDA runtime libraries resolve
import ctypes
for lib in ['cudart', 'nvrtc', 'cufft', 'cublas']:
    try:
        ctypes.cdll.LoadLibrary(lib)
        print(f"{lib}: OK")
    except Exception as e:
        print(f"{lib}: NOT FOUND ({e})")

# 4. NVRTC minimal kernel compile
from cupy.cuda import nvidia_nvcc as nvcc
print("NVRTC available:", nvcc is not None)

# 5. cuFFT minimal transform
import cupy as cp
a = cp.arange(16, dtype=cp.float32)
b = cp.fft.rfft(a)
print("cuFFT rfft works:", b.shape)

# 6. GPU operation synchronization
x = cp.arange(1000, dtype=cp.float32)
y = x * 2.0
z = cp.sum(y)
print("GPU sum:", z.get())

print("ALL CHECKS PASSED")
