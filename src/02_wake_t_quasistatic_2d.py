"""
02_wake_t_quasistatic_2d.py
Tier 2 Verification: Full 0.85 m real-field Wake-T (quasistatic_2d) tracking.

Lead Author / Principal Investigator: Abhishek Singh
ORCID: https://orcid.org/0009-0004-6913-096X
Copyright (c) 2026 Abhishek Singh. Licensed under Apache-2.0.
"""

import numpy as np
import matplotlib.pyplot as plt
import scipy.constants as ct
from wake_t import PlasmaStage, ParticleBunch

n0_m3 = 2.0e22
L_stage = 0.85

def density_taper(z):
    return n0_m3 * (1.0 + 0.22 * (z / L_stage))

def make_bunches(witness_offset_um=0.5, bns_chirp_pct=0.0):
    gamma_0 = (10.0e9 * ct.e) / (ct.m_e * ct.c**2)
    rng = np.random.default_rng(42)

    N_d = 15000
    driver = ParticleBunch(
        np.full(N_d, (2.0e-9 / ct.e) / N_d),
        rng.normal(0.0, 8e-6, N_d), rng.normal(0.0, 8e-6, N_d), rng.normal(0.0, 25e-6, N_d),
        rng.normal(0.0, 0.5, N_d), rng.normal(0.0, 0.5, N_d), rng.normal(gamma_0, 0.01 * gamma_0, N_d),
        name="driver"
    )

    N_w = 10000
    xi_w = rng.normal(-120e-6, 12e-6, N_w)
    xi_norm = (xi_w - xi_w.min()) / (xi_w.max() - xi_w.min() + 1e-12)
    pz_w = gamma_0 * (1.0 - bns_chirp_pct * (1.0 - xi_norm))
    witness = ParticleBunch(
        np.full(N_w, (0.5e-9 / ct.e) / N_w),
        rng.normal(witness_offset_um * 1e-6, 4e-6, N_w), rng.normal(0.0, 4e-6, N_w), xi_w,
        rng.normal(0.0, 0.3, N_w), rng.normal(0.0, 0.3, N_w), pz_w,
        name="witness"
    )
    return driver, witness

def main():
    d_base, w_base = make_bunches(0.5, 0.0)
    history_base = PlasmaStage(
        length=L_stage, density=n0_m3, wakefield_model="quasistatic_2d",
        r_max=150e-6, r_max_plasma=100e-6, xi_min=-200e-6, xi_max=80e-6,
        n_r=100, n_xi=140, n_out=25
    ).track([d_base, w_base])

    d_opt, w_opt = make_bunches(0.5, 0.08)
    history_opt = PlasmaStage(
        length=L_stage, density=density_taper, wakefield_model="quasistatic_2d",
        r_max=150e-6, r_max_plasma=100e-6, xi_min=-200e-6, xi_max=80e-6,
        n_r=100, n_xi=140, n_out=25
    ).track([d_opt, w_opt])

    z_out = np.linspace(0, L_stage, len(history_base[1]))
    mean_x_base = np.array([np.mean(b.x) * 1e6 for b in history_base[1]])
    mean_x_opt = np.array([np.mean(b.x) * 1e6 for b in history_opt[1]])
    mean_E_base = np.array([np.mean(b.pz) * ct.m_e * ct.c**2 / (ct.e * 1e9) for b in history_base[1]])
    mean_E_opt = np.array([np.mean(b.pz) * ct.m_e * ct.c**2 / (ct.e * 1e9) for b in history_opt[1]])

    print(f"Baseline Witness  | Exit Energy: {mean_E_base[-1]:.2f} GeV | Peak |<x>|: {np.max(np.abs(mean_x_base)):.3f} um")
    print(f"Taper+BNS Witness | Exit Energy: {mean_E_opt[-1]:.2f} GeV | Peak |<x>|: {np.max(np.abs(mean_x_opt)):.3f} um")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4.5), dpi=120)
    fig.patch.set_facecolor("#0e1117")
    for ax in (ax1, ax2):
        ax.set_facecolor("#161b22")
        ax.tick_params(colors="#c9d1d9")
        ax.xaxis.label.set_color("#c9d1d9")
        ax.yaxis.label.set_color("#c9d1d9")
        ax.title.set_color("#58a6ff")
        ax.grid(True, linestyle="--", alpha=0.25, color="#8b949e")

    ax1.plot(z_out, np.abs(mean_x_base), color="#ff7b72", lw=2.2, label="Baseline (Uniform, 0% Chirp)")
    ax1.plot(z_out, np.abs(mean_x_opt), color="#3fb950", lw=2.2, label="Mitigated (+22% Taper, 8% BNS Chirp)")
    ax1.set_xlabel("Propagation Distance z (m)")
    ax1.set_ylabel("Witness Centroid |<x>| (um)")
    ax1.set_title("Wake-T Quasistatic 2D: Centroid Oscillation")
    ax1.legend(facecolor="#0e1117", edgecolor="#30363d", labelcolor="#c9d1d9")

    ax2.plot(z_out, mean_E_base, color="#ff7b72", lw=2.2, label="Baseline Energy Gain")
    ax2.plot(z_out, mean_E_opt, color="#3fb950", lw=2.2, label="Mitigated Energy Gain")
    ax2.set_xlabel("Propagation Distance z (m)")
    ax2.set_ylabel("Mean Witness Energy (GeV)")
    ax2.set_title("Wake-T Real-Field Acceleration (10 GeV -> Exit)")
    ax2.legend(facecolor="#0e1117", edgecolor="#30363d", labelcolor="#c9d1d9")

    plt.tight_layout()
    fig.savefig("wake_t_step1_baseline_vs_taper.png", dpi=200, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.show()

if __name__ == "__main__":
    main()
