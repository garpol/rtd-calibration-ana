import os
import pandas as pd

BASE = "/afs/cern.ch/user/v/vgarciap/rtd-calibration-ana/FBG_Sensitivity_Analysis"

# 1. Update reference/runs.csv
runs_path = os.path.join(BASE, "reference/runs.csv")
runs_df = pd.read_csv(runs_path)

runs_df.loc[(runs_df["fiber"] == "POLY-2") & (runs_df["run"].str.contains("Run 1")), "time_shift_s"] = 14280.0
runs_df.loc[(runs_df["fiber"] == "POLY-2") & (runs_df["run"].str.contains("Run 2")), "time_shift_s"] = 14290.0
runs_df.loc[(runs_df["fiber"] == "POLY-2") & (runs_df["run"].str.contains("Run 3")), "time_shift_s"] = 14290.0

runs_df.to_csv(runs_path, index=False)
print("Updated POLY-2 time_shift_s in reference/runs.csv successfully!")

# 2. Update reference/sensitivity.csv
sens_path = os.path.join(BASE, "reference/sensitivity.csv")
sens_df = pd.read_csv(sens_path)

poly2_rows = [
    # Run 1
    {"fiber": "POLY-2", "sensor": "S0", "run": "Run 1 (30/04/26)", "date": "2026-04-30", "polarization": "Pol P",
     "sensitivity_pm_per_K": -9.52, "error_pm_per_K": 6.83, "error_type": "std", "r2": 0.2172, "n_points": 9, "fit_range_K": "76-92 K", "used_in_analysis": "no", "source": "notebook"},
    {"fiber": "POLY-2", "sensor": "S0", "run": "Run 1 (30/04/26)", "date": "2026-04-30", "polarization": "Pol S",
     "sensitivity_pm_per_K": 21.64, "error_pm_per_K": 5.70, "error_type": "std", "r2": 0.6736, "n_points": 9, "fit_range_K": "76-92 K", "used_in_analysis": "no", "source": "notebook"},
    {"fiber": "POLY-2", "sensor": "S1", "run": "Run 1 (30/04/26)", "date": "2026-04-30", "polarization": "Pol P",
     "sensitivity_pm_per_K": 3.60, "error_pm_per_K": 0.02, "error_type": "std", "r2": 0.9997, "n_points": 9, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "POLY-2", "sensor": "S1", "run": "Run 1 (30/04/26)", "date": "2026-04-30", "polarization": "Pol S",
     "sensitivity_pm_per_K": 3.64, "error_pm_per_K": 0.05, "error_type": "std", "r2": 0.9988, "n_points": 9, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "POLY-2", "sensor": "S1", "run": "Run 1 (30/04/26)", "date": "2026-04-30", "polarization": "Mean",
     "sensitivity_pm_per_K": 3.62, "error_pm_per_K": 0.02, "error_type": "std", "r2": 0.9998, "n_points": 9, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "POLY-2", "sensor": "ALL", "run": "Run 1 (30/04/26)", "date": "2026-04-30", "polarization": "Mean",
     "sensitivity_pm_per_K": 3.62, "error_pm_per_K": 0.02, "error_type": "std", "r2": 0.9998, "n_points": 9, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},

    # Run 2
    {"fiber": "POLY-2", "sensor": "S0", "run": "Run 2 (11/05/26)", "date": "2026-05-11", "polarization": "Pol S",
     "sensitivity_pm_per_K": 3.586, "error_pm_per_K": 0.030, "error_type": "std", "r2": 0.999650, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "POLY-2", "sensor": "S0", "run": "Run 2 (11/05/26)", "date": "2026-05-11", "polarization": "Pol P",
     "sensitivity_pm_per_K": 3.585, "error_pm_per_K": 0.037, "error_type": "std", "r2": 0.999454, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "POLY-2", "sensor": "S0", "run": "Run 2 (11/05/26)", "date": "2026-05-11", "polarization": "Mean",
     "sensitivity_pm_per_K": 3.585, "error_pm_per_K": 0.024, "error_type": "std", "r2": 0.999559, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "POLY-2", "sensor": "S1", "run": "Run 2 (11/05/26)", "date": "2026-05-11", "polarization": "Pol S",
     "sensitivity_pm_per_K": 3.540, "error_pm_per_K": 0.022, "error_type": "std", "r2": 0.999801, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "POLY-2", "sensor": "S1", "run": "Run 2 (11/05/26)", "date": "2026-05-11", "polarization": "Pol P",
     "sensitivity_pm_per_K": 3.688, "error_pm_per_K": 0.038, "error_type": "std", "r2": 0.999483, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "POLY-2", "sensor": "S1", "run": "Run 2 (11/05/26)", "date": "2026-05-11", "polarization": "Mean",
     "sensitivity_pm_per_K": 3.614, "error_pm_per_K": 0.022, "error_type": "std", "r2": 0.999684, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},

    # Run 3
    {"fiber": "POLY-2", "sensor": "S0", "run": "Run 3 (12/05/26)", "date": "2026-05-12", "polarization": "Pol S",
     "sensitivity_pm_per_K": 3.714, "error_pm_per_K": 0.025, "error_type": "std", "r2": 0.999775, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "POLY-2", "sensor": "S0", "run": "Run 3 (12/05/26)", "date": "2026-05-12", "polarization": "Pol P",
     "sensitivity_pm_per_K": 3.657, "error_pm_per_K": 0.016, "error_type": "std", "r2": 0.999902, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "POLY-2", "sensor": "S0", "run": "Run 3 (12/05/26)", "date": "2026-05-12", "polarization": "Mean",
     "sensitivity_pm_per_K": 3.685, "error_pm_per_K": 0.015, "error_type": "std", "r2": 0.999850, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "POLY-2", "sensor": "S1", "run": "Run 3 (12/05/26)", "date": "2026-05-12", "polarization": "Pol S",
     "sensitivity_pm_per_K": 3.569, "error_pm_per_K": 0.027, "error_type": "std", "r2": 0.999704, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "POLY-2", "sensor": "S1", "run": "Run 3 (12/05/26)", "date": "2026-05-12", "polarization": "Pol P",
     "sensitivity_pm_per_K": 3.823, "error_pm_per_K": 0.078, "error_type": "std", "r2": 0.997947, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "POLY-2", "sensor": "S1", "run": "Run 3 (12/05/26)", "date": "2026-05-12", "polarization": "Mean",
     "sensitivity_pm_per_K": 3.696, "error_pm_per_K": 0.041, "error_type": "std", "r2": 0.999588, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
]

for row_dict in poly2_rows:
    mask = (sens_df["fiber"] == row_dict["fiber"]) & (sens_df["sensor"] == row_dict["sensor"]) & \
           (sens_df["run"] == row_dict["run"]) & (sens_df["polarization"] == row_dict["polarization"])
    if mask.any():
        for k, v in row_dict.items():
            sens_df.loc[mask, k] = v
    else:
        sens_df = pd.concat([sens_df, pd.DataFrame([row_dict])], ignore_index=True)

sens_df.to_csv(sens_path, index=False)
print("Updated POLY-2 sensitivities in reference/sensitivity.csv successfully!")
