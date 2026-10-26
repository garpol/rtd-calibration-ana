import os
import pandas as pd

BASE = "/afs/cern.ch/user/v/vgarciap/rtd-calibration-ana/FBG_Sensitivity_Analysis"

# 1. Update reference/runs.csv
runs_path = os.path.join(BASE, "reference/runs.csv")
runs_df = pd.read_csv(runs_path)

runs_df.loc[(runs_df["fiber"] == "PEEK-3") & (runs_df["run"].str.contains("Run 1")), "time_shift_s"] = 7100.0
runs_df.loc[(runs_df["fiber"] == "PEEK-3") & (runs_df["run"].str.contains("Run 2")), "time_shift_s"] = 7100.0
runs_df.loc[(runs_df["fiber"] == "PEEK-3") & (runs_df["run"].str.contains("Run 3")), "time_shift_s"] = 14260.0

runs_df.to_csv(runs_path, index=False)
print("Updated PEEK-3 time_shift_s in reference/runs.csv successfully!")

# 2. Update reference/sensitivity.csv
sens_path = os.path.join(BASE, "reference/sensitivity.csv")
sens_df = pd.read_csv(sens_path)

peek3_rows = [
    # Run 1 (26-03-2026)
    {"fiber": "PEEK-3", "sensor": "S0", "run": "Run 1 (26/03/26)", "date": "2026-03-26", "polarization": "Pol S",
     "sensitivity_pm_per_K": 3.0479, "error_pm_per_K": 0.0162, "error_type": "std", "r2": 0.999858, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-3", "sensor": "S0", "run": "Run 1 (26/03/26)", "date": "2026-03-26", "polarization": "Pol P",
     "sensitivity_pm_per_K": 3.1125, "error_pm_per_K": 0.0270, "error_type": "std", "r2": 0.999625, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-3", "sensor": "S0", "run": "Run 1 (26/03/26)", "date": "2026-03-26", "polarization": "Mean",
     "sensitivity_pm_per_K": 3.0802, "error_pm_per_K": 0.0201, "error_type": "std", "r2": 0.999787, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},

    # Run 2 (27-03-2026)
    {"fiber": "PEEK-3", "sensor": "S0", "run": "Run 2 (27/03/26)", "date": "2026-03-27", "polarization": "Pol S",
     "sensitivity_pm_per_K": 3.0762, "error_pm_per_K": 0.0301, "error_type": "std", "r2": 0.999523, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-3", "sensor": "S0", "run": "Run 2 (27/03/26)", "date": "2026-03-27", "polarization": "Pol P",
     "sensitivity_pm_per_K": 3.0484, "error_pm_per_K": 0.0152, "error_type": "std", "r2": 0.999875, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-3", "sensor": "S0", "run": "Run 2 (27/03/26)", "date": "2026-03-27", "polarization": "Mean",
     "sensitivity_pm_per_K": 3.0623, "error_pm_per_K": 0.0224, "error_type": "std", "r2": 0.999733, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},

    # Run 3 (20-04-2026)
    {"fiber": "PEEK-3", "sensor": "S0", "run": "Run 3 (20/04/26)", "date": "2026-04-20", "polarization": "Pol S",
     "sensitivity_pm_per_K": 3.1122, "error_pm_per_K": 0.0225, "error_type": "std", "r2": 0.999896, "n_points": 4, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-3", "sensor": "S0", "run": "Run 3 (20/04/26)", "date": "2026-04-20", "polarization": "Pol P",
     "sensitivity_pm_per_K": 3.1159, "error_pm_per_K": 0.0495, "error_type": "std", "r2": 0.999495, "n_points": 4, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-3", "sensor": "S0", "run": "Run 3 (20/04/26)", "date": "2026-04-20", "polarization": "Mean",
     "sensitivity_pm_per_K": 3.1141, "error_pm_per_K": 0.0351, "error_type": "std", "r2": 0.999745, "n_points": 4, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
]

for row_dict in peek3_rows:
    mask = (sens_df["fiber"] == row_dict["fiber"]) & (sens_df["sensor"] == row_dict["sensor"]) & \
           (sens_df["run"] == row_dict["run"]) & (sens_df["polarization"] == row_dict["polarization"])
    if mask.any():
        for k, v in row_dict.items():
            sens_df.loc[mask, k] = v
    else:
        sens_df = pd.concat([sens_df, pd.DataFrame([row_dict])], ignore_index=True)

sens_df.to_csv(sens_path, index=False)
print("Updated PEEK-3 sensitivities in reference/sensitivity.csv successfully!")

# 3. Update master table and plateaus_all
peek3_res = pd.read_csv(os.path.join(BASE, "figures/peek3_smoothness_results.csv"))

for filepath in [
    os.path.join(BASE, "figures/all_plateaus_master_table.csv"),
    os.path.join(BASE, "reference/plateaus_all.csv")
]:
    df = pd.read_csv(filepath)
    updated = 0
    for idx, r in peek3_res.iterrows():
        p = r["name"]
        mask = (df["fiber"] == "PEEK-3") & (df["plateau"] == p)
        if mask.any():
            df.loc[mask, "fbg_rms_mK"] = round(r["fbg_rms"], 3)
            df.loc[mask, "S_pm_per_K"] = 3.09
            updated += 1
    df.to_csv(filepath, index=False)
    print(f"Updated {updated} PEEK-3 entries in {filepath}")
