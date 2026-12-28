"""
03_fbpic_m1_hosing_gpu.py
Tier 3 Verification: FBPIC Quasi-3D Spectral PIC (Nm=2, m=1 dipole hosing) on CUDA GPU.

Lead Author / Principal Investigator: Abhishek Singh
ORCID: https://orcid.org/0009-0004-6913-096X
Copyright (c) 2026 Abhishek Singh. Licensed under Apache-2.0.
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.constants import c, e, m_e, epsilon_0
from fbpic.main import Simulation
from fbpic.lpa_utils.bunch import add_particle_bunch_from_arrays

def make_gaussian_arrays(N, Q_total, z_center, sig_z, sig_r, gamma_0,
                         sig_gamma_rel=0.01, x0=0.0, bns_chirp=0.0, seed=42):
    rng = np.random.default_rng(seed)
    x = rng.normal(x0, sig_r, N)
    y = rng.normal(0.0, sig_r, N)
    z = rng.normal(z_center, sig_z, N)
    ux = rng.normal(0.0, 0.3, N)
    uy = rng.normal(0.0, 0.3, N)
    z_norm = (z - z.min()) / (z.max() - z.min() + 1e-12)
    gamma = rng.normal(gamma_0 * (1.0 - bns_chirp * (1.0 - z_norm)), sig_gamma_rel * gamma_0)
    uz = np.sqrt(np.maximum(gamma**2 - 1.0 - ux**2 - uy**2, 1.0))
    w = np.full(N, abs(Q_total) / (e * N))
    return x, y, z, ux, uy, uz, w

def run_fbpic_hosing(mode="baseline", z_run_mm=40.0):
    n0 = 2.0e22
    omega_p = np.sqrt(n0 * e**2 / (m_e * epsilon_0))
    lambda_p = 2 * np.pi * c / omega_p

    Nz, zmin, zmax = 200, -2.0 * lambda_p, 0.5 * lambda_p
    Nr, rmax, Nm = 60, 120e-6, 2
    dt = (zmax - zmin) / Nz / c

    sim = Simulation(Nz, zmax, Nr, rmax, Nm, dt, zmin=zmin,
                     use_cuda=True, boundaries={"z": "open", "r": "open"})

    def dens_func(z, r):
        if mode == "mitigated":
            return 1.0 + 0.22 * np.clip(z / (z_run_mm * 1e-3), 0.0, 1.0)
        return np.ones_like(z)

    sim.add_new_species(q=-e, m=m_e, n=n0, dens_func=dens_func,
                        p_zmin=0.0, p_zmax=100e-3, p_rmax=100e-6, p_nz=2, p_nr=2, p_nt=4)

    gamma_0 = (10.0e9 * e) / (m_e * c**2)
    xd, yd, zd, uxd, uyd, uzd, wd = make_gaussian_arrays(
        40000, -2.0e-9, -0.2 * lambda_p, 25e-6, 8e-6, gamma_0, x0=0.0, seed=1
    )
    add_particle_bunch_from_arrays(sim, q=-e, m=m_e, x=xd, y=yd, z=zd, ux=uxd, uy=uyd, uz=uzd, w=wd)

    chirp = 0.08 if mode == "mitigated" else 0.0
    xw, yw, zw, uxw, uyw, uzw, ww = make_gaussian_arrays(
        25000, -0.5e-9, -0.75 * lambda_p, 12e-6, 4e-6, gamma_0, x0=0.5e-6, bns_chirp=chirp, seed=2
    )
    add_particle_bunch_from_arrays(sim, q=-e, m=m_e, x=xw, y=yw, z=zw, ux=uxw, uy=uyw, uz=uzw, w=ww)

    sim.set_moving_window(v=c)
    N_total = int((z_run_mm * 1e-3) / (c * dt))
    sample_every = max(1, N_total // 25)
    z_hist, x_hist = [], []

    for step in range(0, N_total, sample_every):
        sim.step(sample_every)
        z_hist.append(step * c * dt * 1e3)
        x_hist.append(np.mean(sim.ptcl[2].x) * 1e6)

    return np.array(z_hist), np.array(x_hist)

def main():
    z_b, x_b = run_fbpic_hosing("baseline", 40.0)
    z_m, x_m = run_fbpic_hosing("mitigated", 40.0)

    fig, ax = plt.subplots(figsize=(9, 4.5), dpi=150)
    fig.patch.set_facecolor("#0e1117")
    ax.set_facecolor("#161b22")
    ax.tick_params(colors="#c9d1d9")
    ax.xaxis.label.set_color("#c9d1d9")
    ax.yaxis.label.set_color("#c9d1d9")
    ax.title.set_color("#58a6ff")
    ax.grid(True, linestyle="--", alpha=0.25, color="#8b949e")

    ax.plot(z_b, np.abs(x_b), color="#ff7b72", lw=2.2, label="FBPIC Baseline (Uniform, m=1 Hosing)")
    ax.plot(z_m, np.abs(x_m), color="#3fb950", lw=2.2, label="FBPIC Mitigated (+22% Taper, 8% BNS)")
    ax.set_xlabel("Propagation Distance z (mm)")
    ax.set_ylabel("Witness Centroid |<x>| (um)")
    ax.set_title("FBPIC Quasi-3D PIC (Nm=2): Self-Consistent m=1 Dipole Hosing Test")
    ax.legend(facecolor="#0e1117", edgecolor="#30363d", labelcolor="#c9d1d9")

    plt.tight_layout()
    fig.savefig("fbpic_step2_m1_hosing_validation.png", dpi=200, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.show()

if __name__ == "__main__":
    main()
