# Missing and Excluded Data Log (MISSING.md)

In accordance with analysis rules, no missing parameter is estimated, interpolated, or copied from another fiber. All excluded or unacquired records are explicitly documented below:

---

## 1. Unacquired Sensors (Hardware / Interrogator Spectral Limits)

### DW-3 Sensor 4 (S4) in Run 1 (2026-02-02)
- **Status**: Not measured / not acquired.
- **Affected plateaus**: `P1_R1`, `P2_R1`, `P3_R1`, `P4_R1`, `P5_R1` (5 plateaus).
- **Physical Reason**: During Run 1, the interrogator wavelength acquisition window only covered 3 FBG reflection peaks (S1, S2, S3). Sensor 4 (at ~1545 nm) was outside the recorded spectral range.
- **Subsequent Runs**: Spectral range was adjusted; S4 was successfully recorded in Run 2 (7 plateaus) and Run 3 (7 plateaus).
- **Representation**: These 5 rows are completely omitted from `plateaus_all.csv` (71 total rows instead of 76), and noted in `runs.csv` and `sensors.csv`.

---

## 2. Hardware Acquisition Failure (Excluded Data)

### POLY-2 Sensor 0 (S0) in Run 1 (2026-06-03)
- **Status**: `EXCLUDED`.
- **Affected plateaus**: `P1_R1` to `P9_R1` (9 plateaus).
- **Physical Reason**: Hardware acquisition malfunction occurred specifically on optical channel S0 during Run 1 (extreme, unphysical tracking residuals of 41 to 13,375 mK).
- **Representation**: Rows are preserved in `plateaus_all.csv` to maintain record integrity across runs, but marked with:
  - `status = EXCLUDED`
  - `fbg_rms_mK = ` (empty / NaN)
  - `exclusion_reason = hardware acquisition failure in channel S0 during Run 1`
- **Subsequent Runs**: Channel S0 operated properly in Run 2 (7 plateaus) and Run 3 (7 plateaus) with normal sensitivities.

---

## 3. Excluded Calibration Test Runs

### PEEK-3 Test Run (2025-05-15)
- **Status**: Not used in repeatability analysis (`used_in_analysis = no`).
- **Reason**: Preliminary baseline test run performed in 2025 with different thermal ramp protocol prior to the 2026 finalized plateau procedure. Sensitivity recorded ($S = 3.08 \pm 0.04\text{ pm/K}$) is listed in `sensitivity.csv` for reference.

### FBGS-2 Test Run (2025-05-15)
- **Status**: Not used in repeatability analysis (`used_in_analysis = no`).
- **Reason**: Preliminary baseline run prior to finalized 2026 campaign protocol. Listed in `sensitivity.csv` with `used_in_analysis = no`.

---

## 4. Discrepancies in Fiber Diameter Documentation
- **FiberID.xlsx vs Repeatability Study**:
  - `DW-3`: `FiberID.xlsx` specifies $200\,\mu\text{m}$ (ORMOCER-T); repeatability report cites nominal $250\,\mu\text{m}$.
  - `FBGS-2`: `FiberID.xlsx` specifies $200\,\mu\text{m}$ (ORMOCER); repeatability report cites nominal $250\,\mu\text{m}$.
  - `PEEK-7`: `FiberID.xlsx` specifies $410\text{--}420\,\mu\text{m}$ ($\sim 450\,\mu\text{m}$); repeatability report cites nominal $400\,\mu\text{m}$.
  - `PEEK-1`: `FiberID.xlsx` specifies $440\text{--}450\,\mu\text{m}$; repeatability report cites nominal $400\,\mu\text{m}$.
  - `PEEK-4`: `FiberID.xlsx` specifies $>400\,\mu\text{m}$ ($\sim 450\,\mu\text{m}$); repeatability report cites nominal $400\,\mu\text{m}$.
  - **Resolution**: `fibers.csv` records the calibrated value from `FiberID.xlsx` in `coating_diameter_um` and documents the nominal report value in `notes`.
