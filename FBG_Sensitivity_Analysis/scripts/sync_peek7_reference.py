import os
import pandas as pd

BASE = "/afs/cern.ch/user/v/vgarciap/rtd-calibration-ana/FBG_Sensitivity_Analysis"

# 1. Update reference/runs.csv
runs_path = os.path.join(BASE, "reference/runs.csv")
runs_df = pd.read_csv(runs_path)

runs_df.loc[(runs_df["fiber"] == "PEEK-7") & (runs_df["run"].str.contains("Run 1")), "time_shift_s"] = 3960.0
runs_df.loc[(runs_df["fiber"] == "PEEK-7") & (runs_df["run"].str.contains("Run 2")), "time_shift_s"] = 3960.0
runs_df.loc[(runs_df["fiber"] == "PEEK-7") & (runs_df["run"].str.contains("Run 3")), "time_shift_s"] = 3600.0

runs_df.to_csv(runs_path, index=False)
print("Updated PEEK-7 time_shift_s in reference/runs.csv successfully!")

# 2. Update reference/sensitivity.csv
sens_path = os.path.join(BASE, "reference/sensitivity.csv")
sens_df = pd.read_csv(sens_path)

peek7_rows = [
    # Run 1 (27-02-2025)
    {"fiber": "PEEK-7", "sensor": "S1", "run": "Run 1 (27/02/25)", "date": "2025-02-27", "polarization": "Pol P",
     "sensitivity_pm_per_K": 18.681, "error_pm_per_K": 0.073, "error_type": "std", "r2": 0.9999, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-7", "sensor": "S1", "run": "Run 1 (27/02/25)", "date": "2025-02-27", "polarization": "Pol S",
     "sensitivity_pm_per_K": 18.641, "error_pm_per_K": 0.062, "error_type": "std", "r2": 0.9999, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-7", "sensor": "S1", "run": "Run 1 (27/02/25)", "date": "2025-02-27", "polarization": "Mean",
     "sensitivity_pm_per_K": 18.661, "error_pm_per_K": 0.047, "error_type": "std", "r2": 1.0000, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},

    {"fiber": "PEEK-7", "sensor": "S2", "run": "Run 1 (27/02/25)", "date": "2025-02-27", "polarization": "Pol P",
     "sensitivity_pm_per_K": 20.137, "error_pm_per_K": 0.326, "error_type": "std", "r2": 0.9987, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-7", "sensor": "S2", "run": "Run 1 (27/02/25)", "date": "2025-02-27", "polarization": "Pol S",
     "sensitivity_pm_per_K": 20.144, "error_pm_per_K": 0.384, "error_type": "std", "r2": 0.9982, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-7", "sensor": "S2", "run": "Run 1 (27/02/25)", "date": "2025-02-27", "polarization": "Mean",
     "sensitivity_pm_per_K": 20.141, "error_pm_per_K": 0.354, "error_type": "std", "r2": 0.9985, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},

    {"fiber": "PEEK-7", "sensor": "S3", "run": "Run 1 (27/02/25)", "date": "2025-02-27", "polarization": "Pol P",
     "sensitivity_pm_per_K": 22.183, "error_pm_per_K": 0.253, "error_type": "std", "r2": 0.9993, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-7", "sensor": "S3", "run": "Run 1 (27/02/25)", "date": "2025-02-27", "polarization": "Pol S",
     "sensitivity_pm_per_K": 22.182, "error_pm_per_K": 0.247, "error_type": "std", "r2": 0.9994, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-7", "sensor": "S3", "run": "Run 1 (27/02/25)", "date": "2025-02-27", "polarization": "Mean",
     "sensitivity_pm_per_K": 22.183, "error_pm_per_K": 0.250, "error_type": "std", "r2": 0.9994, "n_points": 7, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},

    # Run 2 (28-02-2025)
    {"fiber": "PEEK-7", "sensor": "S1", "run": "Run 2 (28/02/25)", "date": "2025-02-28", "polarization": "Pol P",
     "sensitivity_pm_per_K": 18.624, "error_pm_per_K": 0.364, "error_type": "std", "r2": 0.9977, "n_points": 8, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-7", "sensor": "S1", "run": "Run 2 (28/02/25)", "date": "2025-02-28", "polarization": "Pol S",
     "sensitivity_pm_per_K": 18.656, "error_pm_per_K": 0.373, "error_type": "std", "r2": 0.9976, "n_points": 8, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-7", "sensor": "S1", "run": "Run 2 (28/02/25)", "date": "2025-02-28", "polarization": "Mean",
     "sensitivity_pm_per_K": 18.643, "error_pm_per_K": 0.367, "error_type": "std", "r2": 0.9977, "n_points": 8, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},

    {"fiber": "PEEK-7", "sensor": "S2", "run": "Run 2 (28/02/25)", "date": "2025-02-28", "polarization": "Pol P",
     "sensitivity_pm_per_K": 19.008, "error_pm_per_K": 0.408, "error_type": "std", "r2": 0.9972, "n_points": 8, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-7", "sensor": "S2", "run": "Run 2 (28/02/25)", "date": "2025-02-28", "polarization": "Pol S",
     "sensitivity_pm_per_K": 19.026, "error_pm_per_K": 0.418, "error_type": "std", "r2": 0.9971, "n_points": 8, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-7", "sensor": "S2", "run": "Run 2 (28/02/25)", "date": "2025-02-28", "polarization": "Mean",
     "sensitivity_pm_per_K": 19.016, "error_pm_per_K": 0.414, "error_type": "std", "r2": 0.9972, "n_points": 8, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},

    {"fiber": "PEEK-7", "sensor": "S3", "run": "Run 2 (28/02/25)", "date": "2025-02-28", "polarization": "Pol P",
     "sensitivity_pm_per_K": 18.992, "error_pm_per_K": 0.369, "error_type": "std", "r2": 0.9977, "n_points": 8, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-7", "sensor": "S3", "run": "Run 2 (28/02/25)", "date": "2025-02-28", "polarization": "Pol S",
     "sensitivity_pm_per_K": 18.983, "error_pm_per_K": 0.374, "error_type": "std", "r2": 0.9977, "n_points": 8, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-7", "sensor": "S3", "run": "Run 2 (28/02/25)", "date": "2025-02-28", "polarization": "Mean",
     "sensitivity_pm_per_K": 18.986, "error_pm_per_K": 0.372, "error_type": "std", "r2": 0.9977, "n_points": 8, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},

    # Run 3 (10-03-2025)
    {"fiber": "PEEK-7", "sensor": "S1", "run": "Run 3 (10/03/25)", "date": "2025-03-10", "polarization": "Pol P",
     "sensitivity_pm_per_K": 19.509, "error_pm_per_K": 0.164, "error_type": "std", "r2": 0.9998, "n_points": 5, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-7", "sensor": "S1", "run": "Run 3 (10/03/25)", "date": "2025-03-10", "polarization": "Pol S",
     "sensitivity_pm_per_K": 19.430, "error_pm_per_K": 0.180, "error_type": "std", "r2": 0.9997, "n_points": 5, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-7", "sensor": "S1", "run": "Run 3 (10/03/25)", "date": "2025-03-10", "polarization": "Mean",
     "sensitivity_pm_per_K": 19.470, "error_pm_per_K": 0.171, "error_type": "std", "r2": 0.9998, "n_points": 5, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},

    {"fiber": "PEEK-7", "sensor": "S2", "run": "Run 3 (10/03/25)", "date": "2025-03-10", "polarization": "Pol P",
     "sensitivity_pm_per_K": 19.871, "error_pm_per_K": 0.096, "error_type": "std", "r2": 0.9999, "n_points": 5, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-7", "sensor": "S2", "run": "Run 3 (10/03/25)", "date": "2025-03-10", "polarization": "Pol S",
     "sensitivity_pm_per_K": 19.908, "error_pm_per_K": 0.059, "error_type": "std", "r2": 1.0000, "n_points": 5, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-7", "sensor": "S2", "run": "Run 3 (10/03/25)", "date": "2025-03-10", "polarization": "Mean",
     "sensitivity_pm_per_K": 19.889, "error_pm_per_K": 0.068, "error_type": "std", "r2": 1.0000, "n_points": 5, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},

    {"fiber": "PEEK-7", "sensor": "S3", "run": "Run 3 (10/03/25)", "date": "2025-03-10", "polarization": "Pol P",
     "sensitivity_pm_per_K": 19.596, "error_pm_per_K": 0.065, "error_type": "std", "r2": 1.0000, "n_points": 5, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-7", "sensor": "S3", "run": "Run 3 (10/03/25)", "date": "2025-03-10", "polarization": "Pol S",
     "sensitivity_pm_per_K": 19.634, "error_pm_per_K": 0.092, "error_type": "std", "r2": 0.9999, "n_points": 5, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
    {"fiber": "PEEK-7", "sensor": "S3", "run": "Run 3 (10/03/25)", "date": "2025-03-10", "polarization": "Mean",
     "sensitivity_pm_per_K": 19.615, "error_pm_per_K": 0.078, "error_type": "std", "r2": 1.0000, "n_points": 5, "fit_range_K": "76-92 K", "used_in_analysis": "yes", "source": "notebook"},
]

for row_dict in peek7_rows:
    mask = (sens_df["fiber"] == row_dict["fiber"]) & (sens_df["sensor"] == row_dict["sensor"]) & \
           (sens_df["run"] == row_dict["run"]) & (sens_df["polarization"] == row_dict["polarization"])
    if mask.any():
        for k, v in row_dict.items():
            sens_df.loc[mask, k] = v
    else:
        sens_df = pd.concat([sens_df, pd.DataFrame([row_dict])], ignore_index=True)

sens_df.to_csv(sens_path, index=False)
print("Updated PEEK-7 sensitivities in reference/sensitivity.csv successfully!")

# 3. Update master table and plateaus_all
peek7_res = pd.read_csv(os.path.join(BASE, "figures/peek7_smoothness_results.csv"))

GLOBAL_SENS = {"S1": 18.92, "S2": 19.68, "S3": 20.26}

for filepath in [
    os.path.join(BASE, "figures/all_plateaus_master_table.csv"),
    os.path.join(BASE, "reference/plateaus_all.csv")
]:
    df = pd.read_csv(filepath)
    updated = 0
    for idx, r in peek7_res.iterrows():
        p = r["name"]
        for s in (1, 2, 3):
            sensor_str = f"S{s}"
            mask = (df["fiber"] == "PEEK-7") & (df["sensor"] == sensor_str) & (df["plateau"] == p)
            if mask.any():
                df.loc[mask, "fbg_rms_mK"] = round(r[f"fbg_rms_s{s}"], 3)
                df.loc[mask, "S_pm_per_K"] = GLOBAL_SENS[sensor_str]
                updated += 1
    df.to_csv(filepath, index=False)
    print(f"Updated {updated} PEEK-7 entries in {filepath}")
