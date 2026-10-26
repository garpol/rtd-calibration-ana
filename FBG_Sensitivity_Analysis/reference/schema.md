# Schema and Data Dictionary: FBG/RTD Reference Database

This document details the schema, column definitions, data types, physical units, primary/foreign keys, and data validation rules for all datasets in `reference/`.

---

## 1. Primary and Foreign Keys Hierarchy

```
fibers.csv (PK: fiber)
    │
    ├── runs.csv (PK: fiber, run; FK: fiber -> fibers.csv)
    │
    ├── sensors.csv (PK: fiber, sensor; FK: fiber -> fibers.csv)
    │       │
    │       └── sensitivity.csv (PK: fiber, sensor, run, polarization; FK: (fiber, sensor) -> sensors.csv)
    │
    └── plateaus_windows.csv (PK: fiber, run, plateau; FK: (fiber, run) -> runs.csv)
            │
            └── plateaus_all.csv (PK: fiber, sensor, run, plateau;
                                  FK: (fiber, run, plateau) -> plateaus_windows.csv,
                                  FK: (fiber, sensor) -> sensors.csv)
```

---

## 2. Table Schemas

### 2.1 `fibers.csv`
Summary of each physical optical fiber assembly evaluated across the calibration campaigns.

| Column | Type | Units | Description | Example |
| :--- | :--- | :--- | :--- | :--- |
| `fiber` | string | - | Primary Key. Fiber campaign identifier. | `DW-3`, `PEEK-4` |
| `coating` | string | - | Primary polymer/protective coating material. | `ORMOCER-T`, `PEEK` |
| `coating_diameter_um` | integer | um | Calibrated outer coating diameter from `FiberID.xlsx`. | `200`, `450` |
| `n_fbg_total` | integer | - | Total number of FBGs inscribed in the fiber. | `4`, `1` |
| `n_fbg_in_range` | integer | - | Number of FBGs falling within the interrogator spectral window at 77 K. | `4`, `3` |
| `n_runs_valid` | integer | - | Number of valid thermal cycle runs included in the repeatability study. | `3` |
| `campaign_years` | string | - | Years during which the thermal calibration runs were executed. | `2026`, `2024-2025` |
| `reference_rtd` | string | - | Cryogenic reference sensor used to track temperature. | `RTD-6 (Capsule)` |
| `notes` | string | - | Discrepancies between sources (e.g. `FiberID.xlsx` vs nominal report). | `FiberID: 200 um; study: 250 um` |
| `source` | string | - | Source document / file for the record. | `FiberID.xlsx / repeatability report` |

---

### 2.2 `runs.csv`
Experimental metadata for each thermal cycle run per fiber.

| Column | Type | Units | Description | Example |
| :--- | :--- | :--- | :--- | :--- |
| `fiber` | string | - | Fiber identifier (FK). | `DW-3` |
| `run` | string | - | Run label formatted as `Run X (DD/MM/YY)`. | `Run 1 (02/02/26)` |
| `date` | string (ISO) | `YYYY-MM-DD` | Acquisition start date in ISO-8601 format. | `2026-02-02` |
| `notebook_file` | string | - | Filename of the primary analysis Jupyter notebook. | `Analisis_FBG_DW3_T_20260202_1.ipynb` |
| `n_plateaus` | integer | - | Number of stable thermal plateaus extracted in this run. | `5`, `7`, `8`, `9` |
| `n_sensors_measured` | integer | - | Number of FBG sensors successfully acquired in this run. | `3`, `4`, `1` |
| `sensors_measured` | string | - | Comma-separated list of acquired sensor IDs. | `S1, S2, S3` |
| `time_shift_s` | float | s | Global clock synchronization offset applied to align FBG with RTD time. | `7100.0`, `7200.0` |
| `lag_applied_s` | float | s | Cross-correlation lag applied to compensate thermal response delay. | `0.0` |
| `trim_policy` | string | - | Policy used to trim transient edges (e.g. 120 s trim). | `120 s settling trim` |
| `notes` | string | - | Operational notes (e.g., channels not acquired). | `S4 not acquired in Run 1` |
| `source` | string | - | Source of the metadata. | `notebook` |

---

### 2.3 `sensors.csv`
Catalog of each FBG sensor on each fiber.

| Column | Type | Units | Description | Example |
| :--- | :--- | :--- | :--- | :--- |
| `fiber` | string | - | Fiber identifier (FK). | `DW-3` |
| `sensor` | string | - | Standardized sensor identifier matching slide nomenclature (`S0`–`S4`). | `S1`, `S4` |
| `sensor_id_in_notebook` | string | - | Sensor identifier used internally within the Jupyter notebook. | `Sensor 1`, `Sensor 0 (FBG-1)` |
| `wavelength_nm` | float | nm | Nominal Bragg wavelength at room temperature / cryogenic range. | `1530.0`, `1535.0` |
| `in_range_at_76K` | string | `yes`/`no` | Whether the Bragg reflection remains within the interrogator range at 77 K. | `yes` |
| `runs_valid` | string | - | Runs with valid acquisition and evaluation. | `R1, R2, R3`, `R2, R3` |
| `runs_excluded` | string | - | Runs excluded from calibration or quality analysis. | `R1`, empty |
| `exclusion_reason` | string | - | Rationale for exclusion if any. | `hardware acquisition failure...` |
| `source` | string | - | Source of sensor definitions. | `notebook` |

---

### 2.4 `sensitivity.csv`
Bragg wavelength sensitivity to temperature ($S = d\lambda/dT$) evaluated by linear regression against calibrated RTD.

| Column | Type | Units | Description | Example |
| :--- | :--- | :--- | :--- | :--- |
| `fiber` | string | - | Fiber identifier (FK). | `PEEK-4` |
| `sensor` | string | - | Sensor identifier (FK). | `S0` |
| `run` | string | - | Run label or `GLOBAL` for multi-run pooled average. | `Run 1 (18/06/26)`, `GLOBAL` |
| `date` | string (ISO) | `YYYY-MM-DD` | Date of the run (empty for `GLOBAL`). | `2026-06-18` |
| `polarization` | string | `Mean`/`P`/`S` | Optical polarization state analyzed. | `Mean` |
| `sensitivity_pm_per_K` | float | pm_per_K | Sensitivity coefficient slope $d\lambda/dT$. | `18.23`, `4.68` |
| `error_pm_per_K` | float | pm_per_K | Uncertainty on sensitivity slope. | `0.02`, `0.05` |
| `error_type` | string | `std`/`SEM` | Metric of uncertainty: standard deviation or standard error of the mean. | `std`, `SEM` |
| `r2` | float | - | Coefficient of determination of linear fit. | `0.9999` |
| `n_points` | integer | - | Number of calibration plateaus included in the fit. | `7`, `19`, `20` |
| `fit_range_K` | string | K | Temperature span over which the fit was performed. | `77-90 K`, `77-92 K` |
| `used_in_analysis` | string | `yes`/`no` | Flag indicating whether run enters final calibration metrics. | `yes`, `no` (e.g. 2025 runs) |
| `source` | string | - | Source document. | `repeatability report`, `notebook 2025` |

---

### 2.5 `plateaus_windows.csv`
Temporal and thermodynamic definition of every individual plateau window, independent of individual sensor tracking.

| Column | Type | Units | Description | Example |
| :--- | :--- | :--- | :--- | :--- |
| `fiber` | string | - | Fiber identifier (FK). | `PEEK-3` |
| `run` | string | - | Run code (`R1`, `R2`, `R3`). | `R1` |
| `plateau` | string | - | Plateau code (`P1`–`P9`). | `P1` |
| `t_start` | float | s | Acquisition start timestamp of the window. | `35500.0` |
| `t_end` | float | s | Acquisition end timestamp of the window. | `35980.0` |
| `duration_min` | float | min | Total plateau window duration before trimming. | `8.0` |
| `trim_s` | float | s | Settling time trimmed from the start of the window. | `120.0` |
| `eval_duration_min` | float | min | Net plateau duration evaluated after settling trim. | `7.0`, `1.5` |
| `T_mean_K` | float | K | Mean cryostat bath temperature during evaluated window. | `77.34` |
| `rtd_spline_rms_mK` | float | mK | RTD spline smoothness residual ($\sigma_{spl}$). | `0.45` |
| `ptp_mK` | float | mK | Peak-to-peak temperature variation during plateau. | `3.2` |
| `source_cell` | string | - | Notebook code block/cell defining the plateau window. | `analisis_fbg_auto.py / notebook cell` |

---

### 2.6 `plateaus_all.csv`
Master table of sensor-level tracking performance for every plateau and sensor.

| Column | Type | Units | Description | Example |
| :--- | :--- | :--- | :--- | :--- |
| `fiber` | string | - | Fiber identifier (FK). | `DW-3` |
| `sensor` | string | - | Standardized sensor identifier (`S0`–`S4`). | `S1` |
| `run` | string | - | Run code (`R1`, `R2`, `R3`). | `R1` |
| `plateau` | string | - | Plateau code (`P1`–`P9`). | `P1` |
| `T_mean_K` | float | K | Mean bath temperature during plateau. | `77.35` |
| `rms_spl_mK` | float | mK | RTD spline smoothness residual ($\sigma_{spl}$). | `0.42` |
| `ptp_mK` | float | mK | Peak-to-peak temperature excursion. | `2.8` |
| `fbg_rms_mK` | float | mK | Residual RMS of FBG tracking relative to smoothed RTD. Empty if EXCLUDED. | `3.42` |
| `status` | string | `GOOD`/`DRIFTING`/`EXCLUDED` | Status of the plateau. | `GOOD` |
| `duration_min` | float | min | Total window duration. | `8.0` |
| `trim_s` | float | s | Settling time trimmed. | `120.0` |
| `t_start` | float | s | Window start timestamp. | `35500.0` |
| `t_end` | float | s | Window end timestamp. | `35980.0` |
| `wavelength_nm` | float | nm | Central wavelength of FBG. | `1530.0` |
| `S_pm_per_K` | float | pm_per_K | Sensitivity coefficient applied to convert pm to mK. | `4.68` |
| `exclusion_reason` | string | - | Rationale for exclusion if status is EXCLUDED. | `hardware acquisition failure...` |
| `source` | string | - | Source file/script. | `make_figures.py / master table` |

---

## 3. Data Integrity and Classification Criteria

### 3.1 Plateau Quality Classification
- **GOOD**: Satisfies **both** conditions simultaneously:
  1. $\sigma_{spl} \le 1.5\text{ mK}$ (bath temperature variation is smooth on short timescales).
  2. $\text{PTP} < 150\text{ mK}$ (no macro-drift or convective shift during the plateau).
- **DRIFTING**: Any plateau failing either $\sigma_{spl} \le 1.5\text{ mK}$ or $\text{PTP} \ge 150\text{ mK}$.
  - *Explicit PTP border cases*:
    - `PEEK-7 P4_R1`: $\sigma_{spl} = 0.69\text{ mK}$, but $\text{PTP} = 523.0\text{ mK} \ge 150\text{ mK} \implies$ **DRIFTING**.
    - `PEEK-4 P7_R3`: $\sigma_{spl} = 0.99\text{ mK}$, but $\text{PTP} = 215.5\text{ mK} \ge 150\text{ mK} \implies$ **DRIFTING**.
- **EXCLUDED**: Data point invalid due to instrumental or acquisition failure.
  - `POLY-2 S0` in `Run 1 (R1)`: All 9 plateaus marked `EXCLUDED`, `fbg_rms_mK` is empty (`NaN`), and `exclusion_reason` is set to `"hardware acquisition failure in channel S0 during Run 1"`.
