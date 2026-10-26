# Cryogenic FBG Thermal Sensitivity & Tracking Resolution Analysis (DUNE / protoDUNE)

Framework for thermal sensitivity calibration and cryogenic tracking resolution analysis of Fiber Bragg Grating (FBG) optical sensors versus Resistance Temperature Detectors (RTD PT102) in the 76–92 K liquid nitrogen / argon bath setup.

---

## 🔬 Overview & Fibers Analyzed

The project analyzes 7 optical fibers (17 individual FBG sensors) across 21 cryogenic runs:

| Fiber Name | Coating / Diameter | Sensors | Plateaus (R1/R2/R3) | Total Rows | Calibrated Sensitivity (pm/K) | Good Tracking RMS (mK) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **DW-3** | Draw Tower (125 µm) | 4 (S1–S4) | 19 (5 / 7 / 7) | 71 | 4.67 – 4.78 | 3.32 – 28.53 |
| **FBGS-2** | DTG ORMOCER (125 µm) | 4 (S0–S3) | 25 (8 / 9 / 8) | 100 | 7.12 – 7.27 | 8.59 – 15.53 |
| **POLY-2** | Polyimide (125 µm) | 2 (S0, S1) | 23 (9 / 7 / 7) | 46 | 3.64 | 3.62 – 8.02 |
| **PEEK-1** | PEEK (450 µm) | 1 (S0) | 17 (8 / 6 / 3) | 17 | 20.59 | 4.14 ± 2.04 |
| **PEEK-3** | PEEK (450 µm) | 1 (S0) | 18 (7 / 7 / 4) | 18 | 3.09 | 8.09 ± 3.17 |
| **PEEK-7** | PEEK (450 µm) | 3 (S1–S3) | 20 (7 / 8 / 5) | 60 | 18.92 – 20.26 | 17.49 ± 11.08 |
| **PEEK-4** | PEEK (450 µm) | 2 (S0, S1) | 20 (7 / 5 / 8) | 40 | 18.23 – 19.58 | 3.45 (S0) / 12.52 (S1) |
| **TOTAL** | — | **17** | **142 plateaus** | **352** | — | — |

---

## 📁 Repository Structure

```
FBG_Sensitivity_Analysis/
├── reference/                         # Single source of truth (notebook-verified data)
│   ├── fibers.csv                     # 7 fibers metadata, coatings, and specs
│   ├── runs.csv                       # 21 experimental runs (timestamps, TIME_SHIFT, trims)
│   ├── sensors.csv                    # 17 sensors base wavelengths and status
│   ├── sensitivity.csv                # Calibrated sensitivities (Pol P, Pol S, Mean, GLOBAL)
│   ├── plateaus_windows.csv           # 142 manual plateau windows extracted from notebooks
│   ├── plateaus_all.csv               # 352 evaluated sensor-plateau rows
│   └── manifest.csv                   # Figure manifest linking files to slide decks
├── figures/                           # Canonical figures and master dataset
│   ├── all_plateaus_master_table.csv  # Canonical master table (identical to plateaus_all.csv)
│   ├── manifest.csv                   # Manifest mapping figures to presentation slides
│   ├── unified_fbg_tracking_resolution.pdf/.png  # Global ranking across all 17 sensors
│   ├── unified_fiber_comparison.pdf/.png         # Fiber-by-fiber comparative cards
│   ├── unified_rtd_plateau_quality.pdf/.png      # Global RTD bath stability overview
│   └── *_splines_diagnostic_grid.pdf/.png        # Individual sensor 20-plateau diagnostic grids
├── scripts/                           # Processing, synchronization and plotting pipeline
│   ├── sync_*_reference.py            # Scripts to populate reference/ from notebooks
│   ├── generate_*_sensor_grids.py     # Diagnostic spline grid generators
│   ├── plot_all_fibers_unified_summary.py        # Global summary table generator
│   └── plot_unified_fbg_tracking_resolution.py   # Global ranking plot generator
├── slides/                            # LaTeX Beamer presentation
│   ├── build_slides.py                # Automated slide builder from reference data
│   ├── rtd_plateau_quality_all_fibers.tex        # Beamer presentation LaTeX source
│   ├── rtd_plateau_quality_all_fibers.pdf        # Compiled 31-slide presentation
│   └── archive/                       # Archive of intermediate draft presentations
├── AGENTS.md                          # Mandatory agent rules and single source of truth guidelines
└── README.md                          # Repository documentation
```

---

## ⚙️ Analysis Workflow & Criteria

1. **Quiescent Plateau Criterion**:
   - $\sigma_{\text{spl}} \le 1.5\text{ mK}$ (cubic smoothing spline on RTD reference) AND $\text{PTP} < 150\text{ mK}$.
   - Classification: `GOOD` (quiescent bath) vs. `DRIFTING` (turbulent/temperature ramp).
2. **FBG Tracking Resolution**:
   - Calculated as $\text{RMS}(T_{\text{FBG}} - T_{\text{RTD}})$ evaluated on the plateau window after settling trim.
   - Zero-lag ($0.0\text{ s}$) baseline analysis with no arbitrary data cuts.
3. **Single Source of Truth**:
   - All statistics in slides, tables, and plots are recalculated programmatically from `figures/all_plateaus_master_table.csv`.

---

## 🚀 Quick Execution Guide

### 1. Synchronize Reference Data
```bash
python3 scripts/sync_fbgs2_reference.py
python3 scripts/sync_poly2_reference.py
python3 scripts/sync_peek1_reference.py
python3 scripts/sync_peek3_reference.py
python3 scripts/sync_peek7_reference.py
python3 scripts/sync_peek4_reference.py
```

### 2. Regenerate Diagnostic Grids & Global Figures
```bash
# Individual diagnostic grids
python3 scripts/generate_dw3_smoothness_analysis.py
python3 scripts/generate_fbgs2_smoothness_analysis.py
python3 scripts/generate_poly2_sensor_grids.py
python3 scripts/plot_all_peek1_splines_grid.py
python3 scripts/plot_all_peek3_splines_grid.py
python3 scripts/generate_peek7_smoothness_analysis.py
python3 scripts/generate_peek4_sensor_grids.py

# Global comparison and tracking resolution ranking
python3 scripts/plot_all_fibers_unified_summary.py
python3 scripts/plot_unified_fbg_tracking_resolution.py
```

### 3. Build & Compile Presentation Slides
```bash
python3 slides/build_slides.py
cd slides
pdflatex -interaction=nonstopmode rtd_plateau_quality_all_fibers.tex
pdflatex -interaction=nonstopmode rtd_plateau_quality_all_fibers.tex
cd ..
```

The resulting 31-slide PDF is generated at `slides/rtd_plateau_quality_all_fibers.pdf`.

---

## 👥 Authors & Collaborators

- **Victoria Garcia** - RTD & FBG cryogenic calibration analysis (victoriagarciapol@gmail.com)
- DUNE Cryogenic Instrumentation & Slow Controls Consortium
