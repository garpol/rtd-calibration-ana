#!/usr/bin/env python3
import os
import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 1. Update reference/runs.csv
runs_path = os.path.join(BASE, "reference/runs.csv")
runs_df = pd.read_csv(runs_path)

# Ensure PEEK-4 runs time_shift_s
mask_p4_r1 = (runs_df["fiber"] == "PEEK-4") & (runs_df["run"] == "Run 1 (09/06/26)")
runs_df.loc[mask_p4_r1, "time_shift_s"] = 7200.0

mask_p4_r2 = (runs_df["fiber"] == "PEEK-4") & (runs_df["run"] == "Run 2 (10/06/26)")
runs_df.loc[mask_p4_r2, "time_shift_s"] = 7200.0

mask_p4_r3 = (runs_df["fiber"] == "PEEK-4") & (runs_df["run"] == "Run 3 (11/06/26)")
runs_df.loc[mask_p4_r3, "time_shift_s"] = 0.0
runs_df.loc[mask_p4_r3, "notes"] = "Includes P7_R3 (76.5 K); converters fixed (no time shift required)"

runs_df.to_csv(runs_path, index=False)
print("Updated PEEK-4 in reference/runs.csv successfully!")

# 2. Update reference/sensitivity.csv
sens_path = os.path.join(BASE, "reference/sensitivity.csv")
sens_df = pd.read_csv(sens_path)

# Drop any existing PEEK-4 rows to avoid duplicates or stale entries
sens_df = sens_df[sens_df["fiber"] != "PEEK-4"]

peek4_rows = [
    # Run 1 (09-06-2026)
    {"fiber": "PEEK-4", "sensor": "S0", "run": "Run 1 (09/06/26)", "date": "2026-06-09", "polarization": "Pol P",
     "sensitivity_pm_per_K": 17.760, "error_pm_per_K": 0.060, "error_type": "std", "r2": 0.9999, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-4", "sensor": "S0", "run": "Run 1 (09/06/26)", "date": "2026-06-09", "polarization": "Pol S",
     "sensitivity_pm_per_K": 17.771, "error_pm_per_K": 0.057, "error_type": "std", "r2": 0.9999, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-4", "sensor": "S0", "run": "Run 1 (09/06/26)", "date": "2026-06-09", "polarization": "Mean",
     "sensitivity_pm_per_K": 17.765, "error_pm_per_K": 0.023, "error_type": "std", "r2": 1.0000, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},

    {"fiber": "PEEK-4", "sensor": "S1", "run": "Run 1 (09/06/26)", "date": "2026-06-09", "polarization": "Pol P",
     "sensitivity_pm_per_K": 19.550, "error_pm_per_K": 0.136, "error_type": "std", "r2": 0.9998, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-4", "sensor": "S1", "run": "Run 1 (09/06/26)", "date": "2026-06-09", "polarization": "Pol S",
     "sensitivity_pm_per_K": 19.207, "error_pm_per_K": 0.088, "error_type": "std", "r2": 0.9999, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-4", "sensor": "S1", "run": "Run 1 (09/06/26)", "date": "2026-06-09", "polarization": "Mean",
     "sensitivity_pm_per_K": 19.379, "error_pm_per_K": 0.092, "error_type": "std", "r2": 0.9999, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},

    # Run 2 (10-06-2026)
    {"fiber": "PEEK-4", "sensor": "S0", "run": "Run 2 (10/06/26)", "date": "2026-06-10", "polarization": "Pol P",
     "sensitivity_pm_per_K": 18.287, "error_pm_per_K": 0.104, "error_type": "std", "r2": 0.9999, "n_points": 5, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-4", "sensor": "S0", "run": "Run 2 (10/06/26)", "date": "2026-06-10", "polarization": "Pol S",
     "sensitivity_pm_per_K": 18.232, "error_pm_per_K": 0.076, "error_type": "std", "r2": 0.9999, "n_points": 5, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-4", "sensor": "S0", "run": "Run 2 (10/06/26)", "date": "2026-06-10", "polarization": "Mean",
     "sensitivity_pm_per_K": 18.260, "error_pm_per_K": 0.088, "error_type": "std", "r2": 0.9999, "n_points": 5, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},

    {"fiber": "PEEK-4", "sensor": "S1", "run": "Run 2 (10/06/26)", "date": "2026-06-10", "polarization": "Pol P",
     "sensitivity_pm_per_K": 19.743, "error_pm_per_K": 0.009, "error_type": "std", "r2": 1.0000, "n_points": 5, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-4", "sensor": "S1", "run": "Run 2 (10/06/26)", "date": "2026-06-10", "polarization": "Pol S",
     "sensitivity_pm_per_K": 20.212, "error_pm_per_K": 0.066, "error_type": "std", "r2": 1.0000, "n_points": 5, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-4", "sensor": "S1", "run": "Run 2 (10/06/26)", "date": "2026-06-10", "polarization": "Mean",
     "sensitivity_pm_per_K": 19.977, "error_pm_per_K": 0.029, "error_type": "std", "r2": 1.0000, "n_points": 5, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},

    # Run 3 (11-06-2026)
    {"fiber": "PEEK-4", "sensor": "S0", "run": "Run 3 (11/06/26)", "date": "2026-06-11", "polarization": "Pol P",
     "sensitivity_pm_per_K": 18.658, "error_pm_per_K": 0.102, "error_type": "std", "r2": 0.9998, "n_points": 8, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-4", "sensor": "S0", "run": "Run 3 (11/06/26)", "date": "2026-06-11", "polarization": "Pol S",
     "sensitivity_pm_per_K": 18.681, "error_pm_per_K": 0.143, "error_type": "std", "r2": 0.9996, "n_points": 8, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-4", "sensor": "S0", "run": "Run 3 (11/06/26)", "date": "2026-06-11", "polarization": "Mean",
     "sensitivity_pm_per_K": 18.669, "error_pm_per_K": 0.118, "error_type": "std", "r2": 0.9998, "n_points": 8, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},

    {"fiber": "PEEK-4", "sensor": "S1", "run": "Run 3 (11/06/26)", "date": "2026-06-11", "polarization": "Pol P",
     "sensitivity_pm_per_K": 19.506, "error_pm_per_K": 0.144, "error_type": "std", "r2": 0.9997, "n_points": 8, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-4", "sensor": "S1", "run": "Run 3 (11/06/26)", "date": "2026-06-11", "polarization": "Pol S",
     "sensitivity_pm_per_K": 19.238, "error_pm_per_K": 0.071, "error_type": "std", "r2": 0.9999, "n_points": 8, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-4", "sensor": "S1", "run": "Run 3 (11/06/26)", "date": "2026-06-11", "polarization": "Mean",
     "sensitivity_pm_per_K": 19.372, "error_pm_per_K": 0.074, "error_type": "std", "r2": 0.9999, "n_points": 8, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},

    # GLOBAL (from repeatability report p. 74)
    {"fiber": "PEEK-4", "sensor": "S0", "run": "GLOBAL", "date": "", "polarization": "Mean",
     "sensitivity_pm_per_K": 18.23, "error_pm_per_K": 0.04, "error_type": "std", "r2": 0.9998, "n_points": 20, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "repeatability report"},
    {"fiber": "PEEK-4", "sensor": "S1", "run": "GLOBAL", "date": "", "polarization": "Mean",
     "sensitivity_pm_per_K": 19.58, "error_pm_per_K": 0.04, "error_type": "std", "r2": 0.9998, "n_points": 20, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "repeatability report"},
]

sens_df = pd.concat([sens_df, pd.DataFrame(peek4_rows)], ignore_index=True)
sens_df.to_csv(sens_path, index=False)
print(f"Updated PEEK-4 sensitivities ({len(peek4_rows)} rows) in reference/sensitivity.csv successfully!")

# 3. Synchronize reference/plateaus_all.csv and figures/all_plateaus_master_table.csv
peek4_res = pd.read_csv(os.path.join(BASE, "figures/peek4_smoothness_results.csv"))

GLOBAL_SENS = {"S0": 18.23, "S1": 19.58}

for filepath in [
    os.path.join(BASE, "figures/all_plateaus_master_table.csv"),
    os.path.join(BASE, "reference/plateaus_all.csv")
]:
    df = pd.read_csv(filepath)
    updated = 0
    for idx, r in peek4_res.iterrows():
        p = r["name"]
        for s in (0, 1):
            sensor_str = f"S{s}"
            mask = (df["fiber"] == "PEEK-4") & (df["sensor"] == sensor_str) & (df["plateau"] == p)
            if mask.any():
                df.loc[mask, "fbg_rms_mK"] = round(r[f"fbg_rms_s{s}"], 3)
                df.loc[mask, "S_pm_per_K"] = GLOBAL_SENS[sensor_str]
                updated += 1
    df.to_csv(filepath, index=False)
    print(f"Verified & updated {updated} PEEK-4 entries in {filepath}")
