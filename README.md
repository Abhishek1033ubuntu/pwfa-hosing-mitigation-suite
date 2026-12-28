# pwfa-hosing-mitigation-suite

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Status: In-Silico PoC](https://img.shields.io/badge/Validation-In--Silico%20PoC-2ea44f)](https://github.com/Abhishek1033ubuntu/pwfa-hosing-mitigation-suite)
[![Wake-T](https://img.shields.io/badge/Cross--Check-Wake--T%20(2D)-orange)](https://github.com/AngelFP/Wake-T)
[![FBPIC](https://img.shields.io/badge/Cross--Check-FBPIC%20(Nm%3D2%20GPU)-purple)](https://github.com/fbpic/fbpic)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0004--6913--096X-A6CE39?logo=orcid&logoColor=white)](https://orcid.org/0009-0004-6913-096X)
[![Sponsor](https://img.shields.io/badge/Sponsor-PayPal-00457C?logo=paypal&logoColor=white)](https://www.paypal.me/Abhishek1033ubuntu)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Abhishek1033ubuntu/pwfa-hosing-mitigation-suite/blob/main/notebooks/pwfa_hosing_validation.ipynb)  
[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25712431-blue?style=for-the-badge&logo=zenodo&logoColor=white)](https://doi.org/10.5281/zenodo.25712431)  

**Active Beam-Breakup (Hosing) Instability Mitigation for a 0.85 m Relativistic Plasma Wakefield Accelerator (PWFA)**

*In-silico proof-of-concept and multi-tier physics validation of a hybrid **1.27 THz pilot pulse train**, **reinforced 6-coil active MHz lattice**, **+22% longitudinal density taper**, and **4–8% BNS energy chirp**—achieving **100.0% survival across 100 stressed shots** and cross-checked with `Wake-T` (quasistatic 2D) and `FBPIC` (quasi-3D PIC, `Nm = 2`).*

---

## System Architecture: Original Challenge vs. Developed V4 Solution

<!-- Place your final footer-attributed comparison diagram at assets/System_Challenge_Mitigation.png -->
<p align="center">
  <img src="assets/System_Challenge_Mitigation.png" alt="0.85 m Relativistic PWFA Challenge vs. Developed V4 Mitigation Architecture" width="100%" />
</p>

> *Top:* Unmitigated single-pulse baseline leading to asymmetric bubble tilt, exponential `m = 1` dipole hosing, and wall strike at the `60 µm` bubble boundary.  
> *Bottom:* Developed **V4 Architecture** integrating a `1.27 THz` pilot train, **6-coil active MHz lattice**, smooth `+22%` density taper, and `4–8%` BNS energy chirp for confined transmission across the full `0.85 m` capillary.

---

## 1. Real-World Case & Challenge Identification

Modeled in the **SLAC / FACET-II regime** (`n0 = 2.0e16 cm^-3`, stage length `L = 0.85 m`, `10 GeV` witness beam, bubble wall limit `Rb = 60 µm`), transverse **beam-breakup (hosing) instability** (`m = 1` dipole wakefield coupling) grows exponentially from sub-micron injection offsets (`Δx0 = 0.5 µm`), driving the trailing witness bunch into the blowout wall before exit.

* **Passive-Wall Causality Rejection:** A passive `250 µm` gradient pipe wall was evaluated first and rejected because the electromagnetic round-trip delay (`2 * rw / c ≈ 1.67 ps`) cannot respond within the transit time of a relativistic wake bubble traveling at `v ≈ c`.
* **Physics Justification Note:** In the reduced-order V1–V4 solver, the active MHz lattice term models the **effective phase-mixing, upstream feedforward steering, and density-taper decoherence envelope** combined with BNS energy-chirp detuning—not literal single-particle friction from conservative static fields.

---

## 2. Developed V4 Mitigation Architecture

The V4 architecture decouples fast wakefield excitation from slower plasma conditioning:

1. **1.27 THz Pilot Pulse Train:** Matches the plasma period (`Tp`) to pump the wake smoothly and suppress single-pulse asymmetry.
2. **Reinforced 6-Coil Active MHz Lattice:** Pre-conditions the plasma column ahead of beam arrival to close the early exponential growth window (`z = 0.00–0.27 m`):

| Coil Station | Axial Window (`z`) | Effective Damping Rate (`d_eff`) | Local `k_p` Multiplier |
| :--- | :--- | :--- | :--- |
| **Coil 1 (Entry Match)** | `0.00 – 0.06 m` | `38.0` | `1.00` |
| **Coil 2 (Trap 1)** | `0.08 – 0.16 m` | `34.0` | `1.07` |
| **Coil 3 (Trap 2)** | `0.19 – 0.27 m` | `30.0` | `1.13` |
| **Coil 4 (Mid Mixer)** | `0.31 – 0.39 m` | `26.0` | `1.19` |
| **Coil 5 (Stabilizer)** | `0.44 – 0.54 m` | `24.0` | `1.23` |
| **Coil 6 (Exit Collar)** | `0.60 – 0.85 m` | `20.0` | `1.20` |

3. **Continuous Longitudinal Density Taper (`+22%`):** Ramps `n0(z)` across `0.85 m` to continuously break resonant head-to-tail betatron coupling.
4. **Optimized BNS Energy Chirp (`4% – 8%`):** Delivers Landau/BNS phase-mixing damping without imposing an aggressive `12%` energy spread.

---

## 3. Multi-Tier Validation Summary & Quantitative Results

| Iteration / Validation Tier | Configuration | Key Quantitative Metrics | Outcome |
| :--- | :--- | :--- | :--- |
| **Passive Wall Check** | `250 µm` passive gradient wall | EM round-trip delay `≈ 1.67 ps` | **Rejected** (causality limit) |
| **V3 Jitter Sweep** (`±2%` `n0` noise) | Original 6-coil lattice, `12%` chirp | `0.5 µm`: peak `38.16 µm` (exit `17.25 µm`)<br>`1.0 µm`: peak `75.89 µm` (breakup `0.58 m`)<br>`1.5 µm`: peak `113.62 µm` (breakup `0.43 m`) | Breakdown mapped at `0.8–1.0 µm`; reinforced in V4 |
| **V4 BNS Chirp Tradeoff** (`0.5 µm`) | Reinforced 6-coil, `4% → 12%` chirp | `4%`: `15.19 µm` · `8%`: `13.19 µm` · `12%`: `10.78 µm` | **SAFE (`< 45 µm` margin)** across full sweep |
| **V4 100-Shot Stress Test** | Random `0.2–1.0 µm` jitter, `±2%` `n0` noise, `8%` chirp | **Survival: `100.0%` (`100/100`)**<br>Mean: `13.82 µm` · 95th %ile: `22.55 µm` · Worst: `25.65 µm` | **Qualified** (`34.35 µm` / **57% headroom** vs. `60 µm` wall) |
| **Tier 2: `Wake-T` (`quasistatic_2d`)** | Full `0.85 m` real-field tracking (`m = 0`) | Baseline: `10.00 → 11.26 GeV` (peak `0.478 µm`)<br>Mitigated (`+22%` taper, `8%` BNS): `~9.57 → 11.50 GeV` | **Confirmed** (`+50%` higher net gain & tighter exit damping) |
| **Tier 3: `FBPIC` (`v0.27.1`, `Nm = 2`)** | Quasi-3D PIC on T4 GPU, self-consistent `m = 1` dipole mode (`40 mm`) | Baseline peak: `~0.79 µm` (zero-cross `~38.4 mm`)<br>Mitigated peak: `~0.76 µm` (zero-cross `~36.8 mm`) | **Confirmed** peak suppression & betatron phase-advance detuning |

*Scope Note:* The `FBPIC` (`Nm = 2`) GPU verification covered the first **`40 mm`** (~0.7 betatron periods) within single-GPU Colab compute limits. Over `40 mm`, the `10 GeV` / `0.5 nC` witness remains in the linear/quasi-linear growth regime rather than full `0.85 m` exponential blowout.

### Cross-Platform Validation Plots

| Tier 2: `Wake-T` (`quasistatic_2d`, `0.85 m`) | Tier 3: `FBPIC` (`v0.27.1`, `Nm = 2`, `40 mm`) |
| :---: | :---: |
| <img src="assets/wake_t_step1_baseline_vs_taper.png" alt="Wake-T Quasistatic 2D Validation" width="100%" /> | <img src="assets/fbpic_step2_m1_hosing_validation.png" alt="FBPIC Nm=2 m=1 Hosing Validation" width="100%" /> |

---

## 4. Repository Structure

```text
pwfa-hosing-mitigation-suite/
├── README.md                          # Project overview, V1–V4 metrics, plots & badges
├── CITATION.cff                       # Author metadata (Abhishek Singh, ORCID)
├── LICENSE                            # Apache-2.0
├── requirements.txt                   # numpy, scipy, matplotlib, wake-t
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── 01_v4_super_optimization.py    # Jitter sweep, BNS chirp tradeoff & 100-shot stress test
│   ├── 02_wake_t_quasistatic_2d.py    # Full 0.85 m real-field Wake-T verification
│   └── 03_fbpic_m1_hosing_gpu.py      # Quasi-3D PIC (Nm=2) T4 GPU validation script
├── notebooks/
│   └── pwfa_hosing_validation.ipynb   # Ready-to-run Google Colab notebook
├── docs/
│   ├── case_study_report.md           # Full technical case-study report
│   └── References.md                  # IP-protection notice (extensive citations on request)
└── assets/
    ├── System_Challenge_Mitigation.png
    ├── wake_t_step1_baseline_vs_taper.png
    └── fbpic_step2_m1_hosing_validation.png

```

---

## 5. Quick Start

```bash
# Clone the repository
git clone [https://github.com/Abhishek1033ubuntu/pwfa-hosing-mitigation-suite.git](https://github.com/Abhishek1033ubuntu/pwfa-hosing-mitigation-suite.git)
cd pwfa-hosing-mitigation-suite

# Install core CPU dependencies (V4 solver + Wake-T)
pip install -r requirements.txt

# Run V4 super-optimization & 100-shot stress test (CPU)
python src/01_v4_super_optimization.py

# Run Wake-T quasistatic 2D tracking (CPU)
python src/02_wake_t_quasistatic_2d.py

# Run FBPIC quasi-3D PIC (Nm=2) verification (requires CUDA GPU + fbpic)
pip install fbpic
python src/03_fbpic_m1_hosing_gpu.py

### Run Directly in Google Colab
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Abhishek1033ubuntu/pwfa-hosing-mitigation-suite/blob/main/notebooks/pwfa_hosing_validation.ipynb)

> Run **Cells 1–2** (`V4` + `Wake-T`) on a **Standard CPU** runtime. Switch to a **T4 GPU** runtime only for **Cell 3** (`FBPIC`, `Nm = 2`).

```

---

## 6. Open-Source Platforms & References

* **Wake-T (Fast 2D Quasistatic Wakefield Tracker):** https://github.com/AngelFP/Wake-T
* **FBPIC (Fourier-Bessel Particle-In-Cell Quasi-3D Spectral Code):** https://github.com/fbpic/fbpic
* **HiPACE++ (3D Quasistatic PIC for HPC Multi-GPU Production):** https://github.com/HiPACE/hipace
* **Detailed Bibliography:** See [`docs/References.md`](https://www.google.com/search?q=docs/References.md) (extensive primary literature citations are maintained privately for IP protection and provided upon direct request).

---

## 7. Related Case Studies & International References

### Related In-Silico Engineering & Instability Mitigation Repositories
* **[`aeroelastic-flutter-lco-mitigation`](https://github.com/Abhishek1033ubuntu/aeroelastic-flutter-lco-mitigation)** — Aeroelastic flutter and limit-cycle oscillation (LCO) mitigation for high-aspect-ratio structures using passive composite tailoring and bounded non-uniform rib sizing across dynamic-pressure and atmospheric stress sweeps.
* **[`two-phase-flow-mitigation`](https://github.com/Abhishek1033ubuntu/two-phase-flow-mitigation)** — Control of two-phase flow maldistribution, dry-out, and Ledinegg surge instability in parallel thermal loops via pressure-balanced spool regulation and anti-fouling coatings under +40% heat-surge testing.
* **[`pulsed-high-b-magnetic-nozzle-poc`](https://github.com/Abhishek1033ubuntu/pulsed-high-b-magnetic-nozzle-poc)** — Pulsed high-B magnetic nozzle plasma detachment and Xenon 2D PIC plume collimation modeling for advanced propulsion interfaces.
* **[`project-nest`](https://github.com/Abhishek1033ubuntu/project-nest)** — Causal fault diagnosis and edge telemetry platform (`NORMAL_RUN`, `DEGRADED_WARN`, `CONTROLLED_DECEL`) for industrial and precision-stage stability monitoring.

### International PWFA Facilities & Open-Source Reference Platforms
* **SLAC FACET-II (USA):** [https://facet.slac.stanford.edu/](https://facet.slac.stanford.edu/) — Facility for Advanced Accelerator Experimental Tests II, the benchmark `10 GeV` beam-driven PWFA experimental regime referenced in this study (`n0 ≈ 2.0e16 cm^-3`).
* **DESY FLASHForward (Germany):** [https://flashforward.desy.de/](https://flashforward.desy.de/) — International beam-driven plasma wakefield acceleration facility investigating high-repetition-rate stability, emittance preservation, and active plasma diagnostics.
* **CERN AWAKE (Switzerland):** [https://awake.web.cern.ch/](https://awake.web.cern.ch/) — Advanced Proton Driven Plasma Wakefield Acceleration Experiment addressing long-stage plasma density modulation and transverse stability.
* **EuPRAXIA (European Consortium):** [https://www.eupraxia-project.eu/](https://www.eupraxia-project.eu/) — European Plasma Research Accelerator with Excellence in Applications, establishing collider- and FEL-grade energy-spread and beam-quality requirements.
* **Wake-T (Fast 2D Quasistatic Wakefield Tracker):** [https://github.com/AngelFP/Wake-T](https://github.com/AngelFP/Wake-T) — Open-source quasistatic 2D tracking code used for Tier 2 verification (`0.85 m` real-field acceleration and density tapering).
* **FBPIC (Fourier-Bessel Particle-In-Cell):** [https://github.com/fbpic/fbpic](https://github.com/fbpic/fbpic) — Quasi-3D spectral PIC code (`Nm = 2` azimuthal mode decomposition) used for Tier 3 GPU verification of the self-consistent `m = 1` dipole hosing mode.
* **HiPACE++ (3D Quasistatic PIC):** [https://github.com/HiPACE/hipace](https://github.com/HiPACE/hipace) — AMReX-based 3D quasistatic PIC reference standard for future multi-GPU HPC production runs.

---

## 8. Author Credentials & Collaboration

* **Lead Author / Principal Investigator / Sole Inventor:** Abhishek Singh
* **Location:** Madhya Pradesh, India
* **ORCID:** [https://orcid.org/0009-0004-6913-096X](https://orcid.org/0009-0004-6913-096X)
* **GitHub:** [https://github.com/Abhishek1033ubuntu](https://github.com/Abhishek1033ubuntu)
* **Email:** abhishek1033@gmail.com | abhishek.s@live.in
* **Support / Sponsorship:** [https://www.paypal.me/Abhishek1033ubuntu](https://www.paypal.me/Abhishek1033ubuntu)
* **AI Collaboration Credit:** Computational modeling, iterative architecture review, cross-platform validation setup, and technical documentation supported by **Google Gemini AI**.

## License

Copyright (c) 2026 Abhishek Singh. Released under the **Apache License 2.0** — see [`LICENSE`](https://www.google.com/search?q=LICENSE) for details.
