#!/usr/bin/env python3
"""
Generates complete 20-plateau diagnostic grids for PEEK-4 (Sensor 0 and Sensor 1):
Reads exact metrics from figures/peek4_smoothness_results.csv to guarantee 100% synchronization:
- S0: Good mean = 3.45 ± 1.13 mK, All median = 4.92 mK
- S1: Good mean = 12.52 ± 7.24 mK, All median = 15.66 mK
Grid: 4 rows x 6 cols (20 plateaus + 4-column wide summary card at bottom right).
"""
import os, datetime, numpy as np, pandas as pd, uproot
from scipy.interpolate import splrep, splev
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

OUTPUT_DIR = "/afs/cern.ch/user/v/vgarciap/rtd-calibration-ana/FBG_Sensitivity_Analysis/figures"
BRAIN_DIR = "/afs/cern.ch/user/v/vgarciap/.gemini/antigravity-ide/brain/81cafc34-7bab-4d53-9c9d-8bd02d211614"

# Load exact benchmark metrics from CSV
df_metrics = pd.read_csv(os.path.join(OUTPUT_DIR, "peek4_smoothness_results.csv"))

RUNS_CONFIG = [
    {
        "run_id": "Run 1 (09/06)",
        "file": "/eos/user/j/jcapotor/FBGdata/ROOTFiles/pressure_setup/20260609.root",
        "date": (2026, 6, 9),
        "is_utc": True,
        "fbg_shift_s": 7200.0,
        "sens_s0": 17.765,
        "sens_s1": 19.379,
        "plateaus": [
            ("P1_R1", "14:00", "14:11"),
            ("P2_R1", "14:22", "14:33"),
            ("P3_R1", "14:50", "15:01"),
            ("P4_R1", "15:12", "15:23"),
            ("P5_R1", "15:40", "15:51"),
            ("P6_R1", "16:08", "16:19"),
            ("P7_R1", "16:24", "16:35"),
        ]
    },
    {
        "run_id": "Run 2 (10/06)",
        "file": "/eos/user/j/jcapotor/FBGdata/ROOTFiles/pressure_setup/20260610.root",
        "date": (2026, 6, 10),
        "is_utc": True,
        "fbg_shift_s": 7200.0,
        "sens_s0": 18.260,
        "sens_s1": 19.977,
        "plateaus": [
            ("P1_R2", "14:03", "14:13"),
            ("P2_R2", "14:20", "14:30"),
            ("P3_R2", "14:45", "14:55"),
            ("P4_R2", "15:12", "15:23"),
            ("P5_R2", "15:38", "15:48"),
        ]
    },
    {
        "run_id": "Run 3 (11/06)",
        "file": "/eos/user/j/jcapotor/FBGdata/ROOTFiles/pressure_setup/20260611.root",
        "date": (2026, 6, 11),
        "is_utc": False, # Local CEST -> UTC is h-2
        "fbg_shift_s": 0.0,
        "sens_s0": 18.669,
        "sens_s1": 19.372,
        "plateaus": [
            ("P1_R3", "13:49", "13:59"),
            ("P2_R3", "14:12", "14:22"),
            ("P3_R3", "14:40", "14:50"),
            ("P4_R3", "15:10", "15:20"),
            ("P5_R3", "15:40", "15:50"),
            ("P6_R3", "16:09", "16:19"),
            ("P7_R3", "16:52", "17:02"),
            ("P8_R3", "17:10", "17:20"),
        ]
    }
]

def filter_envelope_fbg2(y, window_size=301, threshold_nm=0.035):
    s = pd.Series(y)
    rolling_q90 = s.rolling(window=window_size, center=True, min_periods=1).quantile(0.90)
    dev = np.abs(s - rolling_q90)
    valid_mask = dev < threshold_nm
    s_clean = s.copy()
    s_clean[~valid_mask] = np.nan
    return s_clean.interpolate(method='linear', limit_direction='both').values

def generate_grid_for_sensor(sensor_idx):
    plateau_data = []

    for run in RUNS_CONFIG:
        with uproot.open(run["file"]) as f:
            peak_data = f["peak"].arrays(["t", "wav"], library="np")
            temp_data = f["temp"].arrays(["t", "temp"], library="np")

        t_temp = np.asarray(temp_data["t"], dtype=float).reshape(-1)
        t_peak = np.asarray(peak_data["t"][:, 0], dtype=float) + run["fbg_shift_s"]
        temp_ref = np.asarray(temp_data["temp"][:, 7], dtype=float)
        
        # Sensor wavelength
        wav_raw = (peak_data["wav"][:, 0, sensor_idx] * 1e9 + peak_data["wav"][:, 1, sensor_idx] * 1e9) / 2.0
        good = (wav_raw > 1500) & np.isfinite(wav_raw)
        t_peak_clean, wav_clean = t_peak[good], wav_raw[good]
        
        if sensor_idx == 1:
            wav_clean = filter_envelope_fbg2(wav_clean)

        dt_fbg = np.median(np.diff(t_peak_clean))
        n_win = max(1, int(round(1.0 / dt_fbg)))
        
        sens_val = run["sens_s0"] if sensor_idx == 0 else run["sens_s1"]
        fbg_mK_all = (wav_clean - np.mean(wav_clean)) * 1000.0 / (sens_val / 1000.0)
        y, m, d = run["date"]

        for name, t_start_str, t_end_str in run["plateaus"]:
            h0, m0 = map(int, t_start_str.split(":"))
            hf, mf = map(int, t_end_str.split(":"))
            if not run["is_utc"]:
                h0 -= 2
                hf -= 2
            t0 = (datetime.datetime(y, m, d, h0, m0) - datetime.datetime(1970, 1, 1)).total_seconds()
            tf = (datetime.datetime(y, m, d, hf, mf) - datetime.datetime(1970, 1, 1)).total_seconds()
            t0_act = t0 + 120.0 # 120 s settling trim

            mT = (t_temp >= t0_act) & (t_temp <= tf)
            tT = t_temp[mT]
            T_raw = temp_ref[mT]
            if len(tT) < 20:
                continue

            t_min = (tT - t0_act) / 60.0
            T_mK = (T_raw - np.mean(T_raw)) * 1000.0
            T_mean = np.mean(T_raw)

            mW = (t_peak_clean >= t0 - 120.0) & (t_peak_clean <= tf + 120.0)
            tW = t_peak_clean[mW]
            fbg_sub = pd.Series(fbg_mK_all[mW]).rolling(n_win, center=True, min_periods=1).mean().values
            fbg_at_rtd = np.interp(tT, tW, fbg_sub)
            fbg_rel = fbg_at_rtd - np.mean(fbg_at_rtd)

            # Spline fit
            n_knots = max(1, int(round((t_min[-1] - t_min[0]) / 2.5)))
            knots = np.linspace(t_min[1], t_min[-2], n_knots + 2)[1:-1]
            tck = splrep(t_min, T_mK, k=3, t=knots)
            spl_fit = splev(t_min, tck)

            # Look up exact CSV benchmark metrics for this plateau
            row_csv = df_metrics[df_metrics["name"] == name].iloc[0]
            rms_spl = float(row_csv["spl_rms"])
            ptp = float(row_csv["ptp"])
            is_good = bool(row_csv["is_good"])
            fbg_rms = float(row_csv[f"fbg_rms_s{sensor_idx}"])

            plateau_data.append({
                "run": run["run_id"],
                "name": name,
                "T_mean": T_mean,
                "t_min": t_min,
                "T_mK": T_mK,
                "spl_fit": spl_fit,
                "fbg_rel": fbg_rel,
                "rms_spl": rms_spl,
                "ptp": ptp,
                "fbg_rms": fbg_rms,
                "selected": is_good
            })

    plt.rcParams.update({
        "font.size": 8.0,
        "font.family": "sans-serif",
        "axes.labelsize": 8.0,
        "axes.titlesize": 8.2,
        "xtick.labelsize": 7.2,
        "ytick.labelsize": 7.2
    })

    fig = plt.figure(figsize=(22.5, 12.0), dpi=300)
    gs = GridSpec(4, 6, figure=fig, hspace=0.35, wspace=0.25)
    slots = [(r, c) for r in range(4) for c in range(6)]

    for idx, p in enumerate(plateau_data):
        r, c = slots[idx]
        ax = fig.add_subplot(gs[r, c])
        ax.plot(p["t_min"], p["T_mK"], 'o', color='#2b2d42', markersize=2.0, alpha=0.6, label='RTD Raw')
        ax.plot(p["t_min"], p["spl_fit"], color='#2a9d8f', lw=1.8, label='Spline Fit')
        ax.plot(p["t_min"], p["fbg_rel"], color='#e76f51', lw=1.3, linestyle='--', alpha=0.85, label='FBG Tracking')

        status_text = "GOOD" if p["selected"] else "DRIFTING"
        status_color = "#2a9d8f" if p["selected"] else "#d90429"
        box_bg = "#e8f5e9" if p["selected"] else "#ffebee"

        ax.set_facecolor(box_bg)
        for spine in ax.spines.values():
            spine.set_edgecolor(status_color)
            spine.set_linewidth(1.8)

        title_str = f"{p['name']} ({p['T_mean']:.1f} K) - {status_text}\nSpline: {p['rms_spl']:.2f} mK | FBG RMS: {p['fbg_rms']:.2f} mK"
        ax.set_title(title_str, fontweight='bold', color=status_color, fontsize=8.0)
        ax.set_xlabel("Time (min)", labelpad=1)
        ax.set_ylabel(r"$\Delta T$ (mK)", labelpad=1)
        ax.grid(True, linestyle=":", alpha=0.5)

        if idx == 0:
            ax.legend(loc='lower left', framealpha=0.85, fontsize=6.8)

    # Horizontal summary panel spanning row 3, columns 2 to 5
    ax_sum = fig.add_subplot(gs[3, 2:])
    ax_sum.axis('off')

    df_p = pd.DataFrame(plateau_data)
    n_tot = len(df_p)
    n_good = df_p['selected'].sum()
    pct_good = n_good / n_tot * 100.0
    good_rms = df_p[df_p['selected']]['fbg_rms']
    mean_good = good_rms.mean()
    std_good = good_rms.std()
    med_all = df_p['fbg_rms'].median()

    sens_name = "Sensor 0 (FBG-1, λ ≈ 1532 nm)" if sensor_idx == 0 else "Sensor 1 (FBG-2, λ ≈ 1535 nm)"
    s_val_str = "S ≈ 18.23 pm/K" if sensor_idx == 0 else "S ≈ 19.58 pm/K"

    summary_text = (
        f"  PEEK-4 (450 µm) -- {sens_name}  |  Sensitivity: {s_val_str}\n"
        f"  ─────────────────────────────────────────────────────────────────────────────────────────────\n"
        f"  • Plateau Statistics:  Total = {n_tot}  |  Quiescent (Good) = {n_good} ({pct_good:.1f}%)  |  Drifting/Turbulent = {n_tot - n_good} ({100.0 - pct_good:.1f}%)\n"
        f"  • FBG Tracking Resolution:  Good Plateaus (mean ± std) = {mean_good:.2f} ± {std_good:.2f} mK  |  All Plateaus (median) = {med_all:.2f} mK\n"
        f"  • Benchmark Criteria (No Cuts):  1. Spline RMS ≤ 1.5 mK   and   2. Peak-to-Peak ΔT < 150 mK"
    )

    ax_sum.text(0.02, 0.5, summary_text, fontsize=9.2, fontweight='bold', color='#023047', va='center',
                family='monospace',
                bbox=dict(boxstyle='round,pad=0.8', facecolor='#f8f9fa', edgecolor='#023047', lw=1.6))

    plt.suptitle(
        f"PEEK-4 (450 µm, Runs 1, 2, 3): Complete Plateau Diagnostic Grid ({sens_name})\n"
        f"Thermal Lag = 0.0 s | Settling Trim = 120 s | Green (GOOD) = Quiescent Plateaus (Spline RMS ≤ 1.5 mK & PTP < 150 mK) | Red (DRIFTING) = Drifting/Turbulent Plateaus",
        fontsize=13, fontweight='bold', y=0.995
    )

    out_prefix = f"peek4_sensor{sensor_idx}_splines_diagnostic_grid"
    out_png = os.path.join(OUTPUT_DIR, f"{out_prefix}.png")
    out_pdf = os.path.join(OUTPUT_DIR, f"{out_prefix}.pdf")
    plt.savefig(out_png, bbox_inches='tight')
    plt.savefig(out_pdf, bbox_inches='tight')
    plt.savefig(os.path.join(BRAIN_DIR, f"{out_prefix}.png"), bbox_inches='tight')

    if sensor_idx == 0:
        plt.savefig(os.path.join(OUTPUT_DIR, "peek4_all_plateaus_spline_grid.png"), bbox_inches='tight')
        plt.savefig(os.path.join(OUTPUT_DIR, "peek4_all_plateaus_spline_grid.pdf"), bbox_inches='tight')

    print(f"Generated {out_pdf} successfully! Good: {mean_good:.2f} ± {std_good:.2f} mK, Med: {med_all:.2f} mK", flush=True)

if __name__ == "__main__":
    print("Generating Sensor 0 grid...")
    generate_grid_for_sensor(0)
    print("Generating Sensor 1 grid...")
    generate_grid_for_sensor(1)
