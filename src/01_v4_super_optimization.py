"""
01_v4_super_optimization.py
V4 Super-Optimization & 100-Shot Stress-Cycle Qualification for 0.85 m PWFA.

Lead Author / Principal Investigator: Abhishek Singh
ORCID: https://orcid.org/0009-0004-6913-096X
Copyright (c) 2026 Abhishek Singh. Licensed under Apache-2.0.
"""

import numpy as np
import matplotlib.pyplot as plt

c = 2.99792458e8
e = 1.60217663e-19
m_e = 9.10938356e-31
eps0 = 8.85418781e-12

n0_cm3 = 2.0e16
n0 = n0_cm3 * 1e6
omega_p = np.sqrt(n0 * e**2 / (m_e * eps0))
lambda_p = 2 * np.pi * c / omega_p
k_p = omega_p / c
R_b = 60e-6

L_stage = 0.85
Nz = 850
dz = L_stage / Nz
z_grid = np.linspace(0, L_stage, Nz)

N_slices = 120
xi_max = 1.2 * lambda_p
dxi = xi_max / N_slices
xi_grid = np.linspace(0, xi_max, N_slices)

E_GeV = 10.0
gamma_0 = (E_GeV * 1e9 * e) / (m_e * c**2)

coils_v3 = [
    ("Coil 1", 0.00, 0.06, 32.0, 1.00),
    ("Coil 2", 0.09, 0.16, 28.0, 1.06),
    ("Coil 3", 0.20, 0.27, 26.0, 1.12),
    ("Coil 4", 0.32, 0.39, 24.0, 1.18),
    ("Coil 5", 0.45, 0.54, 22.0, 1.22),
    ("Coil 6", 0.62, 0.85, 18.0, 1.20),
]

coils_v4 = [
    ("Coil 1 (Entry Match)", 0.00, 0.06, 38.0, 1.00),
    ("Coil 2 (Trap 1)",      0.08, 0.16, 34.0, 1.07),
    ("Coil 3 (Trap 2)",      0.19, 0.27, 30.0, 1.13),
    ("Coil 4 (Mid Mixer)",   0.31, 0.39, 26.0, 1.19),
    ("Coil 5 (Stabilizer)",  0.44, 0.54, 24.0, 1.23),
    ("Coil 6 (Exit Collar)", 0.60, 0.85, 20.0, 1.20),
]

def run_pwfa_shot(dx_offset_0=0.5e-6, bns_chirp=0.12, density_jitter_pct=0.0,
                  coils=coils_v3, bg_damp=8.0, dipole_coupling=0.25, seed=None):
    rng = np.random.default_rng(seed)
    x_b = np.full(N_slices, dx_offset_0, dtype=np.float64)
    px_b = np.zeros(N_slices, dtype=np.float64)
    x_b += np.linspace(0, 0.15e-6, N_slices)

    gamma_slice = gamma_0 * (1.0 - bns_chirp * (xi_grid / xi_max))
    kp_noise_factor = 1.0 + rng.uniform(-density_jitter_pct, density_jitter_pct)

    centroid_max_um = np.zeros(Nz)
    failed_at_z = None

    for i, z in enumerate(z_grid):
        k_p_local = k_p * kp_noise_factor * (1.0 + 0.22 * (z / L_stage))
        damping_factor = bg_damp

        for _, z0, z1, d_val, kp_mult in coils:
            if z0 <= z <= z1:
                damping_factor = d_val
                k_p_local = k_p * kp_noise_factor * kp_mult
                break

        x_c = np.zeros(N_slices)
        dx_c = 0.0
        for s in range(1, N_slices):
            ddx_c = (k_p_local**2) * (dipole_coupling * x_b[s-1] - x_c[s-1])
            dx_c += ddx_c * dxi
            x_c[s] = x_c[s-1] + dx_c * dxi
        x_c = np.clip(x_c, -R_b, R_b)

        k_beta2 = (k_p_local**2) / (2.0 * gamma_slice)
        force_x = -k_beta2 * (x_b - x_c) - damping_factor * px_b
        px_b += force_x * dz
        x_b += px_b * dz

        max_amp = np.max(np.abs(x_b))
        centroid_max_um[i] = max_amp * 1e6
        if max_amp >= R_b and failed_at_z is None:
            failed_at_z = z

    return centroid_max_um, failed_at_z

def main():
    print("=== STEP 1: V3 JITTER SENSITIVITY SWEEP (±2% Density Noise) ===")
    jitters = [0.5e-6, 1.0e-6, 1.5e-6]
    sweep_curves = {}
    for j in jitters:
        curve, fail = run_pwfa_shot(dx_offset_0=j, bns_chirp=0.12, density_jitter_pct=0.02,
                                    coils=coils_v3, bg_damp=8.0, seed=42)
        sweep_curves[j] = curve
        print(f"dx_0 = {j*1e6:.1f} um | Peak: {np.max(curve):.2f} um | Exit: {curve[-1]:.2f} um | Breakup: {f'YES at {fail:.2f} m' if fail else 'NO'}")

    print("\n=== STEP 2: BNS ENERGY-CHIRP TRADEOFF (dx_0 = 0.5 um, V4 Lattice) ===")
    chirps = [0.04, 0.06, 0.08, 0.10, 0.12]
    chirp_peaks = []
    for ch in chirps:
        curve, _ = run_pwfa_shot(dx_offset_0=0.5e-6, bns_chirp=ch, density_jitter_pct=0.02,
                                 coils=coils_v4, bg_damp=9.5, seed=42)
        pk = np.max(curve)
        chirp_peaks.append(pk)
        status = "SAFE (<45 um)" if pk < 45.0 else ("MARGINAL" if pk < 60.0 else "FAIL (>60 um)")
        print(f"BNS Chirp = {ch*100:.0f}% | Peak: {pk:.2f} um | Status: {status}")

    print("\n=== STEP 3: V4 100-SHOT STRESS-CYCLE QUALIFICATION ===")
    N_shots = 100
    rng_mc = np.random.default_rng(123)
    mc_peaks = np.zeros(N_shots)
    mc_fails = 0
    for s in range(N_shots):
        dx_rand = rng_mc.uniform(0.2e-6, 1.0e-6)
        curve, fail = run_pwfa_shot(dx_offset_0=dx_rand, bns_chirp=0.08, density_jitter_pct=0.02,
                                    coils=coils_v4, bg_damp=9.5, seed=s)
        mc_peaks[s] = np.max(curve)
        if fail is not None:
            mc_fails += 1

    survival_rate = ((N_shots - mc_fails) / N_shots) * 100.0
    print(f"100-Shot Survival Rate: {survival_rate:.1f}% ({N_shots - mc_fails}/{N_shots} passed)")
    print(f"Mean Peak Offset:       {np.mean(mc_peaks):.2f} um | 95th Percentile: {np.percentile(mc_peaks, 95):.2f} um | Worst Shot: {np.max(mc_peaks):.2f} um")

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(18, 5), dpi=120)
    fig.patch.set_facecolor("#0e1117")
    for ax in (ax1, ax2, ax3):
        ax.set_facecolor("#161b22")
        ax.tick_params(colors="#c9d1d9")
        ax.xaxis.label.set_color("#c9d1d9")
        ax.yaxis.label.set_color("#c9d1d9")
        ax.title.set_color("#58a6ff")
        ax.grid(True, linestyle="--", alpha=0.25, color="#8b949e")

    for (j, curve), col in zip(sweep_curves.items(), ["#3fb950", "#d29922", "#ff7b72"]):
        ax1.plot(z_grid, curve, color=col, lw=2.0, label=f"dx_0 = {j*1e6:.1f} um (±2% n0)")
    ax1.axhline(60, color="#ffa657", linestyle=":", lw=1.8, label="Bubble Wall (60 um)")
    ax1.set_yscale("log")
    ax1.set_ylim(0.1, 200)
    ax1.set_xlabel("Propagation Distance z (m)")
    ax1.set_ylabel("Max Offset |dx| (um, log)")
    ax1.set_title("1. V3 Jitter Sensitivity Sweep")
    ax1.legend(loc="lower right", fontsize=8, facecolor="#0e1117", edgecolor="#30363d", labelcolor="#c9d1d9")

    ax2.plot([ch*100 for ch in chirps], chirp_peaks, marker="o", color="#58a6ff", lw=2.4, ms=7)
    ax2.axhline(60, color="#ff7b72", linestyle="--", lw=1.6, label="Wall Limit (60 um)")
    ax2.axhline(45, color="#3fb950", linestyle=":", lw=1.6, label="Target Margin (45 um)")
    ax2.set_xlabel("BNS Energy Chirp (%)")
    ax2.set_ylabel("Peak Centroid Offset (um)")
    ax2.set_title("2. Energy-Spread vs. Stability (V4)")
    ax2.legend(loc="upper right", fontsize=8, facecolor="#0e1117", edgecolor="#30363d", labelcolor="#c9d1d9")

    ax3.hist(mc_peaks, bins=18, color="#3fb950", alpha=0.8, edgecolor="#0e1117")
    ax3.axvline(60, color="#ff7b72", linestyle="--", lw=2.0, label="Wall Limit (60 um)")
    ax3.axvline(np.percentile(mc_peaks, 95), color="#ffa657", linestyle=":", lw=2.0, label=f"95th %ile ({np.percentile(mc_peaks, 95):.1f} um)")
    ax3.set_xlabel("Peak Offset per Shot (um)")
    ax3.set_ylabel("Number of Shots (out of 100)")
    ax3.set_title(f"3. V4 100-Shot Stress Test ({survival_rate:.0f}% Pass)")
    ax3.legend(loc="upper right", fontsize=8, facecolor="#0e1117", edgecolor="#30363d", labelcolor="#c9d1d9")

    plt.tight_layout()
    plt.savefig("v4_super_optimization_dashboard.png", dpi=200, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.show()

if __name__ == "__main__":
    main()
