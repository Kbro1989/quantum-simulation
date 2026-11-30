"""FFT normalization audit for 1D/2D/3D energy computation."""
import numpy as np

OUT = 'evidence/simulation_visualization'

def compute_kinetic_fft_corrected(npz_path):
    """Compute kinetic energy with proper FFT normalization (per particle)."""
    d = np.load(npz_path)
    x = d['x']; y = d['y']
    psi_r = d['psi_real']; psi_i = d['psi_imag']
    
    if len(x.shape) == 1:
        N = len(x)
        dx = (x[1]-x[0]) if N > 1 else 1.0
        k = 2 * np.pi * np.fft.fftfreq(N, dx)
        T_k = k**2 / 2.0
        norm = np.sum(np.abs(psi_r[0] + 1j*psi_i[0])**2) * dx
        return T_k, norm, ('1d',)
    elif 'z' in d:
        z = d['z']
        Nx, Ny, Nz = len(x), len(y), len(z)
        dx = (x[1]-x[0]) if Nx > 1 else 1.0
        dy = (y[1]-y[0]) if Ny > 1 else 1.0
        dz = (z[1]-z[0]) if Nz > 1 else 1.0
        kx = 2 * np.pi * np.fft.fftfreq(Nx, dx)
        ky = 2 * np.pi * np.fft.fftfreq(Ny, dy)
        kz = 2 * np.pi * np.fft.fftfreq(Nz, dz)
        KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing='ij')
        T_k = (KX**2 + KY**2 + KZ**2) / 2.0
        psi0 = psi_r[0] + 1j*psi_i[0]
        norm = np.sum(np.abs(psi0)**2) * dx * dy * dz
        N = Nx * Ny * Nz
        return T_k, norm, ('3d', N)
    else:
        Ny = len(y)
        dx = (x[1]-x[0]) if len(x) > 1 else 1.0
        dy = (y[1]-y[0]) if Ny > 1 else 1.0
        kx = 2 * np.pi * np.fft.fftfreq(Nx, dx)
        ky = 2 * np.pi * np.fft.fftfreq(Ny, dy)
        KX, KY = np.meshgrid(kx, ky, indexing='ij')
        T_k = (KX**2 + KY**2) / 2.0
        psi0 = psi_r[0] + 1j*psi_i[0]
        norm = np.sum(np.abs(psi0)**2) * dx * dy
        N = Nx * Ny
        return T_k, norm, ('2d', N)
    ...

def compute_kinetic_fft_unnormalized(npz_path):
    """Compute kinetic energy WITHOUT normalization (what the original code might be doing)."""
    d = np.load(npz_path)
    x = d['x']; y = d['y']
    psi_r = d['psi_real']; psi_i = d['psi_imag']
    
    if 'z' in d:
        z = d['z']
        Nx, Ny, Nz = len(x), len(y), len(z)
        dx = (x[1]-x[0]) if Nx > 1 else 1.0
        dy = (y[1]-y[0]) if Ny > 1 else 1.0
        dz = (z[1]-z[0]) if Nz > 1 else 1.0
        kx = 2 * np.pi * np.fft.fftfreq(Nx, dx)
        ky = 2 * np.pi * np.fft.fftfreq(Ny, dy)
        kz = 2 * np.pi * np.fft.fftfreq(Nz, dz)
        KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing='ij')
        T_k = (KX**2 + KY**2 + KZ**2) / 2.0
        psi0 = psi_r[0] + 1j*psi_i[0]
        psi_k = np.fft.fftn(psi0)
        T = np.sum(np.abs(psi_k)**2 * T_k) / (N**3 * np.sum(np.abs(psi0)**2))
        return T, ('3d',)
    else:
        Nx, Ny = len(x), len(y)
        kx = 2 * np.pi * np.fft.fftfreq(Nx, dx)
        ky = 2 * np.pi * np.fft.fftfreq(Ny, dy)
        KX, KY = np.meshgrid(kx, ky, indexing='ij')
        T_k = (KX**2 + KY**2) / 2.0
        psi0 = psi_r[0] + 1j*psi_i[0]
        N = Nx * Ny
        psi_k = np.fft.fft2(psi0)
        T = np.sum(np.abs(psi_k)**2 * T_k) / (N**2 * np.sum(np.abs(psi0)**2))
        return T, ('2d', N)

for dim in ['2d', '3d']:
    print(f'=== {dim.upper()} kinetic energy from FFT (per particle) ===')
    T_corrected, norm, meta = compute_kinetic_fft_corrected(OUT + f'/{dim}/numerical/numerical_{dim}.npz')
    T_uncorrected, meta2 = compute_kinetic_fft_unnormalized(OUT + f'/{dim}/numerical/numerical_{dim}.npz')
    print(f'  Corrected (per particle): {T_corrected:.6f}  shape={meta[1]}')
    print(f'  Uncorrected (raw FFT):    {T_uncorrected:.6f}  shape={meta2[1]}')
    print(f'  Ratio: {T_uncorrected/T_corrected:.1f}x')
    print()
