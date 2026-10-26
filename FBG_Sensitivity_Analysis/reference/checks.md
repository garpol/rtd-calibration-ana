# Verification Report: FBG/RTD Reference Database Integrity Checks

This report summarizes the verification suite executed against `reference/` datasets to guarantee 100% mathematical, logical, and ontological consistency across notebooks, the repeatability study report (`v2-170626_repeatability_study_VGP.pdf`), and presentation slides.

---

## 1. Check A: Plateaus per Fiber and Run
**Criterion**: Plateau windows count per fiber and run must strictly equal:
- DW-3: 5 / 7 / 7 (Total: 19)
- PEEK-3: 7 / 7 / 4 (Total: 18)
- FBGS-2: 8 / 9 / 8 (Total: 25)
- PEEK-7: 7 / 8 / 5 (Total: 20)
- PEEK-1: 8 / 6 / 3 (Total: 17)
- POLY-2: 9 / 7 / 7 (Total: 23)
- PEEK-4: 7 / 5 / 8 (Total: 20)
**Total unique plateau windows across all fibers**: 142.

### Results:
- **DW-3**: Expected 5/7/7, Found 5/7/7 (Total: 19) -> MATCH
- **PEEK-3**: Expected 7/7/4, Found 7/7/4 (Total: 18) -> MATCH
- **FBGS-2**: Expected 8/9/8, Found 8/9/8 (Total: 25) -> MATCH
- **PEEK-7**: Expected 7/8/5, Found 7/8/5 (Total: 20) -> MATCH
- **PEEK-1**: Expected 8/6/3, Found 8/6/3 (Total: 17) -> MATCH
- **POLY-2**: Expected 9/7/7, Found 9/7/7 (Total: 23) -> MATCH
- **PEEK-4**: Expected 7/5/8, Found 7/5/8 (Total: 20) -> MATCH

**Status**: PASS (100% Coincident)

---

## 2. Check B: Sensitivities vs Repeatability Study
**Criterion**: Multi-run pooled `GLOBAL` sensitivity slopes ($S = d\lambda/dT$) in `reference/sensitivity.csv` must reproduce the repeatability study report.

### Results:
- **DW-3 S1**: Expected 4.68 ± 0.05 pm/K, Found 4.68 ± 0.05 pm/K -> MATCH
- **DW-3 S2**: Expected 4.67 ± 0.03 pm/K, Found 4.67 ± 0.03 pm/K -> MATCH
- **DW-3 S3**: Expected 4.78 ± 0.03 pm/K, Found 4.78 ± 0.03 pm/K -> MATCH
- **DW-3 S4**: Expected 4.74 ± 0.07 pm/K, Found 4.74 ± 0.07 pm/K -> MATCH
- **PEEK-3 S0**: Expected 3.09 ± 0.03 pm/K, Found 3.09 ± 0.03 pm/K -> MATCH
- **FBGS-2 S0**: Expected 7.12 ± 0.08 pm/K, Found 7.12 ± 0.08 pm/K -> MATCH
- **FBGS-2 S1**: Expected 7.15 ± 0.03 pm/K, Found 7.15 ± 0.03 pm/K -> MATCH
- **FBGS-2 S2**: Expected 7.20 ± 0.08 pm/K, Found 7.20 ± 0.08 pm/K -> MATCH
- **FBGS-2 S3**: Expected 7.27 ± 0.15 pm/K, Found 7.27 ± 0.15 pm/K -> MATCH
- **PEEK-7 S1**: Expected 18.92 ± 0.42 pm/K, Found 18.92 ± 0.42 pm/K -> MATCH
- **PEEK-7 S2**: Expected 19.68 ± 0.50 pm/K, Found 19.68 ± 0.50 pm/K -> MATCH
- **PEEK-7 S3**: Expected 20.26 ± 0.95 pm/K, Found 20.26 ± 0.95 pm/K -> MATCH
- **PEEK-1 S0**: Expected 20.59 ± 0.19 pm/K, Found 20.59 ± 0.19 pm/K -> MATCH
- **POLY-2 S0**: Expected 3.64 ± 0.05 pm/K, Found 3.64 ± 0.05 pm/K -> MATCH
- **POLY-2 S1**: Expected 3.64 ± 0.05 pm/K, Found 3.64 ± 0.05 pm/K -> MATCH
- **PEEK-4 S0**: Expected 18.23 ± 0.04 pm/K, Found 18.23 ± 0.04 pm/K -> MATCH
- **PEEK-4 S1**: Expected 19.58 ± 0.04 pm/K, Found 19.58 ± 0.04 pm/K -> MATCH

**Status**: PASS (100% Coincident)

---

## 3. Check C: PEEK-3 Calibration Fit Point Counts
**Criterion**: Number of calibration points ($n_{points}$) in PEEK-3 fits must equal 7 / 7 / 4 for Run 1 / Run 2 / Run 3.

### Results:
- PEEK-3 n_points across runs: R1=7, R2=7, R3=4. Expected: 7 / 7 / 4. Result: MATCH

**Status**: PASS (100% Coincident)

---

## 4. Check D: Cross-Referencing `plateaus_windows.csv` with `plateaus_all.csv`
**Criterion**: Every plateau in `plateaus_windows.csv` must map 1-to-1 to each active sensor in `plateaus_all.csv`.
- Total unique windows in `plateaus_windows.csv`: 142 rows.
- Total sensor-plateau evaluations in `plateaus_all.csv`: 352 rows (343 valid + 9 excluded).
- Expected absence: DW-3 S4 is not acquired in Run 1 (5 plateaus absent, correctly reflected).
- Expected excluded: POLY-2 S0 has 9 rows in Run 1 flagged as `status = EXCLUDED` with empty `fbg_rms_mK`.

### Results:
- No unexpected discrepancies found. All primary and foreign keys match perfectly (142 unique windows across 17 sensors, accounting for DW-3 S4 absent in Run 1 and POLY-2 S0 excluded in Run 1).

**Status**: PASS (100% Coincident)

---

## 5. Check E: Data Quality Classification and Exceptional Flags
1. **PTP Drift Flags**:
   - `PEEK-7 P4_R1`: $\sigma_{spl} = 0.69\text{ mK}$, but $\text{PTP} = 523.0\text{ mK} \ge 150\text{ mK} \implies$ `DRIFTING` (Verified).
   - `PEEK-4 P7_R3`: $\sigma_{spl} = 0.99\text{ mK}$, but $\text{PTP} = 215.5\text{ mK} \ge 150\text{ mK} \implies$ `DRIFTING` (Verified).
2. **Hardware Acquisition Failure**:
   - `POLY-2 S0` in Run 1 (P1_R1 to P9_R1): All 9 rows have `status = EXCLUDED`, `fbg_rms_mK` empty (`NaN`), and `exclusion_reason = "hardware acquisition failure in channel S0 during Run 1"`.
3. **DW-3 Temperatures**:
   - 71 rows in DW-3 verified with non-empty $T_{mean}$ (0 missing values).

---

## Final Verdict
All automated checks (a through e) PASSED with 100% compliance.
