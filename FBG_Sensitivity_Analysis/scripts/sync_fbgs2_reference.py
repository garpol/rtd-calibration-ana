import os
import pandas as pd
import numpy as np

BASE = "/afs/cern.ch/user/v/vgarciap/rtd-calibration-ana/FBG_Sensitivity_Analysis"
fbgs2_res = pd.read_csv(os.path.join(BASE, "figures/fbgs2_smoothness_results.csv"))

# Map of FBGS-2 nominal / global sensitivities from repeatability study
GLOBAL_SENS = {
    "S0": 7.12,
    "S1": 7.15,
    "S2": 7.20,
    "S3": 7.27
}

for filepath in [
    os.path.join(BASE, "figures/all_plateaus_master_table.csv"),
    os.path.join(BASE, "reference/plateaus_all.csv")
]:
    df = pd.read_csv(filepath)
    updated = 0
    for idx, r in fbgs2_res.iterrows():
        p = r["name"]
        run = r["run"]
        for s in range(4):
            sensor_str = f"S{s}"
            mask = (df["fiber"] == "FBGS-2") & (df["sensor"] == sensor_str) & (df["plateau"] == p)
            if mask.any():
                df.loc[mask, "fbg_rms_mK"] = round(r[f"fbg_rms_s{s}"], 3)
                df.loc[mask, "S_pm_per_K"] = GLOBAL_SENS[sensor_str]
                updated += 1
    df.to_csv(filepath, index=False)
    print(f"Updated {updated} FBGS-2 entries in {filepath}")

# Update reference/sensitivity.csv
sens_path = os.path.join(BASE, "reference/sensitivity.csv")
sens_df = pd.read_csv(sens_path)

fiber_summaries = [
    {
        "fiber": "FBGS-2", "sensor": "ALL", "run": "Run 1 (23/04/26)", "date": "2026-04-23",
        "polarization": "Mean", "sensitivity_pm_per_K": 7.08, "error_pm_per_K": 0.11,
        "error_type": "std", "r2": 0.998, "n_points": 8, "fit_range_K": "76-92 K",
        "used_in_analysis": "yes", "source": "notebook"
    },
    {
        "fiber": "FBGS-2", "sensor": "ALL", "run": "Run 2 (27/04/26)", "date": "2026-04-27",
        "polarization": "Mean", "sensitivity_pm_per_K": 7.18, "error_pm_per_K": 0.08,
        "error_type": "std", "r2": 0.999, "n_points": 8, "fit_range_K": "76-92 K",
        "used_in_analysis": "yes", "source": "notebook"
    }
]

for row_dict in fiber_summaries:
    mask = (sens_df["fiber"] == row_dict["fiber"]) & (sens_df["sensor"] == row_dict["sensor"]) & (sens_df["run"] == row_dict["run"])
    if mask.any():
        for k, v in row_dict.items():
            sens_df.loc[mask, k] = v
    else:
        sens_df = pd.concat([sens_df, pd.DataFrame([row_dict])], ignore_index=True)

sens_df.to_csv(sens_path, index=False)
print("Updated reference/sensitivity.csv successfully!")
