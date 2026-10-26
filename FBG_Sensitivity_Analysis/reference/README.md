# FBG/RTD Reference Database

A consolidated, single-source-of-truth reference database of cryogenic thermal calibration experiments for Fiber Bragg Grating (FBG) sensors and reference RTDs across 7 fiber assemblies.

---

## 1. Directory Structure

```
reference/
├── fibers.csv             # Physical properties, coatings, and diameters for the 7 fibers
├── runs.csv               # Thermal calibration run metadata, timestamps, and plateau counts
├── sensors.csv            # Central Bragg wavelengths, valid runs, and notebook sensor IDs
├── sensitivity.csv        # Calibration sensitivities (dlambda/dT) per run and global pooled fits
├── plateaus_windows.csv   # Temporal and RTD thermodynamic metrics for all 142 plateau windows
├── plateaus_all.csv       # Master evaluation table for all 352 sensor-plateau combinations
├── schema.md              # Complete data dictionary, column definitions, units, and keys
├── context_for_ai.md      # Concise 2-page reference summary to initialize AI conversations
├── checks.md              # Formal integrity check report verifying all data against reports
└── MISSING.md             # Explicit documentation of unmeasured or excluded channels
```

---

## 2. Usage Rules

1. **Single Source of Truth**: All numerical figures, tables, slide recuadro values, and plots are derived directly from `reference/*.csv`. Never estimate, interpolate, or invent values.
2. **Standard Vocabulary**: Plateau classification strictly uses:
   - `GOOD`: $\sigma_{spl} \le 1.5\text{ mK}$ and $\text{PTP} < 150\text{ mK}$.
   - `DRIFTING`: $\sigma_{spl} > 1.5\text{ mK}$ or $\text{PTP} \ge 150\text{ mK}$.
   - `EXCLUDED`: Instrumental or channel acquisition failure.
3. **No Direct Notebook Reloading**: For routine analysis, presentations, and cross-checks, all interactions must read from `reference/` without reopening raw notebooks or ROOT files.
