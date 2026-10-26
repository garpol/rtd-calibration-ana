import os
import pandas as pd

BASE = "/afs/cern.ch/user/v/vgarciap/rtd-calibration-ana/FBG_Sensitivity_Analysis"

# 1. Update reference/runs.csv
runs_path = os.path.join(BASE, "reference/runs.csv")
runs_df = pd.read_csv(runs_path)

runs_df.loc[(runs_df["fiber"] == "PEEK-1") & (runs_df["run"].str.contains("Run 1")), "time_shift_s"] = 14400.0
runs_df.loc[(runs_df["fiber"] == "PEEK-1") & (runs_df["run"].str.contains("Run 1")), "notes"] = "Day 1 of 3-day notebook. Early 2024 campaign test."

runs_df.loc[(runs_df["fiber"] == "PEEK-1") & (runs_df["run"].str.contains("Run 2")), "time_shift_s"] = 14400.0
runs_df.loc[(runs_df["fiber"] == "PEEK-1") & (runs_df["run"].str.contains("Run 2")), "notes"] = "Day 2 of 3-day notebook. Early/premature run with few and poorly defined plateaus (bath instability)."

runs_df.loc[(runs_df["fiber"] == "PEEK-1") & (runs_df["run"].str.contains("Run 3")), "time_shift_s"] = 14400.0
runs_df.loc[(runs_df["fiber"] == "PEEK-1") & (runs_df["run"].str.contains("Run 3")), "notes"] = "Day 3 of 3-day notebook. Early/premature run with only 3 plateaus (bath instability / poorly defined plateaus)."

runs_df.to_csv(runs_path, index=False)
print("Updated PEEK-1 in reference/runs.csv successfully!")

# 2. Update reference/fibers.csv
fibers_path = os.path.join(BASE, "reference/fibers.csv")
fibers_df = pd.read_csv(fibers_path)
fibers_df.loc[fibers_df["fiber"] == "PEEK-1", "notes"] = "FiberID.xlsx specifies 440-450 um. Repeatability study cites nominal 400 um. Single sensor S0 at 1554.08 nm. Early/premature 2024 campaign; runs 2 and 3 in particular have limited/poorly defined plateaus."
fibers_df.to_csv(fibers_path, index=False)
print("Updated PEEK-1 in reference/fibers.csv successfully!")

# 3. Update reference/sensitivity.csv
sens_path = os.path.join(BASE, "reference/sensitivity.csv")
sens_df = pd.read_csv(sens_path)

peek1_rows = [
    # Run 1
    {"fiber": "PEEK-1", "sensor": "S0", "run": "Run 1 (26/09/24)", "date": "2024-09-26", "polarization": "Pol P",
     "sensitivity_pm_per_K": 20.74, "error_pm_per_K": 0.23, "error_type": "std", "r2": 0.9995, "n_points": 8, "fit_range_K": "76-90 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-1", "sensor": "S0", "run": "Run 1 (26/09/24)", "date": "2024-09-26", "polarization": "Pol S",
     "sensitivity_pm_per_K": 20.60, "error_pm_per_K": 0.11, "error_type": "std", "r2": 0.9998, "n_points": 8, "fit_range_K": "76-90 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-1", "sensor": "S0", "run": "Run 1 (26/09/24)", "date": "2024-09-26", "polarization": "Mean",
     "sensitivity_pm_per_K": 20.67, "error_pm_per_K": 0.14, "error_type": "std", "r2": 0.9997, "n_points": 8, "fit_range_K": "76-90 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-1", "sensor": "ALL", "run": "Run 1 (26/09/24)", "date": "2024-09-26", "polarization": "Mean",
     "sensitivity_pm_per_K": 20.67, "error_pm_per_K": 0.14, "error_type": "std", "r2": 0.9997, "n_points": 8, "fit_range_K": "76-90 K", "used_in_analysis": "yes", "source": "notebook"},

    # Run 2
    {"fiber": "PEEK-1", "sensor": "S0", "run": "Run 2 (30/09/24)", "date": "2024-09-30", "polarization": "Pol P",
     "sensitivity_pm_per_K": 20.28, "error_pm_per_K": 0.07, "error_type": "std", "r2": 0.9998, "n_points": 6, "fit_range_K": "76-90 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-1", "sensor": "S0", "run": "Run 2 (30/09/24)", "date": "2024-09-30", "polarization": "Pol S",
     "sensitivity_pm_per_K": 20.47, "error_pm_per_K": 0.08, "error_type": "std", "r2": 0.9998, "n_points": 6, "fit_range_K": "76-90 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-1", "sensor": "S0", "run": "Run 2 (30/09/24)", "date": "2024-09-30", "polarization": "Mean",
     "sensitivity_pm_per_K": 20.38, "error_pm_per_K": 0.06, "error_type": "std", "r2": 0.9998, "n_points": 6, "fit_range_K": "76-90 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-1", "sensor": "ALL", "run": "Run 2 (30/09/24)", "date": "2024-09-30", "polarization": "Mean",
     "sensitivity_pm_per_K": 20.38, "error_pm_per_K": 0.06, "error_type": "std", "r2": 0.9998, "n_points": 6, "fit_range_K": "76-90 K", "used_in_analysis": "yes", "source": "notebook"},

    # Run 3
    {"fiber": "PEEK-1", "sensor": "S0", "run": "Run 3 (01/10/24)", "date": "2024-10-01", "polarization": "Pol P",
     "sensitivity_pm_per_K": 20.62, "error_pm_per_K": 0.00, "error_type": "std", "r2": 0.9999, "n_points": 3, "fit_range_K": "76-90 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-1", "sensor": "S0", "run": "Run 3 (01/10/24)", "date": "2024-10-01", "polarization": "Pol S",
     "sensitivity_pm_per_K": 20.83, "error_pm_per_K": 0.03, "error_type": "std", "r2": 0.9999, "n_points": 3, "fit_range_K": "76-90 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-1", "sensor": "S0", "run": "Run 3 (01/10/24)", "date": "2024-10-01", "polarization": "Mean",
     "sensitivity_pm_per_K": 20.73, "error_pm_per_K": 0.01, "error_type": "std", "r2": 0.9999, "n_points": 3, "fit_range_K": "76-90 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-1", "sensor": "ALL", "run": "Run 3 (01/10/24)", "date": "2024-10-01", "polarization": "Mean",
     "sensitivity_pm_per_K": 20.73, "error_pm_per_K": 0.01, "error_type": "std", "r2": 0.9999, "n_points": 3, "fit_range_K": "76-90 K", "used_in_analysis": "yes", "source": "notebook"},
]

for row_dict in peek1_rows:
    mask = (sens_df["fiber"] == row_dict["fiber"]) & (sens_df["sensor"] == row_dict["sensor"]) & \
           (sens_df["run"] == row_dict["run"]) & (sens_df["polarization"] == row_dict["polarization"])
    if mask.any():
        for k, v in row_dict.items():
            sens_df.loc[mask, k] = v
    else:
        sens_df = pd.concat([sens_df, pd.DataFrame([row_dict])], ignore_index=True)

sens_df.to_csv(sens_path, index=False)
print("Updated PEEK-1 sensitivities in reference/sensitivity.csv successfully!")

# 4. Update figures/all_plateaus_master_table.csv and reference/plateaus_all.csv
peek1_res = pd.read_csv(os.path.join(BASE, "figures/peek1_smoothness_results.csv"))

for filepath in [
    os.path.join(BASE, "figures/all_plateaus_master_table.csv"),
    os.path.join(BASE, "reference/plateaus_all.csv")
]:
    df = pd.read_csv(filepath)
    updated = 0
    for idx, r in peek1_res.iterrows():
        p = r["name"]
        mask = (df["fiber"] == "PEEK-1") & (df["plateau"] == p)
        if mask.any():
            df.loc[mask, "fbg_rms_mK"] = round(r["fbg_rms"], 3)
            df.loc[mask, "S_pm_per_K"] = 20.59
            updated += 1
    df.to_csv(filepath, index=False)
    print(f"Updated {updated} PEEK-1 entries in {filepath}")

