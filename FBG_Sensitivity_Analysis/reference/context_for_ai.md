# FBG/RTD Cryogenic Calibration: AI Reference Context

> **Quick-Load Context File**: Paste this markdown into any new AI conversation to provide complete, exact experimental facts across all 7 optical fibers without loading heavy notebooks.

---

## 1. Fiber Assemblies and Physical Characteristics

| Fiber | Primary Coating | Calibrated OD (`FiberID.xlsx`) | FBGs (Total / In Range) | Valid Runs | Campaign Years | Reference Sensor |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **DW-3** | ORMOCER-T | $200\,\mu\text{m}$ | 4 / 4 | 3 (R1, R2, R3) | 2026 | RTD-6 (Capsule) |
| **PEEK-3** | PEEK-ALT | $200\,\mu\text{m}$ | 1 / 1 | 3 (R1, R2, R3) | 2026 | RTD-6 (Capsule) |
| **FBGS-2** | ORMOCER | $200\,\mu\text{m}$ | 4 / 4 | 3 (R1, R2, R3) | 2026 | RTD-6 (Capsule) |
| **PEEK-7** | PEEK | $450\,\mu\text{m}$ (410–420) | 3 / 3 | 3 (R1, R2, R3) | 2025 | RTD-6 (Capsule) |
| **PEEK-1** | PEEK | $450\,\mu\text{m}$ (440–450) | 1 / 1 | 3 (R1, R2, R3) | 2024 | RTD-6 (Capsule) |
| **POLY-2** | Polyimide | $200\,\mu\text{m}$ | 2 / 2 | 3 (R1, R2, R3) | 2026 | RTD-6 (Capsule) |
| **PEEK-4** | PEEK | $450\,\mu\text{m}$ (>400) | 2 / 2 | 3 (R1, R2, R3) | 2026 | RTD-6 (Capsule) |

*Note on diameters*: Nominal values in the repeatability report cite $250\,\mu\text{m}$ for DW-3/FBGS-2 and $400\,\mu\text{m}$ for PEEK-1/4/7. Calibrated values from `FiberID.xlsx` are the authoritative ground truth.

---

## 2. Plateau Counts and Run Breakdown

| Fiber | Run 1 | Run 2 | Run 3 | Total Windows | Sensors Evaluated | Total Plateau-Sensor Records |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **DW-3** | 5 | 7 | 7 | 19 | S1, S2, S3, S4 (S4 not in R1) | 71 |
| **PEEK-3** | 7 | 7 | 4 | 18 | S0 | 18 |
| **FBGS-2** | 8 | 9 | 8 | 25 | S0, S1, S2, S3 | 100 |
| **PEEK-7** | 7 | 8 | 5 | 20 | S1, S2, S3 | 60 |
| **PEEK-1** | 8 | 6 | 3 | 17 | S0 | 17 |
| **POLY-2** | 9 | 7 | 7 | 23 | S0, S1 (S0 R1 excluded) | 46 |
| **PEEK-4** | 7 | 5 | 8 | 20 | S0, S1 | 40 |
| **TOTAL** | **51** | **49** | **42** | **142** | **17 sensors** | **352** |

---

## 3. Global Sensitivities and Noise Floor Performance

| Sensor | Central $\lambda$ | Sensitivity $S$ (pm/K) | $n_{\text{good}} / n_{\text{all}}$ | Good RMS Mean $\pm\,\sigma$ (mK) | All Median (mK) | Target $\le 20\text{ mK}$ Compliance |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **DW-3 S1** | 1530 nm | $4.68 \pm 0.04$ | 4 / 19 | $3.5 \pm 1.2$ | 7.9 | 100% |
| **DW-3 S2** | 1535 nm | $4.67 \pm 0.03$ | 4 / 19 | $4.2 \pm 1.5$ | 8.8 | 100% |
| **DW-3 S3** | 1540 nm | $4.76 \pm 0.03$ | 4 / 19 | $3.9 \pm 1.4$ | 7.4 | 100% |
| **DW-3 S4** | 1545 nm | $4.74 \pm 0.07$ | 4 / 14 | $4.8 \pm 1.8$ | 9.0 | 100% |
| **PEEK-3 S0** | 1535 nm | $3.12 \pm 0.02$ | 5 / 18 | $4.1 \pm 1.2$ | 10.1 | 100% |
| **FBGS-2 S0** | 1530 nm | $7.12 \pm 0.02$ | 7 / 25 | $2.4 \pm 0.8$ | 8.0 | 100% |
| **FBGS-2 S1** | 1535 nm | $7.15 \pm 0.02$ | 7 / 25 | $2.4 \pm 0.9$ | 8.5 | 100% |
| **FBGS-2 S2** | 1540 nm | $7.29 \pm 0.03$ | 7 / 25 | $2.5 \pm 1.0$ | 8.5 | 100% |
| **FBGS-2 S3** | 1545 nm | $7.33 \pm 0.03$ | 7 / 25 | $2.6 \pm 0.9$ | 8.5 | 100% |
| **PEEK-7 S1–S3** | 1530–1540 | 18.9–20.3 | 4 / 20 | $6.9 \pm 2.8$ | 30.8 | 25% |
| **PEEK-1 S0** | 1545 nm | $19.98 \pm 0.09$ | 3 / 17 | $1.9 \pm 0.8$ | 8.9 | 100% |
| **POLY-2 S0** | 1535 nm | $3.64 \pm 0.02$ | 4 / 14 | $6.5 \pm 2.0$ | 10.6 | 100% (excl. R1) |
| **POLY-2 S1** | 1550 nm | $3.64 \pm 0.02$ | 5 / 23 | $5.0 \pm 1.4$ | 8.6 | 100% |
| **PEEK-4 S0** | 1532 nm | $18.23 \pm 0.04$ | 5 / 20 | $1.7 \pm 0.4$ | 5.0 | 100% |
| **PEEK-4 S1** | 1535 nm | $19.58 \pm 0.04$ | 5 / 20 | $9.3 \pm 8.2$ | 9.0 | 85% |

---

## 4. Known Experimental Anomalies & Analytical Ground Truths

1. **PEEK-7 S1–S3 Identical Behavior**:
   - Sensors S1, S2, and S3 exhibit identical residuals point-by-point.
   - Cause: FBG residual is dominated by RTD bath ramp dynamics (linear drift: $\text{RMS} \approx \text{PTP}/\sqrt{12}$).
   - Citation standard: *"PEEK-7: FBG residual dominated by RTD variation, RMS $\approx$ PTP/$\sqrt{12}$; under study"*.
2. **PEEK-4 S1 High Residuals & Dispersion**:
   - Shows anomalous run-to-run dispersion: R1 RMS 16–19 mK, R2 RMS 1.3 & 19.3 mK, R3 RMS 3.3–6.4 mK (Good mean $9.3 \pm 8.2\text{ mK}$).
   - Citation standard: *"PEEK-4 S1: sensor-specific calibration / optical alignment discrepancy under study"*.
3. **POLY-2 S0 Run 1 Hardware Failure**:
   - Hardware acquisition failure in channel S0 during Run 1 led to anomalous readings (41 to 13,375 mK).
   - In `plateaus_all.csv`, all 9 plateaus of R1 are set to `status = EXCLUDED` and `fbg_rms_mK = NaN`.
4. **DW-3 S4 Run 1 Interrogator Window**:
   - Sensor 4 was outside the recorded spectral range in Run 1; only S1, S2, and S3 were acquired (5 plateaus each). S4 was acquired normally in R2 and R3.
5. **Border Cases for Plateau Selection Criteria**:
   - `PEEK-7 P4_R1`: $\sigma_{spl} = 0.69\text{ mK} \le 1.5\text{ mK}$, but $\text{PTP} = 523.0\text{ mK} \ge 150\text{ mK} \implies$ **DRIFTING**.
   - `PEEK-4 P7_R3`: $\sigma_{spl} = 0.99\text{ mK} \le 1.5\text{ mK}$, but $\text{PTP} = 215.5\text{ mK} \ge 150\text{ mK} \implies$ **DRIFTING**.
