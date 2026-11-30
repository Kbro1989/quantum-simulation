"""Independent 2D/3D energy conservation verification from audit repo NPZ."""
import numpy as np
import sys
sys.path.insert(0, 'scripts')
from quantumlab.core.grid import Grid2D, Grid3D
from quantumlab.potentials import GaussianBarrier

OUT = 'evidence/simulation_visualization'

def verify_2d_energy_from_npz():
    """Reconstruct psi from npz and verify energy conservation."""
    d2 = np.load(OUT + '/2d/numerical/numerical_2d.npz')
    x = d2['x']
    y = d2['y']
    psi_r = d2['psi_real']
    psi_i = d2['psi_imag']
    
    N_x, N_y = len(x), len(y)
    dx = (x[1] - x[0]) if len(x) > 1 else 1.0
    dy = (y[1] - y[0]) if len(y) > 1 else 1.0
    g2 = Grid2D(N_x, x[0], x[-1], N_y, y[0], y[-1])
    potential = GaussianBarrier(V0=2.0, width=0.5)
    
    print('=== 2D Energy Conservation (from NPZ data) ===')
    print(f'{"checkpoint":<10} {"t":<10} {"Kinetic":<18} {"Potential":<18} {"Total":<18} {"Drift":<12}')
    prev_E = None
    for cp in range(len(psi_r)):
        psi = psi_r[cp] + 1j * psi_i[cp]
        psi_k = np.fft.fft2(psi)
        kx = 2 * np.pi * np.fft.fftfreq(N_x, dx)
        ky = 2 * np.pi * np.fft.fftfreq(N_y, dy)
        KX, KY = np.meshgrid(kx, ky, indexing='ij')
        T_k = (1.0**2 * (KX**2 + KY**2)) / (2.0 * 1.0)
        norm_sq = np.sum(np.abs(psi)**2) * dx * dy
        T = np.sum(np.abs(psi_k)**2 * T_k) / (2 * np.pi * norm_sq)
        
        V = potential.evaluate(g2)
        V_exp = np.sum(np.abs(psi)**2 * V) * dx * dy
        
        E = T + V_exp
        drift = abs(E - prev_E) if prev_E is not None else 0.0
        print(f'{cp:<6} {cp*0.05:<10.2f} {T:<18.8f} {V_exp:<18.8f} {E:<18.8f} {drift:<12.2e}')
        prev_E = E
    print()

def verify_3d_energy_from_npz():
    """Reconstruct psi from npz and verify energy conservation."""
    d3 = np.load(OUT + '/3d/numerical/numerical_3d.npz')
    x = d3['x']
    y = d3['y']
    z = d3['z']
    psi_r = d3['psi_real']
    psi_i = d3['psi_imag']
    
    N_x, N_y, N_z = len(x), len(y), len(z)
    dx = (x[1] - x[0]) if len(x) > 1 else 1.0
    dy = (y[1] - y[0]) if len(y) > 1 else 1.0
    dz = (z[1] - z[0]) if len(z) > 1 else 1.0
    g3 = Grid3D(N_x, x[0], x[-1], N_y, y[0], y[-1], N_z, z[0], z[-1])
    potential = GaussianBarrier(V0=2.0, width=0.5)
    
    print('=== 3D Energy Conservation (from NPZ data) ===')
    print(f'Grid: {N_x}x{N_y}x{N_z}')
    print(f'{"cp":<6} {"t":<10} {"Kinetic":<18} {"Potential":<18} {"Total":<18} {"Drift":<12}')
    prev_E = None
    for cp in range(len(psi_r)):
        psi = psi_r[cp] + 1j * psi_i[cp]
        psi_k = np.fft.fftn(psi)
        kx = 2 * np.pi * np.fft.fftfreq(N_x, dx)
        ky = 2 * np.pi * np.fft.fftfreq(N_y, dy)
        kz = 2 * np.pi * np.fft.fftfreq(N_z, dz)
        KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing='ij')
        T_k = (1.0**2 * (KX**2 + KY**2 + KZ**2)) / (2.0 * 1.0)
        norm_sq = np.sum(np.abs(psi)**2) * dx * dy * dz
        T = np.sum(np.abs(psi_k)**2 * T_k) / ((2 * np.pi)**1.5 * norm_sq)
        
        V = potential.evaluate(g3)
        V_exp = np.sum(np.abs(psi)**2 * V) * dx * dy * dz
        
        E = T + V_exp
        drift = abs(E - prev_E) if prev_E is not None else 0.0
        print(f'{cp:<6} {cp*0.05:<10.2f} {T:<18.8f} {V_exp:<18.8f} {E:<18.8f} {drift:<12.2e}')
        prev_E = E
    print()

print('=== Independent verification from audit repo artifacts ===')
verify_2d_energy_from_npz()
verify_3d_energy_from_npz()
